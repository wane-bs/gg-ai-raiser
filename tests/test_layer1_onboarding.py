"""
Unit Tests for Layer 1: Static Onboarding & eKYC Assurance
"""

import pytest
from src.data.avs_validator import AVSValidator
from src.data.demographic_checker import DemographicChecker

def test_demographic_checker_valid():
    res = DemographicChecker.validate_demographics(
        current_age=35,
        birth_year=1991,
        retirement_age=65,
        yearly_income=150_000_000,
        current_year=2026
    )
    assert res["is_demographics_valid"] is True
    assert res["is_synthetic_id"] is False
    assert len(res["flags"]) == 0

def test_demographic_checker_age_mismatch():
    res = DemographicChecker.validate_demographics(
        current_age=25,
        birth_year=1980, # 2026 - 1980 = 46 != 25
        retirement_age=65,
        yearly_income=100_000_000,
        current_year=2026
    )
    assert res["is_synthetic_id"] is True
    assert "AGE_BIRTH_YEAR_MISMATCH" in res["flags"]

def test_demographic_checker_underage():
    res = DemographicChecker.validate_demographics(
        current_age=16,
        birth_year=2010,
        retirement_age=65,
        yearly_income=50_000_000,
        current_year=2026
    )
    assert res["is_synthetic_id"] is True
    assert "ILLEGAL_AGE_RANGE" in res["flags"]

def test_avs_validator_valid():
    res = AVSValidator.validate_avs(
        user_zipcode="700000",
        user_lat=10.7769,
        user_lon=106.7009,
        pos_lat=10.7800,
        pos_lon=106.7050,
        errors=None
    )
    assert res["is_avs_valid"] is True
    assert res["is_suspicious"] is False
    assert res["avs_distance_km"] < 10.0

def test_avs_validator_bad_zipcode():
    res = AVSValidator.validate_avs(
        user_zipcode="700000",
        user_lat=10.7769,
        user_lon=106.7009,
        errors="Bad Zipcode"
    )
    assert res["is_avs_valid"] is False
    assert res["is_suspicious"] is True
    assert "ERROR_BAD_ZIPCODE" in res["avs_flags"]

def test_data_loader_parsing_and_filtering():
    from src.data.loader import parse_numeric_columns, filter_active_users
    import pandas as pd
    
    df_users = pd.DataFrame({
        'id': [1, 2, 3],
        'yearly_income': ['$100,000', '$200,000', '150000'],
        'total_debt': ['$20,000', '10,000', '$0'],
        'credit_score': ['750', 'bad_val', None]
    })
    
    df_tx = pd.DataFrame({
        'client_id': [1, 1, 2],
        'amount': ['$50.0', '$100.0', '25.0'],
        'date': ['2024-01-01', '2024-01-02', '2024-01-03']
    })
    
    parsed_users, parsed_tx = parse_numeric_columns(df_users, df_tx)
    
    assert parsed_users.loc[parsed_users['id'] == 1, 'yearly_income_num'].values[0] == 100000.0
    assert parsed_users.loc[parsed_users['id'] == 2, 'credit_score'].values[0] == 650.0  # fallback
    assert parsed_tx.loc[parsed_tx['client_id'] == 2, 'amount_num'].values[0] == 25.0
    
    active_users = filter_active_users(parsed_users, parsed_tx)
    assert len(active_users) == 2  # Users 1 and 2 are active, 3 is ghost
    assert set(active_users['id']) == {1, 2}

