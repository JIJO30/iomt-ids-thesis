# IoMT intrusion detection - XGBoost baseline, results of run_04

Dataset: CICIoMT2024 (WiFi and MQTT). Baseline model: XGBoost (class-weighted). Main protocol: `block_70_15_15` (whole blocks of consecutive rows, stratified), tuned by block-grouped cross-validation, headline numbers on the untouched OFFICIAL TEST files. All numbers are produced by the stage scripts; paths are relative to this folder.


## 0. Final baseline model and the check of the baseline choice (stage 14)
*Professor comment / purpose: one baseline model, tuned; the final model is refit on train + validation after tuning*

XGBoost and a decision tree tuned by the same block-grouped CV, each trained on TRAIN only and on TRAIN + VALIDATION, for every split seed. Official test, mean and std over seeds:

| task | model | macro_f1_mean | macro_f1_std | macro_f1_seed_ci95_low | macro_f1_seed_ci95_high | mcc_mean | benign_false_alarm_rate_mean | attack_detection_rate_mean | internal_test_macro_f1_mean | model_KB_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost, train only | 0.9761 | 0.0012 | 0.9730 | 0.9792 | 0.9528 | 0.0803 | 0.9998 | 0.9485 | 415.8236 |
| binary | xgboost, train + validation | 0.9766 | 0.0017 | 0.9723 | 0.9808 | 0.9538 | 0.0791 | 0.9998 | 0.9604 | 432.6217 |
| binary | decision_tree, train only | 0.9497 | 0.0044 | 0.9389 | 0.9606 | 0.9031 | 0.1709 | 0.9998 | 0.9200 | 160.5322 |
| binary | decision_tree, train + validation | 0.9558 | 0.0114 | 0.9276 | 0.9841 | 0.9147 | 0.1517 | 0.9998 | 0.9304 | 193.4489 |
| category | xgboost, train only | 0.8799 | 0.0074 | 0.8614 | 0.8984 | 0.9767 | 0.1166 | 0.9999 | 0.9365 | 533.8646 |
| category | xgboost, train + validation | 0.8852 | 0.0048 | 0.8733 | 0.8971 | 0.9905 | 0.1050 | 0.9999 | 0.9446 | 538.9062 |
| category | decision_tree, train only | 0.8867 | 0.0027 | 0.8800 | 0.8935 | 0.9915 | 0.1123 | 0.9998 | 0.9374 | 187.5710 |
| category | decision_tree, train + validation | 0.8922 | 0.0006 | 0.8907 | 0.8937 | 0.9917 | 0.1177 | 0.9999 | 0.9423 | 197.7793 |
| attack_type | xgboost, train only | 0.8436 | 0.0216 | 0.7901 | 0.8972 | 0.9894 | 0.1123 | 0.9999 | 0.9216 | 1202.9831 |
| attack_type | xgboost, train + validation | 0.8567 | 0.0261 | 0.7919 | 0.9214 | 0.9824 | 0.1115 | 0.9999 | 0.9220 | 1246.3584 |
| attack_type | decision_tree, train only | 0.8468 | 0.0312 | 0.7693 | 0.9242 | 0.9895 | 0.1553 | 0.9998 | 0.9063 | 681.4837 |
| attack_type | decision_tree, train + validation | 0.8245 | 0.0333 | 0.7418 | 0.9073 | 0.9886 | 0.1438 | 0.9998 | 0.9122 | 780.6243 |

**Bootstrap 95% intervals, seed 42:**

| task | model | metric | value | ci95_low | ci95_high |
|---|---|---|---|---|---|
| binary | xgboost, train only | macro_f1 | 0.9762 | 0.9754 | 0.9770 |
| binary | xgboost, train only | mcc | 0.9528 | 0.9513 | 0.9544 |
| binary | xgboost, train only | benign_false_alarm_rate | 0.0756 | 0.0729 | 0.0781 |
| binary | xgboost, train + validation | macro_f1 | 0.9785 | 0.9778 | 0.9793 |
| binary | xgboost, train + validation | mcc | 0.9574 | 0.9560 | 0.9590 |
| binary | xgboost, train + validation | benign_false_alarm_rate | 0.0675 | 0.0650 | 0.0700 |
| binary | decision_tree, train only | macro_f1 | 0.9534 | 0.9523 | 0.9545 |
| binary | decision_tree, train only | mcc | 0.9100 | 0.9079 | 0.9120 |
| binary | decision_tree, train only | benign_false_alarm_rate | 0.1591 | 0.1557 | 0.1627 |
| binary | decision_tree, train + validation | macro_f1 | 0.9647 | 0.9637 | 0.9657 |
| binary | decision_tree, train + validation | mcc | 0.9310 | 0.9292 | 0.9329 |
| binary | decision_tree, train + validation | benign_false_alarm_rate | 0.1200 | 0.1169 | 0.1232 |
| category | xgboost, train only | macro_f1 | 0.8884 | 0.8859 | 0.8910 |
| category | xgboost, train only | mcc | 0.9915 | 0.9913 | 0.9917 |
| category | xgboost, train only | benign_false_alarm_rate | 0.1038 | 0.1004 | 0.1073 |
| category | xgboost, train + validation | macro_f1 | 0.8901 | 0.8879 | 0.8926 |
| category | xgboost, train + validation | mcc | 0.9916 | 0.9914 | 0.9918 |
| category | xgboost, train + validation | benign_false_alarm_rate | 0.0991 | 0.0962 | 0.1020 |
| category | decision_tree, train only | macro_f1 | 0.8843 | 0.8818 | 0.8867 |
| category | decision_tree, train only | mcc | 0.9910 | 0.9908 | 0.9912 |
| category | decision_tree, train only | benign_false_alarm_rate | 0.1182 | 0.1152 | 0.1215 |
| category | decision_tree, train + validation | macro_f1 | 0.8915 | 0.8889 | 0.8941 |
| category | decision_tree, train + validation | mcc | 0.9921 | 0.9919 | 0.9923 |
| category | decision_tree, train + validation | benign_false_alarm_rate | 0.1119 | 0.1085 | 0.1149 |
| attack_type | xgboost, train only | macro_f1 | 0.8475 | 0.8443 | 0.8507 |
| attack_type | xgboost, train only | mcc | 0.9888 | 0.9887 | 0.9890 |
| attack_type | xgboost, train only | benign_false_alarm_rate | 0.1120 | 0.1088 | 0.1151 |
| attack_type | xgboost, train + validation | macro_f1 | 0.8802 | 0.8772 | 0.8832 |
| attack_type | xgboost, train + validation | mcc | 0.9917 | 0.9915 | 0.9918 |
| attack_type | xgboost, train + validation | benign_false_alarm_rate | 0.1067 | 0.1034 | 0.1099 |
| attack_type | decision_tree, train only | macro_f1 | 0.8610 | 0.8581 | 0.8635 |
| attack_type | decision_tree, train only | mcc | 0.9904 | 0.9903 | 0.9906 |
| attack_type | decision_tree, train only | benign_false_alarm_rate | 0.1795 | 0.1757 | 0.1830 |
| attack_type | decision_tree, train + validation | macro_f1 | 0.8626 | 0.8597 | 0.8654 |
| attack_type | decision_tree, train + validation | mcc | 0.9917 | 0.9915 | 0.9918 |
| attack_type | decision_tree, train + validation | benign_false_alarm_rate | 0.1414 | 0.1378 | 0.1449 |

**McNemar tests, seed 42 (A vs B on the same official-test rows):**

| task | model_A | model_B | only_A_correct | only_B_correct | accuracy_A_minus_B_pp | p_value |
|---|---|---|---|---|---|---|
| binary | xgboost, train + validation | xgboost, train only | 544 | 220 | 0.0201 | 0.0000 |
| binary | xgboost, train + validation | decision_tree, train + validation | 2244 | 408 | 0.1137 | 0.0000 |
| binary | xgboost, train only | decision_tree, train only | 3387 | 440 | 0.1826 | 0.0000 |
| binary | decision_tree, train + validation | decision_tree, train only | 2200 | 765 | 0.0889 | 0.0000 |
| category | xgboost, train + validation | xgboost, train only | 1627 | 1583 | 0.0027 | 0.4479 |
| category | xgboost, train + validation | decision_tree, train + validation | 1970 | 2393 | -0.0262 | 0.0000 |
| category | xgboost, train only | decision_tree, train only | 2425 | 1999 | 0.0264 | 0.0000 |
| category | decision_tree, train + validation | decision_tree, train only | 1756 | 863 | 0.0553 | 0.0000 |
| attack_type | xgboost, train + validation | xgboost, train only | 4929 | 949 | 0.2466 | 0.0000 |
| attack_type | xgboost, train + validation | decision_tree, train + validation | 4637 | 4590 | 0.0029 | 0.6320 |
| attack_type | xgboost, train only | decision_tree, train only | 5757 | 7974 | -0.1373 | 0.0000 |
| attack_type | decision_tree, train + validation | decision_tree, train only | 3684 | 1968 | 0.1063 | 0.0000 |

**Decision-tree settings chosen by CV:**

| task | max_depth | min_samples_leaf | criterion | config | cv_macro_f1_mean | cv_macro_f1_std | tied_settings |
|---|---|---|---|---|---|---|---|
| binary | None | 1 | gini | 18 | 0.9470500013535629 | 0.014081600393397007 | 1 |
| category | 16 | 1 | entropy | 7 | 0.9476865463750237 | 0.008527330892877185 | 3 |
| attack_type | 16 | 1 | entropy | 7 | 0.9395734295692352 | 0.008947409417290882 | 4 |

**Per-class F1 on the official test, seed 42:**

| task | label | xgboost, train only | xgboost, train + validation | decision_tree, train only | decision_tree, train + validation |
|---|---|---|---|---|---|
| binary | Benign | 0.9534 | 0.9580 | 0.9088 | 0.9310 |
| binary | Attack | 0.9989 | 0.9990 | 0.9980 | 0.9984 |
| category | Benign | 0.9432 | 0.9459 | 0.9344 | 0.9379 |
| category | Spoofing | 0.4116 | 0.4165 | 0.4284 | 0.4565 |
| category | Recon | 0.9815 | 0.9839 | 0.9518 | 0.9595 |
| category | MQTT | 0.9970 | 0.9978 | 0.9929 | 0.9961 |
| category | DoS | 0.9979 | 0.9976 | 0.9991 | 0.9994 |
| category | DDoS | 0.9991 | 0.9991 | 0.9994 | 0.9995 |
| attack_type | Benign | 0.9381 | 0.9422 | 0.8981 | 0.9196 |
| attack_type | ARP_Spoofing | 0.3643 | 0.4001 | 0.4056 | 0.4865 |
| attack_type | MQTT-DDoS-Connect_Flood | 0.9998 | 0.9998 | 0.9989 | 0.9985 |
| attack_type | MQTT-DDoS-Publish_Flood | 0.3866 | 0.8002 | 0.9287 | 0.9362 |
| attack_type | MQTT-DoS-Connect_Flood | 0.9981 | 0.9992 | 0.9925 | 0.9963 |
| attack_type | MQTT-DoS-Publish_Flood | 0.7301 | 0.8590 | 0.9415 | 0.9488 |
| attack_type | MQTT-Malformed_Data | 0.8326 | 0.8517 | 0.7782 | 0.8101 |
| attack_type | Recon-OS_Scan | 0.7954 | 0.7930 | 0.7440 | 0.6959 |
| attack_type | Recon-Ping_Sweep | 0.4919 | 0.5270 | 0.3056 | 0.2836 |
| attack_type | Recon-Port_Scan | 0.9487 | 0.9490 | 0.9209 | 0.9284 |
| attack_type | Recon-VulScan | 0.6265 | 0.6120 | 0.4571 | 0.3970 |
| attack_type | TCP_IP-DDoS-ICMP | 0.9991 | 0.9991 | 0.9989 | 0.9997 |
| attack_type | TCP_IP-DDoS-SYN | 0.9970 | 0.9975 | 0.9960 | 0.9965 |
| attack_type | TCP_IP-DDoS-TCP | 0.9995 | 0.9996 | 0.9989 | 0.9978 |
| attack_type | TCP_IP-DDoS-UDP | 0.9992 | 0.9991 | 0.9989 | 0.9995 |
| attack_type | TCP_IP-DoS-ICMP | 0.9980 | 0.9983 | 0.9981 | 0.9979 |
| attack_type | TCP_IP-DoS-SYN | 0.9994 | 0.9992 | 0.9978 | 0.9987 |
| attack_type | TCP_IP-DoS-TCP | 0.9991 | 0.9991 | 0.9997 | 0.9996 |
| attack_type | TCP_IP-DoS-UDP | 0.9985 | 0.9982 | 0.9991 | 0.9991 |

![Official-test macro-F1 per seed: XGBoost vs decision tree, train only vs train + validation](14_final_model/final_model_comparison.png)
*Official-test macro-F1 per seed: XGBoost vs decision tree, train only vs train + validation*


## P. Proposed model: CNN-GRU over consecutive flows (stages 15-18)
*Professor comment / purpose: proposed hybrid model vs the baseline and the reproduced reference model (research-plan task 3)*

The proposed model classifies each flow from itself and the flows recorded just before it in the same capture file (a causal window). It is compared with the final XGBoost baseline on one flow, with the SAME baseline averaged over the same window (so a gain is not only from seeing several flows), and with the Mezina & Nurmi 2025 UNet++-LSTM rebuilt from their paper (one flow). Same blocks, seeds and official test as the baseline. Limitation: every CICIoMT2024 file holds one class, so every window holds one class.

