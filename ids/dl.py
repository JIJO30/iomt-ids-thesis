"""Deep-learning models and their training (PyTorch), used by stages 16-18.

Models take RAW flow features; the input scaling (signed log, then standardisation with training
statistics) is part of the model, so the saved model is the whole deployable classifier.

PROPOSED: CnnGru - a lightweight hybrid over a causal window of k consecutive flows.
    every flow  -> embedding (linear 45 -> w, GELU)
    CNN branch  -> 1-D convolution over time (kernel 3) + GELU, averaged over the window
    GRU branch  -> GRU over the window, last hidden state
    fused head  -> concat (2w) -> linear w -> GELU -> dropout -> classes
REFERENCE: MezinaUnetPPLstm - Mezina & Nurmi 2025 (IEEE Access 13:57589), Sec. III-C, rebuilt from the text.
    One flow at a time: the 45 features are the 1-D "signal" for both branches.
    UNet++ branch: 5 levels, ConvBlock = Conv1d(kernel 3) -> Dropout 0.1 -> LayerNorm -> GELU, filters
        32/64/128/256/512, average pooling (size 2, stride 2), nested skip connections (X^{i,j}).
    LSTM branch: three pairs of LSTM layers (32, 64, 128 units), Dropout 0.3, global average pooling.
    Head: concat -> Dense 64 -> Dropout 0.3 -> Dense 16 -> Dropout 0.3 -> classes.
    Loss: focal loss (alpha 0.5, gamma 1.5); Adam, learning rate 0.001, reduced on plateau; batch 256.
    Assumptions where the text is not explicit (Figure 4 is an image): the UNet++ output is a 1x1
    convolution back to one channel (the "reconstructed signal", 45 values); "three pairs" = two stacked
    LSTM layers of each size; the dense layers use ReLU; upsampling is nearest-neighbour to the skip length.
"""
import copy
import io
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from .metrics import evaluate
from .windows import window_index

DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')


# ----------------------------------------------------------------------------
# Input scaling (inside every model)
# ----------------------------------------------------------------------------
def signed_log(x):
    return torch.sign(x) * torch.log1p(torch.abs(x))


class InputScaler(nn.Module):
    """sign(x) * log(1 + |x|), then (z - mean) / std with statistics of the TRAINING rows."""
    def __init__(self, n_features):
        super().__init__()
        self.register_buffer('mean', torch.zeros(n_features))
        self.register_buffer('std', torch.ones(n_features))

    @torch.no_grad()
    def fit(self, X):
        z = signed_log(torch.nan_to_num(torch.as_tensor(X, dtype=torch.float32, device=self.mean.device), nan=0.0))
        std = z.std(0)
        self.mean.copy_(z.mean(0))
        self.std.copy_(torch.where(std > 1e-6, std, torch.ones_like(std)))   # constant features stay at 0
        return self

    def forward(self, x):
        z = (signed_log(x) - self.mean) / self.std
        return torch.nan_to_num(z, nan=0.0, posinf=0.0, neginf=0.0)


# ----------------------------------------------------------------------------
# Proposed model
# ----------------------------------------------------------------------------
class CnnGru(nn.Module):
    kind = 'proposed'

    def __init__(self, n_features, n_classes, window, width=32, dropout=0.1):
        super().__init__()
        self.window, self.config = window, {'window': window, 'width': width, 'dropout': dropout}
        self.scaler = InputScaler(n_features)
        self.embed = nn.Sequential(nn.Linear(n_features, width), nn.GELU())
        self.conv = nn.Sequential(nn.Conv1d(width, width, 3, padding=1), nn.GELU())
        self.gru = nn.GRU(width, width, batch_first=True)
        self.head = nn.Sequential(nn.Linear(2 * width, width), nn.GELU(), nn.Dropout(dropout), nn.Linear(width, n_classes))

    def forward(self, x):                                  # x: (batch, window, features), raw values
        h = self.embed(self.scaler(x))
        cnn = self.conv(h.transpose(1, 2)).mean(2)
        _, g = self.gru(h)
        return self.head(torch.cat([cnn, g[-1]], 1))


# ----------------------------------------------------------------------------
# Reference model: Mezina & Nurmi 2025
# ----------------------------------------------------------------------------
class ConvBlock(nn.Module):
    def __init__(self, cin, cout, dropout=0.1):
        super().__init__()
        self.conv, self.drop, self.norm = nn.Conv1d(cin, cout, 3, padding=1), nn.Dropout(dropout), nn.LayerNorm(cout)

    def forward(self, x):                                  # (batch, channels, length)
        x = self.drop(self.conv(x))
        return F.gelu(self.norm(x.transpose(1, 2)).transpose(1, 2))


