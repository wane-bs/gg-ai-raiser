# BÁO CÁO KẾT QUẢ THỬ NGHIỆM BACKTEST MÔ HÌNH MACHINE LEARNING
## Phân Tích & So Sánh Tối Ưu Cho Bài Toán eKYC Risk & Fraud Detection

---

## 🏆 1. TỔNG QUAN KẾT QUẢ VÀ MÔ HÌNH HIỆU QUẢ NHẤT
* 🥇 **Mô hình hiệu quả nhất:** **`XGBoost`**
* 📊 **Khung logic ứng dụng:** Framework 2
* ✂️ **Chiến lược chia tập:** `user_time`
* ⚖️ **Phương pháp xử lý mất cân bằng:** `class_weight`
* 🎯 **Chỉ số F1-Score đạt được:** **1.0000**
* 📈 **Chỉ số ROC-AUC:** **1.0000**

## 📊 2. BẢNG XẾP HẠNG LEADERBOARD TOÀN BỘ CÁC THỬ NGHIỆM
| Thứ hạng | Mô hình | Khung Logic | Chia tập | Xử lý mất cân bằng | F1-Score | ROC-AUC |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: |
| **#1** | `XGBoost` | Framework 2 | `user_time` | `class_weight` | **1.0000** | **1.0000** |
| **#2** | `LightGBM` | Framework 2 | `user_time` | `smote` | **1.0000** | **1.0000** |
| **#3** | `XGBoost` | Framework 2 | `user_time` | `smote` | **1.0000** | **1.0000** |
| **#4** | `LightGBM` | Framework 1 | `user_time` | `smote` | **1.0000** | **1.0000** |
| **#5** | `LightGBM` | Framework 2 | `user_time` | `class_weight` | **1.0000** | **1.0000** |
| **#6** | `LightGBM` | Framework 1 | `tx_time` | `smote` | **0.9981** | **1.0000** |
| **#7** | `XGBoost` | Framework 1 | `tx_time` | `smote` | **0.9981** | **1.0000** |
| **#8** | `XGBoost` | Framework 1 | `tx_time` | `class_weight` | **0.9981** | **1.0000** |
| **#9** | `LightGBM` | Framework 1 | `tx_time` | `class_weight` | **0.9972** | **1.0000** |
| **#10** | `LightGBM` | Framework 1 | `user_time` | `class_weight` | **0.8889** | **1.0000** |
| **#11** | `XGBoost` | Framework 1 | `user_time` | `smote` | **0.8889** | **1.0000** |
| **#12** | `XGBoost` | Framework 1 | `user_time` | `class_weight` | **0.8889** | **0.9945** |
| **#13** | `Isolation Forest` | Framework 1 | `tx_time` | `unsupervised` | **0.4328** | **0.9695** |
| **#14** | `Isolation Forest` | Framework 1 | `tx_time` | `unsupervised` | **0.4328** | **0.9695** |
| **#15** | `Isolation Forest` | Framework 2 | `user_time` | `unsupervised` | **0.0000** | **0.7826** |
| **#16** | `Isolation Forest` | Framework 2 | `user_time` | `unsupervised` | **0.0000** | **0.7826** |
| **#17** | `Isolation Forest` | Framework 1 | `user_time` | `unsupervised` | **0.0000** | **0.6478** |
| **#18** | `Isolation Forest` | Framework 1 | `user_time` | `unsupervised` | **0.0000** | **0.6478** |
| **#19** | `LightGBM` | Framework 3 | `user_time` | `class_weight` | **0.0000** | **0.5000** |
| **#20** | `XGBoost` | Framework 3 | `user_time` | `class_weight` | **0.0000** | **0.5000** |
| **#21** | `Isolation Forest` | Framework 3 | `user_time` | `unsupervised` | **0.0000** | **0.5000** |
| **#22** | `LightGBM` | Framework 3 | `user_time` | `smote` | **0.0000** | **0.5000** |
| **#23** | `XGBoost` | Framework 3 | `user_time` | `smote` | **0.0000** | **0.5000** |
| **#24** | `Isolation Forest` | Framework 3 | `user_time` | `unsupervised` | **0.0000** | **0.5000** |