| task | model | macro_f1_mean | macro_f1_std | macro_f1_seed_ci95_low | macro_f1_seed_ci95_high | mcc_mean | benign_false_alarm_rate_mean | attack_detection_rate_mean | internal_test_macro_f1_mean |
|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost (final), one flow | 0.9766 | 0.0017 | 0.9723 | 0.9808 | 0.9538 | 0.0791 | 0.9998 | 0.9616 |
| binary | xgboost (final), mean of 16 flows | 0.9997 | 0.0003 | 0.9989 | 1.0004 | 0.9993 | 0.0013 | 1.0000 | 0.9986 |
| binary | proposed CNN-GRU, train only | 0.9663 | 0.0149 | 0.9293 | 1.0033 | 0.9332 | 0.0929 | 0.9992 | 0.8781 |
| binary | proposed CNN-GRU (final) | 0.9552 | 0.0100 | 0.9304 | 0.9801 | 0.9110 | 0.1173 | 0.9988 | 0.9012 |
| binary | Mezina UNet++-LSTM, train only | 0.9536 | 0.0080 | 0.9338 | 0.9733 | 0.9072 | 0.0874 | 0.9977 | 0.8389 |
| binary | Mezina UNet++-LSTM (final) | 0.9624 | 0.0056 | 0.9484 | 0.9764 | 0.9257 | 0.0383 | 0.9973 | 0.8528 |
| category | xgboost (final), one flow | 0.8852 | 0.0048 | 0.8733 | 0.8971 | 0.9905 | 0.1050 | 0.9999 | 0.9436 |
| category | xgboost (final), mean of 16 flows | 0.9981 | 0.0017 | 0.9939 | 1.0023 | 0.9998 | 0.0000 | 1.0000 | 0.9947 |
| category | proposed CNN-GRU, train only | 0.7028 | 0.0060 | 0.6880 | 0.7176 | 0.3839 | 0.2413 | 0.9996 | 0.8030 |
| category | proposed CNN-GRU (final) | 0.7055 | 0.0058 | 0.6910 | 0.7201 | 0.3705 | 0.2195 | 0.9997 | 0.8220 |
| attack_type | xgboost (final), one flow | 0.8567 | 0.0261 | 0.7919 | 0.9214 | 0.9824 | 0.1115 | 0.9999 | 0.9225 |
| attack_type | xgboost (final), mean of 16 flows | 0.9481 | 0.0211 | 0.8955 | 1.0006 | 0.9881 | 0.0000 | 0.9999 | 0.9860 |
| attack_type | proposed CNN-GRU, train only | 0.6644 | 0.0267 | 0.5980 | 0.7308 | 0.6489 | 0.2243 | 0.9996 | 0.7812 |
| attack_type | proposed CNN-GRU (final) | 0.6607 | 0.0429 | 0.5541 | 0.7673 | 0.6555 | 0.2122 | 0.9997 | 0.7769 |
| attack_type | Mezina UNet++-LSTM, train only | 0.5615 | 0.0288 | 0.4900 | 0.6330 | 0.5594 | 0.2580 | 0.9998 | 0.6350 |
| attack_type | Mezina UNet++-LSTM (final) | 0.5641 | 0.0569 | 0.4228 | 0.7054 | 0.5667 | 0.2384 | 0.9999 | 0.6501 |

![Official-test macro-F1 per seed](18_dl_evaluate/comparison.png)
*Official-test macro-F1 per seed*

**McNemar tests, seed 42 (proposed final model A vs B):**

| task | model_B | only_A_correct | only_B_correct | accuracy_A_minus_B_pp | p_value |
|---|---|---|---|---|---|
| binary | xgboost (final), one flow | 801 | 3534 | -0.1693 | 0.0000 |
| binary | xgboost (final), mean of 16 flows | 0 | 5806 | -0.3597 | 0.0000 |
| binary | Mezina UNet++-LSTM (final) | 3124 | 2691 | 0.0268 | 0.0000 |
| binary | proposed CNN-GRU, train only | 1128 | 3453 | -0.1440 | 0.0000 |
| category | xgboost (final), one flow | 2436 | 581257 | -35.8585 | 0.0000 |
| category | xgboost (final), mean of 16 flows | 0 | 585463 | -36.2699 | 0.0000 |
| category | proposed CNN-GRU, train only | 49534 | 23885 | 1.5890 | 0.0000 |
| attack_type | xgboost (final), one flow | 2709 | 623012 | -38.4283 | 0.0000 |
| attack_type | xgboost (final), mean of 16 flows | 106 | 627809 | -38.8868 | 0.0000 |
| attack_type | Mezina UNet++-LSTM (final) | 353248 | 480169 | -7.8629 | 0.0000 |
| attack_type | proposed CNN-GRU, train only | 90846 | 92851 | -0.1242 | 0.0000 |

**Bootstrap 95% intervals, seed 42:**

| task | model | metric | value | ci95_low | ci95_high |
|---|---|---|---|---|---|
| binary | xgboost (final), one flow | macro_f1 | 0.9785 | 0.9778 | 0.9793 |
| binary | xgboost (final), one flow | benign_false_alarm_rate | 0.0675 | 0.0650 | 0.0700 |
| binary | xgboost (final), mean of 16 flows | macro_f1 | 1.0000 | 1.0000 | 1.0000 |
| binary | xgboost (final), mean of 16 flows | benign_false_alarm_rate | 0.0000 | 0.0000 | 0.0000 |
| binary | proposed CNN-GRU, train only | macro_f1 | 0.9759 | 0.9751 | 0.9766 |
| binary | proposed CNN-GRU, train only | benign_false_alarm_rate | 0.0652 | 0.0627 | 0.0675 |
| binary | proposed CNN-GRU (final) | macro_f1 | 0.9587 | 0.9577 | 0.9598 |
| binary | proposed CNN-GRU (final) | benign_false_alarm_rate | 0.1210 | 0.1178 | 0.1241 |
| binary | Mezina UNet++-LSTM, train only | macro_f1 | 0.9622 | 0.9612 | 0.9631 |
| binary | Mezina UNet++-LSTM, train only | benign_false_alarm_rate | 0.0660 | 0.0636 | 0.0683 |
| binary | Mezina UNet++-LSTM (final) | macro_f1 | 0.9577 | 0.9566 | 0.9587 |
| binary | Mezina UNet++-LSTM (final) | benign_false_alarm_rate | 0.0790 | 0.0763 | 0.0817 |
| category | xgboost (final), one flow | macro_f1 | 0.8901 | 0.8879 | 0.8926 |
| category | xgboost (final), one flow | benign_false_alarm_rate | 0.0991 | 0.0962 | 0.1020 |
| category | xgboost (final), mean of 16 flows | macro_f1 | 1.0000 | 1.0000 | 1.0000 |
| category | xgboost (final), mean of 16 flows | benign_false_alarm_rate | 0.0000 | 0.0000 | 0.0000 |
| category | proposed CNN-GRU, train only | macro_f1 | 0.7071 | 0.7050 | 0.7090 |
| category | proposed CNN-GRU, train only | benign_false_alarm_rate | 0.2181 | 0.2140 | 0.2222 |
| category | proposed CNN-GRU (final) | macro_f1 | 0.7116 | 0.7095 | 0.7134 |
| category | proposed CNN-GRU (final) | benign_false_alarm_rate | 0.2210 | 0.2167 | 0.2254 |
| attack_type | xgboost (final), one flow | macro_f1 | 0.8802 | 0.8772 | 0.8832 |
| attack_type | xgboost (final), one flow | benign_false_alarm_rate | 0.1067 | 0.1034 | 0.1099 |
| attack_type | xgboost (final), mean of 16 flows | macro_f1 | 0.9724 | 0.9707 | 0.9738 |
| attack_type | xgboost (final), mean of 16 flows | benign_false_alarm_rate | 0.0000 | 0.0000 | 0.0000 |
| attack_type | proposed CNN-GRU, train only | macro_f1 | 0.6335 | 0.6299 | 0.6370 |
| attack_type | proposed CNN-GRU, train only | benign_false_alarm_rate | 0.2829 | 0.2783 | 0.2874 |
| attack_type | proposed CNN-GRU (final) | macro_f1 | 0.6148 | 0.6108 | 0.6182 |
| attack_type | proposed CNN-GRU (final) | benign_false_alarm_rate | 0.2447 | 0.2402 | 0.2488 |
| attack_type | Mezina UNet++-LSTM, train only | macro_f1 | 0.5846 | 0.5814 | 0.5877 |
| attack_type | Mezina UNet++-LSTM, train only | benign_false_alarm_rate | 0.2525 | 0.2481 | 0.2570 |
| attack_type | Mezina UNet++-LSTM (final) | macro_f1 | 0.5816 | 0.5786 | 0.5845 |
| attack_type | Mezina UNet++-LSTM (final) | benign_false_alarm_rate | 0.2516 | 0.2473 | 0.2564 |

**Tuning (validation blocks): window length and width:**

| window | width | parameters | validation_macro_f1 | best_epoch | seconds |
|---|---|---|---|---|---|
| 1 | 32 | 13619 | 0.6715 | 31 | 62.1575 |
| 1 | 64 | 49747 | 0.7440 | 36 | 70.7727 |
| 4 | 32 | 13619 | 0.7291 | 2 | 18.8736 |
| 4 | 64 | 49747 | 0.7388 | 2 | 19.7257 |
| 8 | 32 | 13619 | 0.7803 | 6 | 25.1025 |
| 8 | 64 | 49747 | 0.7948 | 6 | 25.3856 |
| 16 | 32 | 13619 | 0.8233 | 10 | 31.2213 |
| 16 | 64 | 49747 | 0.8115 | 7 | 26.7940 |

![Validation macro-F1 by window length, and per epoch](16_dl_tune/tuning.png)
*Validation macro-F1 by window length, and per epoch*

**Training (loss vs epochs, early stopping, refit on train + validation):**

| model_id | parameters | loss_function | best_epoch | best_validation_macro_f1 | seconds_per_epoch |
|---|---|---|---|---|---|
| binary__seed42__proposed | 13058 | cross-entropy | 31 | 0.9380 | 0.1687 |
| binary__seed42__mezina | 1979411 | focal (alpha 0.5, gamma 1.5) | 31 | 0.9364 | 0.8733 |
| category__seed42__proposed | 13190 | cross-entropy | 17 | 0.8770 | 0.4922 |
| attack_type__seed42__proposed | 13619 | cross-entropy | 10 | 0.8233 | 1.4790 |
| attack_type__seed42__mezina | 1979700 | focal (alpha 0.5, gamma 1.5) | 38 | 0.6645 | 8.1585 |

![Loss and validation macro-F1 per epoch (first seed)](17_dl_train/loss_curves_first_seed.png)
*Loss and validation macro-F1 per epoch (first seed)*

**Per-class F1 on the official test, seed 42:**

| task | label | xgboost (final), one flow | xgboost (final), mean of 16 flows | proposed CNN-GRU, train only | proposed CNN-GRU (final) | Mezina UNet++-LSTM, train only | Mezina UNet++-LSTM (final) |
|---|---|---|---|---|---|---|---|
| binary | Benign | 0.9580 | 1.0000 | 0.9528 | 0.9193 | 0.9262 | 0.9174 |
| binary | Attack | 0.9990 | 1.0000 | 0.9989 | 0.9982 | 0.9982 | 0.9980 |
| category | Benign | 0.9459 | 1.0000 | 0.8679 | 0.8704 |  |  |
| category | Spoofing | 0.4165 | 1.0000 | 0.2607 | 0.2641 |  |  |
| category | Recon | 0.9839 | 1.0000 | 0.9687 | 0.9712 |  |  |
| category | MQTT | 0.9978 | 1.0000 | 0.9926 | 0.9912 |  |  |
| category | DoS | 0.9976 | 0.9999 | 0.4875 | 0.4827 |  |  |
| category | DDoS | 0.9991 | 0.9999 | 0.6651 | 0.6897 |  |  |
| attack_type | Benign | 0.9422 | 1.0000 | 0.8337 | 0.8561 | 0.8525 | 0.8538 |
| attack_type | ARP_Spoofing | 0.4001 | 0.9689 | 0.2141 | 0.2722 | 0.0807 | 0.0816 |
| attack_type | MQTT-DDoS-Connect_Flood | 0.9998 | 1.0000 | 0.9994 | 0.9990 | 0.9975 | 0.9978 |
| attack_type | MQTT-DDoS-Publish_Flood | 0.8002 | 0.7669 | 0.1863 | 0.1840 | 0.2020 | 0.2916 |
| attack_type | MQTT-DoS-Connect_Flood | 0.9992 | 0.9994 | 0.9665 | 0.9968 | 0.9723 | 0.9730 |
| attack_type | MQTT-DoS-Publish_Flood | 0.8590 | 0.8424 | 0.6819 | 0.6861 | 0.6827 | 0.7030 |
| attack_type | MQTT-Malformed_Data | 0.8517 | 0.9881 | 0.7426 | 0.7055 | 0.4635 | 0.5178 |
| attack_type | Recon-OS_Scan | 0.7930 | 0.9973 | 0.7076 | 0.5611 | 0.5118 | 0.4947 |
| attack_type | Recon-Ping_Sweep | 0.5270 | 0.9300 | 0.6969 | 0.6762 | 0.2753 | 0.2626 |
| attack_type | Recon-Port_Scan | 0.9490 | 0.9920 | 0.9213 | 0.8672 | 0.9230 | 0.9134 |
| attack_type | Recon-VulScan | 0.6120 | 0.9933 | 0.2351 | 0.2181 | 0.2347 | 0.2201 |
| attack_type | TCP_IP-DDoS-ICMP | 0.9991 | 0.9994 | 0.7622 | 0.8311 | 0.6205 | 0.6397 |
| attack_type | TCP_IP-DDoS-SYN | 0.9975 | 0.9986 | 0.8924 | 0.8758 | 0.8805 | 0.8151 |
| attack_type | TCP_IP-DDoS-TCP | 0.9996 | 1.0000 | 0.8044 | 0.7420 | 0.8360 | 0.7980 |
| attack_type | TCP_IP-DDoS-UDP | 0.9991 | 0.9997 | 0.2008 | 0.0748 | 0.8370 | 0.8376 |
| attack_type | TCP_IP-DoS-ICMP | 0.9983 | 0.9998 | 0.3997 | 0.4112 | 0.3192 | 0.2948 |
| attack_type | TCP_IP-DoS-SYN | 0.9992 | 1.0000 | 0.8193 | 0.7509 | 0.8183 | 0.7621 |
| attack_type | TCP_IP-DoS-TCP | 0.9991 | 1.0000 | 0.5879 | 0.5633 | 0.5897 | 0.5850 |
| attack_type | TCP_IP-DoS-UDP | 0.9982 | 0.9996 | 0.3855 | 0.4106 | 0.0109 | 0.0078 |

**Edge: size and one-thread CPU latency per window:**

| task | model | window | parameters | size_KB | latency_median_ms | latency_p95_ms | throughput_windows_per_s_1_thread |
|---|---|---|---|---|---|---|---|
| binary | proposed CNN-GRU (final) | 16 | 13058.0000 | 55.5645 | 0.5648 | 0.6196 | 51758.8228 |
| category | proposed CNN-GRU (final) | 16 | 13190.0000 | 56.0645 | 0.5802 | 0.7123 | 60098.1290 |
| attack_type | proposed CNN-GRU (final) | 16 | 13619.0000 | 57.7520 | 0.5534 | 0.6974 | 65020.8270 |
| binary | Mezina UNet++-LSTM (final) | 1 | 1979411.0000 | 7760.0078 | 4.6860 | 5.2978 | 885.0654 |
| attack_type | Mezina UNet++-LSTM (final) | 1 | 1979700.0000 | 7761.1328 | 4.5512 | 5.2240 | 884.3698 |
| binary | xgboost (main), stage 11 | 1 | 1352.0000 | 122.8799 | 0.1436 | 0.2648 |  |
| category | xgboost (main), stage 11 | 1 | 10154.0000 | 875.9863 | 0.1578 | 0.1969 |  |
| attack_type | xgboost (main), stage 11 | 1 | 16361.0000 | 1596.1084 | 0.2165 | 0.2544 |  |

