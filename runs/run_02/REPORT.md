# IoMT intrusion detection - results of run_02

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

| feature | kept_partner | pearson_r | binary_macro_f1_change_pp | attack_type_macro_f1_change_pp | decision |
|---|---|---|---|---|---|
| Rate | Srate | 1.0000 | 0.0390 | -0.1737 | removed |
| IPv | LLC | 1.0000 | 0.0165 | 0.0011 | removed |
| ARP | LLC | -1.0000 | 0.0089 | 0.0019 | removed |
| Std | Radius | 1.0000 | -0.0357 | 0.0232 | removed |
| Weight | Number | 0.9999 | -0.0312 | -0.0503 | removed |
| IAT | Number | 0.9984 | -2.1504 | -11.3413 | KEPT (removal loses information) |
| Magnitue | AVG | 0.9827 | -0.0033 | -0.0724 | removed |
| Tot size | AVG | 0.9731 | -0.0741 | -0.0747 | removed |
| Covariance | Radius | 0.9720 | -0.0154 | 0.0626 | removed |

![Feature correlation on training rows](04_features/correlation_heatmap.png)
*Feature correlation on training rows*


## 5. Hyperparameter tuning with cross-validation
*Professor comment: hyperparameters and tuning; is cross-validation happening; R-squared CV for the binary classifier*

| task | max_depth | learning_rate | min_child_weight | cv_macro_f1_mean | cv_macro_f1_std | cv_rounds_median | config |
|---|---|---|---|---|---|---|---|
| binary | 6.0000 | 0.1000 | 1.0000 | 0.9376 | 0.0075 | 87.0000 | 4.0000 |
| category | 6.0000 | 0.1000 | 5.0000 | 0.9671 | 0.0019 | 182.0000 | 5.0000 |
| attack_type | 6.0000 | 0.1000 | 1.0000 | 0.9673 | 0.0010 | 151.0000 | 4.0000 |

| fold | train_r2_probability | cv_r2_probability | train_r2_hard | cv_r2_hard | cv_macro_f1 |
|---|---|---|---|---|---|
| 1 | 0.8256 | 0.7938 | 0.7489 | 0.7217 | 0.9370 |
| 2 | 0.8681 | 0.8379 | 0.8115 | 0.7561 | 0.9439 |
| 3 | 0.8081 | 0.7724 | 0.7176 | 0.6647 | 0.9260 |
| 4 | 0.8698 | 0.8388 | 0.8148 | 0.7601 | 0.9446 |
| 5 | 0.8360 | 0.8043 | 0.7577 | 0.7177 | 0.9364 |

![CV macro-F1 for each hyperparameter combination](05_tune_cv/cv_hyperparameters.png)
*CV macro-F1 for each hyperparameter combination*

![Binary R-squared on training and CV folds](05_tune_cv/binary_r2_per_fold.png)
*Binary R-squared on training and CV folds*


## 6. Loss function and loss vs boosting rounds
*Professor comment: loss function; graphs of classification loss vs rounds*

