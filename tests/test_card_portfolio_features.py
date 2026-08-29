import pandas as pd
import numpy as np
from src.features.card_portfolio_features import build_card_portfolio_features

def test_card_portfolio_features():
    df_cards = pd.DataFrame({
        "id": [101, 102, 103],
        "client_id": [1, 1, 2],
        "credit_limit": ["$1,000", "$10,000", "$5,000"]
    })
    
    df_tx = pd.DataFrame({
        "card_id": [101, 101, 102, 103],
        "amount_num": [960.0, 40.0, 100.0, 1000.0],
        "date_dt": [
            pd.to_datetime("2024-06-01"),
            pd.to_datetime("2024-06-15"),
            pd.to_datetime("2024-06-20"),
            pd.to_datetime("2024-06-25")
        ]
    })
    
    cutoff = pd.to_datetime("2024-06-30")
    res = build_card_portfolio_features(df_tx, df_cards, cutoff)
    
    assert len(res) == 2
    assert "card_spending_skewness" in res.columns
    assert "max_single_card_utilization" in res.columns
    assert "portfolio_utilization" in res.columns
    assert "is_credit_camouflage_flag" in res.columns
    
    # User 1 spent 1000 on card 101, and 100 on card 102. Max card spend is 1000. Total spend is 1100.
    # Skewness = 1000 / 1100 = 0.909
    user1 = res[res['client_id'] == 1].iloc[0]
    assert np.isclose(user1['card_spending_skewness'], 1000.0 / 1100.0)
    # Card 101 utilization = 1000 / 1000 = 1.0 (which is > 0.95)
    # Portfolio utilization = 1100 / 11000 = 0.10 (which is < 0.20)
    # So is_credit_camouflage_flag should be 1
    assert user1['is_credit_camouflage_flag'] == 1
