# IoMT intrusion detection - XGBoost baseline, results of run_05

Dataset: CICIoMT2024 (WiFi and MQTT). Baseline model: XGBoost (class-weighted). Main protocol: `block_70_15_15` (whole blocks of consecutive rows, stratified), tuned by block-grouped cross-validation, headline numbers on the untouched OFFICIAL TEST files. All numbers are produced by the stage scripts; paths are relative to this folder.

**Data used:** the ENTIRE de-duplicated official train (every row of every class) for train / validation / internal test; every row of the official test files. Hyperparameter CV uses up to 20,000 rows per class of the CV TRAIN part.

**Stages skipped in this run (settings.skip_stages):** 12, 15, 16, 17, 18.


## 0. Final baseline model (stage 14)
*Professor comment / purpose: one baseline model, tuned; the final model is refit on train + validation after tuning*

XGBoost trained on TRAIN only and on TRAIN + VALIDATION, for every split seed. Official test, mean and std over seeds:

| task | model | macro_f1_mean | macro_f1_std | macro_f1_seed_ci95_low | macro_f1_seed_ci95_high | mcc_mean | benign_false_alarm_rate_mean | attack_detection_rate_mean | internal_test_macro_f1_mean | model_KB_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost, train only | 0.9878 | 0.0033 | 0.9795 | 0.9961 | 0.9757 | 0.0183 | 0.9993 | 0.9914 | 851.6784 |
| binary | xgboost, train + validation | 0.9860 | 0.0018 | 0.9814 | 0.9905 | 0.9719 | 0.0253 | 0.9993 | 0.9915 | 861.8649 |
| category | xgboost, train only | 0.9197 | 0.0128 | 0.8880 | 0.9513 | 0.9821 | 0.0417 | 0.9996 | 0.9465 | 2736.5391 |
| category | xgboost, train + validation | 0.9236 | 0.0037 | 0.9144 | 0.9329 | 0.9956 | 0.0427 | 0.9996 | 0.9456 | 2796.8363 |
| attack_type | xgboost, train only | 0.9157 | 0.0218 | 0.8616 | 0.9699 | 0.9801 | 0.0468 | 0.9996 | 0.9250 | 7874.5605 |
| attack_type | xgboost, train + validation | 0.9275 | 0.0076 | 0.9086 | 0.9464 | 0.9954 | 0.0539 | 0.9997 | 0.9244 | 8082.8190 |

**Bootstrap 95% intervals, seed 42:**

| task | model | metric | value | ci95_low | ci95_high |
|---|---|---|---|---|---|
| binary | xgboost, train only | macro_f1 | 0.9896 | 0.9890 | 0.9901 |
| binary | xgboost, train only | mcc | 0.9792 | 0.9781 | 0.9802 |
| binary | xgboost, train only | benign_false_alarm_rate | 0.0122 | 0.0112 | 0.0133 |
| binary | xgboost, train + validation | macro_f1 | 0.9847 | 0.9840 | 0.9853 |
| binary | xgboost, train + validation | mcc | 0.9693 | 0.9681 | 0.9705 |
| binary | xgboost, train + validation | benign_false_alarm_rate | 0.0305 | 0.0288 | 0.0321 |
| category | xgboost, train only | macro_f1 | 0.9281 | 0.9255 | 0.9310 |
| category | xgboost, train only | mcc | 0.9958 | 0.9957 | 0.9960 |
| category | xgboost, train only | benign_false_alarm_rate | 0.0373 | 0.0353 | 0.0392 |
| category | xgboost, train + validation | macro_f1 | 0.9232 | 0.9205 | 0.9260 |
| category | xgboost, train + validation | mcc | 0.9959 | 0.9957 | 0.9960 |
| category | xgboost, train + validation | benign_false_alarm_rate | 0.0410 | 0.0390 | 0.0430 |
| attack_type | xgboost, train only | macro_f1 | 0.9346 | 0.9314 | 0.9376 |
| attack_type | xgboost, train only | mcc | 0.9957 | 0.9956 | 0.9958 |
| attack_type | xgboost, train only | benign_false_alarm_rate | 0.0341 | 0.0322 | 0.0360 |
| attack_type | xgboost, train + validation | macro_f1 | 0.9349 | 0.9320 | 0.9376 |
| attack_type | xgboost, train + validation | mcc | 0.9955 | 0.9954 | 0.9956 |
| attack_type | xgboost, train + validation | benign_false_alarm_rate | 0.0503 | 0.0482 | 0.0525 |

**McNemar tests, seed 42 (A vs B on the same official-test rows):**

| task | model_A | model_B | only_A_correct | only_B_correct | accuracy_A_minus_B_pp | p_value |
|---|---|---|---|---|---|---|
| binary | xgboost, train + validation | xgboost, train only | 186 | 893 | -0.0438 | 0.0000 |
| category | xgboost, train + validation | xgboost, train only | 614 | 596 | 0.0011 | 0.6250 |
| attack_type | xgboost, train + validation | xgboost, train only | 1239 | 1518 | -0.0173 | 0.0000 |

**Per-class F1 on the official test, seed 42:**

| task | label | xgboost, train only | xgboost, train + validation |
|---|---|---|---|
| binary | Benign | 0.9796 | 0.9700 |
| binary | Attack | 0.9995 | 0.9993 |
| category | Benign | 0.9727 | 0.9710 |
| category | Spoofing | 0.6156 | 0.5872 |
| category | Recon | 0.9837 | 0.9843 |
| category | MQTT | 0.9982 | 0.9980 |
| category | DoS | 0.9990 | 0.9993 |
| category | DDoS | 0.9996 | 0.9997 |
| attack_type | Benign | 0.9761 | 0.9681 |
| attack_type | ARP_Spoofing | 0.5925 | 0.5496 |
| attack_type | MQTT-DDoS-Connect_Flood | 0.9999 | 0.9999 |
| attack_type | MQTT-DDoS-Publish_Flood | 0.9946 | 0.9962 |
| attack_type | MQTT-DoS-Connect_Flood | 0.9994 | 0.9994 |
| attack_type | MQTT-DoS-Publish_Flood | 0.9954 | 0.9964 |
| attack_type | MQTT-Malformed_Data | 0.9456 | 0.9480 |
| attack_type | Recon-OS_Scan | 0.8205 | 0.8256 |
| attack_type | Recon-Ping_Sweep | 0.8031 | 0.8449 |
| attack_type | Recon-Port_Scan | 0.9632 | 0.9521 |
| attack_type | Recon-VulScan | 0.6808 | 0.6949 |
| attack_type | TCP_IP-DDoS-ICMP | 0.9984 | 0.9987 |
| attack_type | TCP_IP-DDoS-SYN | 0.9986 | 0.9989 |
| attack_type | TCP_IP-DDoS-TCP | 0.9989 | 0.9989 |
| attack_type | TCP_IP-DDoS-UDP | 0.9994 | 0.9997 |
| attack_type | TCP_IP-DoS-ICMP | 0.9942 | 0.9943 |
| attack_type | TCP_IP-DoS-SYN | 0.9992 | 0.9992 |
| attack_type | TCP_IP-DoS-TCP | 0.9991 | 0.9991 |
| attack_type | TCP_IP-DoS-UDP | 0.9992 | 0.9992 |

![Official-test macro-F1 per seed, train only vs train + validation](14_final_model/final_model_comparison.png)
*Official-test macro-F1 per seed, train only vs train + validation*


## 0b. Statistics of the stage-6 models trained on TRAIN only (official test, 95% confidence intervals)
*Professor comment / purpose: confidence intervals and spread over split seeds*

