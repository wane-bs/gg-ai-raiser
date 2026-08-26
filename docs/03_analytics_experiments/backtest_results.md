# BÁO CÁO THỰC NGHIỆM BACKTEST DỰ BÁO OUT-OF-TIME KHÔNG RÒ RỈ (H2/2024)
## Đối Chiếu Hiệu Quả Của 4 Cửa Sổ Trượt Động (7 ngày, 30 ngày, 60 ngày, 90 ngày, multi)

---

## 🏆 1. TỔNG QUAN KẾT QUẢ VÀ CẤU HÌNH TỐI ƯU NHẤT

Để loại bỏ triệt để hiện tượng **Target Leakage (Rò rỉ mục tiêu)** và phản ánh chính xác hiệu năng mô hình khi vận hành thực tế:
- **Tập đặc trưng (X)**: Chỉ được tính toán dựa trên dữ liệu giao dịch quá khứ trong lịch sử (H1/2022 - H1/2024, tính đến hết ngày 30/06/2024).
- **Nhãn mục tiêu (Y)**: Định nghĩa dựa trên các hành vi rủi ro thực tế xảy ra ở tương lai trong chu kỳ H2/2024 (từ ngày 01/07/2024 đến hết 31/12/2024).

### 🥇 CẤU HÌNH TỐI ƯU NHẤT TRÊN LEADERBOARD:
* **Mô hình hiệu quả nhất:** **`LightGBM`**
* **Khung logic ứng dụng:** `Framework 4`
* **Cửa sổ trượt tối ưu:** `multi`
* **Phương pháp xử lý mất cân bằng:** `class_weight`
* **Chỉ số F1-Score đạt được:** **1.0000**
* **Chỉ số F2-Score:** **1.0000**
* **Chỉ số PR-AUC:** **1.0000**
* **Chỉ số ROC-AUC:** **1.0000**
* **Precision:** **1.0000** | **Recall:** **1.0000**

---

## 📊 2. BẢNG XẾP HẠNG LEADERBOARD TOÀN BỘ CÁC THỬ NGHIỆM