| model_id | task | split | seed | feature_set | loss_function | rounds_kept | trees | model_bytes | fit_seconds | train_rows | validation_rows | final_train_loss | final_validation_loss |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| binary__70_15_15__seed42__all | binary | 70_15_15 | 42 | all | logloss | 208 | 208 | 608431 | 2.4700 | 217592 | 46628 | 0.0125 | 0.0257 |
| binary__70_20_10__seed42__all | binary | 70_20_10 | 42 | all | logloss | 191 | 191 | 537262 | 2.2300 | 217593 | 31085 | 0.0135 | 0.0231 |
| binary__two_way__seed42__all | binary | two_way | 42 | all | logloss | 87 | 87 | 236062 | 1.0300 | 264220 | 0 | 0.0241 |  |
| binary__70_15_15__seed42__correlation_reduced | binary | 70_15_15 | 42 | correlation_reduced | logloss | 150 | 150 | 420610 | 2.1300 | 217592 | 46628 | 0.0169 | 0.0259 |
| category__70_15_15__seed42__all | category | 70_15_15 | 42 | all | mlogloss | 329 | 1974 | 4402948 | 21.0300 | 217592 | 46628 | 0.0213 | 0.0455 |
| category__70_20_10__seed42__all | category | 70_20_10 | 42 | all | mlogloss | 371 | 2226 | 4901956 | 24.5200 | 217593 | 31085 | 0.0192 | 0.0464 |
| category__two_way__seed42__all | category | two_way | 42 | all | mlogloss | 182 | 1092 | 2585104 | 10.6600 | 264220 | 0 | 0.0352 |  |
| category__70_15_15__seed42__correlation_reduced | category | 70_15_15 | 42 | correlation_reduced | mlogloss | 329 | 1974 | 4402664 | 17.3900 | 217592 | 46628 | 0.0221 | 0.0456 |
| attack_type__70_15_15__seed42__all | attack_type | 70_15_15 | 42 | all | mlogloss | 130 | 2470 | 4877797 | 29.9100 | 217592 | 46628 | 0.0468 | 0.0751 |
| attack_type__70_20_10__seed42__all | attack_type | 70_20_10 | 42 | all | mlogloss | 174 | 3306 | 6240028 | 34.3300 | 217593 | 31085 | 0.0393 | 0.0742 |
| attack_type__two_way__seed42__all | attack_type | two_way | 42 | all | mlogloss | 151 | 2869 | 5724843 | 29.6600 | 264220 | 0 | 0.0445 |  |
| attack_type__70_15_15__seed42__correlation_reduced | attack_type | 70_15_15 | 42 | correlation_reduced | mlogloss | 130 | 2470 | 4830948 | 27.7800 | 217592 | 46628 | 0.0477 | 0.0752 |
| binary__70_15_15__seed7__all | binary | 70_15_15 | 7 | all | logloss | 159 | 159 | 433247 | 2.6300 | 217592 | 46628 | 0.0155 | 0.0268 |
| binary__70_20_10__seed7__all | binary | 70_20_10 | 7 | all | logloss | 163 | 163 | 453774 | 2.3900 | 217593 | 31085 | 0.0150 | 0.0234 |
| binary__two_way__seed7__all | binary | two_way | 7 | all | logloss | 87 | 87 | 236674 | 1.3700 | 264220 | 0 | 0.0239 |  |
| category__70_15_15__seed7__all | category | 70_15_15 | 7 | all | mlogloss | 336 | 2016 | 4508359 | 23.9400 | 217592 | 46628 | 0.0200 | 0.0500 |
| category__70_20_10__seed7__all | category | 70_20_10 | 7 | all | mlogloss | 397 | 2382 | 5221861 | 27.1900 | 217593 | 31085 | 0.0174 | 0.0476 |
| category__two_way__seed7__all | category | two_way | 7 | all | mlogloss | 182 | 1092 | 2591964 | 14.1900 | 264220 | 0 | 0.0350 |  |
| attack_type__70_15_15__seed7__all | attack_type | 70_15_15 | 7 | all | mlogloss | 120 | 2280 | 4557267 | 25.2300 | 217592 | 46628 | 0.0480 | 0.0844 |
| attack_type__70_20_10__seed7__all | attack_type | 70_20_10 | 7 | all | mlogloss | 227 | 4313 | 7948874 | 44.1200 | 217593 | 31085 | 0.0338 | 0.0629 |
| attack_type__two_way__seed7__all | attack_type | two_way | 7 | all | mlogloss | 151 | 2869 | 5780288 | 29.9400 | 264220 | 0 | 0.0439 |  |
| binary__70_15_15__seed2024__all | binary | 70_15_15 | 2024 | all | logloss | 186 | 186 | 533119 | 2.6300 | 217592 | 46628 | 0.0141 | 0.0222 |
| binary__70_20_10__seed2024__all | binary | 70_20_10 | 2024 | all | logloss | 140 | 140 | 387824 | 1.8200 | 217593 | 31085 | 0.0172 | 0.0245 |
| binary__two_way__seed2024__all | binary | two_way | 2024 | all | logloss | 87 | 87 | 236470 | 1.0400 | 264220 | 0 | 0.0240 |  |
| category__70_15_15__seed2024__all | category | 70_15_15 | 2024 | all | mlogloss | 300 | 1800 | 4045655 | 19.7000 | 217592 | 46628 | 0.0231 | 0.0472 |
| category__70_20_10__seed2024__all | category | 70_20_10 | 2024 | all | mlogloss | 384 | 2304 | 5068305 | 22.0900 | 217593 | 31085 | 0.0183 | 0.0449 |
| category__two_way__seed2024__all | category | two_way | 2024 | all | mlogloss | 182 | 1092 | 2579870 | 10.7500 | 264220 | 0 | 0.0354 |  |
| attack_type__70_15_15__seed2024__all | attack_type | 70_15_15 | 2024 | all | mlogloss | 124 | 2356 | 4709084 | 22.7800 | 217592 | 46628 | 0.0484 | 0.0728 |
| attack_type__70_20_10__seed2024__all | attack_type | 70_20_10 | 2024 | all | mlogloss | 180 | 3420 | 6556306 | 56.8200 | 217593 | 31085 | 0.0385 | 0.0668 |
| attack_type__two_way__seed2024__all | attack_type | two_way | 2024 | all | mlogloss | 151 | 2869 | 5753269 | 32.7500 | 264220 | 0 | 0.0444 |  |

![binary: training and validation loss per round](06_train/models/binary__70_15_15__seed42__all/loss_curve.png)
*binary: training and validation loss per round*