| task | metric | value | ci95_low | ci95_high | seed_mean | seed_std | seed_ci95_low | seed_ci95_high |
|---|---|---|---|---|---|---|---|---|
| binary | accuracy | 0.9990 | 0.9990 | 0.9991 | 0.9989 | 0.0003 | 0.9981 | 0.9996 |
| binary | balanced_accuracy | 0.9936 | 0.9930 | 0.9941 | 0.9905 | 0.0057 | 0.9763 | 1.0047 |
| binary | macro_f1 | 0.9896 | 0.9890 | 0.9901 | 0.9878 | 0.0033 | 0.9795 | 0.9961 |
| binary | mcc | 0.9792 | 0.9781 | 0.9802 | 0.9757 | 0.0067 | 0.9590 | 0.9923 |
| binary | benign_false_alarm_rate | 0.0122 | 0.0112 | 0.0133 | 0.0183 | 0.0114 | -0.0101 | 0.0466 |
| binary | attack_detection_rate | 0.9993 | 0.9993 | 0.9994 | 0.9993 | 0.0000 | 0.9992 | 0.9994 |
| category | accuracy | 0.9979 | 0.9979 | 0.9980 | 0.9909 | 0.0117 | 0.9617 | 1.0201 |
| category | balanced_accuracy | 0.9646 | 0.9620 | 0.9674 | 0.9620 | 0.0088 | 0.9402 | 0.9837 |
| category | macro_f1 | 0.9281 | 0.9255 | 0.9310 | 0.9197 | 0.0128 | 0.8880 | 0.9513 |
| category | mcc | 0.9958 | 0.9957 | 0.9960 | 0.9821 | 0.0228 | 0.9255 | 1.0388 |
| category | benign_false_alarm_rate | 0.0373 | 0.0353 | 0.0392 | 0.0417 | 0.0077 | 0.0225 | 0.0609 |
| category | attack_detection_rate | 0.9996 | 0.9996 | 0.9996 | 0.9996 | 0.0001 | 0.9993 | 0.9998 |
| attack_type | accuracy | 0.9963 | 0.9962 | 0.9964 | 0.9826 | 0.0119 | 0.9530 | 1.0122 |
| attack_type | balanced_accuracy | 0.9412 | 0.9378 | 0.9449 | 0.9251 | 0.0222 | 0.8699 | 0.9803 |
| attack_type | macro_f1 | 0.9346 | 0.9314 | 0.9376 | 0.9157 | 0.0218 | 0.8616 | 0.9699 |
| attack_type | mcc | 0.9957 | 0.9956 | 0.9958 | 0.9801 | 0.0135 | 0.9465 | 1.0137 |
| attack_type | benign_false_alarm_rate | 0.0341 | 0.0322 | 0.0360 | 0.0468 | 0.0111 | 0.0193 | 0.0743 |
| attack_type | attack_detection_rate | 0.9997 | 0.9997 | 0.9997 | 0.9996 | 0.0001 | 0.9993 | 1.0000 |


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
| Benign | 192732 | 1000 | 20 | 193 | 7720 |
| MQTT-DDoS-Connect_Flood | 173036 | 1000 | 20 | 174 | 6956 |
| MQTT-DDoS-Publish_Flood | 27623 | 552 | 20 | 51 | 2023 |
| MQTT-DoS-Connect_Flood | 12773 | 255 | 12 | 51 | 1223 |
| MQTT-DoS-Publish_Flood | 44376 | 887 | 20 | 51 | 2026 |
| MQTT-Malformed_Data | 5130 | 102 | 5 | 51 | 510 |
| Recon-OS_Scan | 14214 | 284 | 14 | 51 | 1414 |
| Recon-Ping_Sweep | 689 | 13 | 0 | 53 | 0 |
| Recon-Port_Scan | 73885 | 1000 | 20 | 74 | 2960 |
| Recon-VulScan | 2032 | 40 | 2 | 51 | 204 |
| TCP_IP-DDoS-ICMP | 210258 | 1000 | 20 | 211 | 8440 |
| TCP_IP-DDoS-SYN | 577649 | 1000 | 20 | 578 | 23120 |
| TCP_IP-DDoS-TCP | 248267 | 1000 | 20 | 249 | 9960 |
| TCP_IP-DDoS-UDP | 1635956 | 1000 | 20 | 1636 | 65440 |
| TCP_IP-DoS-ICMP | 145313 | 1000 | 20 | 146 | 5840 |
| TCP_IP-DoS-SYN | 347035 | 1000 | 20 | 348 | 13915 |
| TCP_IP-DoS-TCP | 221181 | 1000 | 20 | 222 | 8880 |
| TCP_IP-DoS-UDP | 566921 | 1000 | 20 | 567 | 22680 |

| split | test_%_of_pool | train_%_of_pool | validation_%_of_pool | largest_class_share_difference_pp |
|---|---|---|---|---|
| block_70_15_15 | 14.9800 | 70.0400 | 14.9800 | 0.1298 |
| block_70_20_10 | 20.0200 | 70.0400 | 9.9500 | 0.2904 |
| block_two_way | 14.9800 | 85.0200 |  | 0.0748 |
| random_70_15_15 | 15.0000 | 70.0000 | 15.0000 | 0.0001 |

| split | seed | window_rows | test_rows_with_train_neighbour_% |
|---|---|---|---|
| block_70_15_15 | 42 | 1 | 0.0017 |
| block_70_15_15 | 42 | 10 | 0.0245 |
| block_70_20_10 | 42 | 1 | 0.0018 |
| block_70_20_10 | 42 | 10 | 0.0239 |
| random_70_15_15 | 42 | 1 | 90.9541 |
| random_70_15_15 | 42 | 10 | 100.0000 |
| block_two_way | 42 | 1 | 0.0018 |
| block_two_way | 42 | 10 | 0.0270 |

![block_70_15_15 split of the experiment pool](03_split/split_block_70_15_15.png)
*block_70_15_15 split of the experiment pool*

![Block split vs random split for one class, rows in capture order](03_split/block_vs_random_example.png)
*Block split vs random split for one class, rows in capture order*


## 4. Feature reduction (only strongly correlated features)
*Professor comment / purpose: reduce features only when strongly correlated*

| feature | kept_partner | pearson_r | binary_macro_f1_change_pp | attack_type_macro_f1_change_pp | decision |
|---|---|---|---|---|---|
| Rate | Srate | 1.0000 | -0.0172 | 0.2234 | removed |
| IPv | LLC | 1.0000 | 0.0272 | -0.1558 | removed |
| ARP | LLC | -1.0000 | -0.0067 | -0.1572 | removed |
| Std | Radius | 1.0000 | 0.0198 | -0.0488 | removed |
| Weight | Number | 0.9998 | 0.0232 | -0.0681 | removed |
| IAT | Number | 0.9983 | -0.9325 | -14.5410 | KEPT (removal loses information) |
| AVG | Tot size | 0.9802 | 0.0071 | -0.1431 | removed |
| UDP | Protocol Type | 0.9769 | 0.0133 | -0.0520 | removed |
| Magnitue | Tot size | 0.9610 | -0.0158 | -0.3106 | KEPT (removal loses information) |
| Covariance | Radius | 0.9606 | -0.0012 | -0.2133 | KEPT (removal loses information) |

![Feature correlation on training rows](04_features/correlation_heatmap.png)
*Feature correlation on training rows*


## 5. Hyperparameter tuning with cross-validation
*Professor comment / purpose: hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier*

| task | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_rounds_median | config |
|---|---|---|---|---|---|---|---|
| binary | 6.0000 | 0.3000 | 1.0000 | 0.9674 | 0.0077 | 150.0000 | 6.0000 |
| category | 6.0000 | 0.3000 | 5.0000 | 0.9695 | 0.0015 | 66.0000 | 7.0000 |
| attack_type | 6.0000 | 0.3000 | 1.0000 | 0.9459 | 0.0067 | 61.0000 | 6.0000 |

