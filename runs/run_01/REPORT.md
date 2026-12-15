# IoMT intrusion detection - results of run_01

Dataset: CICIoMT2024 (WiFi and MQTT). Main model: XGBoost. All numbers below are produced by the stage scripts; file paths are relative to this run folder.


## 1. Data and class imbalance
*Professor comment: what is the data; stratification and balancing depend on it*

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
*Professor comment: the result itself is too good to be true*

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


## 3. Data split and stratification
*Professor comment: data split and its effects; 70/15/15 or 70/20/10; stratification*

![70/15/15 split of the experiment pool](03_split/split_70_15_15.png)
*70/15/15 split of the experiment pool*


## 4. Feature reduction (only strongly correlated features)
*Professor comment: reduce features only when strongly correlated*

| dropped_feature | kept_partner | pearson_r |
|---|---|---|
| Rate | Srate | 1.0000 |
| IPv | LLC | 1.0000 |
| ARP | LLC | -1.0000 |
| Std | Radius | 1.0000 |
| Weight | Number | 0.9999 |
| IAT | Number | 0.9984 |
| Magnitue | AVG | 0.9827 |
| Tot size | AVG | 0.9731 |
| Covariance | Radius | 0.9720 |

![Feature correlation on training rows](04_features/correlation_heatmap.png)
*Feature correlation on training rows*


## 5. Hyperparameter tuning with cross-validation
*Professor comment: hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier*

| task | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_rounds_median | config |
|---|---|---|---|---|---|---|---|
| binary | 3.0000 | 0.1000 | 1.0000 | 0.9701 | 0.0030 | 294.0000 | 0.0000 |
| category | 6.0000 | 0.3000 | 1.0000 | 0.9684 | 0.0021 | 70.0000 | 6.0000 |
| attack_type | 6.0000 | 0.1000 | 1.0000 | 0.9681 | 0.0011 | 194.0000 | 4.0000 |

| fold | train_r2_probability | cv_r2_probability | train_r2_hard | cv_r2_hard | cv_macro_f1 |
|---|---|---|---|---|---|
| 1 | 0.9450 | 0.8908 | 0.9245 | 0.8635 | 0.9650 |
| 2 | 0.9406 | 0.9122 | 0.9212 | 0.8834 | 0.9704 |
| 3 | 0.9514 | 0.9170 | 0.9348 | 0.8873 | 0.9714 |
| 4 | 0.9443 | 0.9122 | 0.9275 | 0.8900 | 0.9718 |
| 5 | 0.9268 | 0.9155 | 0.9065 | 0.8913 | 0.9722 |

![CV macro-F1 for each hyperparameter combination](05_tune_cv/cv_hyperparameters.png)
*CV macro-F1 for each hyperparameter combination*

![Binary R-squared on training and CV folds](05_tune_cv/binary_r2_per_fold.png)
*Binary R-squared on training and CV folds*


## 6. Loss function and loss vs boosting rounds
*Professor comment: loss function; graphs of classification loss vs rounds*

| model_id | task | split | seed | feature_set | loss_function | rounds_kept | trees | model_bytes | fit_seconds | train_rows | validation_rows | final_train_loss | final_validation_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary__70_15_15__seed42__all | binary | 70_15_15 | 42 | all | logloss | 400 | 400 | 453040 | 3.5500 | 217592 | 46628 | 0.0118 | 0.0129 |
| binary__70_15_15__seed42__correlation_reduced | binary | 70_15_15 | 42 | correlation_reduced | logloss | 400 | 400 | 461159 | 3.8700 | 217592 | 46628 | 0.0240 | 0.0251 |
| binary__70_20_10__seed42__all | binary | 70_20_10 | 42 | all | logloss | 400 | 400 | 452761 | 4.0700 | 217593 | 31085 | 0.0116 | 0.0132 |
| binary__two_way__seed42__all | binary | two_way | 42 | all | logloss | 294 | 294 | 333785 | 3.2100 | 264220 | 0 | 0.0130 |  |
| category__70_15_15__seed42__all | category | 70_15_15 | 42 | all | mlogloss | 104 | 624 | 1639486 | 8.9900 | 217592 | 46628 | 0.0109 | 0.0242 |
| category__70_15_15__seed42__correlation_reduced | category | 70_15_15 | 42 | correlation_reduced | mlogloss | 266 | 1596 | 5382893 | 17.3800 | 217592 | 46628 | 0.1780 | 0.2308 |
| category__70_20_10__seed42__all | category | 70_20_10 | 42 | all | mlogloss | 115 | 690 | 1824601 | 9.6200 | 217593 | 31085 | 0.0101 | 0.0249 |
| category__two_way__seed42__all | category | two_way | 42 | all | mlogloss | 70 | 420 | 1136241 | 6.5100 | 264220 | 0 | 0.0160 |  |
| attack_type__70_15_15__seed42__all | attack_type | 70_15_15 | 42 | all | mlogloss | 336 | 6384 | 11238864 | 68.1800 | 217592 | 46628 | 0.0236 | 0.0452 |
| attack_type__70_15_15__seed42__correlation_reduced | attack_type | 70_15_15 | 42 | correlation_reduced | mlogloss | 399 | 7581 | 19964910 | 108.6000 | 217592 | 46628 | 0.2106 | 0.2733 |
| attack_type__70_20_10__seed42__all | attack_type | 70_20_10 | 42 | all | mlogloss | 317 | 6023 | 10649105 | 97.2900 | 217593 | 31085 | 0.0245 | 0.0482 |
| attack_type__two_way__seed42__all | attack_type | two_way | 42 | all | mlogloss | 194 | 3686 | 7112386 | 63.7000 | 264220 | 0 | 0.0329 |  |