![category: training and validation loss per round](06_train/models/category__70_15_15__seed42__all/loss_curve.png)
*category: training and validation loss per round*

![attack_type: training and validation loss per round](06_train/models/attack_type__70_15_15__seed42__all/loss_curve.png)
*attack_type: training and validation loss per round*


## 7. Results, confusion matrices, split and feature effects
*Professor comment: confusion matrix; change the data split and compare*

**Effect of the split (mean and std over the random split seeds):**

| task | partition | split | macro_f1_mean | macro_f1_std | accuracy_mean | accuracy_std | benign_false_alarm_rate_mean | benign_false_alarm_rate_std | seeds |
|---|---|---|---|---|---|---|---|---|---|
| attack_type | internal_test | 70_15_15 | 0.9531 | 0.0016 | 0.9773 | 0.0001 | 0.0496 | 0.0034 | 3 |
| attack_type | internal_test | 70_20_10 | 0.9585 | 0.0010 | 0.9791 | 0.0003 | 0.0438 | 0.0024 | 3 |
| attack_type | internal_test | two_way | 0.9550 | 0.0017 | 0.9780 | 0.0005 | 0.0468 | 0.0030 | 3 |
| attack_type | official_test | 70_15_15 | 0.8991 | 0.0013 | 0.9951 | 0.0001 | 0.0926 | 0.0003 | 3 |
| attack_type | official_test | 70_20_10 | 0.9103 | 0.0045 | 0.9955 | 0.0001 | 0.0825 | 0.0061 | 3 |
| attack_type | official_test | two_way | 0.9022 | 0.0024 | 0.9953 | 0.0001 | 0.0886 | 0.0019 | 3 |
| binary | internal_test | 70_15_15 | 0.9625 | 0.0026 | 0.9904 | 0.0007 | 0.0103 | 0.0020 | 3 |
| binary | internal_test | 70_20_10 | 0.9609 | 0.0033 | 0.9900 | 0.0009 | 0.0096 | 0.0030 | 3 |
| binary | internal_test | two_way | 0.9464 | 0.0020 | 0.9859 | 0.0006 | 0.0050 | 0.0006 | 3 |
| binary | official_test | 70_15_15 | 0.9846 | 0.0017 | 0.9986 | 0.0002 | 0.0364 | 0.0048 | 3 |
| binary | official_test | 70_20_10 | 0.9851 | 0.0008 | 0.9986 | 0.0001 | 0.0322 | 0.0055 | 3 |
| binary | official_test | two_way | 0.9834 | 0.0010 | 0.9985 | 0.0001 | 0.0283 | 0.0021 | 3 |
| category | internal_test | 70_15_15 | 0.9775 | 0.0006 | 0.9898 | 0.0003 | 0.0348 | 0.0034 | 3 |
| category | internal_test | 70_20_10 | 0.9778 | 0.0003 | 0.9900 | 0.0000 | 0.0344 | 0.0026 | 3 |
| category | internal_test | two_way | 0.9764 | 0.0006 | 0.9893 | 0.0003 | 0.0373 | 0.0045 | 3 |
| category | official_test | 70_15_15 | 0.9074 | 0.0010 | 0.9971 | 0.0003 | 0.0725 | 0.0041 | 3 |
| category | official_test | 70_20_10 | 0.9097 | 0.0067 | 0.9973 | 0.0002 | 0.0703 | 0.0114 | 3 |
| category | official_test | two_way | 0.9024 | 0.0018 | 0.9968 | 0.0003 | 0.0776 | 0.0042 | 3 |

**Effect of validated correlation-based feature reduction:**

| Unnamed: 0 | Unnamed: 1 | accuracy | accuracy.1 | macro_f1 | macro_f1.1 | model_bytes | model_bytes.1 |
|---|---|---|---|---|---|---|---|
| feature_set | nan | all | correlation_reduced | all | correlation_reduced | all | correlation_reduced |
| task | partition | nan | nan | nan | nan | nan | nan |
| attack_type | internal_test | 0.9773741099768379 | 0.9770738611992794 | 0.9529781637718964 | 0.9519221607236994 | 4877797.0 | 4830948.0 |
| attack_type | official_test | 0.9951027827097564 | 0.995296069464286 | 0.8990466109391033 | 0.8997214828815991 | 4877797.0 | 4830948.0 |
| attack_type | official_unseen | 0.995087617585117 | 0.9952825385203127 | 0.8990382908304584 | 0.8997317360811072 | 4877797.0 | 4830948.0 |
| binary | internal_test | 0.9911855537445312 | 0.9890623659603671 | 0.9651969523315073 | 0.9575518985120042 | 608431.0 | 420610.0 |
| binary | official_test | 0.9987721335016745 | 0.998635841559378 | 0.9864477020456688 | 0.9849853108574023 | 608431.0 | 420610.0 |
| binary | official_unseen | 0.9987617522642378 | 0.9986243080150614 | 0.9864449815093685 | 0.9849822879322785 | 608431.0 | 420610.0 |
| category | internal_test | 0.989984558634297 | 0.9900488976580596 | 0.9779708068006882 | 0.9780956233999206 | 4402948.0 | 4402664.0 |
| category | official_test | 0.9967240373142557 | 0.9968578512212377 | 0.9085907809387527 | 0.911471942845894 | 4402948.0 | 4402664.0 |
| category | official_unseen | 0.9967150824446833 | 0.9968500277075112 | 0.9085253192447253 | 0.9114046136041482 | 4402948.0 | 4402664.0 |

