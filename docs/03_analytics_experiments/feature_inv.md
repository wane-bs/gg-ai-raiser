# 📋 SmartShield — Feature Inventory: Layer 2 Input

> **Trạng thái**: Kiểm kê tính đến phiên làm việc 2026-08-27  
> **Tập dữ liệu gốc**: `transactions_data` ∩ `cards_data` ∩ `users_data` (H2/2024, tập ACT)

---

## ✅ PARTITION A — Đặc trưng Nhân khẩu học & Tín dụng Tĩnh (Static Demographics)
> **Nguồn**: `users_data` | **Cell**: 1.1, 1.4, 1.5, 1.8 | **Loại**: Không phụ thuộc thời gian

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 1 | `current_age_2024` | int | Tuổi động chuẩn hóa về năm 2024 |
| 2 | `age_bracket` | cat | Khung tuổi 4 năm (e.g. `22-25`, `62-65`) |
| 3 | `credit_score` | int | Điểm tín dụng FICO tĩnh |
| 4 | `yearly_income_num` | float | Thu nhập hàng năm (đã parse `$`) |
| 5 | `total_debt_num` | float | Tổng nợ hiện tại |
| 6 | `dit` | float | **Debt-to-Income Ratio** $= \frac{\text{total\_debt}}{\text{yearly\_income}}$ |
| 7 | `gender` | cat | Giới tính (Male/Female) |
| 8 | `user_cluster` | int | Nhãn K-Means nhân khẩu học (k=4): Cụm 0 Cao tuổi / Cụm 1 Trẻ / Cụm 2 TB-Xấu / Cụm 3 Xuất sắc |

**Subtotal: 8 features**

---

## ✅ PARTITION B — Đặc trưng Thẻ Tín dụng Tĩnh (Card Profile)
> **Nguồn**: `cards_data` | **Cell**: 1.2, 1.2b | **Loại**: Per-card, không thay đổi theo thời gian

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 9 | `credit_limit_num` | float | Hạn mức tín dụng thẻ |
| 10 | `card_type` | cat | Credit / Debit / Debit (Prepaid) |
| 11 | `card_brand` | cat | Visa / Mastercard / Amex / Discover |
| 12 | `max_over_ratio` | float | $\frac{\max(\text{running\_balance})}{\text{credit\_limit}}$ — Biên độ vượt hạn mức lũy kế tối đa |
| 13 | `max_utilization_hist` | float | Tỷ lệ sử dụng hạn mức lịch sử cao nhất |

**Subtotal: 5 features**

---

## ✅ PARTITION C — Đặc trưng Giao dịch Tức thời (Transaction-level)
> **Nguồn**: `transactions_data` | **Cell**: 1.2, 1.2b | **Loại**: Per-transaction tại thời điểm t

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 14 | `amount_num` | float | Giá trị giao dịch (đã parse) |
| 15 | `amount_num_success` | float | Giá trị giao dịch thành công (= 0 nếu có lỗi) |
| 16 | `use_chip` | cat | Phương thức: Chip / Swipe / Online |
| 17 | `is_error` | int | Binary: có lỗi giao dịch (1/0) |
| 18 | `is_mcc_c1` | int | Binary: MCC thuộc **Red Cluster 1** (Chuyển tiền / Thuê xe) |
| 19 | `running_balance` | float | Dư nợ lũy kế tại thời điểm t (cumsum theo card_id) |
| 20 | `over_ratio` | float | $\frac{\text{running\_balance}}{\text{credit\_limit}}$ tại thời điểm t |

**Subtotal: 7 features**

---

## ✅ PARTITION D — Đặc trưng Trượt Lịch sử có Anti-Leakage (Rolling Features)
> **Nguồn**: `transactions_data` | **Cell**: 1.11, 1.12 | **Loại**: `.shift(1)` toàn bộ — không có data leakage

### D.1 — Cửa sổ 7 ngày
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 21 | `rolling_tx_cnt_7d` | float | Số GD trong 7 ngày trước (shift 1) |
| 22 | `rolling_error_cnt_7d` | float | Số lỗi trong 7 ngày trước |
| 23 | `rolling_mean_amount_7d` | float | Giá trị GD TB trong 7 ngày trước |
| 24 | `rolling_mcc_c1_cnt_7d` | float | Số GD Red MCC C1 trong 7 ngày trước |

### D.2 — Cửa sổ 30 ngày
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 25 | `rolling_tx_cnt_30d` | float | Số GD trong 30 ngày trước |
| 26 | `rolling_error_cnt_30d` | float | Số lỗi trong 30 ngày trước |
| 27 | `rolling_mean_amount_30d` | float | Giá trị GD TB trong 30 ngày trước |
| 28 | `rolling_mcc_c1_cnt_30d` | float | Số GD Red MCC C1 trong 30 ngày trước |

### D.3 — Cửa sổ 60 ngày
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 29 | `rolling_tx_cnt_60d` | float | Số GD trong 60 ngày trước |
| 30 | `rolling_error_cnt_60d` | float | Số lỗi trong 60 ngày trước |
| 31 | `rolling_mean_amount_60d` | float | Giá trị GD TB trong 60 ngày trước |
| 32 | `rolling_mcc_c1_cnt_60d` | float | Số GD Red MCC C1 trong 60 ngày trước |