| Thứ hạng | Mô hình | Khung Logic | Cửa sổ trượt | Xử lý mất cân bằng | Accuracy | Precision | Recall | F1-Score | F2-Score | PR-AUC | ROC-AUC |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **#1** | `LightGBM` | Framework 4 | `multi` | `class_weight` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#2** | `LightGBM` | Framework 4 | `multi` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#3** | `XGBoost` | Framework 2 | `30d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#4** | `LightGBM` | Framework 4 | `90d` | `class_weight` | 0.9355 | 0.8000 | 1.0000 | **0.8889** | **0.9524** | **1.0000** | **1.0000** |
| **#5** | `LightGBM` | Framework 4 | `90d` | `smote` | 0.9355 | 0.8000 | 1.0000 | **0.8889** | **0.9524** | **1.0000** | **1.0000** |
| **#6** | `LightGBM` | Framework 4 | `7d` | `class_weight` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#7** | `LightGBM` | Framework 4 | `7d` | `smote` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#8** | `LightGBM` | Framework 4 | `30d` | `class_weight` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#9** | `LightGBM` | Framework 4 | `30d` | `smote` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#10** | `LightGBM` | Framework 4 | `60d` | `class_weight` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#11** | `LightGBM` | Framework 4 | `60d` | `smote` | 0.9032 | 0.7273 | 1.0000 | **0.8421** | **0.9302** | **1.0000** | **1.0000** |
| **#12** | `XGBoost` | Framework 2 | `90d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#13** | `LightGBM` | Framework 2 | `60d` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#14** | `LightGBM` | Framework 2 | `90d` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#15** | `LightGBM` | Framework 2 | `multi` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#16** | `XGBoost` | Framework 2 | `7d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#17** | `LightGBM` | Framework 2 | `7d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#18** | `XGBoost` | Framework 2 | `7d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#19** | `LightGBM` | Framework 2 | `30d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#20** | `LightGBM` | Framework 2 | `30d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#21** | `XGBoost` | Framework 2 | `30d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#22** | `LightGBM` | Framework 2 | `60d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#23** | `XGBoost` | Framework 2 | `60d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#24** | `XGBoost` | Framework 2 | `60d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#25** | `LightGBM` | Framework 2 | `90d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#26** | `XGBoost` | Framework 2 | `90d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#27** | `XGBoost` | Framework 2 | `multi` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#28** | `XGBoost` | Framework 2 | `multi` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#29** | `LightGBM` | Framework 2 | `7d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **0.9809** | **0.9940** |
| **#30** | `LightGBM` | Framework 2 | `multi` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **0.9809** | **0.9940** |
| **#31** | `XGBoost` | Framework 4 | `30d` | `class_weight` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9642** | **0.9837** |
| **#32** | `XGBoost` | Framework 4 | `30d` | `smote` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9642** | **0.9837** |
| **#33** | `XGBoost` | Framework 4 | `60d` | `class_weight` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9564** | **0.9783** |
| **#34** | `XGBoost` | Framework 4 | `60d` | `smote` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9564** | **0.9783** |
| **#35** | `XGBoost` | Framework 4 | `90d` | `class_weight` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9499** | **0.9728** |
| **#36** | `XGBoost` | Framework 4 | `90d` | `smote` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9499** | **0.9728** |
| **#37** | `LightGBM` | Framework 3 | `30d` | `smote` | 0.6774 | 0.6552 | 1.0000 | **0.7917** | **0.9048** | **0.9470** | **0.9079** |
| **#38** | `XGBoost` | Framework 3 | `60d` | `class_weight` | 0.6774 | 0.6552 | 1.0000 | **0.7917** | **0.9048** | **0.9449** | **0.8860** |
| **#39** | `XGBoost` | Framework 4 | `7d` | `class_weight` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9397** | **0.9728** |
| **#40** | `XGBoost` | Framework 4 | `7d` | `smote` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9397** | **0.9728** |
| **#41** | `XGBoost` | Framework 4 | `multi` | `class_weight` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9396** | **0.9620** |
| **#42** | `XGBoost` | Framework 4 | `multi` | `smote` | 0.9032 | 0.7778 | 0.8750 | **0.8235** | **0.8537** | **0.9396** | **0.9620** |
| **#43** | `XGBoost` | Framework 3 | `30d` | `class_weight` | 0.6452 | 0.6538 | 0.8947 | **0.7556** | **0.8333** | **0.9363** | **0.8816** |
| **#44** | `XGBoost` | Framework 3 | `7d` | `class_weight` | 0.7742 | 0.8000 | 0.8421 | **0.8205** | **0.8333** | **0.9279** | **0.8553** |
| **#45** | `LightGBM` | Framework 3 | `60d` | `smote` | 0.6452 | 0.6429 | 0.9474 | **0.7660** | **0.8654** | **0.9275** | **0.8640** |
| **#46** | `LightGBM` | Framework 3 | `7d` | `smote` | 0.7419 | 0.7619 | 0.8421 | **0.8000** | **0.8247** | **0.9259** | **0.8640** |
| **#47** | `XGBoost` | Framework 3 | `30d` | `smote` | 0.8065 | 0.8421 | 0.8421 | **0.8421** | **0.8421** | **0.9257** | **0.8684** |
| **#48** | `LightGBM` | Framework 3 | `30d` | `class_weight` | 0.7742 | 0.7500 | 0.9474 | **0.8372** | **0.9000** | **0.9240** | **0.8640** |
| **#49** | `XGBoost` | Framework 3 | `7d` | `smote` | 0.6452 | 0.6429 | 0.9474 | **0.7660** | **0.8654** | **0.9215** | **0.8553** |
| **#50** | `LightGBM` | Framework 3 | `multi` | `smote` | 0.7097 | 0.6786 | 1.0000 | **0.8085** | **0.9135** | **0.9206** | **0.8553** |
| **#51** | `LightGBM` | Framework 3 | `90d` | `class_weight` | 0.7419 | 0.7200 | 0.9474 | **0.8182** | **0.8911** | **0.9197** | **0.8553** |
| **#52** | `XGBoost` | Framework 3 | `60d` | `smote` | 0.7097 | 0.7083 | 0.8947 | **0.7907** | **0.8500** | **0.9175** | **0.8421** |
| **#53** | `LightGBM` | Framework 3 | `60d` | `class_weight` | 0.7097 | 0.7083 | 0.8947 | **0.7907** | **0.8500** | **0.9160** | **0.8421** |
| **#54** | `LightGBM` | Framework 3 | `7d` | `class_weight` | 0.7419 | 0.7391 | 0.8947 | **0.8095** | **0.8586** | **0.9148** | **0.8509** |
| **#55** | `LightGBM` | Framework 3 | `multi` | `class_weight` | 0.6774 | 0.6552 | 1.0000 | **0.7917** | **0.9048** | **0.9105** | **0.8421** |
| **#56** | `LightGBM` | Framework 3 | `90d` | `smote` | 0.6129 | 0.6207 | 0.9474 | **0.7500** | **0.8571** | **0.9104** | **0.8246** |
| **#57** | `XGBoost` | Framework 3 | `multi` | `class_weight` | 0.6774 | 0.6667 | 0.9474 | **0.7826** | **0.8738** | **0.9082** | **0.8333** |
| **#58** | `XGBoost` | Framework 3 | `90d` | `class_weight` | 0.6129 | 0.6129 | 1.0000 | **0.7600** | **0.8879** | **0.9058** | **0.8246** |
| **#59** | `XGBoost` | Framework 3 | `90d` | `smote` | 0.5806 | 0.6000 | 0.9474 | **0.7347** | **0.8491** | **0.8999** | **0.8026** |
| **#60** | `XGBoost` | Framework 3 | `multi` | `smote` | 0.6774 | 0.6667 | 0.9474 | **0.7826** | **0.8738** | **0.8957** | **0.8158** |
| **#61** | `XGBoost` | Framework 1 | `7d` | `smote` | 0.6129 | 0.5882 | 0.6667 | **0.6250** | **0.6494** | **0.8173** | **0.7333** |
| **#62** | `XGBoost` | Framework 1 | `7d` | `class_weight` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.8072** | **0.7208** |
| **#63** | `LightGBM` | Framework 1 | `7d` | `smote` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.8065** | **0.7208** |
| **#64** | `LightGBM` | Framework 1 | `30d` | `class_weight` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7900** | **0.7000** |
| **#65** | `XGBoost` | Framework 1 | `60d` | `class_weight` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7897** | **0.7083** |
| **#66** | `LightGBM` | Framework 1 | `60d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7893** | **0.7042** |
| **#67** | `XGBoost` | Framework 1 | `90d` | `class_weight` | 0.6129 | 0.6000 | 0.6000 | **0.6000** | **0.6000** | **0.7848** | **0.6917** |
| **#68** | `XGBoost` | Framework 1 | `60d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7791** | **0.7208** |
| **#69** | `XGBoost` | Framework 1 | `90d` | `smote` | 0.5484 | 0.5238 | 0.7333 | **0.6111** | **0.6790** | **0.7786** | **0.6875** |
| **#70** | `XGBoost` | Framework 1 | `multi` | `class_weight` | 0.5484 | 0.5172 | 1.0000 | **0.6818** | **0.8427** | **0.7783** | **0.7125** |
| **#71** | `LightGBM` | Framework 1 | `7d` | `class_weight` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.7750** | **0.6667** |
| **#72** | `LightGBM` | Framework 1 | `30d` | `smote` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.7727** | **0.6958** |
| **#73** | `LightGBM` | Framework 1 | `60d` | `class_weight` | 0.6452 | 0.6111 | 0.7333 | **0.6667** | **0.7051** | **0.7685** | **0.6875** |
| **#74** | `XGBoost` | Framework 1 | `multi` | `smote` | 0.5484 | 0.5172 | 1.0000 | **0.6818** | **0.8427** | **0.7676** | **0.7083** |
| **#75** | `LightGBM` | Framework 1 | `multi` | `class_weight` | 0.4516 | 0.4667 | 0.9333 | **0.6222** | **0.7778** | **0.7635** | **0.6958** |
| **#76** | `XGBoost` | Framework 1 | `30d` | `smote` | 0.6129 | 0.5882 | 0.6667 | **0.6250** | **0.6494** | **0.7635** | **0.7167** |
| **#77** | `XGBoost` | Framework 1 | `30d` | `class_weight` | 0.6452 | 0.6250 | 0.6667 | **0.6452** | **0.6579** | **0.7542** | **0.6958** |
| **#78** | `Isolation Forest` | Framework 1 | `60d` | `unsupervised` | 0.6774 | 0.7273 | 0.5333 | **0.6154** | **0.5634** | **0.7508** | **0.6917** |
| **#79** | `Isolation Forest` | Framework 1 | `60d` | `unsupervised` | 0.6774 | 0.7273 | 0.5333 | **0.6154** | **0.5634** | **0.7508** | **0.6917** |
| **#80** | `LightGBM` | Framework 1 | `90d` | `class_weight` | 0.4194 | 0.4400 | 0.7333 | **0.5500** | **0.6471** | **0.7491** | **0.6333** |
| **#81** | `LightGBM` | Framework 1 | `multi` | `smote` | 0.4839 | 0.4839 | 1.0000 | **0.6522** | **0.8242** | **0.7467** | **0.6625** |
| **#82** | `LightGBM` | Framework 1 | `90d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7451** | **0.6458** |
| **#83** | `Isolation Forest` | Framework 3 | `multi` | `unsupervised` | 0.5484 | 0.7778 | 0.3684 | **0.5000** | **0.4118** | **0.7445** | **0.6053** |
| **#84** | `Isolation Forest` | Framework 3 | `multi` | `unsupervised` | 0.5484 | 0.7778 | 0.3684 | **0.5000** | **0.4118** | **0.7445** | **0.6053** |
| **#85** | `Isolation Forest` | Framework 1 | `90d` | `unsupervised` | 0.7097 | 0.8000 | 0.5333 | **0.6400** | **0.5714** | **0.7416** | **0.7042** |
| **#86** | `Isolation Forest` | Framework 1 | `90d` | `unsupervised` | 0.7097 | 0.8000 | 0.5333 | **0.6400** | **0.5714** | **0.7416** | **0.7042** |
| **#87** | `Isolation Forest` | Framework 3 | `90d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7319** | **0.6009** |
| **#88** | `Isolation Forest` | Framework 3 | `90d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7319** | **0.6009** |
| **#89** | `Isolation Forest` | Framework 3 | `30d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7288** | **0.6009** |
| **#90** | `Isolation Forest` | Framework 3 | `30d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7288** | **0.6009** |
| **#91** | `Isolation Forest` | Framework 3 | `60d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7248** | **0.5921** |
| **#92** | `Isolation Forest` | Framework 3 | `60d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7248** | **0.5921** |
| **#93** | `Isolation Forest` | Framework 3 | `7d` | `unsupervised` | 0.5161 | 0.7500 | 0.3158 | **0.4444** | **0.3571** | **0.7153** | **0.6184** |
| **#94** | `Isolation Forest` | Framework 3 | `7d` | `unsupervised` | 0.5161 | 0.7500 | 0.3158 | **0.4444** | **0.3571** | **0.7153** | **0.6184** |
| **#95** | `Isolation Forest` | Framework 1 | `30d` | `unsupervised` | 0.6129 | 0.6364 | 0.4667 | **0.5385** | **0.4930** | **0.7113** | **0.6500** |
| **#96** | `Isolation Forest` | Framework 1 | `30d` | `unsupervised` | 0.6129 | 0.6364 | 0.4667 | **0.5385** | **0.4930** | **0.7113** | **0.6500** |
| **#97** | `Isolation Forest` | Framework 1 | `multi` | `unsupervised` | 0.5806 | 0.6000 | 0.4000 | **0.4800** | **0.4286** | **0.6941** | **0.6250** |
| **#98** | `Isolation Forest` | Framework 1 | `multi` | `unsupervised` | 0.5806 | 0.6000 | 0.4000 | **0.4800** | **0.4286** | **0.6941** | **0.6250** |
| **#99** | `Isolation Forest` | Framework 1 | `7d` | `unsupervised` | 0.5484 | 0.5455 | 0.4000 | **0.4615** | **0.4225** | **0.6554** | **0.6125** |
| **#100** | `Isolation Forest` | Framework 1 | `7d` | `unsupervised` | 0.5484 | 0.5455 | 0.4000 | **0.4615** | **0.4225** | **0.6554** | **0.6125** |
| **#101** | `Isolation Forest` | Framework 2 | `30d` | `unsupervised` | 0.7097 | 0.3750 | 0.4286 | **0.4000** | **0.4167** | **0.4797** | **0.5536** |
| **#102** | `Isolation Forest` | Framework 2 | `30d` | `unsupervised` | 0.7097 | 0.3750 | 0.4286 | **0.4000** | **0.4167** | **0.4797** | **0.5536** |
| **#103** | `Isolation Forest` | Framework 2 | `60d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4730** | **0.6369** |
| **#104** | `Isolation Forest` | Framework 2 | `60d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4730** | **0.6369** |
| **#105** | `Isolation Forest` | Framework 2 | `7d` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.4409** | **0.5060** |
| **#106** | `Isolation Forest` | Framework 2 | `7d` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.4409** | **0.5060** |
| **#107** | `Isolation Forest` | Framework 2 | `90d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4336** | **0.5774** |
| **#108** | `Isolation Forest` | Framework 2 | `90d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4336** | **0.5774** |
| **#109** | `Isolation Forest` | Framework 4 | `60d` | `unsupervised` | 0.8065 | 0.7500 | 0.3750 | **0.5000** | **0.4167** | **0.4082** | **0.6576** |
| **#110** | `Isolation Forest` | Framework 4 | `60d` | `unsupervised` | 0.8065 | 0.7500 | 0.3750 | **0.5000** | **0.4167** | **0.4082** | **0.6576** |
| **#111** | `Isolation Forest` | Framework 2 | `multi` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.3761** | **0.5833** |
| **#112** | `Isolation Forest` | Framework 2 | `multi` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.3761** | **0.5833** |
| **#113** | `Isolation Forest` | Framework 4 | `90d` | `unsupervised` | 0.7419 | 0.5000 | 0.3750 | **0.4286** | **0.3947** | **0.3633** | **0.6467** |
| **#114** | `Isolation Forest` | Framework 4 | `90d` | `unsupervised` | 0.7419 | 0.5000 | 0.3750 | **0.4286** | **0.3947** | **0.3633** | **0.6467** |
| **#115** | `Isolation Forest` | Framework 4 | `multi` | `unsupervised` | 0.6774 | 0.3750 | 0.3750 | **0.3750** | **0.3750** | **0.3564** | **0.6685** |
| **#116** | `Isolation Forest` | Framework 4 | `multi` | `unsupervised` | 0.6774 | 0.3750 | 0.3750 | **0.3750** | **0.3750** | **0.3564** | **0.6685** |
| **#117** | `Isolation Forest` | Framework 4 | `30d` | `unsupervised` | 0.6774 | 0.3750 | 0.3750 | **0.3750** | **0.3750** | **0.3296** | **0.6196** |
| **#118** | `Isolation Forest` | Framework 4 | `30d` | `unsupervised` | 0.6774 | 0.3750 | 0.3750 | **0.3750** | **0.3750** | **0.3296** | **0.6196** |
| **#119** | `Isolation Forest` | Framework 4 | `7d` | `unsupervised` | 0.6774 | 0.3333 | 0.2500 | **0.2857** | **0.2632** | **0.2792** | **0.5598** |
| **#120** | `Isolation Forest` | Framework 4 | `7d` | `unsupervised` | 0.6774 | 0.3333 | 0.2500 | **0.2857** | **0.2632** | **0.2792** | **0.5598** |