| task | config | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_mcc_mean | train_macro_f1_mean | rounds_mean | model_KB_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| attack_type | 0 | 3 | 0.1000 | 1 | 0.9445 | 0.0066 | 0.9742 | 0.9692 | 615.8000 | 11346.5922 |
| attack_type | 1 | 3 | 0.1000 | 5 | 0.9438 | 0.0070 | 0.9738 | 0.9682 | 603.0000 | 10526.5887 |
| attack_type | 2 | 3 | 0.3000 | 1 | 0.9451 | 0.0074 | 0.9741 | 0.9702 | 209.6000 | 3854.8443 |
| attack_type | 3 | 3 | 0.3000 | 5 | 0.9444 | 0.0071 | 0.9739 | 0.9691 | 217.2000 | 3769.7787 |
| attack_type | 4 | 6 | 0.1000 | 1 | 0.9459 | 0.0067 | 0.9744 | 0.9758 | 184.8000 | 6457.9666 |
| attack_type | 5 | 6 | 0.1000 | 5 | 0.9462 | 0.0061 | 0.9745 | 0.9760 | 213.6000 | 6137.2398 |
| attack_type | 6 | 6 | 0.3000 | 1 | 0.9459 | 0.0067 | 0.9742 | 0.9776 | 61.8000 | 2156.1365 |
| attack_type | 7 | 6 | 0.3000 | 5 | 0.9461 | 0.0068 | 0.9743 | 0.9786 | 79.2000 | 2235.7176 |
| binary | 0 | 3 | 0.1000 | 1 | 0.9609 | 0.0073 | 0.9239 | 0.9732 | 831.0000 | 920.2486 |
| binary | 1 | 3 | 0.1000 | 5 | 0.9593 | 0.0079 | 0.9210 | 0.9703 | 732.4000 | 796.7943 |
| binary | 2 | 3 | 0.3000 | 1 | 0.9628 | 0.0074 | 0.9272 | 0.9768 | 384.4000 | 428.7531 |
| binary | 3 | 3 | 0.3000 | 5 | 0.9642 | 0.0056 | 0.9298 | 0.9790 | 429.2000 | 468.3816 |
| binary | 4 | 6 | 0.1000 | 1 | 0.9688 | 0.0053 | 0.9385 | 0.9910 | 443.2000 | 1269.2584 |
| binary | 5 | 6 | 0.1000 | 5 | 0.9679 | 0.0061 | 0.9368 | 0.9872 | 512.6000 | 1152.8615 |
| binary | 6 | 6 | 0.3000 | 1 | 0.9674 | 0.0077 | 0.9357 | 0.9887 | 134.4000 | 391.0863 |
| binary | 7 | 6 | 0.3000 | 5 | 0.9687 | 0.0029 | 0.9380 | 0.9892 | 194.6000 | 442.8494 |
| category | 0 | 3 | 0.1000 | 1 | 0.9691 | 0.0018 | 0.9841 | 0.9821 | 561.4000 | 3670.9437 |
| category | 1 | 3 | 0.1000 | 5 | 0.9691 | 0.0017 | 0.9841 | 0.9825 | 586.0000 | 3712.4801 |
| category | 2 | 3 | 0.3000 | 1 | 0.9689 | 0.0013 | 0.9839 | 0.9826 | 193.6000 | 1268.6744 |
| category | 3 | 3 | 0.3000 | 5 | 0.9692 | 0.0019 | 0.9841 | 0.9839 | 225.0000 | 1425.2242 |
| category | 4 | 6 | 0.1000 | 1 | 0.9692 | 0.0014 | 0.9843 | 0.9894 | 215.8000 | 3328.5672 |
| category | 5 | 6 | 0.1000 | 5 | 0.9697 | 0.0020 | 0.9844 | 0.9889 | 236.4000 | 3082.4572 |
| category | 6 | 6 | 0.3000 | 1 | 0.9694 | 0.0019 | 0.9842 | 0.9885 | 67.0000 | 1046.9359 |
| category | 7 | 6 | 0.3000 | 5 | 0.9695 | 0.0015 | 0.9843 | 0.9887 | 75.4000 | 993.1074 |

| fold | train_r2_probability | cv_r2_probability | train_r2_hard | cv_r2_hard | cv_macro_f1 |
|---|---|---|---|---|---|
| 1 | 0.9295 | 0.8660 | 0.9048 | 0.8011 | 0.9538 |
| 2 | 0.9750 | 0.9039 | 0.9670 | 0.8733 | 0.9695 |
| 3 | 0.9818 | 0.9134 | 0.9771 | 0.8910 | 0.9728 |
| 4 | 0.9545 | 0.9004 | 0.9369 | 0.8711 | 0.9692 |
| 5 | 0.9853 | 0.9112 | 0.9822 | 0.8848 | 0.9715 |

![CV macro-F1 for each hyperparameter combination](05_tune_cv/cv_hyperparameters.png)
*CV macro-F1 for each hyperparameter combination*

![Binary R-squared on training and CV folds](05_tune_cv/binary_r2_per_fold.png)
*Binary R-squared on training and CV folds*


## 6. Loss function, loss vs boosting rounds, model complexity
*Professor comment / purpose: loss function; graphs of classification loss vs rounds*

| model_id | loss_function | rounds_kept | trees | leaves | max_tree_depth | model_bytes | fit_seconds | train_rows | validation_rows | final_train_loss | final_validation_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|
| binary__block_70_15_15__seed42__all | logloss | 282 | 282 | 11026 | 6 | 926908 | 53.2900 | 3032644 | 648809 | 0.0016 | 0.0040 |
| binary__block_70_20_10__seed42__all | logloss | 280 | 280 | 10955 | 6 | 920828 | 50.3500 | 3032644 | 430639 | 0.0016 | 0.0046 |
| binary__block_two_way__seed42__all | logloss | 150 | 150 | 5795 | 6 | 488554 | 29.8900 | 3681453 | 0 | 0.0029 |  |
| binary__random_70_15_15__seed42__all | logloss | 437 | 437 | 16955 | 6 | 1427126 | 78.2100 | 3031111 | 649524 | 0.0010 | 0.0033 |
| binary__block_70_15_15__seed42__correlation_reduced | logloss | 328 | 328 | 12871 | 6 | 1081173 | 53.6800 | 3032644 | 648809 | 0.0014 | 0.0041 |
| binary__block_70_15_15__seed42__without_leakage_suspects | logloss | 287 | 287 | 12823 | 6 | 1052270 | 50.5200 | 3032644 | 648809 | 0.0042 | 0.0079 |
| category__block_70_15_15__seed42__all | mlogloss | 209 | 1254 | 42560 | 6 | 3676911 | 177.9900 | 3032644 | 648809 | 0.0016 | 0.0061 |
| category__block_70_20_10__seed42__all | mlogloss | 210 | 1260 | 42723 | 6 | 3691736 | 174.1900 | 3032644 | 430639 | 0.0016 | 0.0067 |
| category__block_two_way__seed42__all | mlogloss | 66 | 396 | 14654 | 6 | 1244201 | 58.8800 | 3681453 | 0 | 0.0047 |  |
| category__random_70_15_15__seed42__all | mlogloss | 258 | 1548 | 52780 | 6 | 4555218 | 212.2200 | 3031111 | 649524 | 0.0013 | 0.0043 |
| category__block_70_15_15__seed42__correlation_reduced | mlogloss | 197 | 1182 | 40481 | 6 | 3490641 | 156.8700 | 3032644 | 648809 | 0.0017 | 0.0059 |
| category__block_70_15_15__seed42__without_leakage_suspects | mlogloss | 608 | 3648 | 155149 | 6 | 12826403 | 462.6700 | 3032644 | 648809 | 0.3158 | 0.3364 |
| attack_type__block_70_15_15__seed42__all | mlogloss | 229 | 4351 | 108403 | 6 | 10083356 | 561.1900 | 3032644 | 648809 | 0.0039 | 0.0127 |
| attack_type__block_70_20_10__seed42__all | mlogloss | 230 | 4370 | 108857 | 6 | 10126066 | 564.4700 | 3032644 | 430639 | 0.0039 | 0.0128 |
| attack_type__block_two_way__seed42__all | mlogloss | 61 | 1159 | 33589 | 6 | 3007307 | 161.3600 | 3681453 | 0 | 0.0090 |  |
| attack_type__random_70_15_15__seed42__all | mlogloss | 273 | 5187 | 126554 | 6 | 11838522 | 640.6300 | 3031111 | 649524 | 0.0036 | 0.0084 |
| attack_type__block_70_15_15__seed42__correlation_reduced | mlogloss | 185 | 3515 | 90174 | 6 | 8322950 | 431.8200 | 3032644 | 648809 | 0.0044 | 0.0123 |
| attack_type__block_70_15_15__seed42__without_leakage_suspects | mlogloss | 334 | 6346 | 238465 | 6 | 20172466 | 774.8300 | 3032644 | 648809 | 0.3305 | 0.3657 |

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
| attack_type | internal_test | block_70_15_15 | 0.9250 | 0.0114 | 0.9939 | 0.0003 | 0.9950 | 0.0002 | 0.9475 | 0.0136 | 0.0280 | 0.0040 | 3 |
| attack_type | internal_test | block_70_20_10 | 0.9279 | 0.0024 | 0.9942 | 0.0007 | 0.9952 | 0.0006 | 0.9497 | 0.0084 | 0.0250 | 0.0030 | 3 |
| attack_type | internal_test | block_two_way | 0.9067 | 0.0103 | 0.9928 | 0.0005 | 0.9941 | 0.0004 | 0.9549 | 0.0111 | 0.0446 | 0.0035 | 3 |
| attack_type | internal_test | random_70_15_15 | 0.9504 | 0.0025 | 0.9958 | 0.0001 | 0.9966 | 0.0001 | 0.9628 | 0.0017 | 0.0162 | 0.0005 | 3 |
| attack_type | official_test | block_70_15_15 | 0.9157 | 0.0218 | 0.9801 | 0.0135 | 0.9826 | 0.0119 | 0.9251 | 0.0222 | 0.0468 | 0.0111 | 3 |
| attack_type | official_test | block_70_20_10 | 0.9158 | 0.0218 | 0.9801 | 0.0135 | 0.9826 | 0.0119 | 0.9251 | 0.0223 | 0.0468 | 0.0110 | 3 |
| attack_type | official_test | block_two_way | 0.9140 | 0.0006 | 0.9952 | 0.0001 | 0.9958 | 0.0001 | 0.9434 | 0.0016 | 0.0752 | 0.0023 | 3 |
| attack_type | official_test | random_70_15_15 | 0.9376 | 0.0008 | 0.9962 | 0.0004 | 0.9968 | 0.0003 | 0.9421 | 0.0032 | 0.0410 | 0.0063 | 3 |
| binary | internal_test | block_70_15_15 | 0.9914 | 0.0028 | 0.9829 | 0.0056 | 0.9986 | 0.0005 | 0.9954 | 0.0026 | 0.0080 | 0.0050 | 3 |
| binary | internal_test | block_70_20_10 | 0.9919 | 0.0022 | 0.9838 | 0.0044 | 0.9986 | 0.0004 | 0.9960 | 0.0022 | 0.0070 | 0.0042 | 3 |
| binary | internal_test | block_two_way | 0.9911 | 0.0026 | 0.9823 | 0.0052 | 0.9985 | 0.0004 | 0.9960 | 0.0027 | 0.0068 | 0.0053 | 3 |
| binary | internal_test | random_70_15_15 | 0.9943 | 0.0002 | 0.9886 | 0.0003 | 0.9991 | 0.0000 | 0.9986 | 0.0001 | 0.0019 | 0.0002 | 3 |
| binary | official_test | block_70_15_15 | 0.9878 | 0.0033 | 0.9757 | 0.0067 | 0.9989 | 0.0003 | 0.9905 | 0.0057 | 0.0183 | 0.0114 | 3 |
| binary | official_test | block_70_20_10 | 0.9874 | 0.0040 | 0.9749 | 0.0080 | 0.9989 | 0.0004 | 0.9902 | 0.0062 | 0.0189 | 0.0123 | 3 |
| binary | official_test | block_two_way | 0.9857 | 0.0015 | 0.9714 | 0.0030 | 0.9987 | 0.0001 | 0.9886 | 0.0027 | 0.0219 | 0.0054 | 3 |
| binary | official_test | random_70_15_15 | 0.9869 | 0.0015 | 0.9739 | 0.0031 | 0.9988 | 0.0001 | 0.9877 | 0.0029 | 0.0239 | 0.0059 | 3 |
| category | internal_test | block_70_15_15 | 0.9465 | 0.0119 | 0.9948 | 0.0009 | 0.9971 | 0.0005 | 0.9626 | 0.0169 | 0.0215 | 0.0041 | 3 |
| category | internal_test | block_70_20_10 | 0.9538 | 0.0074 | 0.9953 | 0.0006 | 0.9973 | 0.0003 | 0.9682 | 0.0084 | 0.0197 | 0.0038 | 3 |
| category | internal_test | block_two_way | 0.9376 | 0.0141 | 0.9940 | 0.0013 | 0.9966 | 0.0007 | 0.9658 | 0.0137 | 0.0325 | 0.0036 | 3 |
| category | internal_test | random_70_15_15 | 0.9748 | 0.0009 | 0.9972 | 0.0000 | 0.9984 | 0.0000 | 0.9797 | 0.0008 | 0.0103 | 0.0005 | 3 |
| category | official_test | block_70_15_15 | 0.9197 | 0.0128 | 0.9821 | 0.0228 | 0.9909 | 0.0117 | 0.9620 | 0.0088 | 0.0417 | 0.0077 | 3 |
| category | official_test | block_70_20_10 | 0.9176 | 0.0164 | 0.9820 | 0.0230 | 0.9908 | 0.0119 | 0.9623 | 0.0081 | 0.0449 | 0.0133 | 3 |
| category | official_test | block_two_way | 0.9087 | 0.0078 | 0.9943 | 0.0004 | 0.9972 | 0.0002 | 0.9699 | 0.0043 | 0.0671 | 0.0070 | 3 |
| category | official_test | random_70_15_15 | 0.9288 | 0.0021 | 0.9695 | 0.0216 | 0.9844 | 0.0111 | 0.9659 | 0.0036 | 0.0331 | 0.0068 | 3 |

