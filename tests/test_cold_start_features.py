import pandas as pd
import numpy as np
from src.features.cold_start_features import build_cold_start_features

def test_cold_start_features():
    df_users = pd.DataFrame({
        "id": [1, 2],
        "yearly_income": ["$50,000", "$100,000"],
        "total_debt": ["$5,000", "$0"],
        "credit_score": [700, 800],
        "latitude": [10.7769, 0.0],
        "longitude": [106.7009, 0.0]
    })
    
    df_cards = pd.DataFrame({
        "id": [101, 102],
        "client_id": [1, 2]
    })
    
    df_tx = pd.DataFrame({
        "client_id": [1, 2],
        "date_dt": [pd.to_datetime("2024-06-01"), pd.to_datetime("2024-06-02")],
        "merchant_latitude": [10.7900, 12.0000],
        "merchant_longitude": [106.7200, 108.0000]
    })
    
    cutoff = pd.to_datetime("2024-06-30")
    res = build_cold_start_features(df_users, df_cards, df_tx, cutoff)
    
    assert len(res) == 2
    assert "dti" in res.columns
    assert "num_cards_issued" in res.columns
    assert "avs_distance_km" in res.columns
    assert "is_online_or_missing_geo" in res.columns
    
    user1 = res[res['client_id'] == 1].iloc[0]
    assert user1['is_online_or_missing_geo'] == 0
    assert user1['avs_distance_km'] > 0.0
    
    user2 = res[res['client_id'] == 2].iloc[0]
    assert user2['is_online_or_missing_geo'] == 1
    assert user2['avs_distance_km'] == -1.0
