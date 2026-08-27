# 📋 SmartShield — Feature Inventory: Layer 2 Input

> **Trạng thái**: Cập nhật phiên 2026-08-27 (Post-Backtest Expansion)
> **Tập dữ liệu gốc**: `transactions_data` ∩ `cards_data` ∩ `users_data` (H1+H2/2024, tập ACT)
> **Notebook backtest**: `notebooks/02_feature_backtest.ipynb`

---

## ✅ PARTITION A — Đặc trưng Nhân khẩu học & Tín dụng Tĩnh (Static Demographics)
> **Nguồn**: `users_data` | **Cell**: 1.1, 1.4, 1.5, 1.8 | **Loại**: Không phụ thuộc thời gian

| # | Feature | Kiểu | Mô tả | Model |
|:---:|:---|:---:|:---|:---:|
| 1 | `current_age_2024` | int | Tuổi động chuẩn hóa về năm 2024 | ❌ Analysis-only |
| 2 | `age_bracket` | cat | Khung tuổi 4 năm (e.g. `22-25`, `62-65`) | ❌ Analysis-only |
| 3 | `credit_score` | int | Điểm tín dụng FICO tĩnh | ✅ |
| 4 | `yearly_income_num` | float | Thu nhập hàng năm (đã parse `$`) | ✅ |
| 5 | `total_debt_num` | float | Tổng nợ hiện tại | ✅ |
| 6 | `dit` | float | **Debt-to-Income Ratio** $= \frac{\text{total\_debt}}{\text{yearly\_income}}$ | ✅ |
| 7 | `gender` | cat | Giới tính (Male/Female) | ❌ Analysis-only |
| 8 | `user_cluster` | int | Nhãn K-Means nhân khẩu học (k=4) | ✅ |

> [!WARNING]
> **Fairness Exclusion (Cell 2.0):** `current_age_2024`, `age_bracket`, `gender` bị **DROP khỏi feature matrix ML** sau khi dùng cho EDA/Clustering analysis. Chỉ còn 5 features được nạp vào model.

**Subtotal Active cho Model: 5 features (sau khi loại 3 fairness)**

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

| # | Feature | Kiểu | Mô tả | Rolling |
|:---:|:---|:---:|:---|:---:|
| 14 | `amount_num` | float | Giá trị giao dịch (đã parse) | ✅ D+F |
| 15 | `amount_num_success` | float | Giá trị giao dịch thành công (= 0 nếu có lỗi) | ✅ D+F |
| 16 | `use_chip` | cat | Phương thức: Chip / Swipe / Online | ❌ |
| 17 | `is_error` | int | Binary: có lỗi giao dịch (1/0) | ✅ D+F |
| 18 | `is_mcc_c1` | int | Binary: MCC thuộc **Red Cluster 1** | ✅ D+F |
| 19 | `running_balance` | float | Dư nợ lũy kế tại thời điểm t | ✅ D+F |
| 20 | `over_ratio` | float | $\frac{\text{running\_balance}}{\text{credit\_limit}}$ tại t | ✅ D+F |

> [!NOTE]
> `use_chip` được loại khỏi rolling (categorical). 6 features còn lại được đưa vào PARTITION D+F expansion với `.shift(1)` anti-leakage.

**Subtotal: 7 features (6 dùng cho rolling, 1 bị loại khỏi rolling)**

---

## ✅ PARTITION D — Đặc trưng Trượt Lịch sử có Anti-Leakage (Rolling Features)
> **Nguồn**: `transactions_data` | **Cell**: 1.11, 1.12, **2.1** | **Loại**: `.shift(1)` toàn bộ — không có data leakage

### D.1–D.4 — Original (4 metrics × 4 windows = 16 features)
| # | Feature Pattern | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 21-36 | `rolling_{metric}_{W}d` | float | 4 metrics × {7d,30d,60d,90d} = 16 rolling features |

Metrics: `tx_cnt`, `error_cnt`, `mean_amount`, `mcc_c1_cnt`

### D.5 — Đặc trưng Shift-1 trực tiếp (Previous transaction)
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 37 | `prev_is_error` | float | Lỗi của GD ngay trước |
| 38 | `prev_amount` | float | Giá trị GD ngay trước (thành công) |
| 39 | `prev_tx_indicator` | int | Binary: có GD ngay trước (1/0) |
| 40 | `prev_is_mcc_c1` | float | Red MCC C1 của GD ngay trước |

### D.6–D.9 — **[MỚI]** C-features Expanded (6 C-features × 4 windows × 3 agg_sets)
> **Cell**: 2.1 | **Anti-leakage**: `.shift(1)` trước rolling

| Pattern Tên | Formula | Agg Set | Số features |
|:---|:---|:---:|:---:|
| `c_{feat}_{W}d_sum_agg1` | `.shift(1).rolling(W).sum()` | agg1 | 24 |
| `c_{feat}_{W}d_mean_agg1` | `.shift(1).rolling(W).mean()` | agg1 | 24 |
| `c_{feat}_{W}d_sum_agg2` | `.shift(1).rolling(W).sum()` | agg2 | 24 |
| `c_{feat}_{W}d_mean_agg2` | `.shift(1).rolling(W).mean()` | agg2 | 24 |
| `c_{feat}_{W}d_std_agg2` | `.shift(1).rolling(W).std()` | agg2 | 24 |
| `c_{feat}_{W}d_max_agg2` | `.shift(1).rolling(W).max()` | agg2 | 24 |
| `c_{feat}_{W}d_sum_agg3` | `.shift(1).rolling(W).sum()` | agg3 | 24 |