**Internal test vs official test by split (random splits overstate the internal score):**

| task | split | internal_test | official_test | internal_minus_official_pp |
|---|---|---|---|---|
| attack_type | block_70_15_15 | 0.9250 | 0.9157 | 0.9253 |
| attack_type | block_70_20_10 | 0.9279 | 0.9158 | 1.2045 |
| attack_type | block_two_way | 0.9067 | 0.9140 | -0.7303 |
| attack_type | random_70_15_15 | 0.9504 | 0.9376 | 1.2880 |
| binary | block_70_15_15 | 0.9914 | 0.9878 | 0.3609 |
| binary | block_70_20_10 | 0.9919 | 0.9874 | 0.4436 |
| binary | block_two_way | 0.9911 | 0.9857 | 0.5440 |
| binary | random_70_15_15 | 0.9943 | 0.9869 | 0.7373 |
| category | block_70_15_15 | 0.9465 | 0.9197 | 2.6839 |
| category | block_70_20_10 | 0.9538 | 0.9176 | 3.6226 |
| category | block_two_way | 0.9376 | 0.9087 | 2.8880 |
| category | random_70_15_15 | 0.9748 | 0.9288 | 4.6031 |

**Overfitting check, macro-F1 on training rows vs test rows (first seed):**

| task | split | internal_test | official_test | train |
|---|---|---|---|---|
| attack_type | block_70_15_15 | 0.9290 | 0.9346 | 0.9814 |
| attack_type | block_70_20_10 | 0.9290 | 0.9346 | 0.9814 |
| attack_type | block_two_way | 0.9068 | 0.9143 | 0.9388 |
| attack_type | random_70_15_15 | 0.9529 | 0.9376 | 0.9837 |
| binary | block_70_15_15 | 0.9937 | 0.9896 | 0.9964 |
| binary | block_70_20_10 | 0.9940 | 0.9895 | 0.9964 |
| binary | block_two_way | 0.9929 | 0.9855 | 0.9939 |
| binary | random_70_15_15 | 0.9945 | 0.9867 | 0.9977 |
| category | block_70_15_15 | 0.9375 | 0.9281 | 0.9918 |
| category | block_70_20_10 | 0.9474 | 0.9282 | 0.9919 |
| category | block_two_way | 0.9240 | 0.9003 | 0.9654 |
| category | random_70_15_15 | 0.9741 | 0.9286 | 0.9952 |

**All models, first seed:**