**Windows: raw rows of the pool per class:**

| label | distinct_rows_in_pool | raw_rows_in_pool | runs | median_run_length | train_full_windows_seed42 | validation_full_windows_seed42 | test_full_windows_seed42 |
|---|---|---|---|---|---|---|---|
| ARP_Spoofing | 14400 | 14431 | 50 | 288.0000 | 9586 | 2184 | 1911 |
| Benign | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |
| MQTT-DDoS-Connect_Flood | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |
| MQTT-DDoS-Publish_Flood | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |
| MQTT-DoS-Connect_Flood | 11550 | 11550 | 50 | 231.0000 | 7560 | 1728 | 1512 |
| MQTT-DoS-Publish_Flood | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |
| MQTT-Malformed_Data | 4620 | 4620 | 51 | 92.0000 | 2695 | 616 | 544 |
| Recon-OS_Scan | 12800 | 15146 | 50 | 297.0000 | 10035 | 2301 | 2060 |
| Recon-Ping_Sweep | 689 | 740 | 53 | 14.0000 | 7 | 1 | 0 |
| Recon-Port_Scan | 20045 | 22868 | 56 | 413.5000 | 15297 | 3571 | 3160 |
| Recon-VulScan | 1828 | 1968 | 51 | 36.0000 | 801 | 226 | 176 |
| TCP_IP-DDoS-ICMP | 20160 | 142300 | 56 | 793.0000 | 110010 | 11576 | 19874 |
| TCP_IP-DDoS-SYN | 20160 | 26717 | 56 | 366.0000 | 19134 | 3972 | 2771 |
| TCP_IP-DDoS-TCP | 20160 | 59105 | 56 | 906.5000 | 45792 | 7097 | 5376 |
| TCP_IP-DDoS-UDP | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |
| TCP_IP-DoS-ICMP | 20160 | 48741 | 56 | 517.5000 | 34707 | 6119 | 7075 |
| TCP_IP-DoS-SYN | 20160 | 25400 | 56 | 360.0000 | 16497 | 4597 | 3466 |
| TCP_IP-DoS-TCP | 20160 | 34718 | 56 | 473.5000 | 23559 | 5307 | 5012 |
| TCP_IP-DoS-UDP | 20160 | 20160 | 56 | 360.0000 | 13455 | 3105 | 2760 |


## 0b. Statistics of the stage-6 models trained on TRAIN only (official test, 95% confidence intervals)
*Professor comment / purpose: confidence intervals and spread over split seeds*

| task | metric | value | ci95_low | ci95_high | seed_mean | seed_std | seed_ci95_low | seed_ci95_high |
|---|---|---|---|---|---|---|---|---|
| binary | accuracy | 0.9979 | 0.9978 | 0.9980 | 0.9979 | 0.0001 | 0.9976 | 0.9981 |
| binary | balanced_accuracy | 0.9620 | 0.9608 | 0.9634 | 0.9597 | 0.0036 | 0.9509 | 0.9686 |
| binary | macro_f1 | 0.9762 | 0.9754 | 0.9770 | 0.9761 | 0.0012 | 0.9730 | 0.9792 |
| binary | mcc | 0.9528 | 0.9513 | 0.9544 | 0.9528 | 0.0023 | 0.9471 | 0.9586 |
| binary | benign_false_alarm_rate | 0.0756 | 0.0729 | 0.0781 | 0.0803 | 0.0072 | 0.0623 | 0.0983 |
| binary | attack_detection_rate | 0.9996 | 0.9996 | 0.9997 | 0.9998 | 0.0001 | 0.9995 | 1.0000 |
| category | accuracy | 0.9958 | 0.9957 | 0.9959 | 0.9881 | 0.0128 | 0.9564 | 1.0199 |
| category | balanced_accuracy | 0.9625 | 0.9600 | 0.9649 | 0.9632 | 0.0016 | 0.9593 | 0.9671 |
| category | macro_f1 | 0.8884 | 0.8859 | 0.8910 | 0.8799 | 0.0074 | 0.8614 | 0.8984 |
| category | mcc | 0.9915 | 0.9913 | 0.9917 | 0.9767 | 0.0247 | 0.9153 | 1.0380 |
| category | benign_false_alarm_rate | 0.1038 | 0.1004 | 0.1073 | 0.1166 | 0.0185 | 0.0707 | 0.1624 |
| category | attack_detection_rate | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.0001 | 0.9997 | 1.0000 |
| attack_type | accuracy | 0.9904 | 0.9902 | 0.9905 | 0.9908 | 0.0015 | 0.9872 | 0.9944 |
| attack_type | balanced_accuracy | 0.9047 | 0.9015 | 0.9079 | 0.9101 | 0.0148 | 0.8734 | 0.9469 |
| attack_type | macro_f1 | 0.8475 | 0.8443 | 0.8507 | 0.8436 | 0.0216 | 0.7901 | 0.8972 |
| attack_type | mcc | 0.9888 | 0.9887 | 0.9890 | 0.9894 | 0.0017 | 0.9852 | 0.9935 |
| attack_type | benign_false_alarm_rate | 0.1120 | 0.1088 | 0.1151 | 0.1123 | 0.0004 | 0.1113 | 0.1132 |
| attack_type | attack_detection_rate | 0.9999 | 0.9999 | 0.9999 | 0.9999 | 0.0000 | 0.9998 | 1.0000 |


## 1. Data and class imbalance
*Professor comment / purpose: what is the data; stratification and balancing depend on it*

| label | test | train | train_share_% | test_share_% | category |
|---|---|---|---|---|---|
| TCP_IP-DDoS-UDP | 362070 | 1635956 | 22.8459 | 22.4306 | DDoS |
| TCP_IP-DDoS-ICMP | 349699 | 1537476 | 21.4706 | 21.6642 | DDoS |
| TCP_IP-DDoS-TCP | 182598 | 804465 | 11.2342 | 11.3121 | DDoS |
| TCP_IP-DDoS-SYN | 172397 | 801962 | 11.1993 | 10.6801 | DDoS |
| TCP_IP-DoS-UDP | 137553 | 566950 | 7.9174 | 8.5215 | DoS |
| TCP_IP-DoS-SYN | 98595 | 441903 | 6.1711 | 6.1080 | DoS |
| TCP_IP-DoS-ICMP | 98432 | 416292 | 5.8135 | 6.0979 | DoS |
| TCP_IP-DoS-TCP | 82096 | 380384 | 5.3120 | 5.0859 | DoS |
| Benign | 37607 | 192732 | 2.6915 | 2.3298 | Benign |
| MQTT-DDoS-Connect_Flood | 41916 | 173036 | 2.4164 | 2.5967 | MQTT |
| Recon-Port_Scan | 22622 | 83981 | 1.1728 | 1.4015 | Recon |
| MQTT-DoS-Publish_Flood | 8505 | 44376 | 0.6197 | 0.5269 | MQTT |
| MQTT-DDoS-Publish_Flood | 8416 | 27623 | 0.3858 | 0.5214 | MQTT |
| Recon-OS_Scan | 3834 | 16832 | 0.2351 | 0.2375 | Recon |
| ARP_Spoofing | 1744 | 16047 | 0.2241 | 0.1080 | Spoofing |
| MQTT-DoS-Connect_Flood | 3131 | 12773 | 0.1784 | 0.1940 | MQTT |
| MQTT-Malformed_Data | 1747 | 5130 | 0.0716 | 0.1082 | MQTT |
| Recon-VulScan | 1034 | 2173 | 0.0303 | 0.0641 | Recon |
| Recon-Ping_Sweep | 186 | 740 | 0.0103 | 0.0115 | Recon |

![Rows per class in the official train files (log scale)](01_inspect/class_sizes.png)
*Rows per class in the official train files (log scale)*


## 2. Duplicates and train/test overlap
*Professor comment / purpose: the result itself is too good to be true*

| label | train_rows | train_unique_kept | train_duplicate_% | train_conflicting_label_rows | test_rows | test_rows_also_in_train_% |
|---|---|---|---|---|---|---|
| ARP_Spoofing | 16047 | 16010 | 0.2306 | 0 | 1744 | 0.0000 |
| Benign | 192732 | 192732 | 0.0000 | 0 | 37607 | 0.0000 |
| MQTT-DDoS-Connect_Flood | 173036 | 173036 | 0.0000 | 0 | 41916 | 0.0000 |
| MQTT-DDoS-Publish_Flood | 27623 | 27623 | 0.0000 | 0 | 8416 | 0.0000 |
| MQTT-DoS-Connect_Flood | 12773 | 12773 | 0.0000 | 0 | 3131 | 0.0000 |
| MQTT-DoS-Publish_Flood | 44376 | 44376 | 0.0000 | 0 | 8505 | 0.0000 |
| MQTT-Malformed_Data | 5130 | 5130 | 0.0000 | 0 | 1747 | 0.0000 |
| Recon-OS_Scan | 16832 | 14214 | 15.5537 | 0 | 3834 | 0.0000 |
| Recon-Ping_Sweep | 740 | 689 | 6.8919 | 0 | 186 | 0.0000 |
| Recon-Port_Scan | 83981 | 73885 | 12.0218 | 0 | 22622 | 3.2844 |
| Recon-VulScan | 2173 | 2032 | 6.4887 | 0 | 1034 | 0.0000 |
| TCP_IP-DDoS-ICMP | 1537476 | 210258 | 86.3245 | 0 | 349699 | 1.2511 |
| TCP_IP-DDoS-SYN | 801962 | 577649 | 27.9705 | 0 | 172397 | 0.0168 |
| TCP_IP-DDoS-TCP | 804465 | 248267 | 69.1389 | 0 | 182598 | 3.2175 |
| TCP_IP-DDoS-UDP | 1635956 | 1635956 | 0.0000 | 0 | 362070 | 0.0000 |
| TCP_IP-DoS-ICMP | 416292 | 145313 | 65.0935 | 0 | 98432 | 2.2950 |
| TCP_IP-DoS-SYN | 441903 | 347035 | 21.4681 | 0 | 98595 | 0.0010 |
| TCP_IP-DoS-TCP | 380384 | 221181 | 41.8532 | 0 | 82096 | 0.3057 |
| TCP_IP-DoS-UDP | 566950 | 566921 | 0.0051 | 0 | 137553 | 0.0000 |


## 3. Data split, blocks and stratification
*Professor comment / purpose: data split and its effects; 70/15/15 or 70/20/10; stratification; neighbouring rows*

Rows inside every CSV are in capture order and neighbouring rows are near-copies, so the pool is cut into blocks of consecutive rows and whole blocks are assigned to train / validation / test.

| label | rows | block_rows | gap_rows | blocks | rows_lost_to_gaps |
|---|---|---|---|---|---|
| ARP_Spoofing | 16010 | 320 | 16 | 51 | 1610 |
| Benign | 192732 | 400 | 20 | 482 | 19280 |
| MQTT-DDoS-Connect_Flood | 173036 | 400 | 20 | 433 | 17320 |
| MQTT-DDoS-Publish_Flood | 27623 | 400 | 20 | 70 | 2783 |
| MQTT-DoS-Connect_Flood | 12773 | 255 | 12 | 51 | 1223 |
| MQTT-DoS-Publish_Flood | 44376 | 400 | 20 | 111 | 4440 |
| MQTT-Malformed_Data | 5130 | 102 | 5 | 51 | 510 |
| Recon-OS_Scan | 14214 | 284 | 14 | 51 | 1414 |
| Recon-Ping_Sweep | 689 | 13 | 0 | 53 | 0 |
| Recon-Port_Scan | 73885 | 400 | 20 | 185 | 7400 |
| Recon-VulScan | 2032 | 40 | 2 | 51 | 204 |
| TCP_IP-DDoS-ICMP | 210258 | 400 | 20 | 526 | 21040 |
| TCP_IP-DDoS-SYN | 577649 | 400 | 20 | 1445 | 57800 |
| TCP_IP-DDoS-TCP | 248267 | 400 | 20 | 621 | 24840 |
| TCP_IP-DDoS-UDP | 1635956 | 400 | 20 | 4090 | 163600 |
| TCP_IP-DoS-ICMP | 145313 | 400 | 20 | 364 | 14560 |
| TCP_IP-DoS-SYN | 347035 | 400 | 20 | 868 | 34720 |
| TCP_IP-DoS-TCP | 221181 | 400 | 20 | 553 | 22120 |
| TCP_IP-DoS-UDP | 566921 | 400 | 20 | 1418 | 56720 |

| split | test_%_of_pool | train_%_of_pool | validation_%_of_pool | largest_class_share_difference_pp |
|---|---|---|---|---|
| block_70_15_15 | 14.2700 | 69.6800 | 16.0500 | 0.0875 |
| block_70_20_10 | 19.7100 | 69.6800 | 10.6100 | 0.2685 |
| block_two_way | 14.2700 | 85.7300 |  | 0.0875 |
| random_70_15_15 | 15.0000 | 70.0000 | 15.0000 | 0.0011 |

| split | seed | window_rows | test_rows_with_train_neighbour_% |
|---|---|---|---|
| block_70_15_15 | 42 | 1 | 0.0228 |
| block_70_15_15 | 42 | 10 | 0.3301 |
| block_70_20_10 | 42 | 1 | 0.0264 |
| block_70_20_10 | 42 | 10 | 0.3428 |
| random_70_15_15 | 42 | 1 | 91.0455 |
| random_70_15_15 | 42 | 10 | 100.0000 |
| block_two_way | 42 | 1 | 0.0296 |
| block_two_way | 42 | 10 | 0.3939 |

![block_70_15_15 split of the experiment pool](03_split/split_block_70_15_15.png)
*block_70_15_15 split of the experiment pool*

![Block split vs random split for one class, rows in capture order](03_split/block_vs_random_example.png)
*Block split vs random split for one class, rows in capture order*


## 4. Feature reduction (only strongly correlated features)
*Professor comment / purpose: reduce features only when strongly correlated*

| feature | kept_partner | pearson_r | binary_macro_f1_change_pp | attack_type_macro_f1_change_pp | decision |
|---|---|---|---|---|---|
| Rate | Srate | 1.0000 | 0.4692 | 0.3188 | removed |
| IPv | LLC | 1.0000 | 0.6363 | -0.0784 | removed |
| ARP | LLC | -1.0000 | 0.3535 | 0.1410 | removed |
| Std | Radius | 1.0000 | -0.3619 | 0.3411 | KEPT (removal loses information) |
| Weight | Number | 0.9999 | -0.2052 | 0.3732 | KEPT (removal loses information) |
| IAT | Number | 0.9989 | -4.3789 | -13.9318 | KEPT (removal loses information) |
| Magnitue | AVG | 0.9827 | 0.2545 | 0.5169 | removed |
| Tot size | AVG | 0.9740 | 0.4594 | 0.0017 | removed |
| Covariance | Radius | 0.9723 | -0.3412 | 0.0918 | KEPT (removal loses information) |

