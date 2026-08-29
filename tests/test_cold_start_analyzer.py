import pandas as pd
import numpy as np
from src.analytics.cold_start_analyzer import segment_by_tenure, evaluate_by_cohort

def test_cold_start():
    df_tx = pd.DataFrame({
        "client_id": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        "date_dt": [
            pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-15"),
            pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-15"),
            pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-15"),
            pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-15"),
            pd.to_datetime("2024-01-01"), pd.to_datetime("2024-06-15")
        ],
        "amount_num": [10.0] * 10
    })
    df_users = pd.DataFrame({"id": list(range(1, 11))})
    
    tenure = segment_by_tenure(df_tx, df_users, "2024-06-30")
    assert len(tenure) == 10
    assert "tenure_segment" in tenure.columns
    
    df_features = pd.DataFrame({
        "client_id": list(range(1, 11)),
        "feat1": [1.0] * 10,
        "target": [0, 1, 0, 1, 0, 1, 0, 1, 0, 1]
    })
    eval_df = evaluate_by_cohort(df_features, ["feat1"], "target", tenure)
    assert len(eval_df) > 0
