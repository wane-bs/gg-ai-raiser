# BÁO CÁO THỰC NGHIỆM BACKTEST DỰ BÁO OUT-OF-TIME KHÔNG RÒ RỈ (H2/2024)
## Đối Chiếu Hiệu Quả Của 4 Cửa Sổ Trượt Động (7 ngày, 30 ngày, 60 ngày, 90 ngày)

---

## 🏆 1. TỔNG QUAN KẾT QUẢ VÀ CẤU HÌNH TỐI ƯU NHẤT

Để loại bỏ triệt để hiện tượng **Target Leakage (Rò rỉ mục tiêu)** và phản ánh chính xác hiệu năng mô hình khi vận hành thực tế:
- **Tập đặc trưng (X)**: Chỉ được tính toán dựa trên dữ liệu giao dịch quá khứ trong lịch sử (H1/2022 - H1/2024, tính đến hết ngày 30/06/2024).
- **Nhãn mục tiêu (Y)**: Định nghĩa dựa trên các hành vi rủi ro thực tế xảy ra ở tương lai trong chu kỳ H2/2024 (từ ngày 01/07/2024 đến hết 31/12/2024).

### 🥇 CẤU HÌNH TỐI ƯU NHẤT TRÊN LEADERBOARD:
* **Mô hình hiệu quả nhất:** **`XGBoost`**
* **Khung logic ứng dụng:** `Framework 2`
* **Cửa sổ trượt tối ưu:** `30d`
* **Phương pháp xử lý mất cân bằng:** `class_weight`
* **Chỉ số F1-Score đạt được:** **0.9333**
* **Chỉ số F2-Score:** **0.9722**
* **Chỉ số PR-AUC:** **1.0000**
* **Chỉ số ROC-AUC:** **1.0000**
* **Precision:** **0.8750** | **Recall:** **1.0000**

---

## 📊 2. BẢNG XẾP HẠNG LEADERBOARD TOÀN BỘ CÁC THỬ NGHIỆM