**All models, first seed:**

| task | split | feature_set | partition | accuracy | macro_f1 | benign_false_alarm_rate | model_bytes |
|---|---|---|---|---|---|---|---|
| binary | 70_15_15 | all | internal_test | 0.9912 | 0.9652 | 0.0127 | 608431 |
| binary | 70_15_15 | all | official_test | 0.9988 | 0.9864 | 0.0311 | 608431 |
| binary | 70_15_15 | all | official_unseen | 0.9988 | 0.9864 | 0.0311 | 608431 |
| binary | 70_20_10 | all | internal_test | 0.9909 | 0.9642 | 0.0120 | 537262 |
| binary | 70_20_10 | all | official_test | 0.9986 | 0.9842 | 0.0383 | 537262 |
| binary | 70_20_10 | all | official_unseen | 0.9986 | 0.9842 | 0.0383 | 537262 |
| binary | two_way | all | internal_test | 0.9864 | 0.9483 | 0.0043 | 236062 |
| binary | two_way | all | official_test | 0.9984 | 0.9822 | 0.0307 | 236062 |
| binary | two_way | all | official_unseen | 0.9984 | 0.9822 | 0.0307 | 236062 |
| binary | 70_15_15 | correlation_reduced | internal_test | 0.9891 | 0.9576 | 0.0093 | 420610 |
| binary | 70_15_15 | correlation_reduced | official_test | 0.9986 | 0.9850 | 0.0311 | 420610 |
| binary | 70_15_15 | correlation_reduced | official_unseen | 0.9986 | 0.9850 | 0.0311 | 420610 |
| category | 70_15_15 | all | internal_test | 0.9900 | 0.9780 | 0.0333 | 4402948 |
| category | 70_15_15 | all | official_test | 0.9967 | 0.9086 | 0.0689 | 4402948 |
| category | 70_15_15 | all | official_unseen | 0.9967 | 0.9085 | 0.0689 | 4402948 |
| category | 70_20_10 | all | internal_test | 0.9900 | 0.9781 | 0.0345 | 4901956 |
| category | 70_20_10 | all | official_test | 0.9971 | 0.9080 | 0.0766 | 4901956 |
| category | 70_20_10 | all | official_unseen | 0.9971 | 0.9079 | 0.0766 | 4901956 |
| category | two_way | all | internal_test | 0.9893 | 0.9767 | 0.0370 | 2585104 |
| category | two_way | all | official_test | 0.9965 | 0.9036 | 0.0743 | 2585104 |
| category | two_way | all | official_unseen | 0.9965 | 0.9036 | 0.0743 | 2585104 |
| category | 70_15_15 | correlation_reduced | internal_test | 0.9900 | 0.9781 | 0.0347 | 4402664 |
| category | 70_15_15 | correlation_reduced | official_test | 0.9969 | 0.9115 | 0.0634 | 4402664 |
| category | 70_15_15 | correlation_reduced | official_unseen | 0.9969 | 0.9114 | 0.0634 | 4402664 |
| attack_type | 70_15_15 | all | internal_test | 0.9774 | 0.9530 | 0.0500 | 4877797 |
| attack_type | 70_15_15 | all | official_test | 0.9951 | 0.8990 | 0.0926 | 4877797 |
| attack_type | 70_15_15 | all | official_unseen | 0.9951 | 0.8990 | 0.0926 | 4877797 |
| attack_type | 70_20_10 | all | internal_test | 0.9788 | 0.9578 | 0.0432 | 6240028 |
| attack_type | 70_20_10 | all | official_test | 0.9954 | 0.9075 | 0.0895 | 6240028 |
| attack_type | 70_20_10 | all | official_unseen | 0.9954 | 0.9075 | 0.0895 | 6240028 |
| attack_type | two_way | all | internal_test | 0.9777 | 0.9533 | 0.0470 | 5724843 |
| attack_type | two_way | all | official_test | 0.9953 | 0.9017 | 0.0900 | 5724843 |
| attack_type | two_way | all | official_unseen | 0.9953 | 0.9017 | 0.0900 | 5724843 |
| attack_type | 70_15_15 | correlation_reduced | internal_test | 0.9771 | 0.9519 | 0.0500 | 4830948 |
| attack_type | 70_15_15 | correlation_reduced | official_test | 0.9953 | 0.8997 | 0.0942 | 4830948 |
| attack_type | 70_15_15 | correlation_reduced | official_unseen | 0.9953 | 0.8997 | 0.0942 | 4830948 |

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
| binary | 0.9652 | 0.2094 | 0.2571 | 0.5000 |
| attack_type | 0.9530 | 0.0251 | 0.0240 | 0.0526 |