![Feature correlation on training rows](04_features/correlation_heatmap.png)
*Feature correlation on training rows*


## 5. Hyperparameter tuning with cross-validation
*Professor comment / purpose: hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier*

| task | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_rounds_median | config |
|---|---|---|---|---|---|---|---|
| binary | 6.0000 | 0.3000 | 5.0000 | 0.9448 | 0.0218 | 30.0000 | 7.0000 |
| category | 6.0000 | 0.3000 | 1.0000 | 0.9534 | 0.0054 | 52.0000 | 6.0000 |
| attack_type | 6.0000 | 0.3000 | 1.0000 | 0.9518 | 0.0076 | 38.0000 | 6.0000 |

| task | config | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_mcc_mean | train_macro_f1_mean | rounds_mean | model_KB_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| attack_type | 0 | 3 | 0.1000 | 1 | 0.9525 | 0.0081 | 0.9590 | 0.9769 | 289.6000 | 5225.7512 |
| attack_type | 1 | 3 | 0.1000 | 5 | 0.9528 | 0.0077 | 0.9593 | 0.9765 | 313.4000 | 5288.2174 |
| attack_type | 2 | 3 | 0.3000 | 1 | 0.9521 | 0.0086 | 0.9583 | 0.9769 | 91.6000 | 1657.8258 |
| attack_type | 3 | 3 | 0.3000 | 5 | 0.9518 | 0.0085 | 0.9586 | 0.9760 | 98.8000 | 1667.1199 |
| attack_type | 4 | 6 | 0.1000 | 1 | 0.9517 | 0.0066 | 0.9587 | 0.9847 | 129.4000 | 3817.0334 |
| attack_type | 5 | 6 | 0.1000 | 5 | 0.9520 | 0.0082 | 0.9588 | 0.9832 | 170.2000 | 4061.1344 |
| attack_type | 6 | 6 | 0.3000 | 1 | 0.9518 | 0.0076 | 0.9586 | 0.9849 | 42.8000 | 1251.6051 |
| attack_type | 7 | 6 | 0.3000 | 5 | 0.9509 | 0.0093 | 0.9584 | 0.9817 | 54.2000 | 1286.0732 |
| binary | 0 | 3 | 0.1000 | 1 | 0.9404 | 0.0125 | 0.8837 | 0.9679 | 340.4000 | 367.3217 |
| binary | 1 | 3 | 0.1000 | 5 | 0.9452 | 0.0130 | 0.8928 | 0.9677 | 327.6000 | 343.7660 |
| binary | 2 | 3 | 0.3000 | 1 | 0.9425 | 0.0136 | 0.8876 | 0.9710 | 126.0000 | 137.6312 |
| binary | 3 | 3 | 0.3000 | 5 | 0.9411 | 0.0210 | 0.8844 | 0.9678 | 139.0000 | 147.1102 |
| binary | 4 | 6 | 0.1000 | 1 | 0.9456 | 0.0148 | 0.8927 | 0.9810 | 144.8000 | 326.5273 |
| binary | 5 | 6 | 0.1000 | 5 | 0.9440 | 0.0146 | 0.8898 | 0.9769 | 169.0000 | 309.4904 |
| binary | 6 | 6 | 0.3000 | 1 | 0.9464 | 0.0137 | 0.8944 | 0.9813 | 57.4000 | 131.8834 |
| binary | 7 | 6 | 0.3000 | 5 | 0.9448 | 0.0218 | 0.8907 | 0.9802 | 72.8000 | 130.0861 |
| category | 0 | 3 | 0.1000 | 1 | 0.9509 | 0.0069 | 0.9675 | 0.9772 | 275.6000 | 1768.0287 |
| category | 1 | 3 | 0.1000 | 5 | 0.9506 | 0.0079 | 0.9675 | 0.9763 | 283.4000 | 1738.7164 |
| category | 2 | 3 | 0.3000 | 1 | 0.9503 | 0.0085 | 0.9670 | 0.9760 | 89.0000 | 572.3510 |
| category | 3 | 3 | 0.3000 | 5 | 0.9523 | 0.0056 | 0.9684 | 0.9775 | 97.4000 | 598.2908 |
| category | 4 | 6 | 0.1000 | 1 | 0.9541 | 0.0051 | 0.9699 | 0.9875 | 134.2000 | 1770.9887 |
| category | 5 | 6 | 0.1000 | 5 | 0.9539 | 0.0065 | 0.9695 | 0.9858 | 143.6000 | 1554.2109 |
| category | 6 | 6 | 0.3000 | 1 | 0.9534 | 0.0054 | 0.9692 | 0.9871 | 43.4000 | 583.6652 |
| category | 7 | 6 | 0.3000 | 5 | 0.9542 | 0.0054 | 0.9699 | 0.9895 | 76.6000 | 781.1357 |

| fold | train_r2_probability | cv_r2_probability | train_r2_hard | cv_r2_hard | cv_macro_f1 |
|---|---|---|---|---|---|
| 1 | 0.9224 | 0.8654 | 0.8997 | 0.8159 | 0.9559 |
| 2 | 0.8738 | 0.7218 | 0.8276 | 0.6278 | 0.9067 |
| 3 | 0.9311 | 0.8419 | 0.9001 | 0.7654 | 0.9460 |
| 4 | 0.9860 | 0.8798 | 0.9858 | 0.8359 | 0.9580 |
| 5 | 0.9748 | 0.8632 | 0.9698 | 0.8344 | 0.9573 |

![CV macro-F1 for each hyperparameter combination](05_tune_cv/cv_hyperparameters.png)
*CV macro-F1 for each hyperparameter combination*

![Binary R-squared on training and CV folds](05_tune_cv/binary_r2_per_fold.png)
*Binary R-squared on training and CV folds*


## 6. Loss function, loss vs boosting rounds, model complexity
*Professor comment / purpose: loss function; graphs of classification loss vs rounds*

| model_id | loss_function | rounds_kept | trees | leaves | max_tree_depth | model_bytes | fit_seconds | train_rows | validation_rows | final_train_loss | final_validation_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| binary__block_70_15_15__seed42__all | logloss | 53 | 53 | 1352 | 6 | 125829 | 1.2700 | 214519 | 49412 | 0.0129 | 0.0310 |
| binary__block_70_20_10__seed42__all | logloss | 349 | 349 | 7609 | 6 | 736455 | 4.9600 | 214519 | 32660 | 0.0022 | 0.0113 |
| binary__block_two_way__seed42__all | logloss | 30 | 30 | 806 | 6 | 74349 | 0.6700 | 263931 | 0 | 0.0192 |  |
| binary__random_70_15_15__seed42__all | logloss | 233 | 233 | 5584 | 6 | 526147 | 3.5200 | 215496 | 46178 | 0.0044 | 0.0133 |
| binary__block_70_15_15__seed42__correlation_reduced | logloss | 35 | 35 | 927 | 6 | 85697 | 1.2000 | 214519 | 49412 | 0.0164 | 0.0292 |
| binary__block_70_15_15__seed42__without_leakage_suspects | logloss | 16 | 16 | 725 | 6 | 60110 | 0.7800 | 214519 | 49412 | 0.0446 | 0.0741 |
| category__block_70_15_15__seed42__all | mlogloss | 55 | 330 | 10154 | 6 | 897010 | 5.0200 | 214519 | 49412 | 0.0139 | 0.0423 |
| category__block_70_20_10__seed42__all | mlogloss | 100 | 600 | 18207 | 6 | 1612985 | 7.6800 | 214519 | 32660 | 0.0073 | 0.0244 |
| category__block_two_way__seed42__all | mlogloss | 52 | 312 | 9894 | 6 | 868095 | 3.7600 | 263931 | 0 | 0.0156 |  |
| category__random_70_15_15__seed42__all | mlogloss | 108 | 648 | 19724 | 6 | 1746060 | 7.8200 | 215496 | 46178 | 0.0074 | 0.0223 |
| category__block_70_15_15__seed42__correlation_reduced | mlogloss | 45 | 270 | 8365 | 6 | 737936 | 4.1700 | 214519 | 49412 | 0.0168 | 0.0439 |
| category__block_70_15_15__seed42__without_leakage_suspects | mlogloss | 96 | 576 | 23354 | 6 | 1948093 | 6.9100 | 214519 | 49412 | 0.1891 | 0.3028 |
| attack_type__block_70_15_15__seed42__all | mlogloss | 44 | 836 | 16361 | 6 | 1634415 | 11.6600 | 214519 | 49412 | 0.0347 | 0.0859 |
| attack_type__block_70_20_10__seed42__all | mlogloss | 70 | 1330 | 23842 | 6 | 2450745 | 15.2000 | 214519 | 32660 | 0.0270 | 0.0434 |
| attack_type__block_two_way__seed42__all | mlogloss | 38 | 722 | 14968 | 6 | 1468694 | 7.2100 | 263931 | 0 | 0.0396 |  |
| attack_type__random_70_15_15__seed42__all | mlogloss | 112 | 2128 | 35616 | 6 | 3748224 | 20.6600 | 215496 | 46178 | 0.0228 | 0.0448 |
| attack_type__block_70_15_15__seed42__correlation_reduced | mlogloss | 40 | 760 | 14897 | 6 | 1487519 | 10.2300 | 214519 | 49412 | 0.0365 | 0.0864 |
| attack_type__block_70_15_15__seed42__without_leakage_suspects | mlogloss | 47 | 893 | 25148 | 6 | 2267515 | 12.9000 | 214519 | 49412 | 0.2337 | 0.3937 |

![binary: training and validation loss per round](06_train/models/binary__block_70_15_15__seed42__all/loss_curve.png)
*binary: training and validation loss per round*

![category: training and validation loss per round](06_train/models/category__block_70_15_15__seed42__all/loss_curve.png)
*category: training and validation loss per round*

![attack_type: training and validation loss per round](06_train/models/attack_type__block_70_15_15__seed42__all/loss_curve.png)
*attack_type: training and validation loss per round*


## 7. Results, confusion matrices, split and feature effects
*Professor comment / purpose: confusion matrix; change the data split and compare*

**Effect of the split (mean and std over the split seeds):**

| task | partition | split | macro_f1_mean | macro_f1_std | mcc_mean | mcc_std | accuracy_mean | accuracy_std | balanced_accuracy_mean | balanced_accuracy_std | benign_false_alarm_rate_mean | benign_false_alarm_rate_std | seeds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| attack_type | internal_test | block_70_15_15 | 0.9216 | 0.0165 | 0.9565 | 0.0104 | 0.9589 | 0.0099 | 0.9523 | 0.0092 | 0.2022 | 0.0977 | 3 |
| attack_type | internal_test | block_70_20_10 | 0.9216 | 0.0109 | 0.9583 | 0.0088 | 0.9606 | 0.0085 | 0.9503 | 0.0131 | 0.1719 | 0.0906 | 3 |
| attack_type | internal_test | block_two_way | 0.9239 | 0.0189 | 0.9598 | 0.0092 | 0.9621 | 0.0087 | 0.9559 | 0.0080 | 0.1668 | 0.0609 | 3 |
| attack_type | internal_test | random_70_15_15 | 0.9631 | 0.0033 | 0.9792 | 0.0010 | 0.9804 | 0.0009 | 0.9694 | 0.0019 | 0.0345 | 0.0056 | 3 |
| attack_type | official_test | block_70_15_15 | 0.8436 | 0.0216 | 0.9894 | 0.0017 | 0.9908 | 0.0015 | 0.9101 | 0.0148 | 0.1123 | 0.0004 | 3 |
| attack_type | official_test | block_70_20_10 | 0.8296 | 0.0204 | 0.9880 | 0.0007 | 0.9897 | 0.0006 | 0.8981 | 0.0064 | 0.1136 | 0.0036 | 3 |
| attack_type | official_test | block_two_way | 0.8697 | 0.0233 | 0.9834 | 0.0157 | 0.9855 | 0.0138 | 0.9289 | 0.0153 | 0.1104 | 0.0043 | 3 |
| attack_type | official_test | random_70_15_15 | 0.9013 | 0.0029 | 0.9846 | 0.0134 | 0.9866 | 0.0118 | 0.9327 | 0.0063 | 0.0894 | 0.0023 | 3 |
| binary | internal_test | block_70_15_15 | 0.9485 | 0.0256 | 0.8983 | 0.0500 | 0.9880 | 0.0057 | 0.9337 | 0.0407 | 0.1288 | 0.0811 | 3 |
| binary | internal_test | block_70_20_10 | 0.9522 | 0.0269 | 0.9064 | 0.0512 | 0.9890 | 0.0057 | 0.9372 | 0.0489 | 0.1223 | 0.0986 | 3 |
| binary | internal_test | block_two_way | 0.9547 | 0.0086 | 0.9109 | 0.0181 | 0.9884 | 0.0020 | 0.9759 | 0.0200 | 0.0384 | 0.0412 | 3 |
| binary | internal_test | random_70_15_15 | 0.9786 | 0.0007 | 0.9574 | 0.0015 | 0.9946 | 0.0002 | 0.9887 | 0.0016 | 0.0181 | 0.0033 | 3 |
| binary | official_test | block_70_15_15 | 0.9761 | 0.0012 | 0.9528 | 0.0023 | 0.9979 | 0.0001 | 0.9597 | 0.0036 | 0.0803 | 0.0072 | 3 |
| binary | official_test | block_70_20_10 | 0.9756 | 0.0026 | 0.9520 | 0.0049 | 0.9979 | 0.0002 | 0.9578 | 0.0058 | 0.0842 | 0.0117 | 3 |
| binary | official_test | block_two_way | 0.9788 | 0.0003 | 0.9576 | 0.0007 | 0.9981 | 0.0000 | 0.9712 | 0.0011 | 0.0570 | 0.0023 | 3 |
| binary | official_test | random_70_15_15 | 0.9783 | 0.0002 | 0.9570 | 0.0004 | 0.9981 | 0.0000 | 0.9639 | 0.0008 | 0.0720 | 0.0017 | 3 |
| category | internal_test | block_70_15_15 | 0.9365 | 0.0170 | 0.9676 | 0.0074 | 0.9745 | 0.0058 | 0.9447 | 0.0210 | 0.2066 | 0.0794 | 3 |
| category | internal_test | block_70_20_10 | 0.9433 | 0.0129 | 0.9701 | 0.0055 | 0.9764 | 0.0043 | 0.9514 | 0.0168 | 0.1766 | 0.0653 | 3 |
| category | internal_test | block_two_way | 0.9484 | 0.0127 | 0.9730 | 0.0057 | 0.9788 | 0.0044 | 0.9535 | 0.0158 | 0.1475 | 0.0613 | 3 |
| category | internal_test | random_70_15_15 | 0.9787 | 0.0023 | 0.9882 | 0.0011 | 0.9908 | 0.0009 | 0.9822 | 0.0018 | 0.0277 | 0.0053 | 3 |
| category | official_test | block_70_15_15 | 0.8799 | 0.0074 | 0.9767 | 0.0247 | 0.9881 | 0.0128 | 0.9632 | 0.0016 | 0.1166 | 0.0185 | 3 |
| category | official_test | block_70_20_10 | 0.8788 | 0.0109 | 0.9765 | 0.0246 | 0.9880 | 0.0127 | 0.9626 | 0.0018 | 0.1188 | 0.0242 | 3 |
| category | official_test | block_two_way | 0.8883 | 0.0054 | 0.9786 | 0.0245 | 0.9891 | 0.0127 | 0.9640 | 0.0104 | 0.0983 | 0.0030 | 3 |
| category | official_test | random_70_15_15 | 0.9079 | 0.0040 | 0.9937 | 0.0003 | 0.9969 | 0.0002 | 0.9714 | 0.0008 | 0.0845 | 0.0011 | 3 |