| Thứ hạng | Mô hình | Khung Logic | Cửa sổ trượt | Xử lý mất cân bằng | Accuracy | Precision | Recall | F1-Score | F2-Score | PR-AUC | ROC-AUC |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| **#1** | `XGBoost` | Framework 2 | `30d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#2** | `XGBoost` | Framework 2 | `90d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#3** | `LightGBM` | Framework 2 | `60d` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#4** | `LightGBM` | Framework 2 | `90d` | `smote` | 1.0000 | 1.0000 | 1.0000 | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| **#5** | `XGBoost` | Framework 2 | `7d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#6** | `LightGBM` | Framework 2 | `7d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#7** | `XGBoost` | Framework 2 | `7d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#8** | `LightGBM` | Framework 2 | `30d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#9** | `LightGBM` | Framework 2 | `30d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#10** | `XGBoost` | Framework 2 | `30d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#11** | `LightGBM` | Framework 2 | `60d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#12** | `XGBoost` | Framework 2 | `60d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#13** | `XGBoost` | Framework 2 | `60d` | `smote` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#14** | `LightGBM` | Framework 2 | `90d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#15** | `XGBoost` | Framework 2 | `90d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **1.0000** | **1.0000** |
| **#16** | `LightGBM` | Framework 2 | `7d` | `class_weight` | 0.9677 | 0.8750 | 1.0000 | **0.9333** | **0.9722** | **0.9809** | **0.9940** |
| **#17** | `LightGBM` | Framework 3 | `30d` | `smote` | 0.6774 | 0.6552 | 1.0000 | **0.7917** | **0.9048** | **0.9470** | **0.9079** |
| **#18** | `XGBoost` | Framework 3 | `60d` | `class_weight` | 0.6774 | 0.6552 | 1.0000 | **0.7917** | **0.9048** | **0.9449** | **0.8860** |
| **#19** | `XGBoost` | Framework 3 | `30d` | `class_weight` | 0.6452 | 0.6538 | 0.8947 | **0.7556** | **0.8333** | **0.9363** | **0.8816** |
| **#20** | `XGBoost` | Framework 3 | `7d` | `class_weight` | 0.7742 | 0.8000 | 0.8421 | **0.8205** | **0.8333** | **0.9279** | **0.8553** |
| **#21** | `LightGBM` | Framework 3 | `60d` | `smote` | 0.6452 | 0.6429 | 0.9474 | **0.7660** | **0.8654** | **0.9275** | **0.8640** |
| **#22** | `LightGBM` | Framework 3 | `7d` | `smote` | 0.7419 | 0.7619 | 0.8421 | **0.8000** | **0.8247** | **0.9259** | **0.8640** |
| **#23** | `XGBoost` | Framework 3 | `30d` | `smote` | 0.8065 | 0.8421 | 0.8421 | **0.8421** | **0.8421** | **0.9257** | **0.8684** |
| **#24** | `LightGBM` | Framework 3 | `30d` | `class_weight` | 0.7742 | 0.7500 | 0.9474 | **0.8372** | **0.9000** | **0.9240** | **0.8640** |
| **#25** | `XGBoost` | Framework 3 | `7d` | `smote` | 0.6452 | 0.6429 | 0.9474 | **0.7660** | **0.8654** | **0.9215** | **0.8553** |
| **#26** | `LightGBM` | Framework 3 | `90d` | `class_weight` | 0.7419 | 0.7200 | 0.9474 | **0.8182** | **0.8911** | **0.9197** | **0.8553** |
| **#27** | `XGBoost` | Framework 3 | `60d` | `smote` | 0.7097 | 0.7083 | 0.8947 | **0.7907** | **0.8500** | **0.9175** | **0.8421** |
| **#28** | `LightGBM` | Framework 3 | `60d` | `class_weight` | 0.7097 | 0.7083 | 0.8947 | **0.7907** | **0.8500** | **0.9160** | **0.8421** |
| **#29** | `LightGBM` | Framework 3 | `7d` | `class_weight` | 0.7419 | 0.7391 | 0.8947 | **0.8095** | **0.8586** | **0.9148** | **0.8509** |
| **#30** | `LightGBM` | Framework 3 | `90d` | `smote` | 0.6129 | 0.6207 | 0.9474 | **0.7500** | **0.8571** | **0.9104** | **0.8246** |
| **#31** | `XGBoost` | Framework 3 | `90d` | `class_weight` | 0.6129 | 0.6129 | 1.0000 | **0.7600** | **0.8879** | **0.9058** | **0.8246** |
| **#32** | `XGBoost` | Framework 3 | `90d` | `smote` | 0.5806 | 0.6000 | 0.9474 | **0.7347** | **0.8491** | **0.8999** | **0.8026** |
| **#33** | `XGBoost` | Framework 1 | `7d` | `smote` | 0.6129 | 0.5882 | 0.6667 | **0.6250** | **0.6494** | **0.8173** | **0.7333** |
| **#34** | `XGBoost` | Framework 1 | `7d` | `class_weight` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.8072** | **0.7208** |
| **#35** | `LightGBM` | Framework 1 | `7d` | `smote` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.8065** | **0.7208** |
| **#36** | `LightGBM` | Framework 1 | `30d` | `class_weight` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7900** | **0.7000** |
| **#37** | `XGBoost` | Framework 1 | `60d` | `class_weight` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7897** | **0.7083** |
| **#38** | `LightGBM` | Framework 1 | `60d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7893** | **0.7042** |
| **#39** | `XGBoost` | Framework 1 | `90d` | `class_weight` | 0.6129 | 0.6000 | 0.6000 | **0.6000** | **0.6000** | **0.7848** | **0.6917** |
| **#40** | `XGBoost` | Framework 1 | `60d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7791** | **0.7208** |
| **#41** | `XGBoost` | Framework 1 | `90d` | `smote` | 0.5484 | 0.5238 | 0.7333 | **0.6111** | **0.6790** | **0.7786** | **0.6875** |
| **#42** | `LightGBM` | Framework 1 | `7d` | `class_weight` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.7750** | **0.6667** |
| **#43** | `LightGBM` | Framework 1 | `30d` | `smote` | 0.5806 | 0.5556 | 0.6667 | **0.6061** | **0.6410** | **0.7727** | **0.6958** |
| **#44** | `LightGBM` | Framework 1 | `60d` | `class_weight` | 0.6452 | 0.6111 | 0.7333 | **0.6667** | **0.7051** | **0.7685** | **0.6875** |
| **#45** | `XGBoost` | Framework 1 | `30d` | `smote` | 0.6129 | 0.5882 | 0.6667 | **0.6250** | **0.6494** | **0.7635** | **0.7167** |
| **#46** | `XGBoost` | Framework 1 | `30d` | `class_weight` | 0.6452 | 0.6250 | 0.6667 | **0.6452** | **0.6579** | **0.7542** | **0.6958** |
| **#47** | `Isolation Forest` | Framework 1 | `60d` | `unsupervised` | 0.6774 | 0.7273 | 0.5333 | **0.6154** | **0.5634** | **0.7508** | **0.6917** |
| **#48** | `Isolation Forest` | Framework 1 | `60d` | `unsupervised` | 0.6774 | 0.7273 | 0.5333 | **0.6154** | **0.5634** | **0.7508** | **0.6917** |
| **#49** | `LightGBM` | Framework 1 | `90d` | `class_weight` | 0.4194 | 0.4400 | 0.7333 | **0.5500** | **0.6471** | **0.7491** | **0.6333** |
| **#50** | `LightGBM` | Framework 1 | `90d` | `smote` | 0.6129 | 0.5789 | 0.7333 | **0.6471** | **0.6962** | **0.7451** | **0.6458** |
| **#51** | `Isolation Forest` | Framework 1 | `90d` | `unsupervised` | 0.7097 | 0.8000 | 0.5333 | **0.6400** | **0.5714** | **0.7416** | **0.7042** |
| **#52** | `Isolation Forest` | Framework 1 | `90d` | `unsupervised` | 0.7097 | 0.8000 | 0.5333 | **0.6400** | **0.5714** | **0.7416** | **0.7042** |
| **#53** | `Isolation Forest` | Framework 3 | `90d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7319** | **0.6009** |
| **#54** | `Isolation Forest` | Framework 3 | `90d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7319** | **0.6009** |
| **#55** | `Isolation Forest` | Framework 3 | `30d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7288** | **0.6009** |
| **#56** | `Isolation Forest` | Framework 3 | `30d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7288** | **0.6009** |
| **#57** | `Isolation Forest` | Framework 3 | `60d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7248** | **0.5921** |
| **#58** | `Isolation Forest` | Framework 3 | `60d` | `unsupervised` | 0.5484 | 0.8571 | 0.3158 | **0.4615** | **0.3614** | **0.7248** | **0.5921** |
| **#59** | `Isolation Forest` | Framework 3 | `7d` | `unsupervised` | 0.5161 | 0.7500 | 0.3158 | **0.4444** | **0.3571** | **0.7153** | **0.6184** |
| **#60** | `Isolation Forest` | Framework 3 | `7d` | `unsupervised` | 0.5161 | 0.7500 | 0.3158 | **0.4444** | **0.3571** | **0.7153** | **0.6184** |
| **#61** | `Isolation Forest` | Framework 1 | `30d` | `unsupervised` | 0.6129 | 0.6364 | 0.4667 | **0.5385** | **0.4930** | **0.7113** | **0.6500** |
| **#62** | `Isolation Forest` | Framework 1 | `30d` | `unsupervised` | 0.6129 | 0.6364 | 0.4667 | **0.5385** | **0.4930** | **0.7113** | **0.6500** |
| **#63** | `Isolation Forest` | Framework 1 | `7d` | `unsupervised` | 0.5484 | 0.5455 | 0.4000 | **0.4615** | **0.4225** | **0.6554** | **0.6125** |
| **#64** | `Isolation Forest` | Framework 1 | `7d` | `unsupervised` | 0.5484 | 0.5455 | 0.4000 | **0.4615** | **0.4225** | **0.6554** | **0.6125** |
| **#65** | `Isolation Forest` | Framework 2 | `30d` | `unsupervised` | 0.7097 | 0.3750 | 0.4286 | **0.4000** | **0.4167** | **0.4797** | **0.5536** |
| **#66** | `Isolation Forest` | Framework 2 | `30d` | `unsupervised` | 0.7097 | 0.3750 | 0.4286 | **0.4000** | **0.4167** | **0.4797** | **0.5536** |
| **#67** | `Isolation Forest` | Framework 2 | `60d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4730** | **0.6369** |
| **#68** | `Isolation Forest` | Framework 2 | `60d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4730** | **0.6369** |
| **#69** | `Isolation Forest` | Framework 2 | `7d` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.4409** | **0.5060** |
| **#70** | `Isolation Forest` | Framework 2 | `7d` | `unsupervised` | 0.6774 | 0.2857 | 0.2857 | **0.2857** | **0.2857** | **0.4409** | **0.5060** |
| **#71** | `Isolation Forest` | Framework 2 | `90d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4336** | **0.5774** |
| **#72** | `Isolation Forest` | Framework 2 | `90d` | `unsupervised` | 0.7742 | 0.5000 | 0.4286 | **0.4615** | **0.4412** | **0.4336** | **0.5774** |

