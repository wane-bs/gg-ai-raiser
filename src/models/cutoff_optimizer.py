"""
Module Dynamic Cut-Off & Scorecard Optimizer
Tầng 3A: Tối ưu hóa F-beta (beta=2) Score, PR-AUC và Dynamic Cut-off Scoring (CLV > CAC)
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, List
from sklearn.metrics import precision_recall_curve, auc, precision_score, recall_score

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