class UnetPP1d(nn.Module):
    def __init__(self, filters=(32, 64, 128, 256, 512)):
        super().__init__()
        self.L = len(filters)
        self.blocks = nn.ModuleDict()
        for i in range(self.L):
            for j in range(self.L - i):
                cin = (1 if i == 0 else filters[i - 1]) if j == 0 else filters[i] * j + filters[i + 1]
                self.blocks[f'{i}_{j}'] = ConvBlock(cin, filters[i])
        self.pool = nn.AvgPool1d(2, 2)
        self.out = nn.Conv1d(filters[0], 1, 1)

    def forward(self, x):                                  # (batch, 1, features)
        X = {}
        for i in range(self.L):
            X[i, 0] = self.blocks[f'{i}_0'](x if i == 0 else self.pool(X[i - 1, 0]))
        for j in range(1, self.L):
            for i in range(self.L - j):
                up = F.interpolate(X[i + 1, j - 1], size=X[i, 0].shape[-1], mode='nearest')
                X[i, j] = self.blocks[f'{i}_{j}'](torch.cat([X[i, m] for m in range(j)] + [up], 1))
        return self.out(X[0, self.L - 1]).flatten(1)


class MezinaUnetPPLstm(nn.Module):
    kind = 'mezina'

    def __init__(self, n_features, n_classes):
        super().__init__()
        self.window, self.config = 1, {'window': 1}
        self.scaler = InputScaler(n_features)
        self.unet = UnetPP1d()
        self.lstms = nn.ModuleList()
        cin = 1
        for units in (32, 64, 128):
            self.lstms.append(nn.LSTM(cin, units, num_layers=2, batch_first=True))
            cin = units
        self.lstm_drop = nn.Dropout(0.3)
        self.head = nn.Sequential(nn.Linear(n_features + 128, 64), nn.ReLU(), nn.Dropout(0.3),
                                  nn.Linear(64, 16), nn.ReLU(), nn.Dropout(0.3), nn.Linear(16, n_classes))

    def forward(self, x):                                  # (batch, 1, features): one flow
        z = self.scaler(x[:, -1])
        u = self.unet(z[:, None, :])
        h = z[:, :, None]
        for lstm in self.lstms:
            h, _ = lstm(h)
            h = self.lstm_drop(h)
        return self.head(torch.cat([u, h.mean(1)], 1))


def focal_loss(logits, y, alpha=0.5, gamma=1.5):
    logp = F.log_softmax(logits.float(), 1).gather(1, y[:, None]).squeeze(1)
    return (-alpha * (1 - logp.exp()) ** gamma * logp).mean()


def cross_entropy(logits, y):
    return F.cross_entropy(logits.float(), y)


LOSSES = {'proposed': cross_entropy, 'mezina': focal_loss}


def build(kind, n_features, n_classes, config, dropout=0.1):
    if kind == 'proposed':
        return CnnGru(n_features, n_classes, int(config['window']), int(config['width']), float(config.get('dropout', dropout)))
    return MezinaUnetPPLstm(n_features, n_classes)


# ----------------------------------------------------------------------------
# Data on the GPU and training
# ----------------------------------------------------------------------------
class Rows:
    """Feature rows and their run starts on the GPU; gathers causal windows of any length."""
    def __init__(self, X, run_start):
        self.X = torch.as_tensor(np.ascontiguousarray(X), dtype=torch.float32, device=DEVICE)
        self.rs = torch.as_tensor(run_start, dtype=torch.int64, device=DEVICE)

    def windows(self, ends, k):
        return self.X[window_index(ends, self.rs, k)]


def as_index(a):
    return torch.as_tensor(np.asarray(a), dtype=torch.int64, device=DEVICE)


@torch.no_grad()
def predict(model, rows, ends, batch):
    """Class probabilities (numpy float32) for the windows ending at `ends`."""
    model.eval()
    ends = as_index(ends)
    out = []
    for a in range(0, len(ends), batch):
        with torch.autocast(DEVICE.type, enabled=DEVICE.type == 'cuda'):
            logits = model(rows.windows(ends[a:a + batch], model.window))
        out.append(torch.softmax(logits.float(), 1).cpu())
    return torch.cat(out).numpy()


def loss_from_proba(kind, proba, y):
    p = np.clip(proba[np.arange(len(y)), y].astype(np.float64), 1e-7, 1)
    if kind == 'mezina':
        return float(np.mean(-0.5 * (1 - p) ** 1.5 * np.log(p)))
    return float(np.mean(-np.log(p)))