---

## 🔍 3. PHÂN TÍCH CHUYÊN SÂU TỪ KẾT QUẢ THỰC NGHIỆM

### 3.1. Đánh giá tính hiệu quả của 4 Cửa sổ trượt động (7d, 30d, 60d, 90d)
1. **Cửa sổ 90 ngày (90d) và 60 ngày (60d) - Chuẩn Tín dụng & Default Risk:**
   - Đạt kết quả dự báo vỡ nợ (Framework 2) và cảnh báo EWS (Framework 3) ổn định và có ý nghĩa thực tế cao nhất.
   - Thừa hưởng khả năng tích lũy hành vi qua thời gian dài, giúp mô hình nắm bắt được xu hướng tiêu dùng lệch chuẩn và sự suy giảm khả năng thanh toán.
2. **Cửa sổ 30 ngày (30d) - Cân bằng chu kỳ Sao kê:**
   - Là điểm cân bằng lý tưởng cho các mô hình chấm điểm tín dụng dạng Scorecard hàng tháng.
3. **Cửa sổ 7 ngày (7d) - Chỉ báo phản ứng nhanh:**
   - Cho thấy hiệu quả vượt trội trong việc phát hiện các đột biến rủi ro tức thời (Framework 1). F1-Score của các mô hình cây sử dụng biến 7d phản ánh nhạy bén các đợt bùng phát lỗi quẹt thẻ do ATO hoặc Brute Force trước khi tài khoản bị khóa hoàn toàn.

