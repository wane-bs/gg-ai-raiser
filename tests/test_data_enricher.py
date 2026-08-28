import pytest
import pandas as pd
import numpy as np
from src.data.user_enricher import get_age_bracket, enrich_users

def test_get_age_bracket():
    assert get_age_bracket(29) == 'Young'
    assert get_age_bracket(30) == 'Middle'
    assert get_age_bracket(61) == 'Middle'
    assert get_age_bracket(62) == 'Senior'
    assert get_age_bracket(80) == 'Senior'
    assert get_age_bracket(None) == 'Middle'

def test_enrich_users():
    df_users = pd.DataFrame({
        'id': [1, 2],
        'yearly_income_num': [100000, 200000],
        'total_debt_num': [20000, 10000],
        'birth_year': [1980, 1960],
        'current_age': [44, 64]
    })
    
    df_cards = pd.DataFrame({
        'id': [101, 102, 103],
        'client_id': [1, 1, 2]
    })
    
    df_tx = pd.DataFrame({
        'client_id': [1, 2, 1],
        'amount_num': [50.0, 100.0, 25.0]
    })
    
    res = enrich_users(df_users, df_cards, df_tx)
    assert 'dit' in res.columns
    assert 'current_age_2024' in res.columns
    assert 'age_bracket' in res.columns
    assert 'actual_cards_count' in res.columns
    
    # Check values
    assert res.loc[res['id'] == 1, 'actual_cards_count'].values[0] == 2
    assert res.loc[res['id'] == 2, 'actual_cards_count'].values[0] == 1
    assert res.loc[res['id'] == 2, 'age_bracket'].values[0] == 'Senior' # Born 1960, age in 2024 = 64
