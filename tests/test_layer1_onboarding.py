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