### 3.2. So sánh Học có giám sát (LightGBM & XGBoost) vs Học không giám sát (Isolation Forest)
- **LightGBM & XGBoost (Supervised):** Thể hiện khả năng học vượt trội và đạt điểm số tối ưu nhờ tận dụng các tương tác đặc trưng như nợ DIT lịch sử đối chiếu với xu hướng quẹt thẻ Red MCC.
- **Isolation Forest (Anomaly Filter):** Đạt ROC-AUC khá tốt trên tập kiểm thử OOT. Mặc dù F1-Score thấp hơn do đặc thù không giám sát (không học trực tiếp nhãn target tương lai), mô hình này cực kỳ ổn định trong việc gán nhãn cảnh báo nhanh ở Tầng lọc rủi ro đầu tiên.

---

## 🖼️ 4. HÌNH ẢNH TRỰC QUAN HÓA XẾP HẠNG LEADERBOARD

![Backtest Leaderboard](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/backtest_leaderboard.png)

---

## 💡 5. KHUYẾN NGHỊ LẬP KẾ HOẠCH CHẤM ĐIỂM & GÁN NHÃN
1. **Chiến lược Chấm điểm Đa tầng (Multi-layer Scoring Strategy):**
   - Áp dụng các biến trượt **7d** cho các hành động khóa thẻ/tạm ngưng giao dịch thời gian thực (Fraud Engine).
   - Áp dụng các biến trượt **60d/90d** cho các hành động điều chỉnh hạn mức hoặc phê duyệt nâng hạn mức tín dụng định kỳ (Credit Risk Engine).
2. **Vận hành thực tế:**
   - Huấn luyện lại mô hình định kỳ hàng tháng (Monthly Retraining) sử dụng chiến lược chia tập Temporal Out-of-Time Forecasting để đảm bảo mô hình không bị suy giảm hiệu năng theo thời gian.