![binary: training and validation loss per round](06_train/models/binary__70_15_15__seed42__all/loss_curve.png)
*binary: training and validation loss per round*

![category: training and validation loss per round](06_train/models/category__70_15_15__seed42__all/loss_curve.png)
*category: training and validation loss per round*

![attack_type: training and validation loss per round](06_train/models/attack_type__70_15_15__seed42__all/loss_curve.png)
*attack_type: training and validation loss per round*


## 7. Results, confusion matrices, split and feature effects
*Professor comment: confusion matrix; change the data split and compare*

| task | split | feature_set | partition | accuracy | macro_f1 | benign_false_alarm_rate | model_bytes |
|---|---|---|---|---|---|---|---|
| binary | 70_15_15 | all | internal_test | 0.9943 | 0.9759 | 0.0567 | 453040 |
| binary | 70_15_15 | all | official_test | 0.9975 | 0.9710 | 0.1000 | 453040 |
| binary | 70_15_15 | all | official_unseen | 0.9975 | 0.9710 | 0.1000 | 453040 |
| binary | 70_15_15 | correlation_reduced | internal_test | 0.9886 | 0.9513 | 0.1160 | 461159 |
| binary | 70_15_15 | correlation_reduced | official_test | 0.9953 | 0.9425 | 0.1975 | 461159 |
| binary | 70_15_15 | correlation_reduced | official_unseen | 0.9952 | 0.9425 | 0.1975 | 461159 |
| binary | 70_20_10 | all | internal_test | 0.9941 | 0.9752 | 0.0573 | 452761 |
| binary | 70_20_10 | all | official_test | 0.9975 | 0.9715 | 0.0975 | 452761 |
| binary | 70_20_10 | all | official_unseen | 0.9975 | 0.9715 | 0.0975 | 452761 |
| binary | two_way | all | internal_test | 0.9941 | 0.9753 | 0.0593 | 333785 |
| binary | two_way | all | official_test | 0.9974 | 0.9707 | 0.1007 | 333785 |
| binary | two_way | all | official_unseen | 0.9974 | 0.9706 | 0.1007 | 333785 |
| category | 70_15_15 | all | internal_test | 0.9895 | 0.9774 | 0.0417 | 1639486 |
| category | 70_15_15 | all | official_test | 0.9964 | 0.9015 | 0.0838 | 1639486 |
| category | 70_15_15 | all | official_unseen | 0.9964 | 0.9014 | 0.0838 | 1639486 |
| category | 70_15_15 | correlation_reduced | internal_test | 0.8892 | 0.8990 | 0.0763 | 5382893 |
| category | 70_15_15 | correlation_reduced | official_test | 0.7248 | 0.7536 | 0.1572 | 5382893 |
| category | 70_15_15 | correlation_reduced | official_unseen | 0.7241 | 0.7534 | 0.1572 | 5382893 |
| category | 70_20_10 | all | internal_test | 0.9898 | 0.9776 | 0.0400 | 1824601 |
| category | 70_20_10 | all | official_test | 0.9965 | 0.9079 | 0.0781 | 1824601 |
| category | 70_20_10 | all | official_unseen | 0.9965 | 0.9078 | 0.0781 | 1824601 |
| category | two_way | all | internal_test | 0.9897 | 0.9775 | 0.0420 | 1136241 |
| category | two_way | all | official_test | 0.9964 | 0.9078 | 0.0771 | 1136241 |
| category | two_way | all | official_unseen | 0.9964 | 0.9077 | 0.0771 | 1136241 |
| attack_type | 70_15_15 | all | internal_test | 0.9805 | 0.9660 | 0.0357 | 11238864 |
| attack_type | 70_15_15 | all | official_test | 0.9918 | 0.8805 | 0.0785 | 11238864 |
| attack_type | 70_15_15 | all | official_unseen | 0.9918 | 0.8805 | 0.0785 | 11238864 |
| attack_type | 70_15_15 | correlation_reduced | internal_test | 0.8720 | 0.8587 | 0.0757 | 19964910 |
| attack_type | 70_15_15 | correlation_reduced | official_test | 0.7223 | 0.6822 | 0.1551 | 19964910 |
| attack_type | 70_15_15 | correlation_reduced | official_unseen | 0.7242 | 0.6838 | 0.1551 | 19964910 |
| attack_type | 70_20_10 | all | internal_test | 0.9801 | 0.9636 | 0.0365 | 10649105 |
| attack_type | 70_20_10 | all | official_test | 0.9937 | 0.9034 | 0.0762 | 10649105 |
| attack_type | 70_20_10 | all | official_unseen | 0.9936 | 0.9034 | 0.0762 | 10649105 |
| attack_type | two_way | all | internal_test | 0.9799 | 0.9647 | 0.0387 | 7112386 |
| attack_type | two_way | all | official_test | 0.9936 | 0.9040 | 0.0781 | 7112386 |
| attack_type | two_way | all | official_unseen | 0.9935 | 0.9041 | 0.0781 | 7112386 |