def fit(model, rows, y, class_ends, cfg, seed, val=None, epochs=None, lr_by_epoch=None, names=None, log=print):
    """Train with the same number of windows per class every epoch (equal class representation).

    With val=(ends, y_val): early stopping on validation macro-F1 (patience), learning rate reduced on
    plateau; the best epoch's weights are kept. Without val: a fixed number of epochs replaying the
    learning rates of an earlier run (refit on train + validation).
    Returns the per-epoch history and the best (or last) epoch."""
    torch.manual_seed(seed)
    g = torch.Generator(device=DEVICE).manual_seed(seed)
    model.to(DEVICE)
    loss_fn = LOSSES[model.kind]
    opt = torch.optim.Adam(model.parameters(), lr=cfg['learning_rate'])
    sched = (torch.optim.lr_scheduler.ReduceLROnPlateau(opt, mode='max', factor=cfg['lr_reduce_factor'],
                                                        patience=cfg['lr_reduce_patience']) if val is not None else None)
    scaler = torch.amp.GradScaler(enabled=DEVICE.type == 'cuda')
    y_t = as_index(y)
    class_ends = [as_index(c) for c in class_ends]
    n_per_class, bs = cfg['samples_per_class_per_epoch'], cfg['batch_size']
    history, best_f1, best_state, best_epoch, wait = [], -1.0, None, 0, 0
    for epoch in range(1, (epochs or cfg['max_epochs']) + 1):
        if lr_by_epoch is not None:
            for grp in opt.param_groups:
                grp['lr'] = lr_by_epoch[epoch - 1]
        lr = opt.param_groups[0]['lr']
        model.train()
        ends = torch.cat([c[torch.randint(len(c), (n_per_class,), generator=g, device=DEVICE)] for c in class_ends if len(c)])
        ends = ends[torch.randperm(len(ends), generator=g, device=DEVICE)]
        total = torch.zeros((), device=DEVICE)
        t0 = time.perf_counter()
        for a in range(0, len(ends), bs):
            e = ends[a:a + bs]
            with torch.autocast(DEVICE.type, enabled=DEVICE.type == 'cuda'):
                loss = loss_fn(model(rows.windows(e, model.window)), y_t[e])
            opt.zero_grad(set_to_none=True)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            total += loss.detach() * len(e)
        rec = {'epoch': epoch, 'learning_rate': lr, 'train_loss': float(total) / len(ends),
               'epoch_seconds': time.perf_counter() - t0}
        if val is not None:
            proba = predict(model, rows, val[0], cfg['inference_batch'])
            ov, _, _ = evaluate(val[1], proba, names)
            rec.update(validation_loss=loss_from_proba(model.kind, proba, val[1]), validation_macro_f1=ov['macro_f1'])
            sched.step(ov['macro_f1'])
            if ov['macro_f1'] > best_f1:
                best_f1, best_epoch, wait = ov['macro_f1'], epoch, 0
                best_state = copy.deepcopy(model.state_dict())
            else:
                wait += 1
        history.append(rec)
        if epoch == 1 or epoch % 5 == 0 or (val is not None and wait >= cfg['early_stopping_patience']):
            extra = f', validation macro-F1 {rec["validation_macro_f1"]:.4f}' if val is not None else ''
            log(f'    epoch {epoch:>3}: train loss {rec["train_loss"]:.4f}{extra}, lr {lr:.5f}, {rec["epoch_seconds"]:.1f}s')
        if val is not None and wait >= cfg['early_stopping_patience']:
            break
    if val is not None:
        model.load_state_dict(best_state)
        return history, best_epoch
    return history, len(history)


# ----------------------------------------------------------------------------
# Size and speed
# ----------------------------------------------------------------------------
def n_parameters(model):
    return int(sum(p.numel() for p in model.parameters()))


def model_bytes(model):
    buf = io.BytesIO()
    torch.save(model.state_dict(), buf)
    return buf.getbuffer().nbytes


def cpu_latency(model, n_features, repeats=300, batch=1024):
    """One-thread CPU latency of ONE window (median and 95th percentile, ms) and batch throughput."""
    m = copy.deepcopy(model).cpu().eval()
    threads = torch.get_num_threads()
    torch.set_num_threads(1)
    one = torch.randn(1, m.window, n_features).abs()
    many = torch.randn(batch, m.window, n_features).abs()
    times = []
    with torch.inference_mode():
        for _ in range(20):
            m(one)
        for _ in range(repeats):
            t0 = time.perf_counter()
            m(one)
            times.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        for _ in range(3):
            m(many)
        throughput = 3 * batch / (time.perf_counter() - t0)
    torch.set_num_threads(threads)
    return {'latency_median_ms': 1000 * float(np.median(times)), 'latency_p95_ms': 1000 * float(np.percentile(times, 95)),
            'throughput_windows_per_s_1_thread': throughput}