**Internal test vs official test by split (random splits overstate the internal score):**

| task | split | internal_test | official_test | internal_minus_official_pp |
|---|---|---|---|---|
| attack_type | block_70_15_15 | 0.9216 | 0.8436 | 7.7998 |
| attack_type | block_70_20_10 | 0.9216 | 0.8296 | 9.2015 |
| attack_type | block_two_way | 0.9239 | 0.8697 | 5.4212 |
| attack_type | random_70_15_15 | 0.9631 | 0.9013 | 6.1766 |
| binary | block_70_15_15 | 0.9485 | 0.9761 | -2.7623 |
| binary | block_70_20_10 | 0.9522 | 0.9756 | -2.3375 |
| binary | block_two_way | 0.9547 | 0.9788 | -2.4045 |
| binary | random_70_15_15 | 0.9786 | 0.9783 | 0.0303 |
| category | block_70_15_15 | 0.9365 | 0.8799 | 5.6565 |
| category | block_70_20_10 | 0.9433 | 0.8788 | 6.4539 |
| category | block_two_way | 0.9484 | 0.8883 | 6.0088 |
| category | random_70_15_15 | 0.9787 | 0.9079 | 7.0784 |

**Overfitting check, macro-F1 on training rows vs test rows (first seed):**

| task | split | internal_test | official_test | train |
|---|---|---|---|---|
| attack_type | block_70_15_15 | 0.9228 | 0.8475 | 0.9710 |
| attack_type | block_70_20_10 | 0.9246 | 0.8520 | 0.9807 |
| attack_type | block_two_way | 0.9225 | 0.8897 | 0.9615 |
| attack_type | random_70_15_15 | 0.9643 | 0.8982 | 0.9868 |
| binary | block_70_15_15 | 0.9233 | 0.9762 | 0.9774 |
| binary | block_70_20_10 | 0.9245 | 0.9735 | 0.9972 |
| binary | block_two_way | 0.9481 | 0.9786 | 0.9670 |
| binary | random_70_15_15 | 0.9793 | 0.9783 | 0.9930 |
| category | block_70_15_15 | 0.9197 | 0.8884 | 0.9878 |
| category | block_70_20_10 | 0.9305 | 0.8913 | 0.9949 |
| category | block_two_way | 0.9413 | 0.8852 | 0.9858 |
| category | random_70_15_15 | 0.9798 | 0.9120 | 0.9952 |

**All models, first seed:**

| task | split | feature_set | partition | accuracy | macro_f1 | mcc | cohen_kappa | benign_false_alarm_rate | macro_roc_auc | model_bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | block_70_15_15 | all | internal_test | 0.9824 | 0.9233 | 0.8491 | 0.8467 | 0.1997 | 0.9959 | 125829 |
| binary | block_70_15_15 | all | official_test | 0.9979 | 0.9762 | 0.9528 | 0.9523 | 0.0756 | 0.9999 | 125829 |
| binary | block_70_20_10 | all | internal_test | 0.9832 | 0.9245 | 0.8541 | 0.8491 | 0.2212 | 0.9923 | 736455 |
| binary | block_70_20_10 | all | official_test | 0.9977 | 0.9735 | 0.9481 | 0.9471 | 0.0928 | 0.9969 | 736455 |
| binary | block_two_way | all | internal_test | 0.9871 | 0.9481 | 0.8963 | 0.8962 | 0.0840 | 0.9981 | 74349 |
| binary | block_two_way | all | official_test | 0.9981 | 0.9786 | 0.9573 | 0.9571 | 0.0592 | 0.9999 | 74349 |
| binary | random_70_15_15 | all | internal_test | 0.9948 | 0.9793 | 0.9589 | 0.9586 | 0.0155 | 0.9998 | 526147 |
| binary | random_70_15_15 | all | official_test | 0.9981 | 0.9783 | 0.9570 | 0.9565 | 0.0717 | 0.9999 | 526147 |
| binary | block_70_15_15 | correlation_reduced | internal_test | 0.9817 | 0.9220 | 0.8451 | 0.8440 | 0.1851 | 0.9962 | 85697 |
| binary | block_70_15_15 | correlation_reduced | official_test | 0.9979 | 0.9764 | 0.9532 | 0.9528 | 0.0707 | 0.9999 | 85697 |
| binary | block_70_15_15 | without_leakage_suspects | internal_test | 0.9584 | 0.8216 | 0.6445 | 0.6434 | 0.3694 | 0.9687 | 60110 |
| binary | block_70_15_15 | without_leakage_suspects | official_test | 0.9955 | 0.9490 | 0.8986 | 0.8979 | 0.1318 | 0.9995 | 60110 |
| category | block_70_15_15 | all | internal_test | 0.9689 | 0.9197 | 0.9604 | 0.9601 | 0.2799 | 0.9985 | 897010 |
| category | block_70_15_15 | all | official_test | 0.9958 | 0.8884 | 0.9915 | 0.9915 | 0.1038 | 0.9998 | 897010 |
| category | block_70_20_10 | all | internal_test | 0.9724 | 0.9305 | 0.9649 | 0.9647 | 0.2409 | 0.9987 | 1612985 |
| category | block_70_20_10 | all | official_test | 0.9959 | 0.8913 | 0.9917 | 0.9917 | 0.1015 | 0.9998 | 1612985 |
| category | block_two_way | all | internal_test | 0.9764 | 0.9413 | 0.9699 | 0.9698 | 0.1799 | 0.9991 | 868095 |
| category | block_two_way | all | official_test | 0.9964 | 0.8852 | 0.9927 | 0.9927 | 0.0991 | 0.9998 | 868095 |
| category | random_70_15_15 | all | internal_test | 0.9911 | 0.9798 | 0.9887 | 0.9887 | 0.0225 | 0.9998 | 1746060 |
| category | random_70_15_15 | all | official_test | 0.9969 | 0.9120 | 0.9938 | 0.9938 | 0.0833 | 0.9999 | 1746060 |
| category | block_70_15_15 | correlation_reduced | internal_test | 0.9686 | 0.9187 | 0.9602 | 0.9599 | 0.2844 | 0.9984 | 737936 |
| category | block_70_15_15 | correlation_reduced | official_test | 0.9957 | 0.8865 | 0.9913 | 0.9913 | 0.1043 | 0.9998 | 737936 |
| category | block_70_15_15 | without_leakage_suspects | internal_test | 0.8146 | 0.7661 | 0.7636 | 0.7627 | 0.5382 | 0.9780 | 1948093 |
| category | block_70_15_15 | without_leakage_suspects | official_test | 0.7398 | 0.7379 | 0.5071 | 0.5019 | 0.2017 | 0.9360 | 1948093 |
| attack_type | block_70_15_15 | all | internal_test | 0.9508 | 0.9228 | 0.9480 | 0.9476 | 0.2937 | 0.9990 | 1634415 |
| attack_type | block_70_15_15 | all | official_test | 0.9904 | 0.8475 | 0.9888 | 0.9888 | 0.1120 | 0.9996 | 1634415 |
| attack_type | block_70_20_10 | all | internal_test | 0.9521 | 0.9246 | 0.9495 | 0.9490 | 0.2578 | 0.9988 | 2450745 |
| attack_type | block_70_20_10 | all | official_test | 0.9902 | 0.8520 | 0.9887 | 0.9886 | 0.1096 | 0.9996 | 2450745 |
| attack_type | block_two_way | all | internal_test | 0.9573 | 0.9225 | 0.9548 | 0.9545 | 0.1872 | 0.9993 | 1468694 |
| attack_type | block_two_way | all | official_test | 0.9941 | 0.8897 | 0.9932 | 0.9932 | 0.1071 | 0.9996 | 1468694 |
| attack_type | random_70_15_15 | all | internal_test | 0.9809 | 0.9643 | 0.9797 | 0.9797 | 0.0288 | 0.9997 | 3748224 |
| attack_type | random_70_15_15 | all | official_test | 0.9932 | 0.8982 | 0.9921 | 0.9921 | 0.0914 | 0.9997 | 3748224 |
| attack_type | block_70_15_15 | correlation_reduced | internal_test | 0.9507 | 0.9207 | 0.9479 | 0.9475 | 0.2913 | 0.9989 | 1487519 |
| attack_type | block_70_15_15 | correlation_reduced | official_test | 0.9900 | 0.8411 | 0.9883 | 0.9883 | 0.1109 | 0.9996 | 1487519 |
| attack_type | block_70_15_15 | without_leakage_suspects | internal_test | 0.7761 | 0.7464 | 0.7637 | 0.7621 | 0.5781 | 0.9901 | 2267515 |
| attack_type | block_70_15_15 | without_leakage_suspects | official_test | 0.7280 | 0.6507 | 0.6943 | 0.6882 | 0.2175 | 0.9478 | 2267515 |

![binary: confusion matrix on the official test](07_evaluate/binary__block_70_15_15__seed42__all/official_test_confusion.png)
*binary: confusion matrix on the official test*

**binary: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| Benign | 37607 | 0.9843 | 0.9244 | 0.9534 | 0.9996 | 0.0756 | 0.9999 | 0.9957 |
| Attack | 1576575 | 0.9982 | 0.9996 | 0.9989 | 0.9244 | 0.0004 | 0.9999 | 1.0000 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| Benign | Attack | 2843 | 7.5598 |
| Attack | Benign | 554 | 0.0351 |

![category: confusion matrix on the official test](07_evaluate/category__block_70_15_15__seed42__all/official_test_confusion.png)
*category: confusion matrix on the official test*

**category: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| Benign | 37607 | 0.9954 | 0.8962 | 0.9432 | 0.9999 | 0.1038 | 0.9998 | 0.9939 |
| Spoofing | 1744 | 0.2661 | 0.9088 | 0.4116 | 0.9973 | 0.0912 | 0.9994 | 0.7888 |
| Recon | 27676 | 0.9852 | 0.9777 | 0.9815 | 0.9997 | 0.0223 | 1.0000 | 0.9982 |
| MQTT | 63715 | 0.9979 | 0.9961 | 0.9970 | 0.9999 | 0.0039 | 1.0000 | 0.9999 |
| DoS | 416676 | 0.9989 | 0.9969 | 0.9979 | 0.9996 | 0.0031 | 0.9997 | 0.9995 |
| DDoS | 1066764 | 0.9988 | 0.9995 | 0.9991 | 0.9977 | 0.0005 | 0.9999 | 0.9999 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| Benign | Spoofing | 3682 | 9.7907 |
| DoS | DDoS | 1269 | 0.3046 |
| Recon | Spoofing | 521 | 1.8825 |
| DDoS | DoS | 461 | 0.0432 |
| Benign | Recon | 212 | 0.5637 |
| MQTT | Spoofing | 164 | 0.2574 |
| Spoofing | Recon | 124 | 7.1101 |
| DDoS | MQTT | 104 | 0.0097 |
| Recon | Benign | 82 | 0.2963 |
| MQTT | Recon | 46 | 0.0722 |

![attack_type: confusion matrix on the official test](07_evaluate/attack_type__block_70_15_15__seed42__all/official_test_confusion.png)
*attack_type: confusion matrix on the official test*

**attack_type: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| ARP_Spoofing | 1744 | 0.2417 | 0.7391 | 0.3643 | 0.9975 | 0.2609 | 0.9984 | 0.4285 |
| Benign | 37607 | 0.9943 | 0.8880 | 0.9381 | 0.9999 | 0.1120 | 0.9994 | 0.9824 |
| MQTT-DDoS-Connect_Flood | 41916 | 0.9999 | 0.9997 | 0.9998 | 1.0000 | 0.0003 | 1.0000 | 1.0000 |
| MQTT-DDoS-Publish_Flood | 8416 | 0.9732 | 0.2412 | 0.3866 | 1.0000 | 0.7588 | 0.9997 | 0.9748 |
| MQTT-DoS-Connect_Flood | 3131 | 0.9971 | 0.9990 | 0.9981 | 1.0000 | 0.0010 | 1.0000 | 1.0000 |
| MQTT-DoS-Publish_Flood | 8505 | 0.5750 | 1.0000 | 0.7301 | 0.9961 | 0.0000 | 1.0000 | 0.9999 |
| MQTT-Malformed_Data | 1747 | 0.7539 | 0.9296 | 0.8326 | 0.9997 | 0.0704 | 0.9999 | 0.9607 |
| Recon-OS_Scan | 3834 | 0.7105 | 0.9032 | 0.7954 | 0.9991 | 0.0968 | 0.9995 | 0.9058 |
| Recon-Ping_Sweep | 186 | 0.3395 | 0.8925 | 0.4919 | 0.9998 | 0.1075 | 0.9999 | 0.8861 |
| Recon-Port_Scan | 22622 | 0.9547 | 0.9427 | 0.9487 | 0.9994 | 0.0573 | 0.9999 | 0.9923 |
| Recon-VulScan | 1034 | 0.5896 | 0.6683 | 0.6265 | 0.9997 | 0.3317 | 0.9961 | 0.6267 |
| TCP_IP-DDoS-ICMP | 349699 | 0.9987 | 0.9996 | 0.9991 | 0.9996 | 0.0004 | 1.0000 | 0.9999 |
| TCP_IP-DDoS-SYN | 172397 | 0.9997 | 0.9944 | 0.9970 | 1.0000 | 0.0056 | 1.0000 | 1.0000 |
| TCP_IP-DDoS-TCP | 182598 | 0.9998 | 0.9992 | 0.9995 | 1.0000 | 0.0008 | 1.0000 | 1.0000 |
| TCP_IP-DDoS-UDP | 362070 | 0.9999 | 0.9985 | 0.9992 | 1.0000 | 0.0015 | 1.0000 | 0.9999 |
| TCP_IP-DoS-ICMP | 98432 | 0.9991 | 0.9969 | 0.9980 | 0.9999 | 0.0031 | 0.9999 | 0.9993 |
| TCP_IP-DoS-SYN | 98595 | 0.9997 | 0.9990 | 0.9994 | 1.0000 | 0.0010 | 1.0000 | 1.0000 |
| TCP_IP-DoS-TCP | 82096 | 0.9983 | 0.9998 | 0.9991 | 0.9999 | 0.0002 | 1.0000 | 1.0000 |
| TCP_IP-DoS-UDP | 137553 | 0.9975 | 0.9995 | 0.9985 | 0.9998 | 0.0005 | 1.0000 | 1.0000 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| MQTT-DDoS-Publish_Flood | MQTT-DoS-Publish_Flood | 6279 | 74.6079 |
| Benign | ARP_Spoofing | 3445 | 9.1605 |
| Recon-Port_Scan | Recon-OS_Scan | 970 | 4.2879 |
| TCP_IP-DDoS-SYN | Recon-Port_Scan | 544 | 0.3156 |
| TCP_IP-DDoS-UDP | TCP_IP-DoS-UDP | 339 | 0.0936 |
| Benign | Recon-OS_Scan | 241 | 0.6408 |
| ARP_Spoofing | Recon-VulScan | 225 | 12.9014 |
| Benign | Recon-Port_Scan | 167 | 0.4441 |
| Recon-Port_Scan | ARP_Spoofing | 155 | 0.6852 |
| Benign | Recon-Ping_Sweep | 152 | 0.4042 |