| task | partition | macro_f1_all_features | macro_f1_without_suspects | change_pp | accuracy_all | accuracy_without | benign_false_alarm_all | benign_false_alarm_without |
|---|---|---|---|---|---|---|---|---|
| binary | internal | 0.9652 | 0.9321 | -3.3062 | 0.9912 | 0.9818 | 0.0127 | 0.0190 |
| binary | official | 0.9864 | 0.9662 | -2.0212 | 0.9988 | 0.9970 | 0.0311 | 0.0800 |
| attack_type | internal | 0.9530 | 0.8420 | -11.0939 | 0.9774 | 0.8649 | 0.0500 | 0.0963 |
| attack_type | official | 0.8990 | 0.6614 | -23.7651 | 0.9951 | 0.7046 | 0.0926 | 0.1715 |

| train_fraction | train_rows | rounds | internal_macro_f1 | official_macro_f1 | official_accuracy |
|---|---|---|---|---|---|
| 0.0100 | 2175 | 72 | 0.9034 | 0.7814 | 0.9847 |
| 0.0500 | 10879 | 80 | 0.9391 | 0.8313 | 0.9890 |
| 0.1000 | 21759 | 81 | 0.9497 | 0.8368 | 0.9897 |
| 0.2500 | 54398 | 81 | 0.9519 | 0.8453 | 0.9899 |
| 0.5000 | 108796 | 99 | 0.9506 | 0.8781 | 0.9931 |
| 1.0000 | 217592 | 130 | 0.9530 | 0.8990 | 0.9951 |

| task | internal_test | official_test | official_unseen | gap_internal_minus_official_pp |
|---|---|---|---|---|
| attack_type | 0.9530 | 0.8990 | 0.8990 | 5.3932 |
| binary | 0.9652 | 0.9864 | 0.9864 | -2.1251 |
| category | 0.9780 | 0.9086 | 0.9085 | 6.9380 |

![Learning curve and single-feature screen](08_sanity/sanity_overview.png)
*Learning curve and single-feature screen*


## 9. Class balancing and per-class metrics
*Professor comment: effects of balancing on per-class precision, recall, accuracy*

| task | strategy | partition | training_rows | rounds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | benign_false_alarm_rate | attack_detection_rate |
|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | natural | internal_test | 217592 | 135 | 0.9873 | 0.9890 | 0.9198 | 0.9890 | 0.9513 | 0.0090 | 0.9870 |
| binary | natural | official_test | 217592 | 135 | 0.9985 | 0.9820 | 0.9842 | 0.9820 | 0.9831 | 0.0354 | 0.9993 |
| binary | capped | internal_test | 217592 | 318 | 0.9949 | 0.9740 | 0.9831 | 0.9740 | 0.9785 | 0.0500 | 0.9980 |
| binary | capped | official_test | 217592 | 318 | 0.9976 | 0.9522 | 0.9940 | 0.9522 | 0.9722 | 0.0953 | 0.9998 |
| binary | undersample_equal | internal_test | 28000 | 140 | 0.9857 | 0.9905 | 0.9098 | 0.9905 | 0.9459 | 0.0040 | 0.9850 |
| binary | undersample_equal | official_test | 28000 | 140 | 0.9986 | 0.9884 | 0.9814 | 0.9884 | 0.9849 | 0.0224 | 0.9991 |
| binary | oversample_equal | internal_test | 407184 | 691 | 0.9946 | 0.9845 | 0.9711 | 0.9845 | 0.9777 | 0.0270 | 0.9960 |
| binary | oversample_equal | official_test | 407184 | 691 | 0.9982 | 0.9670 | 0.9933 | 0.9670 | 0.9798 | 0.0657 | 0.9997 |
| binary | class_weight | internal_test | 217592 | 691 | 0.9947 | 0.9863 | 0.9710 | 0.9863 | 0.9785 | 0.0233 | 0.9960 |
| binary | class_weight | official_test | 217592 | 691 | 0.9984 | 0.9720 | 0.9934 | 0.9720 | 0.9824 | 0.0558 | 0.9997 |
| attack_type | natural | internal_test | 217592 | 120 | 0.9632 | 0.9186 | 0.9579 | 0.9186 | 0.9320 | 0.0053 | 0.9839 |
| attack_type | natural | official_test | 217592 | 120 | 0.9932 | 0.8652 | 0.9217 | 0.8652 | 0.8704 | 0.0038 | 0.9991 |
| attack_type | capped | internal_test | 217592 | 336 | 0.9805 | 0.9636 | 0.9688 | 0.9636 | 0.9660 | 0.0357 | 0.9972 |
| attack_type | capped | official_test | 217592 | 336 | 0.9918 | 0.8989 | 0.9035 | 0.8989 | 0.8805 | 0.0785 | 0.9997 |
| attack_type | undersample_equal | internal_test | 9177 | 99 | 0.9680 | 0.9652 | 0.9141 | 0.9652 | 0.9292 | 0.0740 | 0.9968 |
| attack_type | undersample_equal | official_test | 9177 | 99 | 0.9873 | 0.9032 | 0.8165 | 0.9032 | 0.8141 | 0.1115 | 0.9998 |
| attack_type | oversample_equal | internal_test | 266000 | 424 | 0.9799 | 0.9703 | 0.9572 | 0.9703 | 0.9631 | 0.0390 | 0.9975 |
| attack_type | oversample_equal | official_test | 266000 | 424 | 0.9953 | 0.9385 | 0.9043 | 0.9385 | 0.9145 | 0.0798 | 0.9998 |
| attack_type | class_weight | internal_test | 217592 | 387 | 0.9804 | 0.9700 | 0.9576 | 0.9700 | 0.9631 | 0.0420 | 0.9977 |
| attack_type | class_weight | official_test | 217592 | 387 | 0.9950 | 0.9440 | 0.9058 | 0.9440 | 0.9178 | 0.0793 | 0.9998 |