| task | split | feature_set | partition | accuracy | macro_f1 | mcc | cohen_kappa | benign_false_alarm_rate | macro_roc_auc | model_bytes |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | block_70_15_15 | all | internal_test | 0.9990 | 0.9937 | 0.9874 | 0.9874 | 0.0025 | 1.0000 | 926908 |
| binary | block_70_15_15 | all | official_test | 0.9990 | 0.9896 | 0.9792 | 0.9791 | 0.0122 | 1.0000 | 926908 |
| binary | block_70_20_10 | all | internal_test | 0.9990 | 0.9940 | 0.9881 | 0.9880 | 0.0022 | 1.0000 | 920828 |
| binary | block_70_20_10 | all | official_test | 0.9990 | 0.9895 | 0.9791 | 0.9791 | 0.0123 | 1.0000 | 920828 |
| binary | block_two_way | all | internal_test | 0.9988 | 0.9929 | 0.9858 | 0.9857 | 0.0009 | 1.0000 | 488554 |
| binary | block_two_way | all | official_test | 0.9987 | 0.9855 | 0.9709 | 0.9709 | 0.0225 | 0.9999 | 488554 |
| binary | random_70_15_15 | all | internal_test | 0.9991 | 0.9945 | 0.9890 | 0.9889 | 0.0018 | 1.0000 | 1427126 |
| binary | random_70_15_15 | all | official_test | 0.9988 | 0.9867 | 0.9734 | 0.9734 | 0.0253 | 0.9999 | 1427126 |
| binary | block_70_15_15 | correlation_reduced | internal_test | 0.9990 | 0.9937 | 0.9875 | 0.9875 | 0.0029 | 1.0000 | 1081173 |
| binary | block_70_15_15 | correlation_reduced | official_test | 0.9987 | 0.9852 | 0.9704 | 0.9704 | 0.0295 | 0.9999 | 1081173 |
| binary | block_70_15_15 | without_leakage_suspects | internal_test | 0.9978 | 0.9867 | 0.9737 | 0.9734 | 0.0047 | 0.9999 | 1052270 |
| binary | block_70_15_15 | without_leakage_suspects | official_test | 0.9972 | 0.9691 | 0.9382 | 0.9382 | 0.0609 | 0.9998 | 1052270 |
| category | block_70_15_15 | all | internal_test | 0.9968 | 0.9375 | 0.9942 | 0.9942 | 0.0168 | 0.9993 | 3676911 |
| category | block_70_15_15 | all | official_test | 0.9979 | 0.9281 | 0.9958 | 0.9958 | 0.0373 | 0.9999 | 3676911 |
| category | block_70_20_10 | all | internal_test | 0.9971 | 0.9474 | 0.9949 | 0.9949 | 0.0154 | 0.9995 | 3691736 |
| category | block_70_20_10 | all | official_test | 0.9979 | 0.9282 | 0.9958 | 0.9958 | 0.0372 | 0.9999 | 3691736 |
| category | block_two_way | all | internal_test | 0.9959 | 0.9240 | 0.9927 | 0.9927 | 0.0367 | 0.9997 | 1244201 |
| category | block_two_way | all | official_test | 0.9970 | 0.9003 | 0.9939 | 0.9939 | 0.0750 | 0.9999 | 1244201 |
| category | random_70_15_15 | all | internal_test | 0.9984 | 0.9741 | 0.9972 | 0.9972 | 0.0108 | 1.0000 | 4555218 |
| category | random_70_15_15 | all | official_test | 0.9972 | 0.9286 | 0.9944 | 0.9944 | 0.0406 | 0.9999 | 4555218 |
| category | block_70_15_15 | correlation_reduced | internal_test | 0.9967 | 0.9367 | 0.9942 | 0.9942 | 0.0184 | 0.9994 | 3490641 |
| category | block_70_15_15 | correlation_reduced | official_test | 0.9979 | 0.9302 | 0.9958 | 0.9958 | 0.0404 | 0.9999 | 3490641 |
| category | block_70_15_15 | without_leakage_suspects | internal_test | 0.8511 | 0.8583 | 0.7446 | 0.7416 | 0.0272 | 0.9783 | 12826403 |
| category | block_70_15_15 | without_leakage_suspects | official_test | 0.6666 | 0.7594 | 0.4504 | 0.4188 | 0.0661 | 0.9347 | 12826403 |
| attack_type | block_70_15_15 | all | internal_test | 0.9948 | 0.9290 | 0.9936 | 0.9936 | 0.0235 | 0.9999 | 10083356 |
| attack_type | block_70_15_15 | all | official_test | 0.9963 | 0.9346 | 0.9957 | 0.9957 | 0.0341 | 0.9995 | 10083356 |
| attack_type | block_70_20_10 | all | internal_test | 0.9947 | 0.9290 | 0.9935 | 0.9935 | 0.0222 | 0.9999 | 10126066 |
| attack_type | block_70_20_10 | all | official_test | 0.9963 | 0.9346 | 0.9957 | 0.9957 | 0.0342 | 0.9995 | 10126066 |
| attack_type | block_two_way | all | internal_test | 0.9937 | 0.9068 | 0.9923 | 0.9923 | 0.0477 | 0.9999 | 3007307 |
| attack_type | block_two_way | all | official_test | 0.9959 | 0.9143 | 0.9952 | 0.9952 | 0.0777 | 0.9998 | 3007307 |
| attack_type | random_70_15_15 | all | internal_test | 0.9966 | 0.9529 | 0.9958 | 0.9958 | 0.0162 | 0.9999 | 11838522 |
| attack_type | random_70_15_15 | all | official_test | 0.9964 | 0.9376 | 0.9958 | 0.9958 | 0.0392 | 0.9996 | 11838522 |
| attack_type | block_70_15_15 | correlation_reduced | internal_test | 0.9947 | 0.9295 | 0.9936 | 0.9936 | 0.0272 | 0.9999 | 8322950 |
| attack_type | block_70_15_15 | correlation_reduced | official_test | 0.9961 | 0.9302 | 0.9955 | 0.9955 | 0.0477 | 0.9997 | 8322950 |
| attack_type | block_70_15_15 | without_leakage_suspects | internal_test | 0.8375 | 0.8059 | 0.8059 | 0.8039 | 0.0517 | 0.9931 | 20172466 |
| attack_type | block_70_15_15 | without_leakage_suspects | official_test | 0.7098 | 0.6896 | 0.6756 | 0.6689 | 0.1088 | 0.9573 | 20172466 |

![binary: confusion matrix on the official test](07_evaluate/binary__block_70_15_15__seed42__all/official_test_confusion.png)
*binary: confusion matrix on the official test*

**binary: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| Benign | 37607 | 0.9716 | 0.9878 | 0.9796 | 0.9993 | 0.0122 | 1.0000 | 0.9984 |
| Attack | 1576575 | 0.9997 | 0.9993 | 0.9995 | 0.9878 | 0.0007 | 1.0000 | 1.0000 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| Attack | Benign | 1086 | 0.0689 |
| Benign | Attack | 459 | 1.2205 |

![category: confusion matrix on the official test](07_evaluate/category__block_70_15_15__seed42__all/official_test_confusion.png)
*category: confusion matrix on the official test*

**category: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| Benign | 37607 | 0.9829 | 0.9627 | 0.9727 | 0.9996 | 0.0373 | 1.0000 | 0.9981 |
| Spoofing | 1744 | 0.4817 | 0.8526 | 0.6156 | 0.9990 | 0.1474 | 0.9996 | 0.8457 |
| Recon | 27676 | 0.9902 | 0.9773 | 0.9837 | 0.9998 | 0.0227 | 1.0000 | 0.9983 |
| MQTT | 63715 | 0.9997 | 0.9966 | 0.9982 | 1.0000 | 0.0034 | 1.0000 | 1.0000 |
| DoS | 416676 | 0.9991 | 0.9990 | 0.9990 | 0.9997 | 0.0010 | 1.0000 | 0.9999 |
| DDoS | 1066764 | 0.9996 | 0.9996 | 0.9996 | 0.9992 | 0.0004 | 1.0000 | 1.0000 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| Benign | Spoofing | 1264 | 3.3611 |
| DoS | DDoS | 424 | 0.1018 |
| DDoS | DoS | 375 | 0.0352 |
| Recon | Benign | 373 | 1.3477 |
| Recon | Spoofing | 246 | 0.8889 |
| Spoofing | Benign | 146 | 8.3716 |
| Benign | Recon | 134 | 0.3563 |
| Spoofing | Recon | 109 | 6.2500 |
| MQTT | Benign | 108 | 0.1695 |
| MQTT | Spoofing | 87 | 0.1365 |

![attack_type: confusion matrix on the official test](07_evaluate/attack_type__block_70_15_15__seed42__all/official_test_confusion.png)
*attack_type: confusion matrix on the official test*

**attack_type: per-class results on the official test**