### D.4 — Cửa sổ 90 ngày (Baseline)
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 33 | `rolling_tx_cnt_90d` | float | Số GD trong 90 ngày trước |
| 34 | `rolling_error_cnt_90d` | float | Số lỗi trong 90 ngày trước |
| 35 | `rolling_mean_amount_90d` | float | Giá trị GD TB trong 90 ngày trước |
| 36 | `rolling_mcc_c1_cnt_90d` | float | Số GD Red MCC C1 trong 90 ngày trước |

### D.5 — Đặc trưng Shift-1 trực tiếp (Previous transaction)
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 37 | `prev_is_error` | float | Lỗi của GD ngay trước |
| 38 | `prev_amount` | float | Giá trị GD ngay trước (thành công) |
| 39 | `prev_tx_indicator` | int | Binary: có GD ngay trước (1/0) |
| 40 | `prev_is_mcc_c1` | float | Red MCC C1 của GD ngay trước |

**Subtotal: 20 features (D.1+D.2+D.3+D.4+D.5)**

---

## ✅ PARTITION E — Đặc trưng Phân cụm MCC (MCC Cluster)
> **Nguồn**: `transactions_data` + KMeans (k=3 MCC) | **Cell**: 1.10 | **Loại**: Categorical signal về hành vi chi tiêu

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 41 | `mcc_cluster` | int | Cụm MCC: 0=Tiêu dùng nợ cao / 1=Rủi ro thanh khoản (Red) / 2=Phúc lợi nợ thấp |
| 42 | `is_mcc_c1` | int | *(Đã tính ở Partition C — đây là biến phái sinh từ `mcc_cluster`)* |

**Subtotal: 1 feature mới (mcc_cluster)**

---

## 🔶 PARTITION F — Đặc trưng Velocity & Gia tốc Giao dịch (Derived Ratio)
> **Nguồn**: Tính toán từ Rolling D | **Cell**: 1.12 | **Loại**: Cross-window comparison

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 43 | `rolling_velocity_7_30` | float | $\frac{\text{rolling\_tx\_cnt\_7d}}{\text{rolling\_tx\_cnt\_30d}}$ — Gia tốc 7d/30d |
| 44 | `rolling_velocity_30_90` | float | $\frac{\text{rolling\_tx\_cnt\_30d}}{\text{rolling\_tx\_cnt\_90d}}$ — Gia tốc 30d/90d |

**Subtotal: 2 features**

---

## 🔶 PARTITION G — Đặc trưng Không gian Địa lý & Kênh Giao dịch
> **Nguồn**: `transactions_data` | **Cell**: 1.2 (lọc NULL) | **Loại**: Contextual

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 45 | `has_merchant_location` | int | Binary: có `merchant_state` + `merchant_zip` (1=có) |
| 46 | `is_online_tx` | int | Binary: `use_chip == 'Online'` |
| 47 | `is_suspicious_geo` | int | Binary: Thẻ vật lý nhưng thiếu địa điểm POS |

**Subtotal: 3 features**

---

## ⏳ PARTITION H — Đặc trưng Phân cụm Vượt Hạn mức K-Means [PENDING — Chưa nạp chính thức]
> **Nguồn**: KMeans (k=4 tối ưu) trên tập thẻ Credit vượt hạn mức | **Cell**: 1.4c  
> **Trạng thái**: Đã tính toán & kiểm định, **CHƯA join vào feature matrix chính thức**

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| H1 | `overlimit_cluster_id` | int | Nhãn cụm K-Means vượt hạn mức [0,1,2,3] — k=4 tối ưu (Silhouette=0.156) |
| H2 | `overlimit_cluster_risk_tier` | int | Ordinal risk: 0=Accidental / 1=Medium / 2=High / 3=Bust-Out Fraud |
| H3 | `cluster_avg_over_ratio` | float | avg `max_over_ratio` của cụm mà thẻ thuộc về |
| H4 | `cluster_avg_dit` | float | avg `DIT` của cụm — gánh nặng nợ tập thể nhóm |
| H5 | `cluster_avg_credit_score` | float | avg Credit Score của cụm — chuẩn mực điểm nhóm |
| H6 | `indiv_vs_cluster_ratio` | float | $\frac{\text{card.max\_over\_ratio}}{\text{cluster.avg\_over\_ratio}}$ — Độ lệch cá nhân vs nhóm |
| H7 | `indiv_dit_vs_cluster` | float | $\frac{\text{card.dit}}{\text{cluster.avg\_dit}}$ — Nặng nợ hơn cả trung bình cụm của mình |

> [!WARNING]
> **Chưa join chính thức**: 7 features này cần được join vào `tx_h2_age` DataFrame (kết hợp qua `card_id → client_id`) trước khi nạp vào Layer 2. Cần thêm 1 cell code vào Cell 1.4c để thực hiện join này.

**Subtotal (Pending): 7 features**

---

## 📊 TỔNG KẾT

| Partition | Mô tả | Số đặc trưng | Trạng thái |
|:---:|:---|:---:|:---:|
| A | Nhân khẩu học & Tín dụng tĩnh | 8 | ✅ Active |
| B | Thẻ tín dụng tĩnh | 5 | ✅ Active |
| C | Giao dịch tức thời | 7 | ✅ Active |
| D | Rolling features (4 cửa sổ + shift-1) | 20 | ✅ Active |
| E | Phân cụm MCC | 1 | ✅ Active |
| F | Velocity & Gia tốc | 2 | ✅ Active |
| G | Địa lý & Kênh giao dịch | 3 | ✅ Active |
| **Tổng Active** | | **46** | ✅ |
| H | K-Means Vượt Hạn mức (PENDING) | 7 | ⏳ Pending |
| **Tổng Tất cả** | | **53** | |
