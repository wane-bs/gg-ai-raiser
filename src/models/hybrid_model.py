"""
Module Hybrid Predictive Risk Model
Tầng 3A: Hybrid Predictive Engine (Supervised LightGBM/XGBoost + Unsupervised Isolation Forest)
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Tuple, Optional, List
from sklearn.ensemble import IsolationForest
import lightgbm as lgb

class HybridRiskModel:
    """
    Mô hình Hybrid kết hợp:
    1. Supervised Learning (LightGBM): Dự báo xác suất trốn nợ / gian lận dựa trên nhãn lịch sử
    2. Unsupervised Learning (Isolation Forest): Phát hiện các mẫu hành vi dị biệt chưa từng thấy trong quá khứ
    """

    def __init__(
        self,
        supervised_weight: float = 0.75,
        anomaly_weight: float = 0.25,
        random_state: int = 42
    ):
        self.supervised_weight = supervised_weight
        self.anomaly_weight = anomaly_weight
        self.random_state = random_state
        self.lgb_model: Optional[lgb.Booster] = None
        self.isolation_forest = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=random_state
        )
        self.feature_names: List[str] = []

    def fit(
        self,
        X: pd.DataFrame,
        y: pd.Series,
        lgb_params: Optional[Dict[str, Any]] = None,
        num_boost_round: int = 100
    ) -> "HybridRiskModel":
        """
        Huấn luyện đồng thời LightGBM và Isolation Forest.
        """
        self.feature_names = list(X.columns)
        
        # 1. Huấn luyện Unsupervised Isolation Forest
        self.isolation_forest.fit(X)

        # 2. Huấn luyện Supervised LightGBM
        if lgb_params is None:
            lgb_params = {
                "objective": "binary",
                "metric": "binary_logloss",
                "boosting_type": "gbdt",
                "learning_rate": 0.05,
                "num_leaves": 31,
                "is_unbalance": True,
                "random_state": self.random_state,
                "verbose": -1
            }
        
        train_data = lgb.Dataset(X, label=y)
        self.lgb_model = lgb.train(
            lgb_params,
            train_data,
            num_boost_round=num_boost_round
        )
        return self

    def predict_risk(self, X: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Dự báo điểm rủi ro Hybrid:
        Returns:
            (hybrid_score, supervised_prob, anomaly_score)
        """
        if self.lgb_model is None:
            # Fallback nếu chưa fit model cụ thể
            n_samples = len(X)
            return np.zeros(n_samples), np.zeros(n_samples), np.zeros(n_samples)

        # 1. Supervised probability [0, 1]
        supervised_prob = self.lgb_model.predict(X)

        # 2. Unsupervised Anomaly score: decision_function trả về giá trị âm cho anomaly, chuyển sang thang [0, 1]
        raw_anomaly = self.isolation_forest.decision_function(X)
        # Chuyển raw score sang xác suất anomaly (giá trị càng nhỏ thì càng bất thường)
        min_score, max_score = raw_anomaly.min(), raw_anomaly.max()
        if max_score > min_score:
            anomaly_score = 1.0 - (raw_anomaly - min_score) / (max_score - min_score)
        else:
            anomaly_score = np.zeros(len(X))

        # 3. Hybrid score = w1 * supervised + w2 * anomaly
        hybrid_score = (
            self.supervised_weight * supervised_prob +
            self.anomaly_weight * anomaly_score
        )
        hybrid_score = np.clip(hybrid_score, 0.0, 1.0)

        return hybrid_score, supervised_prob, anomaly_score