| label | support | precision | recall | f1 | specificity | miss_rate | roc_auc | average_precision |
|---|---|---|---|---|---|---|---|---|
| ARP_Spoofing | 1744 | 0.4810 | 0.7712 | 0.5925 | 0.9991 | 0.2288 | 0.9994 | 0.7651 |
| Benign | 37607 | 0.9866 | 0.9659 | 0.9761 | 0.9997 | 0.0341 | 1.0000 | 0.9988 |
| MQTT-DDoS-Connect_Flood | 41916 | 0.9999 | 1.0000 | 0.9999 | 1.0000 | 0.0000 | 1.0000 | 1.0000 |
| MQTT-DDoS-Publish_Flood | 8416 | 0.9998 | 0.9894 | 0.9946 | 1.0000 | 0.0106 | 1.0000 | 0.9987 |
| MQTT-DoS-Connect_Flood | 3131 | 1.0000 | 0.9987 | 0.9994 | 1.0000 | 0.0013 | 1.0000 | 0.9999 |
| MQTT-DoS-Publish_Flood | 8505 | 0.9909 | 1.0000 | 0.9954 | 1.0000 | 0.0000 | 1.0000 | 1.0000 |
| MQTT-Malformed_Data | 1747 | 0.9665 | 0.9256 | 0.9456 | 1.0000 | 0.0744 | 1.0000 | 0.9802 |
| Recon-OS_Scan | 3834 | 0.7920 | 0.8511 | 0.8205 | 0.9995 | 0.1489 | 0.9995 | 0.9000 |
| Recon-Ping_Sweep | 186 | 0.7846 | 0.8226 | 0.8031 | 1.0000 | 0.1774 | 0.9999 | 0.8782 |
| Recon-Port_Scan | 22622 | 0.9627 | 0.9636 | 0.9632 | 0.9995 | 0.0364 | 0.9999 | 0.9954 |
| Recon-VulScan | 1034 | 0.7760 | 0.6064 | 0.6808 | 0.9999 | 0.3936 | 0.9924 | 0.6705 |
| TCP_IP-DDoS-ICMP | 349699 | 0.9991 | 0.9977 | 0.9984 | 0.9997 | 0.0023 | 1.0000 | 0.9999 |
| TCP_IP-DDoS-SYN | 172397 | 0.9993 | 0.9979 | 0.9986 | 0.9999 | 0.0021 | 1.0000 | 1.0000 |
| TCP_IP-DDoS-TCP | 182598 | 0.9989 | 0.9989 | 0.9989 | 0.9999 | 0.0011 | 1.0000 | 1.0000 |
| TCP_IP-DDoS-UDP | 362070 | 0.9998 | 0.9991 | 0.9994 | 0.9999 | 0.0009 | 1.0000 | 1.0000 |
| TCP_IP-DoS-ICMP | 98432 | 0.9917 | 0.9967 | 0.9942 | 0.9995 | 0.0033 | 0.9999 | 0.9991 |
| TCP_IP-DoS-SYN | 98595 | 0.9991 | 0.9994 | 0.9992 | 0.9999 | 0.0006 | 1.0000 | 1.0000 |
| TCP_IP-DoS-TCP | 82096 | 0.9983 | 0.9998 | 0.9991 | 0.9999 | 0.0002 | 1.0000 | 1.0000 |
| TCP_IP-DoS-UDP | 137553 | 0.9990 | 0.9994 | 0.9992 | 0.9999 | 0.0006 | 1.0000 | 1.0000 |

| actual | predicted_as | rows | share_of_actual_% |
|---|---|---|---|
| Benign | ARP_Spoofing | 1135 | 3.0181 |
| TCP_IP-DDoS-ICMP | TCP_IP-DoS-ICMP | 803 | 0.2296 |
| Recon-Port_Scan | Recon-OS_Scan | 647 | 2.8600 |
| Recon-OS_Scan | Recon-Port_Scan | 364 | 9.4940 |
| TCP_IP-DDoS-SYN | Recon-Port_Scan | 253 | 0.1468 |
| TCP_IP-DDoS-UDP | TCP_IP-DDoS-ICMP | 202 | 0.0558 |
| TCP_IP-DoS-ICMP | TCP_IP-DDoS-TCP | 193 | 0.1961 |
| Recon-VulScan | Benign | 176 | 17.0213 |
| ARP_Spoofing | Recon-Port_Scan | 155 | 8.8876 |
| TCP_IP-DDoS-TCP | TCP_IP-DoS-TCP | 139 | 0.0761 |


## 8. Statistics: significance, curves, calibration, threshold, feature importance
*Professor comment / purpose: is a difference between splits / feature sets real; how confident are the numbers*

| task | model_B | only_A_correct | only_B_correct | accuracy_A_minus_B_pp | p_value | test |
|---|---|---|---|---|---|---|
| binary | binary__block_70_15_15__seed42__correlation_reduced | 772 | 143 | 0.0390 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__block_70_15_15__seed42__without_leakage_suspects | 3121 | 130 | 0.1853 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__block_70_20_10__seed42__all | 10 | 5 | 0.0003 | 0.3018 | exact binomial |
| binary | binary__block_two_way__seed42__all | 733 | 130 | 0.0374 | 0.0000 | chi-square (continuity corrected) |
| binary | binary__random_70_15_15__seed42__all | 641 | 228 | 0.0256 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_70_15_15__seed42__correlation_reduced | 410 | 359 | 0.0032 | 0.0714 | chi-square (continuity corrected) |
| category | category__block_70_15_15__seed42__without_leakage_suspects | 535772 | 887 | 33.1366 | 0.0000 | chi-square (continuity corrected) |
| category | category__block_70_20_10__seed42__all | 8 | 9 | -0.0001 | 1.0000 | exact binomial |
| category | category__block_two_way__seed42__all | 1815 | 262 | 0.0962 | 0.0000 | chi-square (continuity corrected) |
| category | category__random_70_15_15__seed42__all | 1797 | 635 | 0.0720 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_15_15__seed42__correlation_reduced | 1271 | 911 | 0.0223 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_15_15__seed42__without_leakage_suspects | 464213 | 1679 | 28.6544 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__block_70_20_10__seed42__all | 27 | 18 | 0.0006 | 0.2330 | chi-square (continuity corrected) |
| attack_type | attack_type__block_two_way__seed42__all | 2486 | 1759 | 0.0450 | 0.0000 | chi-square (continuity corrected) |
| attack_type | attack_type__random_70_15_15__seed42__all | 1639 | 1716 | -0.0048 | 0.1895 | chi-square (continuity corrected) |

![ROC and precision-recall curves, one class vs rest (official test)](08_statistics/roc_pr_curves.png)
*ROC and precision-recall curves, one class vs rest (official test)*

![Calibration of P(Attack), binary model](08_statistics/binary_reliability.png)
*Calibration of P(Attack), binary model*

| rule | threshold | validation_benign_false_alarm_rate | benign_false_alarm_rate | attack_detection_rate | attack_precision | macro_f1 |
|---|---|---|---|---|---|---|
| default 0.5 | 0.5000 | 0.0020 | 0.0122 | 0.9993 | 0.9997 | 0.9896 |
| best validation macro-F1 | 0.3200 | 0.0038 | 0.0182 | 0.9994 | 0.9996 | 0.9889 |
| validation false alarms <= 1% | 0.0988 | 0.0100 | 0.0318 | 0.9996 | 0.9992 | 0.9872 |
| validation false alarms <= 2% | 0.0345 | 0.0200 | 0.0477 | 0.9997 | 0.9989 | 0.9843 |
| validation false alarms <= 5% | 0.0060 | 0.0499 | 0.0866 | 0.9999 | 0.9979 | 0.9757 |

![Binary model: false alarms and misses vs decision threshold](08_statistics/binary_threshold_sweep.png)
*Binary model: false alarms and misses vs decision threshold*

![Mean |SHAP| feature importance](08_statistics/shap_importance.png)
*Mean |SHAP| feature importance*