![binary: confusion matrix on the official test](07_evaluate/binary__70_15_15__seed42__all/official_test_confusion.png)
*binary: confusion matrix on the official test*

Per-class table: `07_evaluate/binary__70_15_15__seed42__all/official_test_per_class.csv`

![category: confusion matrix on the official test](07_evaluate/category__70_15_15__seed42__all/official_test_confusion.png)
*category: confusion matrix on the official test*

Per-class table: `07_evaluate/category__70_15_15__seed42__all/official_test_per_class.csv`

![attack_type: confusion matrix on the official test](07_evaluate/attack_type__70_15_15__seed42__all/official_test_confusion.png)
*attack_type: confusion matrix on the official test*

Per-class table: `07_evaluate/attack_type__70_15_15__seed42__all/official_test_per_class.csv`


## 8. Too good to be true? Sanity checks
*Professor comment: the result itself is too good to be true*

| task | macro_f1_real_labels | macro_f1_shuffled_labels | accuracy_shuffled_labels | chance_macro_f1_approx |
|---|---|---|---|---|
| binary | 0.9759 | 0.4834 | 0.9357 | 0.5000 |
| attack_type | 0.9660 | 0.0321 | 0.0587 | 0.0526 |

| task | partition | macro_f1_all_features | macro_f1_without_suspects | change_pp | accuracy_all | accuracy_without | benign_false_alarm_all | benign_false_alarm_without |
|---|---|---|---|---|---|---|---|---|
| binary | internal | 0.9759 | 0.9523 | -2.3554 | 0.9943 | 0.9888 | 0.0567 | 0.1140 |
| binary | official | 0.9710 | 0.9449 | -2.6095 | 0.9975 | 0.9954 | 0.1000 | 0.1897 |
| attack_type | internal | 0.9660 | 0.8577 | -10.8273 | 0.9805 | 0.8740 | 0.0357 | 0.0707 |
| attack_type | official | 0.8805 | 0.6768 | -20.3737 | 0.9918 | 0.7149 | 0.0785 | 0.1493 |

| train_fraction | train_rows | rounds | internal_macro_f1 | official_macro_f1 | official_accuracy |
|---|---|---|---|---|---|
| 0.0100 | 2175 | 97 | 0.8977 | 0.7807 | 0.9852 |
| 0.0500 | 10879 | 104 | 0.9442 | 0.8393 | 0.9892 |
| 0.1000 | 21759 | 123 | 0.9453 | 0.8355 | 0.9898 |
| 0.2500 | 54398 | 175 | 0.9579 | 0.8437 | 0.9680 |
| 0.5000 | 108796 | 227 | 0.9614 | 0.8730 | 0.9916 |
| 1.0000 | 217592 | 336 | 0.9660 | 0.8805 | 0.9918 |

| task | internal_test | official_test | official_unseen | gap_internal_minus_official_pp |
|---|---|---|---|---|
| attack_type | 0.9660 | 0.8805 | 0.8805 | 8.5470 |
| binary | 0.9759 | 0.9710 | 0.9710 | 0.4898 |
| category | 0.9774 | 0.9015 | 0.9014 | 7.5860 |