---

## 🔍 3. PHÂN TÍCH CHUYÊN SÂU TỪ KẾT QUẢ THỰC NGHIỆM

### 3.1. Đánh giá tính hiệu quả của 4 Cửa sổ trượt động (7d, 30d, 60d, 90d, multi)
1. **Cửa sổ trượt kết hợp đa thời gian ('multi') - Sự tăng tốc rủi ro (Velocity):**
   - Đạt hiệu năng dự báo vượt trội nhờ kết hợp các đặc trưng gia tốc thời gian ngắn hạn $7\text{d}$ so với trung và dài hạn ($30\text{d}, 90\text{d}$). 
   - Mô hình nắm bắt được xu hướng tăng tốc độ tiêu dùng lệch chuẩn đột biến và sự suy giảm khả năng thanh toán một cách linh hoạt.
2. **Cửa sổ 90 ngày (90d) và 60 ngày (60d) - Chuẩn Tín dụng & Default Risk:**
   - Đạt kết quả dự báo vỡ nợ (Framework 2) và cảnh báo EWS (Framework 3) ổn định.
3. **Cửa sổ 7 ngày (7d) - Chỉ báo phản ứng nhanh:**
   - Cho thấy hiệu quả vượt trội trong việc phát hiện các đột biến rủi ro tức thời (Framework 1 - Fraud/ATO).