| task | label | top1 | top2 | top3 | top4 | top5 |
|---|---|---|---|---|---|---|
| category | Benign | IAT (3.453) | rst_count (2.660) | Rate (1.011) | Number (0.851) | Duration (0.322) |
| category | Spoofing | Header_Length (1.993) | IAT (1.826) | rst_count (0.314) | Protocol Type (0.306) | Tot size (0.294) |
| category | Recon | fin_count (3.224) | IAT (1.812) | rst_flag_number (0.752) | syn_flag_number (0.433) | ack_count (0.292) |
| category | MQTT | ack_count (3.205) | IAT (2.339) | Min (0.762) | rst_count (0.579) | HTTPS (0.561) |
| category | DoS | IAT (5.123) | Magnitue (1.259) | Number (0.833) | Protocol Type (0.370) | Variance (0.362) |
| category | DDoS | IAT (5.887) | Number (0.839) | Rate (0.570) | Magnitue (0.559) | Header_Length (0.407) |
| attack_type | ARP_Spoofing | Header_Length (2.056) | Rate (0.471) | Magnitue (0.445) | IAT (0.434) | rst_count (0.322) |
| attack_type | Benign | IAT (3.932) | rst_count (2.792) | Rate (1.458) | Number (0.488) | Tot size (0.393) |
| attack_type | MQTT-DDoS-Connect_Flood | fin_flag_number (4.577) | IAT (4.209) | ack_count (3.869) | Number (1.773) | Header_Length (0.654) |
| attack_type | MQTT-DDoS-Publish_Flood | IAT (4.211) | Number (3.490) | fin_count (2.835) | Min (0.894) | Weight (0.812) |
| attack_type | MQTT-DoS-Connect_Flood | IAT (6.019) | fin_flag_number (3.449) | syn_count (2.983) | ack_count (1.771) | Number (0.630) |
| attack_type | MQTT-DoS-Publish_Flood | IAT (4.665) | Number (2.681) | ack_flag_number (2.501) | Rate (1.576) | Min (1.132) |
| attack_type | MQTT-Malformed_Data | IAT (2.486) | Rate (1.380) | Weight (1.033) | HTTPS (0.986) | rst_count (0.837) |
| attack_type | Recon-OS_Scan | IAT (2.819) | Rate (0.970) | Tot sum (0.794) | fin_count (0.476) | syn_count (0.140) |
| attack_type | Recon-Ping_Sweep | Rate (3.288) | ARP (3.087) | IAT (2.241) | Protocol Type (1.050) | Header_Length (0.858) |
| attack_type | Recon-Port_Scan | IAT (2.410) | Rate (1.900) | fin_count (1.200) | rst_count (0.421) | rst_flag_number (0.397) |
| attack_type | Recon-VulScan | IAT (5.000) | Rate (1.547) | rst_count (1.090) | Number (0.883) | Duration (0.722) |
| attack_type | TCP_IP-DDoS-ICMP | ICMP (5.560) | IAT (2.770) | Rate (1.294) | Number (0.532) | Min (0.340) |
| attack_type | TCP_IP-DDoS-SYN | IAT (6.057) | syn_flag_number (3.117) | Number (1.556) | Rate (1.302) | syn_count (0.938) |
| attack_type | TCP_IP-DDoS-TCP | IAT (6.982) | Number (1.864) | syn_flag_number (1.358) | Rate (0.871) | rst_count (0.260) |
| attack_type | TCP_IP-DDoS-UDP | Rate (7.120) | IAT (3.120) | Srate (0.901) | Header_Length (0.565) | Number (0.291) |
| attack_type | TCP_IP-DoS-ICMP | IAT (5.173) | ICMP (3.536) | Magnitue (0.834) | Min (0.701) | Rate (0.645) |
| attack_type | TCP_IP-DoS-SYN | IAT (5.192) | syn_flag_number (3.057) | Number (2.156) | Rate (0.860) | syn_count (0.821) |
| attack_type | TCP_IP-DoS-TCP | IAT (7.465) | Number (2.021) | rst_count (0.874) | TCP (0.685) | Rate (0.615) |
| attack_type | TCP_IP-DoS-UDP | Rate (7.514) | IAT (3.593) | Weight (0.706) | Number (0.405) | Header_Length (0.231) |

| task | label | f1_ci95_low | f1_ci95_high |
|---|---|---|---|
| binary | Benign | 0.9785 | 0.9806 |
| binary | Attack | 0.9995 | 0.9995 |
| category | Benign | 0.9715 | 0.9739 |
| category | Spoofing | 0.6006 | 0.6322 |
| category | Recon | 0.9827 | 0.9847 |
| category | MQTT | 0.9979 | 0.9984 |
| category | DoS | 0.9990 | 0.9991 |
| category | DDoS | 0.9996 | 0.9996 |
| attack_type | ARP_Spoofing | 0.5760 | 0.6082 |
| attack_type | Benign | 0.9749 | 0.9773 |
| attack_type | MQTT-DDoS-Connect_Flood | 0.9999 | 1.0000 |
| attack_type | MQTT-DDoS-Publish_Flood | 0.9934 | 0.9957 |
| attack_type | MQTT-DoS-Connect_Flood | 0.9987 | 0.9998 |
| attack_type | MQTT-DoS-Publish_Flood | 0.9944 | 0.9966 |
| attack_type | MQTT-Malformed_Data | 0.9376 | 0.9532 |
| attack_type | Recon-OS_Scan | 0.8114 | 0.8298 |
| attack_type | Recon-Ping_Sweep | 0.7584 | 0.8464 |
| attack_type | Recon-Port_Scan | 0.9614 | 0.9650 |
| attack_type | Recon-VulScan | 0.6561 | 0.7055 |
| attack_type | TCP_IP-DDoS-ICMP | 0.9983 | 0.9985 |
| attack_type | TCP_IP-DDoS-SYN | 0.9985 | 0.9987 |
| attack_type | TCP_IP-DDoS-TCP | 0.9988 | 0.9990 |
| attack_type | TCP_IP-DDoS-UDP | 0.9994 | 0.9995 |
| attack_type | TCP_IP-DoS-ICMP | 0.9939 | 0.9946 |
| attack_type | TCP_IP-DoS-SYN | 0.9991 | 0.9993 |
| attack_type | TCP_IP-DoS-TCP | 0.9989 | 0.9992 |
| attack_type | TCP_IP-DoS-UDP | 0.9991 | 0.9993 |


## 9. Too good to be true? Sanity checks
*Professor comment / purpose: the result itself is too good to be true*

| split | test_rows_with_train_neighbour_within_1 | test_rows_with_train_neighbour_within_10 | internal_minus_official_macro_f1_pp_attack_type | internal_minus_official_macro_f1_pp_binary | internal_minus_official_macro_f1_pp_category |
|---|---|---|---|---|---|
| block_70_15_15 | 0.0018 | 0.0245 | 0.9253 | 0.3609 | 2.6839 |
| block_70_20_10 | 0.0020 | 0.0248 | 1.2045 | 0.4436 | 3.6226 |
| block_two_way | 0.0020 | 0.0266 | -0.7303 | 0.5440 | 2.8880 |
| random_70_15_15 | 90.9758 | 100.0000 | 1.2880 | 0.7373 | 4.6031 |

| task | macro_f1_real_labels | macro_f1_shuffled_labels | accuracy_shuffled_labels | mcc_shuffled_labels | chance_macro_f1_approx |
|---|---|---|---|---|---|
| binary | 0.9937 | 0.3926 | 0.5420 | 0.0319 | 0.5000 |
| attack_type | 0.9290 | 0.0204 | 0.0202 | 0.0021 | 0.0526 |

| task | partition | macro_f1_all_features | macro_f1_without_suspects | change_pp | mcc_all | mcc_without | accuracy_all | accuracy_without | benign_false_alarm_all | benign_false_alarm_without |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | internal_test | 0.9937 | 0.9867 | -0.6976 | 0.9874 | 0.9737 | 0.9990 | 0.9978 | 0.0025 | 0.0047 |
| binary | official_test | 0.9896 | 0.9691 | -2.0459 | 0.9792 | 0.9382 | 0.9990 | 0.9972 | 0.0122 | 0.0609 |
| category | internal_test | 0.9375 | 0.8583 | -7.9256 | 0.9942 | 0.7446 | 0.9968 | 0.8511 | 0.0168 | 0.0272 |
| category | official_test | 0.9281 | 0.7594 | -16.8697 | 0.9958 | 0.4504 | 0.9979 | 0.6666 | 0.0373 | 0.0661 |
| attack_type | internal_test | 0.9290 | 0.8059 | -12.3132 | 0.9936 | 0.8059 | 0.9948 | 0.8375 | 0.0235 | 0.0517 |
| attack_type | official_test | 0.9346 | 0.6896 | -24.5016 | 0.9957 | 0.6756 | 0.9963 | 0.7098 | 0.0341 | 0.1088 |

| train_fraction | train_rows | rounds | internal_macro_f1 | official_macro_f1 | official_mcc | official_accuracy |
|---|---|---|---|---|---|---|
| 0.0100 | 31075 | 38 | 0.7523 | 0.7255 | 0.9772 | 0.9803 |
| 0.0500 | 152390 | 40 | 0.8376 | 0.8298 | 0.9866 | 0.9885 |
| 0.1000 | 304780 | 32 | 0.8729 | 0.8215 | 0.9885 | 0.9901 |
| 0.2500 | 759596 | 72 | 0.8897 | 0.8739 | 0.9900 | 0.9914 |
| 0.5000 | 1515666 | 89 | 0.9290 | 0.9287 | 0.9956 | 0.9963 |
| 1.0000 | 3032644 | 229 | 0.9290 | 0.9346 | 0.9957 | 0.9963 |

![Learning curve and single-feature screen](09_sanity/sanity_overview.png)
*Learning curve and single-feature screen*


