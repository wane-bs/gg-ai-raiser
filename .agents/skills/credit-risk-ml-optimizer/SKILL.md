---
name: credit-risk-ml-optimizer
description: >-
  Hướng dẫn huấn luyện, tinh chỉnh siêu tham số và tối ưu hóa chỉ số F-beta (beta=2) & PR-AUC cho mô hình xếp hạng tín dụng.
---

# Credit Risk Model Optimization Guide

Skill này hướng dẫn phương pháp thiết lập hàm tối ưu, huấn luyện và tinh chỉnh siêu tham số mô hình Machine Learning (LightGBM/XGBoost) nhằm giải quyết đặc thù mất cân bằng dữ liệu trong phát hiện trốn nợ/nợ xấu.

---

## 1. Cơ sở Toán học và Chỉ số Tối ưu

Trong bài toán phát hiện hành vi trốn nợ tín dụng, hậu quả của việc bỏ sót (False Negative - cho vay nhầm khách trốn nợ) lớn hơn rất nhiều so với cảnh báo nhầm (False Positive - từ chối nhầm khách tốt). Do đó, chỉ số tối ưu cốt lõi được định nghĩa như sau:

### Chỉ số $F_\beta$ Score ($\beta=2$):
$$F_2 = 5 \times \frac{\text{Precision} \times \text{Recall}}{4 \times \text{Precision} + \text{Recall}}$$

Chỉ số này đặt trọng số cho Recall gấp 2 lần so với Precision.

### Chỉ số PR-AUC (Precision-Recall Area Under Curve):
Do tập dữ liệu mất cân bằng nghiêm trọng (tỷ lệ nợ xấu thường < 10%), đường cong ROC-AUC có thể cho kết quả quá lạc quan. Đường cong PR-AUC phản ánh chính xác hiệu năng của mô hình trên nhóm thiểu số (Default).

---

## 2. Huấn luyện LightGBM Tối ưu Imbalance

### Kịch bản cấu hình tham số LightGBM:
- `scale_pos_weight`: Tỷ lệ nghịch giữa mẫu đa số và mẫu thiểu số (ví dụ: `sum(negative) / sum(positive)`).
- `is_unbalance`: Thiết lập `True` để LightGBM tự động cân bằng trọng số (không dùng chung với `scale_pos_weight`).
- Thiết lập Early Stopping dựa trên chỉ số PR-AUC (`aucpr`) hoặc F2-score tùy chỉnh.

### Hàm tính F-beta custom cho LightGBM:
```python
import numpy as np
from sklearn.metrics import precision_recall_curve

def lgb_f2_score(y_pred, train_data):
    y_true = train_data.get_label()
    # Chuyển đổi xác suất dự báo sang nhãn nhị phân dựa trên ngưỡng tối ưu F2
    precisions, recalls, thresholds = precision_recall_curve(y_true, y_pred)
    
    # Tính F2 ứng với từng ngưỡng
    f2_scores = (5 * precisions * recalls) / (4 * precisions + recalls + 1e-5)
    best_idx = np.argmax(f2_scores)
    
    return 'f2_score', f2_scores[best_idx], True
```

---

## 3. Quy trình Đánh giá chéo (Cross-Validation)

Để ngăn ngừa rò rỉ dữ liệu chuỗi thời gian hoặc trùng lặp ID:
1. **Stratified K-Fold**: Giữ nguyên tỷ lệ nhãn mục tiêu `TARGET` trên mỗi Fold.
2. **Out-of-Fold (OOF) Predictions**: Lưu trữ giá trị dự báo OOF của toàn bộ tập huấn luyện để đánh giá hiệu năng tổng thể và phục vụ mô hình Ensemble sau này.
3. **Mã mẫu Cross-Validation**:
```python
from sklearn.model_selection import StratifiedKFold
import lightgbm as lgb

def train_cv_model(X, y, params):
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    oof_preds = np.zeros(len(X))
    
    for fold, (train_idx, val_idx) in enumerate(skf.split(X, y)):
        X_train, y_train = X.iloc[train_idx], y.iloc[train_idx]
        X_val, y_val = X.iloc[val_idx], y.iloc[val_idx]
        
        train_dataset = lgb.Dataset(X_train, label=y_train)
        val_dataset = lgb.Dataset(X_val, label=y_val, reference=train_dataset)
        
        model = lgb.train(
            params,
            train_dataset,
            valid_sets=[val_dataset],
            feval=lgb_f2_score,
            callbacks=[lgb.early_stopping(50)]
        )
        oof_preds[val_idx] = model.predict(X_val)
        
    return oof_preds
```