![Learning curve and single-feature screen](08_sanity/sanity_overview.png)
*Learning curve and single-feature screen*


## 9. Class balancing and per-class metrics
*Professor comment: effects of balancing on per-class precision, recall, accuracy*

| task | strategy | partition | training_rows | rounds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | benign_false_alarm_rate | attack_detection_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | natural | internal_test | 217592 | 291 | 0.9875 | 0.9886 | 0.9209 | 0.9886 | 0.9518 | 0.0100 | 0.9873 |
| binary | natural | official_test | 217592 | 291 | 0.9984 | 0.9797 | 0.9839 | 0.9797 | 0.9818 | 0.0399 | 0.9993 |
| binary | capped | internal_test | 217592 | 400 | 0.9943 | 0.9705 | 0.9813 | 0.9705 | 0.9759 | 0.0567 | 0.9978 |
| binary | capped | official_test | 217592 | 400 | 0.9975 | 0.9499 | 0.9942 | 0.9499 | 0.9710 | 0.1000 | 0.9998 |
| binary | undersample_equal | internal_test | 28000 | 345 | 0.9853 | 0.9898 | 0.9083 | 0.9898 | 0.9447 | 0.0050 | 0.9847 |
| binary | undersample_equal | official_test | 28000 | 345 | 0.9987 | 0.9903 | 0.9823 | 0.9903 | 0.9863 | 0.0185 | 0.9992 |
| binary | class_weight | internal_test | 217592 | 400 | 0.9883 | 0.9902 | 0.9250 | 0.9902 | 0.9549 | 0.0077 | 0.9880 |
| binary | class_weight | official_test | 217592 | 400 | 0.9988 | 0.9892 | 0.9851 | 0.9892 | 0.9872 | 0.0208 | 0.9993 |
| attack_type | natural | internal_test | 217592 | 120 | 0.9632 | 0.9186 | 0.9579 | 0.9186 | 0.9320 | 0.0053 | 0.9839 |
| attack_type | natural | official_test | 217592 | 120 | 0.9932 | 0.8652 | 0.9217 | 0.8652 | 0.8704 | 0.0038 | 0.9991 |
| attack_type | capped | internal_test | 217592 | 336 | 0.9805 | 0.9636 | 0.9688 | 0.9636 | 0.9660 | 0.0357 | 0.9972 |
| attack_type | capped | official_test | 217592 | 336 | 0.9918 | 0.8989 | 0.9035 | 0.8989 | 0.8805 | 0.0785 | 0.9997 |
| attack_type | undersample_equal | internal_test | 9177 | 99 | 0.9680 | 0.9652 | 0.9141 | 0.9652 | 0.9292 | 0.0740 | 0.9968 |
| attack_type | undersample_equal | official_test | 9177 | 99 | 0.9873 | 0.9032 | 0.8165 | 0.9032 | 0.8141 | 0.1115 | 0.9998 |
| attack_type | class_weight | internal_test | 217592 | 387 | 0.9804 | 0.9700 | 0.9576 | 0.9700 | 0.9631 | 0.0420 | 0.9977 |
| attack_type | class_weight | official_test | 217592 | 387 | 0.9950 | 0.9440 | 0.9058 | 0.9440 | 0.9178 | 0.0793 | 0.9998 |

![binary: per-class metrics by training strategy](09_balance/per_class_by_strategy_binary.png)
*binary: per-class metrics by training strategy*

![attack_type: per-class metrics by training strategy](09_balance/per_class_by_strategy_attack_type.png)
*attack_type: per-class metrics by training strategy*


## 10. Lightweight and edge deployment
*Professor comment: light weight; edge deployable*

