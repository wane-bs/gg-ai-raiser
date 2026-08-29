import pandas as pd
import numpy as np
from src.analytics.leakage_detector import run_correlation_leakage_test, run_permutation_ablation

def test_leakage_detector():
    np.random.seed(42)
    df = pd.DataFrame({
        "feat1": np.random.rand(100),
        "feat2": np.random.rand(100),
        "target": np.random.randint(0, 2, size=100)
    })
    
    corr_res = run_correlation_leakage_test(df, "feat1", "target")
    assert "pearson_correlation" in corr_res
    
    ablation_res = run_permutation_ablation(df, ["feat1", "feat2"], "target")
    assert len(ablation_res) > 0
    assert "PR-AUC" in ablation_res.columns