## 8. Statistics: significance, curves, calibration, threshold, feature importance
*Professor comment / purpose: is a difference between splits / feature sets real; how confident are the numbers*

| task | model_B | only_A_correct | only_B_correct | accuracy_A_minus_B_pp | p_value | test |
|---|---|---|---|---|---|---|
| binary | binary__block_70_15_15__seed42__correlation_reduced | 260 | 277 | -0.0011 | 0.4899 | chi-square (continuity corrected) |
| binary | binary__block_70_15_15__seed42__without_leakage_suspects | 4313 | 472 | 0.2380 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__block_70_20_10__seed42__all | 687 | 359 | 0.0203 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__block_two_way__seed42__all | 389 | 692 | -0.0188 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__random_70_15_15__seed42__all | 437 | 736 | -0.0185 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_70_15_15__seed42__correlation_reduced | 412 | 270 | 0.0088 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_70_15_15__seed42__without_leakage_suspects | 414119 | 857 | 25.6019 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_70_20_10__seed42__all | 223 | 396 | -0.0107 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_two_way__seed42__all | 629 | 1624 | -0.0616 | 0.0000 | chi-square (continuity corrected) |
| category | category__random_70_15_15__seed42__all | 662 | 2528 | -0.1156 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_15_15__seed42__correlation_reduced | 1477 | 778 | 0.0433 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_15_15__seed42__without_leakage_suspects | 424521 | 969 | 26.2394 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_20_10__seed42__all | 885 | 608 | 0.0172 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_two_way__seed42__all | 1087 | 7129 | -0.3743 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__random_70_15_15__seed42__all | 1434 | 5974 | -0.2813 | 0.0000 | chi-square (continuity corrected) |

![ROC and precision-recall curves, one class vs rest (official test)](08_statistics/roc_pr_curves.png)
*ROC and precision-recall curves, one class vs rest (official test)*

![Calibration of P(Attack), binary model](08_statistics/binary_reliability.png)
*Calibration of P(Attack), binary model*

| rule | threshold | validation_benign_false_alarm_rate | benign_false_alarm_rate | attack_detection_rate | attack_precision | macro_f1 |
|---|---|---|---|---|---|---|
| default 0.5 | 0.5000 | 0.0571 | 0.0756 | 0.9996 | 0.9982 | 0.9762 |
| best validation macro-F1 | 0.0900 | 0.0645 | 0.1113 | 0.9999 | 0.9974 | 0.9692 |
| validation false alarms <= 1% | 0.9988 | 0.0096 | 0.0199 | 0.9983 | 0.9995 | 0.9771 |
| validation false alarms <= 2% | 0.9950 | 0.0185 | 0.0364 | 0.9987 | 0.9991 | 0.9769 |
| validation false alarms <= 5% | 0.9248 | 0.0383 | 0.0583 | 0.9993 | 0.9986 | 0.9767 |

![Binary model: false alarms and misses vs decision threshold](08_statistics/binary_threshold_sweep.png)
*Binary model: false alarms and misses vs decision threshold*

![Mean |SHAP| feature importance](08_statistics/shap_importance.png)
*Mean |SHAP| feature importance*

| task | label | top1 | top2 | top3 | top4 | top5 |
|---|---|---|---|---|---|---|
| category | Benign | IAT (2.584) | rst_count (2.339) | Number (0.758) | Rate (0.731) | HTTP (0.380) |
| category | Spoofing | Header_Length (1.501) | IAT (1.185) | Tot size (0.394) | rst_count (0.288) | Rate (0.193) |
| category | Recon | fin_count (2.650) | IAT (1.338) | ack_count (0.501) | rst_flag_number (0.362) | Number (0.218) |
| category | MQTT | ack_count (2.629) | IAT (1.976) | Min (0.554) | Rate (0.468) | Header_Length (0.408) |
| category | DoS | IAT (3.761) | Magnitue (1.665) | Number (0.670) | Tot size (0.433) | Variance (0.349) |
| category | DDoS | IAT (3.996) | Number (1.996) | Magnitue (0.490) | Rate (0.310) | Variance (0.224) |
| attack_type | ARP_Spoofing | Header_Length (1.394) | Rate (0.454) | IAT (0.411) | Magnitue (0.380) | rst_count (0.370) |
| attack_type | Benign | IAT (2.692) | rst_count (2.382) | Rate (0.853) | Header_Length (0.373) | Number (0.263) |
| attack_type | MQTT-DDoS-Connect_Flood | fin_flag_number (4.835) | ack_count (2.387) | IAT (2.089) | Number (0.983) | Tot sum (0.168) |
| attack_type | MQTT-DDoS-Publish_Flood | fin_count (2.805) | IAT (1.837) | ack_count (0.964) | Number (0.622) | Weight (0.492) |
| attack_type | MQTT-DoS-Connect_Flood | IAT (3.354) | fin_flag_number (2.504) | syn_count (2.376) | ack_count (1.054) | Weight (0.715) |
| attack_type | MQTT-DoS-Publish_Flood | ack_flag_number (2.360) | Rate (1.975) | IAT (1.575) | Min (1.106) | psh_flag_number (0.973) |
| attack_type | MQTT-Malformed_Data | IAT (1.662) | rst_count (0.822) | HTTPS (0.730) | Rate (0.690) | psh_flag_number (0.402) |
| attack_type | Recon-OS_Scan | IAT (2.534) | Rate (0.879) | Tot sum (0.631) | fin_count (0.344) | rst_count (0.124) |
| attack_type | Recon-Ping_Sweep | ARP (2.845) | IAT (2.194) | Header_Length (0.659) | Min (0.314) | Rate (0.301) |
| attack_type | Recon-Port_Scan | IAT (1.882) | fin_count (1.240) | Rate (0.875) | ack_count (0.581) | Tot sum (0.184) |
| attack_type | Recon-VulScan | IAT (3.432) | rst_count (0.840) | Number (0.776) | Rate (0.656) | Duration (0.418) |
| attack_type | TCP_IP-DDoS-ICMP | ICMP (5.910) | IAT (1.224) | Rate (0.533) | Min (0.275) | Protocol Type (0.193) |
| attack_type | TCP_IP-DDoS-SYN | IAT (4.251) | syn_flag_number (3.784) | syn_count (0.565) | Number (0.447) | Max (0.423) |
| attack_type | TCP_IP-DDoS-TCP | IAT (7.565) | Number (0.840) | rst_count (0.428) | TCP (0.317) | ack_flag_number (0.245) |
| attack_type | TCP_IP-DDoS-UDP | Rate (5.883) | IAT (2.090) | Tot size (0.774) | Srate (0.664) | Min (0.285) |
| attack_type | TCP_IP-DoS-ICMP | ICMP (4.362) | IAT (2.429) | Magnitue (1.039) | Min (0.688) | Number (0.240) |
| attack_type | TCP_IP-DoS-SYN | IAT (4.338) | syn_flag_number (3.485) | Number (1.314) | syn_count (0.616) | fin_count (0.371) |
| attack_type | TCP_IP-DoS-TCP | IAT (6.083) | Rate (1.119) | rst_count (0.605) | ack_flag_number (0.599) | Weight (0.534) |
| attack_type | TCP_IP-DoS-UDP | Rate (7.179) | IAT (2.327) | Min (0.311) | Srate (0.216) | Magnitue (0.181) |

| task | label | f1_ci95_low | f1_ci95_high |
|---|---|---|---|
| binary | Benign | 0.9519 | 0.9550 |
| binary | Attack | 0.9989 | 0.9990 |
| category | Benign | 0.9413 | 0.9452 |
| category | Spoofing | 0.3979 | 0.4259 |
| category | Recon | 0.9804 | 0.9825 |
| category | MQTT | 0.9967 | 0.9973 |
| category | DoS | 0.9978 | 0.9980 |
| category | DDoS | 0.9991 | 0.9992 |
| attack_type | ARP_Spoofing | 0.3510 | 0.3780 |
| attack_type | Benign | 0.9364 | 0.9400 |
| attack_type | MQTT-DDoS-Connect_Flood | 0.9997 | 0.9999 |
| attack_type | MQTT-DDoS-Publish_Flood | 0.3745 | 0.3988 |
| attack_type | MQTT-DoS-Connect_Flood | 0.9970 | 0.9991 |
| attack_type | MQTT-DoS-Publish_Flood | 0.7235 | 0.7368 |
| attack_type | MQTT-Malformed_Data | 0.8202 | 0.8456 |
| attack_type | Recon-OS_Scan | 0.7860 | 0.8044 |
| attack_type | Recon-Ping_Sweep | 0.4447 | 0.5382 |
| attack_type | Recon-Port_Scan | 0.9466 | 0.9508 |
| attack_type | Recon-VulScan | 0.6033 | 0.6499 |
| attack_type | TCP_IP-DDoS-ICMP | 0.9991 | 0.9992 |
| attack_type | TCP_IP-DDoS-SYN | 0.9968 | 0.9972 |
| attack_type | TCP_IP-DDoS-TCP | 0.9995 | 0.9996 |
| attack_type | TCP_IP-DDoS-UDP | 0.9991 | 0.9993 |
| attack_type | TCP_IP-DoS-ICMP | 0.9978 | 0.9982 |
| attack_type | TCP_IP-DoS-SYN | 0.9993 | 0.9995 |
| attack_type | TCP_IP-DoS-TCP | 0.9989 | 0.9992 |
| attack_type | TCP_IP-DoS-UDP | 0.9983 | 0.9986 |


## 9. Too good to be true? Sanity checks
*Professor comment / purpose: the result itself is too good to be true*

| split | test_rows_with_train_neighbour_within_1 | test_rows_with_train_neighbour_within_10 | internal_minus_official_macro_f1_pp_attack_type | internal_minus_official_macro_f1_pp_binary | internal_minus_official_macro_f1_pp_category |
|---|---|---|---|---|---|
| block_70_15_15 | 0.0258 | 0.3444 | 7.7998 | -2.7623 | 5.6565 |
| block_70_20_10 | 0.0258 | 0.3346 | 9.2015 | -2.3375 | 6.4539 |
| block_two_way | 0.0326 | 0.4119 | 5.4212 | -2.4045 | 6.0088 |
| random_70_15_15 | 90.9004 | 100.0000 | 6.1766 | 0.0303 | 7.0784 |

| task | macro_f1_real_labels | macro_f1_shuffled_labels | accuracy_shuffled_labels | mcc_shuffled_labels | chance_macro_f1_approx |
|---|---|---|---|---|---|
| binary | 0.9233 | 0.3880 | 0.5634 | -0.1002 | 0.5000 |
| attack_type | 0.9228 | 0.0377 | 0.0366 | -0.0049 | 0.0526 |

| task | partition | macro_f1_all_features | macro_f1_without_suspects | change_pp | mcc_all | mcc_without | accuracy_all | accuracy_without | benign_false_alarm_all | benign_false_alarm_without |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | internal_test | 0.9233 | 0.8216 | -10.1701 | 0.8491 | 0.6445 | 0.9824 | 0.9584 | 0.1997 | 0.3694 |
| binary | official_test | 0.9762 | 0.9490 | -2.7210 | 0.9528 | 0.8986 | 0.9979 | 0.9955 | 0.0756 | 0.1318 |
| category | internal_test | 0.9197 | 0.7661 | -15.3626 | 0.9604 | 0.7636 | 0.9689 | 0.8146 | 0.2799 | 0.5382 |
| category | official_test | 0.8884 | 0.7379 | -15.0480 | 0.9915 | 0.5071 | 0.9958 | 0.7398 | 0.1038 | 0.2017 |
| attack_type | internal_test | 0.9228 | 0.7464 | -17.6344 | 0.9480 | 0.7637 | 0.9508 | 0.7761 | 0.2937 | 0.5781 |
| attack_type | official_test | 0.8475 | 0.6507 | -19.6756 | 0.9888 | 0.6943 | 0.9904 | 0.7280 | 0.1120 | 0.2175 |

| train_fraction | train_rows | rounds | internal_macro_f1 | official_macro_f1 | official_mcc | official_accuracy |
|---|---|---|---|---|---|---|
| 0.0100 | 5596 | 18 | 0.7903 | 0.7175 | 0.9448 | 0.9520 |
| 0.0500 | 11184 | 24 | 0.8279 | 0.7344 | 0.9760 | 0.9793 |
| 0.1000 | 22384 | 27 | 0.8431 | 0.8062 | 0.9834 | 0.9857 |
| 0.2500 | 54929 | 22 | 0.8865 | 0.8090 | 0.9859 | 0.9878 |
| 0.5000 | 110080 | 25 | 0.9142 | 0.8280 | 0.9868 | 0.9886 |
| 1.0000 | 214519 | 44 | 0.9228 | 0.8475 | 0.9888 | 0.9904 |

![Learning curve and single-feature screen](09_sanity/sanity_overview.png)
*Learning curve and single-feature screen*


## 10. Class balancing and per-class metrics
*Professor comment / purpose: effects of balancing on per-class precision, recall, accuracy*

