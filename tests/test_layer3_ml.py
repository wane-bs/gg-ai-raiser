"""
Unit Tests for Layer 3A: Hybrid Predictive ML & Dynamic Cut-off
"""

import pytest
import numpy as np
import pandas as pd
from src.models.hybrid_model import HybridRiskModel
from src.models.shap_explainer import RiskSHAPExplainer
from src.models.cutoff_optimizer import CutoffOptimizer

def test_cutoff_optimizer_f2():
    # Kiểm tra tính toán F2 score
    precision = 0.8
    recall = 0.9
    # F2 = 5 * (0.8 * 0.9) / (4 * 0.8 + 0.9) = 3.6 / 4.1 = ~0.8780
    f2 = CutoffOptimizer.calculate_f2_score(precision, recall)
    assert round(f2, 4) == 0.8780

def test_find_optimal_f2_threshold():
    y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    y_scores = np.array([0.1, 0.2, 0.3, 0.4, 0.6, 0.7, 0.8, 0.9])
    
    res = CutoffOptimizer.find_optimal_f2_threshold(y_true, y_scores)
    assert "optimal_threshold" in res
    assert res["best_f2_score"] > 0.0
    assert res["pr_auc"] > 0.0

def test_business_tier_calibration():
    # High risk
    res_high = CutoffOptimizer.calibrate_business_tiers(0.85)
    assert res_high["risk_tier"] == "HIGH"
    assert "FREEZE" in res_high["recommended_action"]
    
    # Low risk
    res_low = CutoffOptimizer.calibrate_business_tiers(0.15)
    assert res_low["risk_tier"] == "LOW"
    assert "AUTO_APPROVE" in res_low["recommended_action"]

def test_hybrid_risk_model_fit_predict():
    X = pd.DataFrame({
        "feat1": np.random.randn(50),
        "feat2": np.random.randn(50)
    })
    y = pd.Series(np.random.randint(0, 2, size=50))
    
    model = HybridRiskModel()
    model.fit(X, y, num_boost_round=10)
    
    hybrid_score, sup_prob, anom_score = model.predict_risk(X)
    assert len(hybrid_score) == 50
    assert (hybrid_score >= 0.0).all() and (hybrid_score <= 1.0).all()
