"""Model definitions.

Main model: XGBoost (gradient-boosted decision trees).
  * binary task      -> objective 'binary:logistic', loss = log loss (binary cross-entropy)
  * 6 / 19-class task -> objective 'multi:softprob', loss = multi-class log loss (softmax cross-entropy)
  Each boosting ROUND adds one tree per class, so 'loss vs rounds' is the training curve.

Lightweight comparison models (edge stage) and the CICIoMT2024 paper's models
(paper reproduction stage) are defined here too, so every stage builds them the same way.
"""
import numpy as np
from xgboost import XGBClassifier


def xgb_model(settings, params=None, n_classes=2, early_stopping=True, n_jobs=None):
    p = dict(n_estimators=settings['max_boost_rounds'], random_state=settings['seed'],
             n_jobs=settings['n_jobs'] if n_jobs is None else n_jobs)
    p.update(settings['xgboost_fixed'])
    p.update(params or {})
    if n_classes == 2:
        p.update(objective='binary:logistic', eval_metric='logloss')
    else:
        p.update(objective='multi:softprob', eval_metric='mlogloss')
    if early_stopping:
        p['early_stopping_rounds'] = settings['early_stopping_rounds']
    return XGBClassifier(**p)


def best_rounds(model):
    """Number of boosting rounds actually kept (early stopping picks the best validation round)."""
    best = getattr(model, 'best_iteration', None)
    return int(best) + 1 if best is not None else int(model.get_params()['n_estimators'])


def trimmed_booster(model):
    """Booster with only the kept rounds; this is what gets saved and deployed."""
    return model.get_booster()[:best_rounds(model)]


def load_booster(path, n_jobs=-1):
    import xgboost as xgb
    booster = xgb.Booster()
    booster.load_model(str(path))
    booster.set_param({'nthread': n_jobs if n_jobs > 0 else 0})
    return booster


def booster_proba(booster, X):
    """Class probabilities from a saved booster: shape (rows, classes) for every task."""
    p = booster.inplace_predict(X)
    if p.ndim == 1:                       # binary: P(Attack) only
        p = np.column_stack([1 - p, p])
    return p


def main_weights(settings, y):
    """Row weights for the MAIN model, following settings.class_weighting.main_model."""
    return balanced_weights(y) if settings['class_weighting']['main_model'] == 'balanced' else None


def raw_model_bytes(model):
    """Size of the trained XGBoost model as it would be saved (bytes)."""
    return len(trimmed_booster(model).save_raw('ubj'))


def mezina_model(name, task, seed=42, n_jobs=-1):
    """Models and hyperparameters as stated in Mezina & Nurmi 2025 (IEEE Access), Sec. III.

    Every model gets the QuantileTransformer the paper applies to all inputs.
    'auto' max_features in their (older) scikit-learn equals 'sqrt' for classifiers.
    The binary-task RF settings are not readable in the paper text; the attack-classification
    RF settings are used for both tasks (deviation, reported in the stage output).
    """
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import QuantileTransformer
    from sklearn.impute import SimpleImputer
    from sklearn.tree import DecisionTreeClassifier

    binary = task == 'binary'
    models = {
        'random_forest': lambda: RandomForestClassifier(46, max_features=9, max_depth=9, n_jobs=n_jobs, random_state=seed),
        'decision_tree': lambda: DecisionTreeClassifier(max_depth=14 if binary else 13, max_features='sqrt', criterion='entropy',
                                                        min_samples_leaf=1 if binary else 16, random_state=seed),
        'mlp': lambda: (MLPClassifier((95,), solver='adam', max_iter=72, random_state=seed) if binary
                        else MLPClassifier((100,), solver='sgd', max_iter=20, random_state=seed)),
        'knn': lambda: KNeighborsClassifier(5 if binary else 2, weights='distance',
                                            algorithm='ball_tree' if binary else 'brute', n_jobs=n_jobs),
        'logistic_regression': lambda: LogisticRegression(solver='sag', max_iter=300),
    }
    return make_pipeline(SimpleImputer(strategy='median'),
                         QuantileTransformer(output_distribution='uniform', random_state=seed), models[name]())


def sklearn_model(name, seed=42, n_jobs=-1, class_weight=None):
    """Small scikit-learn models used for the edge comparison and the paper reproduction.

    class_weight='balanced' is passed to the models that support it (tree, forest, logistic
    regression); the MLP gets equal class influence through sample weights in stage 10 instead.
    """
    from sklearn.ensemble import AdaBoostClassifier, RandomForestClassifier
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.neural_network import MLPClassifier
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.tree import DecisionTreeClassifier

    scaled = lambda m: make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), m)
    models = {
        # edge comparison
        'decision_tree': lambda: make_pipeline(SimpleImputer(strategy='median'),
                                               DecisionTreeClassifier(max_depth=20, min_samples_leaf=2, random_state=seed,
                                                                      class_weight=class_weight)),
        'random_forest_small': lambda: make_pipeline(SimpleImputer(strategy='median'),
                                                     RandomForestClassifier(50, max_depth=15, n_jobs=n_jobs, random_state=seed,
                                                                            class_weight=class_weight)),
        'logistic_regression': lambda: scaled(LogisticRegression(max_iter=500, class_weight=class_weight)),
        'mlp_small': lambda: scaled(MLPClassifier((64, 32), early_stopping=True, max_iter=60, random_state=seed)),
        # paper reproduction (default-like settings)
        'adaboost': lambda: make_pipeline(SimpleImputer(strategy='median'), AdaBoostClassifier(n_estimators=50, random_state=seed)),
        'random_forest': lambda: make_pipeline(SimpleImputer(strategy='median'),
                                               RandomForestClassifier(100, n_jobs=n_jobs, random_state=seed)),
        'dnn': lambda: scaled(MLPClassifier((128, 64, 32), early_stopping=True, max_iter=60, random_state=seed)),
    }
    return models[name]()


def balanced_weights(y):
    """Weight each row by 1 / (its class frequency), so every class has equal total weight."""
    counts = np.bincount(y)
    w = len(y) / (len(counts) * counts[y].astype(np.float64))
    return w.astype(np.float32)