![binary: per-class metrics by training strategy](09_balance/per_class_by_strategy_binary.png)
*binary: per-class metrics by training strategy*

![attack_type: per-class metrics by training strategy](09_balance/per_class_by_strategy_attack_type.png)
*attack_type: per-class metrics by training strategy*


## 10. Lightweight and edge deployment
*Professor comment: light weight; edge deployable*

| task | model | size_KB | trees | latency_median_ms | latency_p95_ms | throughput_rows_per_s | model_RAM_MB | process_peak_RAM_MB | official_accuracy | official_macro_f1 | fit_seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|
| binary | xgboost (main) | 594.1709 | 208.0000 | 0.1413 | 0.1699 | 328842.7881 | 8.2200 | 146.3000 | 0.9988 | 0.9864 |  |
| binary | decision_tree | 106.3623 |  | 0.2474 | 0.2682 | 2032270.2284 | 11.9100 | 141.5000 | 0.9980 | 0.9775 | 2.0728 |
| binary | random_forest_small | 6690.7988 |  | 2.9319 | 3.5993 | 224502.0778 | 22.3300 | 152.0000 | 0.9981 | 0.9784 | 2.1542 |
| binary | logistic_regression | 2.9814 |  | 0.3830 | 0.4519 | 1572107.3762 | 10.7600 | 140.8000 | 0.9949 | 0.9484 | 1.7793 |
| binary | mlp_small | 70.1064 |  | 0.3761 | 0.4181 | 1305631.1720 | 11.2900 | 142.2000 | 0.9960 | 0.9551 | 26.1485 |
| category | xgboost (main) | 4299.7539 | 1974.0000 | 0.3037 | 0.3806 | 42590.5892 | 16.7300 | 156.4000 | 0.9967 | 0.9086 |  |
| attack_type | xgboost (main) | 4763.4736 | 2470.0000 | 0.4153 | 0.4943 | 35006.1115 | 17.4000 | 156.5000 | 0.9951 | 0.8990 |  |
| attack_type | decision_tree | 694.4795 |  | 0.2858 | 0.3248 | 1837628.3110 | 13.2800 | 142.5000 | 0.9917 | 0.8652 | 3.1184 |
| attack_type | random_forest_small | 44914.7754 |  | 2.6673 | 3.2290 | 140282.5241 | 60.3900 | 190.4000 | 0.9895 | 0.8159 | 2.5014 |
| attack_type | logistic_regression | 6.3018 |  | 0.3617 | 0.3957 | 1370587.2511 | 10.6700 | 141.3000 | 0.5994 | 0.5088 | 31.1898 |
| attack_type | mlp_small | 76.6924 |  | 0.4168 | 0.4688 | 1018809.1673 | 11.3700 | 142.4000 | 0.5280 | 0.5174 | 19.1309 |

![Model size vs official-test macro-F1](10_edge/size_vs_accuracy.png)
*Model size vs official-test macro-F1*


## 11. Reproducing published results
*Professor comment: regenerate the results of the authors*

