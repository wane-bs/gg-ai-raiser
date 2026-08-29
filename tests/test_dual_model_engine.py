import pandas as pd
import numpy as np
import os
import sys
from src.models.dual_model_engine import DualModelEngine

def test_dual_model_engine():
    engine = DualModelEngine()
    engine.load_and_clean_data()
    engine.build_feature_matrices()
    
    assert "tenure_days" in engine.user_features_df.columns
    assert "card_spending_skewness" in engine.user_features_df.columns
    
    # Run a test experiment
    engine.run_experiment(framework_id=3, window_size=90, leak_free=True)
    leaderboard = engine.get_leaderboard()
    assert len(leaderboard) > 0