| task | strategy | partition | training_rows | rounds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | mcc | benign_false_alarm_rate | attack_detection_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | natural | internal_test | 214519 | 35 | 0.9871 | 0.9825 | 0.9237 | 0.9825 | 0.9508 | 0.9043 | 0.0229 | 0.9878 |
| binary | natural | official_test | 214519 | 35 | 0.9989 | 0.9921 | 0.9830 | 0.9921 | 0.9875 | 0.9750 | 0.0150 | 0.9992 |
| binary | capped | internal_test | 214519 | 18 | 0.9709 | 0.7960 | 0.9552 | 0.7960 | 0.8563 | 0.7342 | 0.4052 | 0.9972 |
| binary | capped | official_test | 214519 | 18 | 0.9968 | 0.9347 | 0.9936 | 0.9347 | 0.9622 | 0.9264 | 0.1303 | 0.9998 |
| binary | undersample_equal | internal_test | 28080 | 32 | 0.9778 | 0.9037 | 0.9135 | 0.9037 | 0.9085 | 0.8171 | 0.1816 | 0.9890 |
| binary | undersample_equal | official_test | 28080 | 32 | 0.9980 | 0.9685 | 0.9870 | 0.9685 | 0.9776 | 0.9554 | 0.0624 | 0.9994 |
| binary | oversample_equal | internal_test | 400958 | 71 | 0.9828 | 0.8948 | 0.9603 | 0.8948 | 0.9246 | 0.8525 | 0.2066 | 0.9961 |
| binary | oversample_equal | official_test | 400958 | 71 | 0.9980 | 0.9623 | 0.9926 | 0.9623 | 0.9769 | 0.9544 | 0.0751 | 0.9997 |
| binary | class_weight | internal_test | 214519 | 53 | 0.9824 | 0.8977 | 0.9531 | 0.8977 | 0.9233 | 0.8491 | 0.1997 | 0.9951 |
| binary | class_weight | official_test | 214519 | 53 | 0.9979 | 0.9620 | 0.9913 | 0.9620 | 0.9762 | 0.9528 | 0.0756 | 0.9996 |
| attack_type | natural | internal_test | 214519 | 32 | 0.9580 | 0.9020 | 0.9561 | 0.9020 | 0.9189 | 0.9556 | 0.0128 | 0.9852 |
| attack_type | natural | official_test | 214519 | 32 | 0.9920 | 0.8422 | 0.9042 | 0.8422 | 0.8525 | 0.9908 | 0.0413 | 0.9989 |
| attack_type | capped | internal_test | 214519 | 46 | 0.9569 | 0.9390 | 0.9283 | 0.9390 | 0.9305 | 0.9543 | 0.2753 | 0.9967 |
| attack_type | capped | official_test | 214519 | 46 | 0.9907 | 0.8848 | 0.8730 | 0.8848 | 0.8496 | 0.9893 | 0.0990 | 0.9997 |
| attack_type | undersample_equal | internal_test | 9139 | 28 | 0.9467 | 0.9432 | 0.8854 | 0.9432 | 0.9015 | 0.9436 | 0.2878 | 0.9960 |
| attack_type | undersample_equal | official_test | 9139 | 28 | 0.9881 | 0.8974 | 0.8091 | 0.8974 | 0.8056 | 0.9862 | 0.1230 | 0.9998 |
| attack_type | oversample_equal | internal_test | 266760 | 34 | 0.9508 | 0.9457 | 0.9050 | 0.9457 | 0.9180 | 0.9480 | 0.2896 | 0.9976 |
| attack_type | oversample_equal | official_test | 266760 | 34 | 0.9901 | 0.9023 | 0.8439 | 0.9023 | 0.8388 | 0.9886 | 0.1109 | 0.9999 |
| attack_type | class_weight | internal_test | 214519 | 44 | 0.9508 | 0.9439 | 0.9131 | 0.9439 | 0.9228 | 0.9480 | 0.2937 | 0.9972 |
| attack_type | class_weight | official_test | 214519 | 44 | 0.9904 | 0.9047 | 0.8485 | 0.9047 | 0.8475 | 0.9888 | 0.1120 | 0.9999 |

![binary: per-class metrics by training strategy](10_balance/per_class_by_strategy_binary.png)
*binary: per-class metrics by training strategy*

![attack_type: per-class metrics by training strategy](10_balance/per_class_by_strategy_attack_type.png)
*attack_type: per-class metrics by training strategy*


## 11. Lightweight and edge deployment
*Professor comment / purpose: light weight; edge deployable (measured on this PC; real device in task 4)*

| task | model | size_KB | trees | leaves | max_tree_depth | comparisons_per_row_upper_bound | latency_median_ms | latency_p95_ms | throughput_rows_per_s | model_RAM_MB | process_peak_RAM_MB | official_accuracy | official_macro_f1 | official_mcc | fit_seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost (main) | 122.8799 | 53.0000 | 1352.0000 | 6.0000 | 318.0000 | 0.1436 | 0.2648 | 932142.0607 | 5.5400 | 144.5000 | 0.9979 | 0.9762 | 0.9528 | 1.2700 |
| binary | decision_tree | 83.0811 |  |  |  |  | 0.2532 | 0.2842 | 2184486.7309 | 12.5800 | 142.6000 | 0.9966 | 0.9606 |  | 1.7929 |
| binary | random_forest_small | 5704.2832 |  |  |  |  | 2.7156 | 3.0407 | 224631.6009 | 20.2700 | 150.4000 | 0.9978 | 0.9750 |  | 1.8360 |
| binary | logistic_regression | 2.9814 |  |  |  |  | 0.3786 | 0.4223 | 1586096.8696 | 11.2000 | 141.1000 | 0.9940 | 0.9318 |  | 2.0229 |
| binary | mlp_small | 69.5596 |  |  |  |  | 0.3768 | 0.4262 | 1264619.0705 | 11.3000 | 142.6000 | 0.9953 | 0.9470 |  | 14.7380 |
| category | xgboost (main) | 875.9863 | 330.0000 | 10154.0000 | 6.0000 | 1980.0000 | 0.1578 | 0.1969 | 220334.6979 | 9.5500 | 147.9000 | 0.9958 | 0.8884 | 0.9915 | 5.0200 |
| attack_type | xgboost (main) | 1596.1084 | 836.0000 | 16361.0000 | 6.0000 | 5016.0000 | 0.2165 | 0.2544 | 105435.1077 | 12.3200 | 150.5000 | 0.9904 | 0.8475 | 0.9888 | 11.6600 |
| attack_type | decision_tree | 599.5576 |  |  |  |  | 0.2458 | 0.2740 | 1990959.0240 | 13.0900 | 143.0000 | 0.9920 | 0.8658 |  | 2.9459 |
| attack_type | random_forest_small | 42313.9473 |  |  |  |  | 2.6352 | 4.3990 | 153672.9947 | 57.6100 | 188.1000 | 0.9884 | 0.8078 |  | 2.5278 |
| attack_type | logistic_regression | 6.3018 |  |  |  |  | 0.3732 | 0.4090 | 1468763.6711 | 11.0400 | 141.2000 | 0.5891 | 0.4955 |  | 30.4728 |
| attack_type | mlp_small | 76.8955 |  |  |  |  | 0.4601 | 0.4931 | 941843.0323 | 11.2900 | 142.7000 | 0.6813 | 0.5642 |  | 24.8082 |

| task | threads | batch_size | ms_per_call | ms_per_row | rows_per_s |
|---|---|---|---|---|---|
| binary | 1 | 1 | 0.1829 | 0.1829 | 5468.3356 |
| binary | 1 | 64 | 0.2331 | 0.0036 | 274598.7569 |
| binary | 1 | 1024 | 0.9652 | 0.0009 | 1060873.7377 |
| binary | 4 | 1 | 0.1508 | 0.1508 | 6632.0914 |
| binary | 4 | 64 | 0.2001 | 0.0031 | 319796.3963 |
| binary | 4 | 1024 | 0.3671 | 0.0004 | 2789270.7125 |
| category | 1 | 1 | 0.2222 | 0.2222 | 4500.3555 |
| category | 1 | 64 | 0.6188 | 0.0097 | 103418.9664 |
| category | 1 | 1024 | 4.6501 | 0.0045 | 220208.5734 |
| category | 4 | 1 | 0.1835 | 0.1835 | 5449.8388 |
| category | 4 | 64 | 0.4829 | 0.0075 | 132523.3762 |
| category | 4 | 1024 | 2.0843 | 0.0020 | 491299.4841 |
| attack_type | 1 | 1 | 0.2740 | 0.2740 | 3649.4086 |
| attack_type | 1 | 64 | 0.9673 | 0.0151 | 66166.4894 |
| attack_type | 1 | 1024 | 9.7766 | 0.0095 | 104739.6072 |
| attack_type | 4 | 1 | 0.2060 | 0.2060 | 4854.2354 |
| attack_type | 4 | 64 | 0.8958 | 0.0140 | 71446.1938 |
| attack_type | 4 | 1024 | 2.7861 | 0.0027 | 367535.3821 |

![Model size vs official-test macro-F1](11_edge/size_vs_accuracy.png)
*Model size vs official-test macro-F1*


## 12. Reproducing published results
*Professor comment / purpose: regenerate the results of the authors*

| protocol | test_set | task | model | train_rows | fit_seconds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | weighted_precision | weighted_recall | weighted_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dadkhah2024 | official_all | binary | logistic_regression | 300000.0000 | 2.2017 | 0.9954 | 0.9502 | 0.9493 | 0.9502 | 0.9498 | 0.9954 | 0.9954 | 0.9954 |
| dadkhah2024 | official_all | binary | adaboost | 300000.0000 | 20.5065 | 0.9979 | 0.9724 | 0.9809 | 0.9724 | 0.9766 | 0.9979 | 0.9979 | 0.9979 |
| dadkhah2024 | official_all | binary | random_forest | 300000.0000 | 5.0740 | 0.9979 | 0.9729 | 0.9815 | 0.9729 | 0.9772 | 0.9979 | 0.9979 | 0.9979 |
| dadkhah2024 | official_all | binary | dnn | 300000.0000 | 33.9896 | 0.9961 | 0.9492 | 0.9642 | 0.9492 | 0.9565 | 0.9961 | 0.9961 | 0.9961 |
| dadkhah2024 | official_all | category | logistic_regression | 300000.0000 | 20.3304 | 0.7676 | 0.7221 | 0.7686 | 0.7221 | 0.7053 | 0.7774 | 0.7676 | 0.7082 |
| dadkhah2024 | official_all | category | adaboost | 300000.0000 | 20.9841 | 0.9886 | 0.7797 | 0.8682 | 0.7797 | 0.8095 | 0.9883 | 0.9886 | 0.9872 |
| dadkhah2024 | official_all | category | random_forest | 300000.0000 | 5.8281 | 0.9974 | 0.9424 | 0.9453 | 0.9424 | 0.9438 | 0.9974 | 0.9974 | 0.9974 |
| dadkhah2024 | official_all | category | dnn | 300000.0000 | 72.1335 | 0.7578 | 0.7737 | 0.7434 | 0.7737 | 0.7530 | 0.7524 | 0.7578 | 0.7547 |
| dadkhah2024 | official_all | attack_type | logistic_regression | 300000.0000 | 40.6581 | 0.7131 | 0.5527 | 0.6717 | 0.5527 | 0.5236 | 0.7031 | 0.7131 | 0.6429 |
| dadkhah2024 | official_all | attack_type | adaboost | 300000.0000 | 22.5248 | 0.6820 | 0.4196 | 0.4713 | 0.4196 | 0.3706 | 0.7768 | 0.6820 | 0.5959 |
| dadkhah2024 | official_all | attack_type | random_forest | 300000.0000 | 5.8635 | 0.9918 | 0.8421 | 0.9292 | 0.8421 | 0.8528 | 0.9937 | 0.9918 | 0.9906 |
| dadkhah2024 | official_all | attack_type | dnn | 300000.0000 | 43.8195 | 0.7059 | 0.5649 | 0.7129 | 0.5649 | 0.5360 | 0.7218 | 0.7059 | 0.6738 |
| mezina2025 | test_natural | binary | random_forest | 40000.0000 | 0.4484 | 0.9964 | 0.9981 | 0.9336 | 0.9981 | 0.9635 | 0.9969 | 0.9964 | 0.9966 |
| mezina2025 | test_balanced | binary | random_forest | 40000.0000 | 0.4484 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 |
| mezina2025 | test_natural | binary | decision_tree | 40000.0000 | 0.2488 | 0.9958 | 0.9740 | 0.9382 | 0.9740 | 0.9554 | 0.9960 | 0.9958 | 0.9959 |
| mezina2025 | test_balanced | binary | decision_tree | 40000.0000 | 0.2488 | 0.9770 | 0.9770 | 0.9778 | 0.9770 | 0.9770 | 0.9778 | 0.9770 | 0.9770 |
| mezina2025 | test_natural | binary | mlp | 40000.0000 | 7.5439 | 0.9969 | 0.9981 | 0.9416 | 0.9981 | 0.9680 | 0.9973 | 0.9969 | 0.9970 |
| mezina2025 | test_balanced | binary | mlp | 40000.0000 | 7.5439 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 |
| mezina2025 | test_natural | binary | knn | 40000.0000 | 0.3086 | 0.9959 | 0.9974 | 0.9250 | 0.9974 | 0.9582 | 0.9965 | 0.9959 | 0.9960 |
| mezina2025 | test_balanced | binary | knn | 40000.0000 | 0.3086 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 |
| mezina2025 | test_natural | binary | logistic_regression | 40000.0000 | 0.7273 | 0.9942 | 0.9954 | 0.9008 | 0.9954 | 0.9428 | 0.9953 | 0.9942 | 0.9945 |
| mezina2025 | test_balanced | binary | logistic_regression | 40000.0000 | 0.7273 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 |
| mezina2025 | test_natural | attack_type | random_forest | 380000.0000 | 6.7769 | 0.9857 | 0.8525 | 0.7880 | 0.8525 | 0.7732 | 0.9923 | 0.9857 | 0.9867 |
| mezina2025 | test_balanced | attack_type | random_forest | 380000.0000 | 6.7769 | 0.8790 | 0.8572 | 0.8544 | 0.8572 | 0.8221 | 0.9143 | 0.8790 | 0.8696 |
| mezina2025 | test_natural | attack_type | decision_tree | 380000.0000 | 3.6434 | 0.9725 | 0.8240 | 0.7243 | 0.8240 | 0.7215 | 0.9802 | 0.9725 | 0.9737 |
| mezina2025 | test_balanced | attack_type | decision_tree | 380000.0000 | 3.6434 | 0.8523 | 0.8250 | 0.8222 | 0.8250 | 0.7966 | 0.8755 | 0.8523 | 0.8390 |
| mezina2025 | test_natural | attack_type | mlp | 380000.0000 | 22.9660 | 0.9793 | 0.8286 | 0.7589 | 0.8286 | 0.7340 | 0.9892 | 0.9793 | 0.9806 |
| mezina2025 | test_balanced | attack_type | mlp | 380000.0000 | 22.9660 | 0.8519 | 0.8303 | 0.8321 | 0.8303 | 0.7957 | 0.8811 | 0.8519 | 0.8377 |
| mezina2025 | test_natural | attack_type | knn | 380000.0000 | 2.4286 | 0.9637 | 0.8488 | 0.8125 | 0.8488 | 0.8010 | 0.9727 | 0.9637 | 0.9646 |
| mezina2025 | test_balanced | attack_type | knn | 380000.0000 | 2.4286 | 0.8752 | 0.8462 | 0.8732 | 0.8462 | 0.8365 | 0.8980 | 0.8752 | 0.8613 |
| mezina2025 | test_natural | attack_type | logistic_regression | 380000.0000 | 215.5121 | 0.9840 | 0.8484 | 0.7783 | 0.8484 | 0.7612 | 0.9908 | 0.9840 | 0.9849 |
| mezina2025 | test_balanced | attack_type | logistic_regression | 380000.0000 | 215.5121 | 0.8610 | 0.8450 | 0.8358 | 0.8450 | 0.8078 | 0.8882 | 0.8610 | 0.8479 |
| this_thesis | official_all | binary | xgboost (class-weighted) |  |  | 0.9979 | 0.9620 | 0.9913 | 0.9620 | 0.9762 |  |  | 0.9979 |
| this_thesis | official_all | category | xgboost (class-weighted) |  |  | 0.9958 | 0.9625 | 0.8737 | 0.9625 | 0.8884 |  |  | 0.9965 |
| this_thesis | official_all | attack_type | xgboost (class-weighted) |  |  | 0.9904 | 0.9047 | 0.8485 | 0.9047 | 0.8475 |  |  | 0.9905 |