| protocol | test_set | task | model | train_rows | fit_seconds | accuracy | balanced_accuracy | macro_precision | macro_recall | macro_f1 | weighted_precision | weighted_recall | weighted_f1 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dadkhah2024 | official_all | binary | logistic_regression | 300000.0000 | 2.3258 | 0.9954 | 0.9502 | 0.9493 | 0.9502 | 0.9498 | 0.9954 | 0.9954 | 0.9954 |
| dadkhah2024 | official_all | binary | adaboost | 300000.0000 | 21.5365 | 0.9979 | 0.9724 | 0.9809 | 0.9724 | 0.9766 | 0.9979 | 0.9979 | 0.9979 |
| dadkhah2024 | official_all | binary | random_forest | 300000.0000 | 5.6082 | 0.9979 | 0.9729 | 0.9815 | 0.9729 | 0.9772 | 0.9979 | 0.9979 | 0.9979 |
| dadkhah2024 | official_all | binary | dnn | 300000.0000 | 34.4994 | 0.9961 | 0.9492 | 0.9642 | 0.9492 | 0.9565 | 0.9961 | 0.9961 | 0.9961 |
| dadkhah2024 | official_all | category | logistic_regression | 300000.0000 | 20.2670 | 0.7676 | 0.7221 | 0.7686 | 0.7221 | 0.7053 | 0.7774 | 0.7676 | 0.7082 |
| dadkhah2024 | official_all | category | adaboost | 300000.0000 | 20.9931 | 0.9886 | 0.7797 | 0.8682 | 0.7797 | 0.8095 | 0.9883 | 0.9886 | 0.9872 |
| dadkhah2024 | official_all | category | random_forest | 300000.0000 | 5.8429 | 0.9974 | 0.9424 | 0.9453 | 0.9424 | 0.9438 | 0.9974 | 0.9974 | 0.9974 |
| dadkhah2024 | official_all | category | dnn | 300000.0000 | 72.1616 | 0.7578 | 0.7737 | 0.7434 | 0.7737 | 0.7530 | 0.7524 | 0.7578 | 0.7547 |
| dadkhah2024 | official_all | attack_type | logistic_regression | 300000.0000 | 40.1091 | 0.7131 | 0.5527 | 0.6717 | 0.5527 | 0.5236 | 0.7031 | 0.7131 | 0.6429 |
| dadkhah2024 | official_all | attack_type | adaboost | 300000.0000 | 22.8621 | 0.6820 | 0.4196 | 0.4713 | 0.4196 | 0.3706 | 0.7768 | 0.6820 | 0.5959 |
| dadkhah2024 | official_all | attack_type | random_forest | 300000.0000 | 5.6801 | 0.9918 | 0.8421 | 0.9292 | 0.8421 | 0.8528 | 0.9937 | 0.9918 | 0.9906 |
| dadkhah2024 | official_all | attack_type | dnn | 300000.0000 | 42.9641 | 0.7059 | 0.5649 | 0.7129 | 0.5649 | 0.5360 | 0.7218 | 0.7059 | 0.6738 |
| mezina2025 | test_natural | binary | random_forest | 40000.0000 | 0.4912 | 0.9964 | 0.9981 | 0.9336 | 0.9981 | 0.9635 | 0.9969 | 0.9964 | 0.9966 |
| mezina2025 | test_balanced | binary | random_forest | 40000.0000 | 0.4912 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 | 0.9988 |
| mezina2025 | test_natural | binary | decision_tree | 40000.0000 | 0.2498 | 0.9958 | 0.9740 | 0.9382 | 0.9740 | 0.9554 | 0.9960 | 0.9958 | 0.9959 |
| mezina2025 | test_balanced | binary | decision_tree | 40000.0000 | 0.2498 | 0.9770 | 0.9770 | 0.9778 | 0.9770 | 0.9770 | 0.9778 | 0.9770 | 0.9770 |
| mezina2025 | test_natural | binary | mlp | 40000.0000 | 7.2636 | 0.9969 | 0.9981 | 0.9416 | 0.9981 | 0.9680 | 0.9973 | 0.9969 | 0.9970 |
| mezina2025 | test_balanced | binary | mlp | 40000.0000 | 7.2636 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 | 0.9987 |
| mezina2025 | test_natural | binary | knn | 40000.0000 | 0.3138 | 0.9959 | 0.9974 | 0.9250 | 0.9974 | 0.9582 | 0.9965 | 0.9959 | 0.9960 |
| mezina2025 | test_balanced | binary | knn | 40000.0000 | 0.3138 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 | 0.9978 |
| mezina2025 | test_natural | binary | logistic_regression | 40000.0000 | 0.8098 | 0.9942 | 0.9954 | 0.9008 | 0.9954 | 0.9428 | 0.9953 | 0.9942 | 0.9945 |
| mezina2025 | test_balanced | binary | logistic_regression | 40000.0000 | 0.8098 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 | 0.9950 |
| mezina2025 | test_natural | attack_type | random_forest | 380000.0000 | 6.9315 | 0.9857 | 0.8525 | 0.7880 | 0.8525 | 0.7732 | 0.9923 | 0.9857 | 0.9867 |
| mezina2025 | test_balanced | attack_type | random_forest | 380000.0000 | 6.9315 | 0.8790 | 0.8572 | 0.8544 | 0.8572 | 0.8221 | 0.9143 | 0.8790 | 0.8696 |
| mezina2025 | test_natural | attack_type | decision_tree | 380000.0000 | 3.7631 | 0.9725 | 0.8240 | 0.7243 | 0.8240 | 0.7215 | 0.9802 | 0.9725 | 0.9737 |
| mezina2025 | test_balanced | attack_type | decision_tree | 380000.0000 | 3.7631 | 0.8523 | 0.8250 | 0.8222 | 0.8250 | 0.7966 | 0.8755 | 0.8523 | 0.8390 |
| mezina2025 | test_natural | attack_type | mlp | 380000.0000 | 21.9890 | 0.9793 | 0.8286 | 0.7589 | 0.8286 | 0.7340 | 0.9892 | 0.9793 | 0.9806 |
| mezina2025 | test_balanced | attack_type | mlp | 380000.0000 | 21.9890 | 0.8519 | 0.8303 | 0.8321 | 0.8303 | 0.7957 | 0.8811 | 0.8519 | 0.8377 |
| mezina2025 | test_natural | attack_type | knn | 380000.0000 | 2.5300 | 0.9637 | 0.8488 | 0.8125 | 0.8488 | 0.8010 | 0.9727 | 0.9637 | 0.9646 |
| mezina2025 | test_balanced | attack_type | knn | 380000.0000 | 2.5300 | 0.8752 | 0.8462 | 0.8732 | 0.8462 | 0.8365 | 0.8980 | 0.8752 | 0.8613 |
| mezina2025 | test_natural | attack_type | logistic_regression | 380000.0000 | 216.7362 | 0.9838 | 0.8481 | 0.7776 | 0.8481 | 0.7603 | 0.9907 | 0.9838 | 0.9847 |
| mezina2025 | test_balanced | attack_type | logistic_regression | 380000.0000 | 216.7362 | 0.8603 | 0.8445 | 0.8351 | 0.8445 | 0.8073 | 0.8874 | 0.8603 | 0.8472 |
| this_thesis | official_all | binary | xgboost (class-weighted) |  |  | 0.9988 | 0.9842 | 0.9887 | 0.9842 | 0.9864 |  |  | 0.9988 |
| this_thesis | official_all | category | xgboost (class-weighted) |  |  | 0.9967 | 0.9738 | 0.8886 | 0.9738 | 0.9086 |  |  | 0.9971 |
| this_thesis | official_all | attack_type | xgboost (class-weighted) |  |  | 0.9951 | 0.9473 | 0.8772 | 0.9473 | 0.8990 |  |  | 0.9956 |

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