**C-features**: `amount_num`, `amount_num_success`, `is_error`, `is_mcc_c1`, `running_balance`, `over_ratio`
**Windows**: {7d, 30d, 60d, 90d}

**Subtotal D.6-D.9 (backtest pool): 168 features — best agg_set được chọn sau backtest**

---

## ✅ PARTITION E — Đặc trưng Phân cụm MCC (MCC Cluster)
> **Nguồn**: `transactions_data` + KMeans (k=3 MCC) | **Cell**: 1.10 | **Loại**: Categorical signal về hành vi chi tiêu

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 41 | `mcc_cluster` | int | Cụm MCC: 0=Tiêu dùng nợ cao / 1=Rủi ro thanh khoản (Red) / 2=Phúc lợi nợ thấp |

**Subtotal: 1 feature**

---

## 🔶 PARTITION F — Đặc trưng Velocity & Gia tốc Giao dịch (Derived Ratio)
> **Nguồn**: Tính toán từ Rolling D | **Cell**: 1.12, **2.1** | **Loại**: Cross-window comparison

### F.1 — Original Velocity (2 features)
| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 42 | `rolling_velocity_7_30` | float | $\frac{\text{rolling\_tx\_cnt\_7d}}{\text{rolling\_tx\_cnt\_30d}}$ — Gia tốc 7d/30d |
| 43 | `rolling_velocity_30_90` | float | $\frac{\text{rolling\_tx\_cnt\_30d}}{\text{rolling\_tx\_cnt\_90d}}$ — Gia tốc 30d/90d |

### F.2 — **[MỚI]** Expanded C-feature Velocity
> Velocity cho `amount_num`, `running_balance`, `over_ratio` × 2 cross-windows × 3 agg_sets

Pattern: `vel_{7_30|30_90}_{feat}_{agg_fn}_{agg_set_name}`

**Subtotal F.2 (backtest pool): ~36 velocity features — best agg_set được chọn sau backtest**

---

## 🔶 PARTITION G — Đặc trưng Không gian Địa lý & Kênh Giao dịch
> **Nguồn**: `transactions_data` | **Cell**: 1.2 (lọc NULL) | **Loại**: Contextual

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| 44 | `has_merchant_location` | int | Binary: có `merchant_state` + `merchant_zip` (1=có) |
| 45 | `is_online_tx` | int | Binary: `use_chip == 'Online'` |
| 46 | `is_suspicious_geo` | int | Binary: Thẻ vật lý nhưng thiếu địa điểm POS |

**Subtotal: 3 features**

---

## ✅ PARTITION H — Đặc trưng Phân cụm Vượt Hạn mức K-Means [JOINED — Cell 2.0]
> **Nguồn**: KMeans (k=4) trên tập thẻ Credit vượt hạn mức | **Cell**: 1.4c, **2.0**
> **Trạng thái**: ✅ **Join chính thức** trong Cell 2.0 qua `card_id → client_id`

| # | Feature | Kiểu | Mô tả |
|:---:|:---|:---:|:---|
| H1 | `overlimit_cluster_id` | int | Nhãn cụm K-Means vượt hạn mức [0,1,2,3] — k=4 |
| H2 | `overlimit_cluster_risk_tier` | int | Ordinal risk: 0=Accidental / 1=Medium / 2=High / 3=Bust-Out |
| H3 | `cluster_avg_over_ratio` | float | avg `max_over_ratio` của cụm |
| H4 | `cluster_avg_dit` | float | avg `DIT` của cụm |
| H5 | `cluster_avg_credit_score` | float | avg Credit Score của cụm |
| H6 | `indiv_vs_cluster_ratio` | float | $\frac{\text{card.max\_over\_ratio}}{\text{cluster.avg\_over\_ratio}}$ |
| H7 | `indiv_dit_vs_cluster` | float | $\frac{\text{card.dit}}{\text{cluster.avg\_dit}}$ |

**Subtotal: 7 features (Active từ Cell 2.0)**

---

## 📊 TỔNG KẾT

| Partition | Mô tả | Features cho Model | Features Analysis-only | Trạng thái |
|:---:|:---|:---:|:---:|:---:|
| A | Nhân khẩu học & Tín dụng tĩnh | 5 | 3 (fairness) | ✅ Active |
| B | Thẻ tín dụng tĩnh | 5 | 0 | ✅ Active |
| C | Giao dịch tức thời | 6 (rolling) +1 (use_chip, non-rolling) | 0 | ✅ Active |
| D | Rolling features (4 cửa sổ + shift-1) — Original | 20 | 0 | ✅ Active |
| D.6-9 | **[MỚI]** C-in-D Rolling (backtest pool) | TBD (best agg_set) | 0 | 🔬 Backtest |
| E | Phân cụm MCC | 1 | 0 | ✅ Active |
| F | Velocity & Gia tốc | 2+expanded | 0 | ✅ Active |
| G | Địa lý & Kênh giao dịch | 3 | 0 | ✅ Active |
| H | K-Means Vượt Hạn mức | 7 | 0 | ✅ **Joined** |
| **Tổng Active** | | **~48 (base)** | **3** | ✅ |
| **Pool Backtest** | D.6-9 + F.2 expanded | ~204 | 0 | 🔬 |

> [!NOTE]
> **Scope dữ liệu backtest**: H1+H2/2024 (46,147 transactions, ~45MB) — verified safe
> **Notebook**: `notebooks/02_feature_backtest.ipynb` — chạy Cell 2.0→2.4 để xác định best feature set
