import pandas as pd
import numpy as np
from src.analytics.label_auditor import audit_label_source, sensitivity_table

def test_label_auditor():
    df = pd.DataFrame({
        "target": [0, 1, 0, 1, 0, 0, 0, 1, 0, 1],
        "credit_score": [800, 600, 780, 500, 820, 710, 720, 650, 790, 740]
    })
    
    res = audit_label_source(df, "target")
    assert res["total_records"] == 10
    assert "fp_proxy_rate_high_credit" in res
    
    df_tx = pd.DataFrame({
        "client_id": [1, 1, 2, 2, 3],
        "is_insufficient_balance": [1, 1, 0, 1, 0]
    })
    sens = sensitivity_table(df_tx, [1, 2])
    assert len(sens) == 2
