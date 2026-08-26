"""
Module Dynamic Cut-Off & Scorecard Optimizer
Tầng 3A: Tối ưu hóa F-beta (beta=2) Score, PR-AUC và Dynamic Cut-off Scoring (CLV > CAC)
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, List
from sklearn.metrics import precision_recall_curve, auc, precision_score, recall_score, roc_curve
from sklearn.tree import DecisionTreeClassifier

class CutoffOptimizer:
    """
    Tối ưu hóa ngưỡng phân loại rủi ro (Cut-off Calibration):
    1. Tối ưu hóa chỉ số F2-score (đặt trọng số Recall gấp 2 lần Precision)
    2. Tính toán diện tích dưới đường cong PR-AUC (Precision-Recall AUC)
    3. Phân tầng rủi ro 3 mức (HIGH / MEDIUM / LOW) thỏa mãn bài toán kinh tế CLV > CAC
    """

    @staticmethod
    def calculate_f2_score(precision: float, recall: float) -> float:
        """
        Tính F2 score: F_2 = 5 * (P * R) / (4 * P + R)
        """
        if (4 * precision + recall) <= 0:
            return 0.0
        return (5.0 * precision * recall) / (4.0 * precision + recall)

    @classmethod
    def find_optimal_f2_threshold(
        cls,
        y_true: np.ndarray,
        y_scores: np.ndarray
    ) -> Dict[str, Any]:
        """
        Tìm ngưỡng xác suất tối ưu hóa F2-score trên tập kiểm thử / out-of-fold.
        """
        precisions, recalls, thresholds = precision_recall_curve(y_true, y_scores)
        pr_auc = auc(recalls, precisions)

        f2_scores = []
        for p, r in zip(precisions[:-1], recalls[:-1]):
            f2 = cls.calculate_f2_score(p, r)
            f2_scores.append(f2)

        f2_scores = np.array(f2_scores)
        if len(f2_scores) == 0:
            return {
                "optimal_threshold": 0.5,
                "best_f2_score": 0.0,
                "precision": 0.0,
                "recall": 0.0,
                "pr_auc": float(pr_auc)
            }

        best_idx = int(np.argmax(f2_scores))
        best_threshold = float(thresholds[best_idx])
        best_f2 = float(f2_scores[best_idx])

        return {
            "optimal_threshold": round(best_threshold, 4),
            "best_f2_score": round(best_f2, 4),
            "precision": round(float(precisions[best_idx]), 4),
            "recall": round(float(recalls[best_idx]), 4),
            "pr_auc": round(float(pr_auc), 4)
        }

    @classmethod
    def calibrate_business_tiers(
        cls,
        probability: float,
        high_risk_threshold: float = 0.70,
        medium_risk_threshold: float = 0.35,
        clv: float = 500.0, # Customer Lifetime Value ($)
        cac: float = 120.0  # Customer Acquisition Cost ($)
    ) -> Dict[str, Any]:
        """
        Xác định phân tầng rủi ro và khuyến nghị chính sách:
        - HIGH RISK (prob >= high_risk_threshold): Chặn / Khóa thẻ / Thẩm định thủ công
        - MEDIUM RISK (medium_risk_threshold <= prob < high_risk_threshold): Yêu cầu eKYC liveness / Giảm hạn mức
        - LOW RISK (prob < medium_risk_threshold): Tự động phê duyệt (Straight-Through Processing)
        """
        # Đảm bảo bài toán kinh tế CLV > CAC được duy trì
        economic_margin = clv - cac
        
        if probability >= high_risk_threshold:
            risk_tier = "HIGH"
            action = "FREEZE_OUTGOING_TXN_AND_ESCALATE_FRAUD_OPS"
        elif probability >= medium_risk_threshold:
            risk_tier = "MEDIUM"
            action = "TRIGGER_STEP_UP_EKYC_LIVENESS"
        else:
            risk_tier = "LOW"
            action = "AUTO_APPROVE_STRAIGHT_THROUGH"

        return {
            "risk_score": round(probability, 4),
            "risk_tier": risk_tier,
            "recommended_action": action,
            "economic_viability": {
                "clv": clv,
                "cac": cac,
                "net_customer_value": economic_margin,
                "is_profitable": economic_margin > 0
            }
        }

    @classmethod
    def compare_static_baselines(
        cls,
        df: pd.DataFrame,
        feature: str,
        target: str,
        cost_ratio: float = 10.0
    ) -> Dict[str, Any]:
        """
        So sánh 4 phương pháp xác định ngưỡng tối ưu cho một biến tĩnh (feature) đối chiếu với nhãn đích (target):
        1. CART Decision Tree (depth=1)
        2. Youden's J Index (ROC)
        3. Weight of Evidence (WoE) Turning Point
        4. Asymmetric Cost Minimization
        """
        df_clean = df[[feature, target]].dropna()
        X = df_clean[[feature]].values
        y = df_clean[target].values

        if len(df_clean) == 0:
            return {}

        results = {}

        # 1. CART Decision Tree (depth=1)
        dt = DecisionTreeClassifier(max_depth=1, random_state=42)
        dt.fit(X, y)
        threshold_cart = dt.tree_.threshold[0]
        results["CART"] = round(float(threshold_cart), 4)

        # 2. Youden's J Index (ROC)
        percentiles = np.percentile(X, np.linspace(1, 99, 100))
        best_j = -1.0
        best_t_youden = percentiles[0]
        
        # Determine direction: correlation between feature and target
        corr = pd.Series(X.flatten()).corr(pd.Series(y))
        greater_is_bad = corr > 0

        for t in percentiles:
            if greater_is_bad:
                y_pred = (X.flatten() >= t).astype(int)
            else:
                y_pred = (X.flatten() <= t).astype(int)
            
            tp = np.sum((y == 1) & (y_pred == 1))
            fn = np.sum((y == 1) & (y_pred == 0))
            fp = np.sum((y == 0) & (y_pred == 1))
            tn = np.sum((y == 0) & (y_pred == 0))
            
            sensitivity = tp / (tp + fn) if (tp + fn) > 0 else 0
            specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
            j = sensitivity + specificity - 1.0
            if j > best_j:
                best_j = j
                best_t_youden = t
        results["Youden_ROC"] = round(float(best_t_youden), 4)

        # 3. WoE Binning Turning Point
        try:
            df_clean['bin'] = pd.qcut(df_clean[feature], q=10, duplicates='drop')
            agg = df_clean.groupby('bin', observed=False).agg(
                total=(target, 'count'),
                bad=(target, 'sum')
            )
            agg['good'] = agg['total'] - agg['bad']
            total_good = agg['good'].sum()
            total_bad = agg['bad'].sum()
            agg['pct_good'] = agg['good'] / total_good if total_good > 0 else 0
            agg['pct_bad'] = agg['bad'] / total_bad if total_bad > 0 else 0
            agg['woe'] = np.log((agg['pct_good'] + 1e-5) / (agg['pct_bad'] + 1e-5))
            
            bad_bins = agg[agg['woe'] < 0]
            if not bad_bins.empty:
                first_bad_bin = bad_bins.index[0]
                results["WoE_Binning"] = round(float(first_bad_bin.left), 4)
            else:
                results["WoE_Binning"] = round(float(np.median(X)), 4)
        except Exception:
            results["WoE_Binning"] = round(float(np.median(X)), 4)

        # 4. Asymmetric Cost Minimization (C_FN = cost_ratio, C_FP = 1)
        best_cost = float('inf')
        best_t_cost = percentiles[0]
        for t in percentiles:
            if greater_is_bad:
                y_pred = (X.flatten() >= t).astype(int)
            else:
                y_pred = (X.flatten() <= t).astype(int)
            
            fn = np.sum((y == 1) & (y_pred == 0))
            fp = np.sum((y == 0) & (y_pred == 1))
            cost = cost_ratio * fn + 1.0 * fp
            if cost < best_cost:
                best_cost = cost
                best_t_cost = t
        results["Asymmetric_Cost"] = round(float(best_t_cost), 4)

        return results