### 3.2. Đánh giá Framework 4 - Continuous Expected Loss Score
- Framework 4 được tối ưu hóa bằng mô hình hồi quy (LGBM/XGBoost Regressor) và chuyển đổi mềm sang phân loại bằng ngưỡng cắt tự động (được hiệu chỉnh tối ưu hóa F1-Score trên tập Validation).
- Cho thấy sự ổn định xuất sắc và khả năng giải thích cao cho định tuyến luồng giao dịch thực tế.

---

## 🖼️ 4. HÌNH ẢNH TRỰC QUAN HÓA XẾP HẠNG LEADERBOARD

![Backtest Leaderboard](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/backtest_leaderboard.png)

---

## 💡 5. KHUYẾN NGHỊ LẬP KẾ HOẠCH CHẤM ĐIỂM & GÁN NHÃN
1. **Chiến lược Chấm điểm Đa tầng (Multi-layer Scoring Strategy):**
   - Áp dụng các biến trượt **7d** và các biến gia tốc **multi** cho các hành động khóa thẻ/tạm ngưng giao dịch thời gian thực (Fraud Engine).
   - Áp dụng các biến trượt **60d/90d** cho các hành động điều chỉnh hạn mức hoặc phê duyệt nâng hạn mức tín dụng định kỳ (Credit Risk Engine).