| task | model | size_KB | trees | latency_median_ms | latency_p95_ms | throughput_rows_per_s | official_accuracy | official_macro_f1 | fit_seconds |
|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost (main) | 442.4219 | 400.0000 | 0.2228 | 0.4044 | 194354.6061 | 0.9975 | 0.9710 |  |
| binary | decision_tree | 118.8467 |  | 0.3693 | 0.5575 | 1014062.1906 | 0.9980 | 0.9769 | 2.5349 |
| binary | random_forest_small | 5411.0957 |  | 4.2581 | 6.1756 | 162440.4134 | 0.9974 | 0.9701 | 2.7314 |
| binary | logistic_regression | 2.9658 |  | 0.6623 | 1.2664 | 740663.0526 | 0.9925 | 0.9031 | 2.0997 |
| binary | mlp_small | 69.8877 |  | 0.6422 | 0.9842 | 778000.2203 | 0.9943 | 0.9293 | 39.6083 |
| category | xgboost (main) | 1601.0605 | 624.0000 | 0.6549 | 0.9311 | 36501.4891 | 0.9964 | 0.9015 |  |
| attack_type | xgboost (main) | 10975.4531 | 6384.0000 | 2.7765 | 4.4073 | 6560.0862 | 0.9918 | 0.8805 |  |
| attack_type | decision_tree | 557.7764 |  | 0.8579 | 1.1057 | 641061.7585 | 0.9925 | 0.9013 | 6.6695 |
| attack_type | random_forest_small | 43661.5410 |  | 7.5071 | 11.9269 | 67644.2047 | 0.9901 | 0.8497 | 4.3981 |
| attack_type | logistic_regression | 6.2861 |  | 0.8746 | 1.2115 | 642048.5361 | 0.6986 | 0.5383 | 63.5678 |
| attack_type | mlp_small | 77.2549 |  | 1.0217 | 1.5487 | 449135.6113 | 0.5692 | 0.5738 | 75.0065 |

![Model size vs official-test macro-F1](10_edge/size_vs_accuracy.png)
*Model size vs official-test macro-F1*


## 11. Reproducing the dataset paper
*Professor comment: regenerate the results of the authors*

| task | model | train_rows | fit_seconds | accuracy | macro_precision | macro_recall | macro_f1 | weighted_precision | weighted_recall | weighted_f1 |
|---|---|---|---|---|---|---|---|---|---|---|
| binary | logistic_regression | 300000.0000 | 4.0192 | 0.9954 | 0.9493 | 0.9502 | 0.9498 | 0.9954 | 0.9954 | 0.9954 |
| binary | adaboost | 300000.0000 | 41.7374 | 0.9979 | 0.9809 | 0.9724 | 0.9766 | 0.9979 | 0.9979 | 0.9979 |
| binary | random_forest | 300000.0000 | 7.5897 | 0.9979 | 0.9815 | 0.9729 | 0.9772 | 0.9979 | 0.9979 | 0.9979 |
| binary | dnn | 300000.0000 | 80.3050 | 0.9961 | 0.9642 | 0.9492 | 0.9565 | 0.9961 | 0.9961 | 0.9961 |
| category | logistic_regression | 300000.0000 | 41.9900 | 0.7676 | 0.7686 | 0.7221 | 0.7053 | 0.7774 | 0.7676 | 0.7082 |
| category | adaboost | 300000.0000 | 42.8469 | 0.9886 | 0.8682 | 0.7797 | 0.8095 | 0.9883 | 0.9886 | 0.9872 |
| category | random_forest | 300000.0000 | 9.0926 | 0.9974 | 0.9453 | 0.9424 | 0.9438 | 0.9974 | 0.9974 | 0.9974 |
| category | dnn | 300000.0000 | 163.9679 | 0.7578 | 0.7434 | 0.7737 | 0.7530 | 0.7524 | 0.7578 | 0.7547 |
| attack_type | logistic_regression | 300000.0000 | 86.6585 | 0.7131 | 0.6717 | 0.5527 | 0.5236 | 0.7031 | 0.7131 | 0.6429 |
| attack_type | adaboost | 300000.0000 | 46.5249 | 0.6820 | 0.4713 | 0.4196 | 0.3706 | 0.7768 | 0.6820 | 0.5959 |
| attack_type | random_forest | 300000.0000 | 9.1548 | 0.9918 | 0.9292 | 0.8421 | 0.8528 | 0.9937 | 0.9918 | 0.9906 |
| attack_type | dnn | 300000.0000 | 98.7164 | 0.7059 | 0.7129 | 0.5649 | 0.5360 | 0.7218 | 0.7059 | 0.6738 |
| binary | xgboost (this thesis) |  |  | 0.9975 | 0.9942 | 0.9499 | 0.9710 |  |  | 0.9974 |
| category | xgboost (this thesis) |  |  | 0.9964 | 0.8826 | 0.9618 | 0.9015 |  |  | 0.9968 |
| attack_type | xgboost (this thesis) |  |  | 0.9918 | 0.9035 | 0.8989 | 0.8805 |  |  | 0.9917 |

_(not available: run the stage that writes `11_paper_reproduction/reproduced_vs_reported.csv`)_


## 12. Exact-class comparison with other papers
*Professor comment: compare per class only for the exact same attack class*

_(not available: run the stage that writes `12_literature/exact_class_comparison.csv`)_

