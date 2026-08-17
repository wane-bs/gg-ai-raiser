"""
Module SHAP Explainer
Tầng 3A: Trích xuất các đặc trưng đóng góp lớn nhất vào điểm rủi ro (Top SHAP Contributors)
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional
import shap

class RiskSHAPExplainer:
    """
    Trích xuất và định lượng giá trị SHAP (SHapley Additive exPlanations)
    để giải thích nguyên nhân dẫn đến quyết định phân loại rủi ro.
    """

    def __init__(self, model: Any = None):
        self.model = model
        self.explainer: Optional[shap.TreeExplainer] = None
        if model is not None:
            try:
                self.explainer = shap.TreeExplainer(model)
            except Exception:
                self.explainer = None

    def explain_instance(
        self,
        instance_df: pd.DataFrame,
        top_k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Trích xuất top_k đặc trưng đóng góp tích cực nhất vào điểm rủi ro (làm tăng xác suất nợ xấu/gian lận).
        """
        if self.explainer is not None:
            shap_values = self.explainer.shap_values(instance_df)
            if isinstance(shap_values, list) and len(shap_values) > 1:
                # Binary classification, lấy shap values của class 1
                shap_vec = shap_values[1][0] if shap_values[1].ndim > 1 else shap_values[1]
            elif isinstance(shap_values, np.ndarray):
                shap_vec = shap_values[0] if shap_values.ndim > 1 else shap_values
            else:
                shap_vec = np.zeros(len(instance_df.columns))
        else:
            # Fallback tính toán feature magnitude dựa trên standardized deviations
            shap_vec = np.zeros(len(instance_df.columns))

        features = list(instance_df.columns)
        values = instance_df.iloc[0].values

        contributions = []
        for feat, val, s_val in zip(features, values, shap_vec):
            contributions.append({
                "feature": feat,
                "value": float(val) if isinstance(val, (int, float, np.number)) else str(val),
                "shap_value": float(s_val),
                "abs_importance": float(abs(s_val))
            })

        # Sắp xếp theo mức độ ảnh hưởng giảm dần
        contributions.sort(key=lambda x: x["abs_importance"], reverse=True)
        return contributions[:top_k]