| paper | protocol | task | model | metric | reported | source | test_set | reproduced | difference_pp |
|---|---|---|---|---|---|---|---|---|---|
| Dadkhah2024 | dadkhah2024 | binary | logistic_regression | accuracy | 0.9950 | CICIoMT2024 dataset paper results as tabulated in Mohamadi et al. 2024 (ICIS, arXiv 2410.23306) Table 1 | official_all | 0.9954 | 0.0422 |
| Dadkhah2024 | dadkhah2024 | binary | logistic_regression | macro_precision | 0.9590 | Mohamadi et al. 2024 Table 1 | official_all | 0.9493 | -0.9712 |
| Dadkhah2024 | dadkhah2024 | binary | logistic_regression | macro_recall | 0.9400 | Mohamadi et al. 2024 Table 1 | official_all | 0.9502 | 1.0221 |
| Dadkhah2024 | dadkhah2024 | binary | logistic_regression | macro_f1 | 0.9460 | Mohamadi et al. 2024 Table 1 | official_all | 0.9498 | 0.3754 |
| Dadkhah2024 | dadkhah2024 | category | logistic_regression | accuracy | 0.7290 | Mohamadi et al. 2024 Table 1 | official_all | 0.7676 | 3.8620 |
| Dadkhah2024 | dadkhah2024 | category | logistic_regression | macro_precision | 0.5870 | Mohamadi et al. 2024 Table 1 | official_all | 0.7686 | 18.1642 |
| Dadkhah2024 | dadkhah2024 | category | logistic_regression | macro_recall | 0.7120 | Mohamadi et al. 2024 Table 1 | official_all | 0.7221 | 1.0051 |
| Dadkhah2024 | dadkhah2024 | category | logistic_regression | macro_f1 | 0.6940 | Mohamadi et al. 2024 Table 1 | official_all | 0.7053 | 1.1253 |
| Dadkhah2024 | dadkhah2024 | attack_type | logistic_regression | accuracy | 0.7270 | Mohamadi et al. 2024 Table 1 | official_all | 0.7131 | -1.3945 |
| Dadkhah2024 | dadkhah2024 | attack_type | logistic_regression | macro_precision | 0.1440 | Mohamadi et al. 2024 Table 1 | official_all | 0.6717 | 52.7667 |
| Dadkhah2024 | dadkhah2024 | attack_type | logistic_regression | macro_recall | 0.4710 | Mohamadi et al. 2024 Table 1 | official_all | 0.5527 | 8.1683 |
| Dadkhah2024 | dadkhah2024 | attack_type | logistic_regression | macro_f1 | 0.4320 | Mohamadi et al. 2024 Table 1 | official_all | 0.5236 | 9.1629 |
| Dadkhah2024 | dadkhah2024 | binary | adaboost | accuracy | 0.9960 | Mohamadi et al. 2024 Table 1 | official_all | 0.9979 | 0.1890 |
| Dadkhah2024 | dadkhah2024 | binary | adaboost | macro_precision | 0.9590 | Mohamadi et al. 2024 Table 1 | official_all | 0.9809 | 2.1934 |
| Dadkhah2024 | dadkhah2024 | binary | adaboost | macro_recall | 0.9610 | Mohamadi et al. 2024 Table 1 | official_all | 0.9724 | 1.1366 |
| Dadkhah2024 | dadkhah2024 | binary | adaboost | macro_f1 | 0.9590 | Mohamadi et al. 2024 Table 1 | official_all | 0.9766 | 1.7610 |
| Dadkhah2024 | dadkhah2024 | category | adaboost | accuracy | 0.4370 | Mohamadi et al. 2024 Table 1 | official_all | 0.9886 | 55.1575 |
| Dadkhah2024 | dadkhah2024 | category | adaboost | macro_precision | 0.5010 | Mohamadi et al. 2024 Table 1 | official_all | 0.8682 | 36.7171 |
| Dadkhah2024 | dadkhah2024 | category | adaboost | macro_recall | 0.5060 | Mohamadi et al. 2024 Table 1 | official_all | 0.7797 | 27.3651 |
| Dadkhah2024 | dadkhah2024 | category | adaboost | macro_f1 | 0.5010 | Mohamadi et al. 2024 Table 1 | official_all | 0.8095 | 30.8495 |
| Dadkhah2024 | dadkhah2024 | attack_type | adaboost | accuracy | 0.4220 | Mohamadi et al. 2024 Table 1 | official_all | 0.6820 | 26.0045 |
| Dadkhah2024 | dadkhah2024 | attack_type | adaboost | macro_precision | 0.1410 | Mohamadi et al. 2024 Table 1 | official_all | 0.4713 | 33.0307 |
| Dadkhah2024 | dadkhah2024 | attack_type | adaboost | macro_recall | 0.2380 | Mohamadi et al. 2024 Table 1 | official_all | 0.4196 | 18.1587 |
| Dadkhah2024 | dadkhah2024 | attack_type | adaboost | macro_f1 | 0.1410 | Mohamadi et al. 2024 Table 1 | official_all | 0.3706 | 22.9575 |
| Dadkhah2024 | dadkhah2024 | binary | dnn | accuracy | 0.9960 | Mohamadi et al. 2024 Table 1 | official_all | 0.9961 | 0.0109 |
| Dadkhah2024 | dadkhah2024 | binary | dnn | macro_precision | 0.9560 | Mohamadi et al. 2024 Table 1 | official_all | 0.9642 | 0.8195 |
| Dadkhah2024 | dadkhah2024 | binary | dnn | macro_recall | 0.9480 | Mohamadi et al. 2024 Table 1 | official_all | 0.9492 | 0.1158 |
| Dadkhah2024 | dadkhah2024 | binary | dnn | macro_f1 | 0.9520 | Mohamadi et al. 2024 Table 1 | official_all | 0.9565 | 0.4546 |
| Dadkhah2024 | dadkhah2024 | category | dnn | accuracy | 0.7340 | Mohamadi et al. 2024 Table 1 | official_all | 0.7578 | 2.3760 |
| Dadkhah2024 | dadkhah2024 | category | dnn | macro_precision | 0.7250 | Mohamadi et al. 2024 Table 1 | official_all | 0.7434 | 1.8384 |
| Dadkhah2024 | dadkhah2024 | category | dnn | macro_recall | 0.6930 | Mohamadi et al. 2024 Table 1 | official_all | 0.7737 | 8.0698 |
| Dadkhah2024 | dadkhah2024 | category | dnn | macro_f1 | 0.6650 | Mohamadi et al. 2024 Table 1 | official_all | 0.7530 | 8.7978 |
| Dadkhah2024 | dadkhah2024 | attack_type | dnn | accuracy | 0.7290 | Mohamadi et al. 2024 Table 1 | official_all | 0.7059 | -2.3101 |
| Dadkhah2024 | dadkhah2024 | attack_type | dnn | macro_precision | 0.6490 | Mohamadi et al. 2024 Table 1 | official_all | 0.7129 | 6.3885 |
| Dadkhah2024 | dadkhah2024 | attack_type | dnn | macro_recall | 0.5530 | Mohamadi et al. 2024 Table 1 | official_all | 0.5649 | 1.1915 |
| Dadkhah2024 | dadkhah2024 | attack_type | dnn | macro_f1 | 0.5220 | Mohamadi et al. 2024 Table 1 | official_all | 0.5360 | 1.3972 |
| Dadkhah2024 | dadkhah2024 | binary | random_forest | accuracy | 0.9960 | Mohamadi et al. 2024 Table 1 | official_all | 0.9979 | 0.1939 |
| Dadkhah2024 | dadkhah2024 | binary | random_forest | macro_precision | 0.9710 | Mohamadi et al. 2024 Table 1 | official_all | 0.9815 | 1.0487 |
| Dadkhah2024 | dadkhah2024 | binary | random_forest | macro_recall | 0.9510 | Mohamadi et al. 2024 Table 1 | official_all | 0.9729 | 2.1898 |
| Dadkhah2024 | dadkhah2024 | binary | random_forest | macro_f1 | 0.9610 | Mohamadi et al. 2024 Table 1 | official_all | 0.9772 | 1.6152 |


## 13. Papers on this dataset and exact-class comparison
*Professor comment / purpose: which papers predict attack types on this dataset; compare only the exact same class; papers that also test other datasets*

| paper | year | venue | doi_or_id | url | cic_iomt_tasks | other_datasets | other_dataset_protocol | per_class_values_in_this_project | verification |
|---|---|---|---|---|---|---|---|---|---|
| Dadkhah et al. (CICIoMT2024 dataset paper) | 2024 | (venue not checked here) | nan | https://www.unb.ca/cic/datasets/iomt-dataset-2024.html | binary, 6-class, 19-class (LR, AdaBoost, DNN, RF) | none | nan | overall only (paper_reported_results.csv) | numbers taken from the tables of two citing papers that agree (Mohamadi 2024 Table 1; Mezina 2025 Sec. IV-C); original paper not read here |
| Mohamadi et al. - CNN for medical IoT threat detection | 2024 | 19th Iranian Conf. Intelligent Systems (ICIS) | arXiv:2410.23306 | https://arxiv.org/abs/2410.23306 | binary, 6-class, 19-class | none | nan | overall only; per-class results are only in confusion-matrix figures | Table 1 read from the arXiv PDF |
| Mezina & Nurmi - Hybrid UNet++ and LSTM | 2025 | IEEE Access 13 | 10.1109/ACCESS.2025.3553966 | https://doi.org/10.1109/ACCESS.2025.3553966 | binary, 19-class (WiFi+MQTT part only) | none | nan | overall 19-class only (Tables 5/6 are images; numbers from Sec. IV-C text) | read from the local PDF in Thesis Work/knowledge-base |
| Gueriani et al. - BiGAT-ID (BiGRU-LSTM-Attention) | 2025 | preprint (Elsevier) | arXiv:2508.12470 | https://arxiv.org/abs/2508.12470 | 6 families | EdgeIIoTset (industrial IoT) | trained and evaluated separately on each dataset | 6-family per-class (paper_per_class_results.csv) | Tables 3-4 read from the arXiv PDF |
| Jodayree et al. - Explainable zero-day detection (transformer) | 2026 | Scientific Reports 16:23252 | 10.1038/s41598-026-50813-7 | https://pmc.ncbi.nlm.nih.gov/articles/PMC13402581/ | binary, 19-class (session-wise windows) | WUSTL-EHMS-2020 | trained on CICIoMT2024, tested on WUSTL-EHMS-2020 (cross-dataset) | NOT entered: the 19-class per-class table could not be read verbatim; copy Table 7 by hand from the article | abstract and protocol read; tables need manual check |
| Sogut et al. - MSCA-Net | 2026 | Sensors 26(13):4036 | 10.3390/s26134036 | https://doi.org/10.3390/s26134036 | 6-class, 19-class | WUSTL-EHMS-2020 | trained and evaluated separately on each dataset | NOT entered: publisher page blocked automated reading; copy the per-class table by hand | search-result abstract only |
| Data-adaptive explainable IDS (sampling strategy search + ensembles) | 2026 | Sensors 26(21):7079 | nan | https://www.mdpi.com/1424-8220/26/21/7079 | 6-class | WUSTL-EHMS-2020 | separately (per search abstract) | not entered | search-result abstract only |

| paper | year | doi | dataset | task | label | paper_label | precision_paper | recall_paper | f1_paper | accuracy_paper | support_paper | evaluation_notes | ours | support_ours | precision_ours | recall_ours | f1_ours | accuracy_ours | precision_difference_pp | recall_difference_pp | f1_difference_pp | accuracy_difference_pp |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Benign | Normal | 0.9800 | 0.9800 | 0.9800 |  |  | Table 4, values printed as whole percentages; evaluated on their validation data (39,144 samples) after balancing; own sample of the dataset, not the official test files | main model (balanced class weights) | 37607 | 0.9954 | 0.8962 | 0.9432 | 0.9975 | 1.5422 | -8.3837 | -3.6812 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DDoS | DDoS | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 (row printed as 'DDoS UDP' in the PDF text; the Table 3 family is DDoS) | main model (balanced class weights) | 1066764 | 0.9988 | 0.9995 | 0.9991 | 0.9989 | -0.1189 | -0.0540 | -0.0864 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DoS | DoS | 0.9700 | 0.9800 | 0.9800 |  |  | Table 4 (row printed as 'DoS UDP' in the PDF text; the Table 3 family is DoS) | main model (balanced class weights) | 416676 | 0.9989 | 0.9969 | 0.9979 | 0.9989 | 2.8887 | 1.6894 | 1.7890 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Spoofing | MITM | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4; their MITM family contains only ARP Spoofing (Table 3), i.e. our Spoofing family | main model (balanced class weights) | 1744 | 0.2661 | 0.9088 | 0.4116 | 0.9972 | -73.3926 | -9.1170 | -58.8365 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | MQTT | MQTT | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 63715 | 0.9979 | 0.9961 | 0.9970 | 0.9998 | -0.2060 | -0.3861 | -0.2961 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Recon | Recon. | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 27676 | 0.9852 | 0.9777 | 0.9815 | 0.9994 | -1.4782 | -2.2258 | -1.8534 |  |

