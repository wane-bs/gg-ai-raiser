---
name: fintech-data-pipeline
description: >-
  Hướng dẫn xây dựng và tiền xử lý data pipeline cho dữ liệu tín dụng UCI Credit Card và Home Credit Default Risk.
---

# Fintech Data Pipeline & Feature Engineering Guide

Skill này hướng dẫn quy trình nạp, tiền xử lý và thiết kế đặc trưng (feature engineering) cho bài toán đánh giá rủi ro tín dụng và phát hiện hành vi trốn nợ trong dự án `ai-riser`.

---

## 1. Tiền xử lý Dữ liệu Chuỗi Thời gian (UCI Credit Card Dataset)

UCI dataset chứa chuỗi lịch sử thanh toán 6 tháng từ `PAY_0` (tháng 9) đến `PAY_6` (tháng 4). 

### Nguyên tắc xử lý chuỗi PAY:
- Các giá trị biểu thị trạng thái trễ hạn:
  - `-2`: Không tiêu dùng / dư nợ bằng 0.
  - `-1`: Thanh toán đầy đủ.
  - `0`: Thanh toán tối thiểu (revolving credit).
  - `1`, `2`, ..., `9`: Số tháng trễ hạn thanh toán.
- **Biến đổi đặc trưng chuỗi thời gian**:
  - `PAY_TREND`: Xu hướng trễ hạn (ví dụ: `PAY_0 - PAY_6`). Xu hướng dương thể hiện hành vi ngày càng tệ đi.
  - `PAY_MAX`: Số tháng trễ hạn tối đa trong vòng 6 tháng.
  - `PAY_MEAN`: Giá trị trễ hạn trung bình.

### Trích xuất mã mẫu (Python/Pandas):
```python
import pandas as pd
import numpy as np

def preprocess_uci_features(df: pd.DataFrame) -> pd.DataFrame:
    pay_cols = [f'PAY_{i}' for i in [0, 2, 3, 4, 5, 6]] # PAY_1 thường bị khuyết hoặc tương đương PAY_0
    pay_cols = [col for col in pay_cols if col in df.columns]
    
    # 1. Trích xuất đặc trưng thống kê trên chuỗi PAY
    df['pay_max'] = df[pay_cols].max(axis=1)
    df['pay_mean'] = df[pay_cols].mean(axis=1)
    df['pay_std'] = df[pay_cols].std(axis=1).fillna(0)
    
    # 2. Tính xu hướng biến đổi thanh toán gần đây so với quá khứ
    if 'PAY_0' in df.columns and 'PAY_6' in df.columns:
        df['pay_trend'] = df['PAY_0'] - df['PAY_6']
    
    # 3. Tính tỷ lệ dư nợ trên hạn mức (Bill Amount to Limit Balance)
    bill_cols = [f'BILL_AMT{i}' for i in range(1, 7)]
    for i, col in enumerate(bill_cols, start=1):
        if col in df.columns and 'LIMIT_BAL' in df.columns:
            df[f'bill_ratio_{i}'] = df[col] / (df['LIMIT_BAL'] + 1e-5)
            
    return df
```

---

## 2. Tiền xử lý Dữ liệu Quy mô lớn (Home Credit Default Risk)

Home Credit dataset có kích thước ~14.1 GB với hàng trăm bảng liên kết.

### Nguyên tắc xử lý:
1. **Memory Optimization**: Sử dụng kiểu dữ liệu tối ưu (`float32`, `int32` thay vì `float64`, `int64`) để tránh tràn RAM.
2. **Feature Aggregation**: Thực hiện kết hợp (Aggregation) dữ liệu từ các bảng phụ (`bureau.csv`, `previous_application.csv`, `installments_payments.csv`) về bảng chính `application_train.csv` qua `SK_ID_CURR`.
3. **Mã mẫu Aggregation**:
```python
def aggregate_installments(installments_df: pd.DataFrame) -> pd.DataFrame:
    # Tính số ngày trễ hạn thực tế của mỗi kỳ thanh toán
    installments_df['dpd'] = (installments_df['DAYS_ENTRY_PAYMENT'] - installments_df['DAYS_INSTALMENT']).clip(lower=0)
    # Tính số tiền thiếu hụt
    installments_df['amount_underpay'] = (installments_df['AMT_INSTALMENT'] - installments_df['AMT_PAYMENT']).clip(lower=0)
    
    agg_rules = {
        'dpd': ['max', 'mean', 'sum'],
        'amount_underpay': ['max', 'mean', 'sum'],
        'NUM_INSTALMENT_VERSION': ['nunique']
    }
    
    agg_df = installments_df.groupby('SK_ID_CURR').agg(agg_rules)
    agg_df.columns = [f'inst_{col[0]}_{col[1]}' for col in agg_df.columns]
    return agg_df.reset_index()
```

---

## 3. Quy trình Kiểm tra Chất lượng Dữ liệu (Pipeline Validation)

Mỗi pipeline nạp dữ liệu tại `src/data` cần kiểm tra:
- Không bị rò rỉ thông tin (Data Leakage): Đặc trưng mục tiêu (`TARGET`/`default`) không được sử dụng trực tiếp hoặc gián tiếp để tạo ra các đặc trưng độc lập.
- Kiểm tra tỷ lệ khuyết thiếu (Null Ratio): Loại bỏ các cột có tỷ lệ Null > 60% trừ khi đó là các đặc trưng quan trọng được xử lý bằng các mô hình hỗ trợ Null tự nhiên như LightGBM.