## 10. Class balancing and per-class metrics
*Professor comment / purpose: effects of balancing on per-class precision, recall, accuracy*

| task | strategy | partition | training_rows | rounds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | mcc | benign_false_alarm_rate | attack_detection_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | natural | internal_test | 3032644 | 78 | 0.9989 | 0.9952 | 0.9918 | 0.9952 | 0.9935 | 0.9870 | 0.0090 | 0.9993 |
| binary | natural | official_test | 3032644 | 78 | 0.9992 | 0.9937 | 0.9886 | 0.9937 | 0.9912 | 0.9823 | 0.0120 | 0.9995 |
| binary | capped | internal_test | 290042 | 61 | 0.9972 | 0.9696 | 0.9959 | 0.9696 | 0.9824 | 0.9651 | 0.0606 | 0.9998 |
| binary | capped | official_test | 290042 | 61 | 0.9976 | 0.9555 | 0.9924 | 0.9555 | 0.9732 | 0.9471 | 0.0887 | 0.9997 |
| binary | undersample_equal | internal_test | 259200 | 50 | 0.9977 | 0.9988 | 0.9749 | 0.9988 | 0.9865 | 0.9734 | 0.0001 | 0.9976 |
| binary | undersample_equal | official_test | 259200 | 50 | 0.9986 | 0.9993 | 0.9721 | 0.9993 | 0.9853 | 0.9710 | 0.0000 | 0.9986 |
| binary | class_weight | internal_test | 3032644 | 282 | 0.9990 | 0.9983 | 0.9892 | 0.9983 | 0.9937 | 0.9874 | 0.0025 | 0.9990 |
| binary | class_weight | official_test | 3032644 | 282 | 0.9990 | 0.9936 | 0.9857 | 0.9936 | 0.9896 | 0.9792 | 0.0122 | 0.9993 |
| attack_type | natural | internal_test | 3032644 | 8 | 0.9889 | 0.8253 | 0.8040 | 0.8253 | 0.8074 | 0.9864 | 0.0300 | 0.9981 |
| attack_type | natural | official_test | 3032644 | 8 | 0.9873 | 0.7923 | 0.8097 | 0.7923 | 0.7739 | 0.9853 | 0.0654 | 0.9988 |
| attack_type | capped | internal_test | 290042 | 114 | 0.9935 | 0.9387 | 0.8949 | 0.9387 | 0.9109 | 0.9920 | 0.0435 | 0.9997 |
| attack_type | capped | official_test | 290042 | 114 | 0.9748 | 0.9068 | 0.8981 | 0.9068 | 0.8916 | 0.9713 | 0.0712 | 0.9995 |
| attack_type | undersample_equal | internal_test | 9139 | 34 | 0.9886 | 0.9561 | 0.8246 | 0.9561 | 0.8532 | 0.9861 | 0.0936 | 0.9998 |
| attack_type | undersample_equal | official_test | 9139 | 34 | 0.9887 | 0.9040 | 0.8157 | 0.9040 | 0.8151 | 0.9869 | 0.1188 | 0.9999 |
| attack_type | class_weight | internal_test | 3032644 | 229 | 0.9948 | 0.9477 | 0.9171 | 0.9477 | 0.9290 | 0.9936 | 0.0235 | 0.9995 |
| attack_type | class_weight | official_test | 3032644 | 229 | 0.9963 | 0.9412 | 0.9329 | 0.9412 | 0.9346 | 0.9957 | 0.0341 | 0.9997 |

![binary: per-class metrics by training strategy](10_balance/per_class_by_strategy_binary.png)
*binary: per-class metrics by training strategy*

![attack_type: per-class metrics by training strategy](10_balance/per_class_by_strategy_attack_type.png)
*attack_type: per-class metrics by training strategy*


## 11. Lightweight and edge deployment
*Professor comment / purpose: light weight; edge deployable (measured on this PC; real device in task 4)*

| task | model | size_KB | trees | leaves | max_tree_depth | comparisons_per_row_upper_bound | latency_median_ms | latency_p95_ms | throughput_rows_per_s | model_RAM_MB | process_peak_RAM_MB | official_accuracy | official_macro_f1 | official_mcc | fit_seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost (main) | 905.1836 | 282 | 11026 | 6 | 1692 | 0.1492 | 0.1670 | 259014.6063 | 9.4800 | 147.9000 | 0.9990 | 0.9896 | 0.9792 | 53.2900 |
| category | xgboost (main) | 3590.7334 | 1254 | 42560 | 6 | 7524 | 0.2947 | 0.4991 | 58092.1879 | 15.3600 | 153.9000 | 0.9979 | 0.9281 | 0.9958 | 177.9900 |
| attack_type | xgboost (main) | 9847.0273 | 4351 | 108403 | 6 | 26106 | 0.8371 | 1.0193 | 19902.3831 | 26.1700 | 166.9000 | 0.9963 | 0.9346 | 0.9957 | 561.1900 |

| task | threads | batch_size | ms_per_call | ms_per_row | rows_per_s |
|---|---|---|---|---|---|
| binary | 1 | 1 | 0.2088 | 0.2088 | 4788.9051 |
| binary | 1 | 64 | 0.4660 | 0.0073 | 137351.8281 |
| binary | 1 | 1024 | 3.9956 | 0.0039 | 256283.9356 |
| binary | 4 | 1 | 0.1623 | 0.1623 | 6162.7838 |
| binary | 4 | 64 | 0.4144 | 0.0065 | 154425.3727 |
| binary | 4 | 1024 | 1.1574 | 0.0011 | 884741.6624 |
| category | 1 | 1 | 0.3467 | 0.3467 | 2884.6958 |
| category | 1 | 64 | 1.6189 | 0.0253 | 39533.9361 |
| category | 1 | 1024 | 16.7704 | 0.0164 | 61059.8287 |
| category | 4 | 1 | 0.2720 | 0.2720 | 3676.1778 |
| category | 4 | 64 | 1.4686 | 0.0229 | 43578.6121 |
| category | 4 | 1024 | 5.3664 | 0.0052 | 190817.6836 |
| attack_type | 1 | 1 | 0.8507 | 0.8507 | 1175.4450 |
| attack_type | 1 | 64 | 5.1843 | 0.0810 | 12344.9035 |
| attack_type | 1 | 1024 | 50.3163 | 0.0491 | 20351.2473 |
| attack_type | 4 | 1 | 0.8932 | 0.8932 | 1119.6081 |
| attack_type | 4 | 64 | 4.7357 | 0.0740 | 13514.3648 |
| attack_type | 4 | 1024 | 18.2711 | 0.0178 | 56044.7920 |

![Model size vs official-test macro-F1](11_edge/size_vs_accuracy.png)
*Model size vs official-test macro-F1*


## 13. Papers on this dataset and exact-class comparison
*Professor comment / purpose: which papers predict attack types on this dataset; compare only the exact same class*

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
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Benign | Normal | 0.9800 | 0.9800 | 0.9800 |  |  | Table 4, values printed as whole percentages; evaluated on their validation data (39,144 samples) after balancing; own sample of the dataset, not the official test files | main model (balanced class weights) | 37607 | 0.9829 | 0.9627 | 0.9727 | 0.9987 | 0.2870 | -1.7254 | -0.7296 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DDoS | DDoS | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 (row printed as 'DDoS UDP' in the PDF text; the Table 3 family is DDoS) | main model (balanced class weights) | 1066764 | 0.9996 | 0.9996 | 0.9996 | 0.9995 | -0.0397 | -0.0361 | -0.0379 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DoS | DoS | 0.9700 | 0.9800 | 0.9800 |  |  | Table 4 (row printed as 'DoS UDP' in the PDF text; the Table 3 family is DoS) | main model (balanced class weights) | 416676 | 0.9991 | 0.9990 | 0.9990 | 0.9995 | 2.9100 | 1.8970 | 1.9035 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Spoofing | MITM | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4; their MITM family contains only ARP Spoofing (Table 3), i.e. our Spoofing family | main model (balanced class weights) | 1744 | 0.4817 | 0.8526 | 0.6156 | 0.9988 | -51.8303 | -14.7362 | -38.4392 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | MQTT | MQTT | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 63715 | 0.9997 | 0.9966 | 0.9982 | 0.9999 | -0.0299 | -0.3390 | -0.1847 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Recon | Recon. | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 27676 | 0.9902 | 0.9773 | 0.9837 | 0.9994 | -0.9811 | -2.2727 | -1.6312 |  |