## 12. Papers on this dataset and exact-class comparison
*Professor comment: which papers predict attack types on this dataset; compare only the exact same class; papers that also test other datasets*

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
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Benign | Normal | 0.9800 | 0.9800 | 0.9800 |  |  | Table 4, values printed as whole percentages; evaluated on their validation data (39,144 samples) after balancing; own sample of the dataset, not the official test files | main model (balanced class weights) | 37607 | 0.9918 | 0.9311 | 0.9605 | 0.9982 | 1.1814 | -4.8950 | -1.9528 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DDoS | DDoS | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 (row printed as 'DDoS UDP' in the PDF text; the Table 3 family is DDoS) | main model (balanced class weights) | 1066764 | 0.9988 | 0.9996 | 0.9992 | 0.9989 | -0.1182 | -0.0427 | -0.0805 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | DoS | DoS | 0.9700 | 0.9800 | 0.9800 |  |  | Table 4 (row printed as 'DoS UDP' in the PDF text; the Table 3 family is DoS) | main model (balanced class weights) | 416676 | 0.9990 | 0.9969 | 0.9979 | 0.9989 | 2.8956 | 1.6911 | 1.7933 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Spoofing | MITM | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4; their MITM family contains only ARP Spoofing (Table 3), i.e. our Spoofing family | main model (balanced class weights) | 1744 | 0.3510 | 0.9415 | 0.5114 | 0.9981 | -64.8995 | -5.8486 | -48.8633 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | MQTT | MQTT | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 63715 | 0.9992 | 0.9964 | 0.9978 | 0.9998 | -0.0787 | -0.3626 | -0.2208 |  |
| Gueriani2025_BiGAT-ID | 2025 | arXiv:2508.12470 | CICIoMT2024 | category | Recon | Recon. | 1.0000 | 1.0000 | 1.0000 |  |  | Table 4 | main model (balanced class weights) | 27676 | 0.9920 | 0.9776 | 0.9848 | 0.9995 | -0.7956 | -2.2366 | -1.5214 |  |

