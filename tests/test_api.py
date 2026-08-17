"""
Integration Tests for SmartShield FastAPI Endpoints
"""

import pytest
from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)

def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "SmartShield Risk Engine"

def test_onboarding_verify_endpoint():
    payload = {
        "client_id": "HC-88204",
        "current_age": 35,
        "birth_year": 1991,
        "retirement_age": 65,
        "yearly_income": 150000000.0,
        "user_zipcode": "700000",
        "user_lat": 10.7769,
        "user_lon": 106.7009
    }
    response = client.post("/api/v1/onboarding/verify", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["client_id"] == "HC-88204"
    assert data["is_onboarding_valid"] is True

def test_behavioral_monitor_endpoint():
    payload = {
        "client_id": "HC-88204",
        "credit_limit": 5000.0,
        "current_balance": 4825.0,
        "year_pin_last_changed": 2026,
        "recent_transactions": [
            {
                "timestamp": "2026-08-17T10:00:00",
                "lat": 10.7769,
                "lon": 106.7009,
                "mcc": 4829,
                "amount": 4500.0,
                "error_type": "Bad PIN"
            },
            {
                "timestamp": "2026-08-17T10:15:00",
                "lat": 10.7769,
                "lon": 106.7009,
                "mcc": 4829,
                "amount": 325.0,
                "error_type": "Bad PIN"
            }
        ]
    }
    response = client.post("/api/v1/behavioral/monitor", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["bustout_result"]["is_bustout_alert"] is True

def test_full_predict_risk_endpoint():
    payload = {
        "client_id": "HC-88204",
        "onboarding_data": {
            "client_id": "HC-88204",
            "current_age": 35,
            "birth_year": 1991,
            "retirement_age": 65,
            "yearly_income": 120000000.0,
            "user_zipcode": "700000",
            "user_lat": 10.7769,
            "user_lon": 106.7009
        },
        "behavioral_data": {
            "client_id": "HC-88204",
            "credit_limit": 5000.0,
            "current_balance": 4825.0,
            "year_pin_last_changed": 2026,
            "recent_transactions": [
                {
                    "timestamp": "2026-08-17T14:00:00",
                    "lat": 10.7769,
                    "lon": 106.7009,
                    "mcc": 4829,
                    "amount": 4500.0,
                    "error_type": "Bad PIN"
                },
                {
                    "timestamp": "2026-08-17T14:15:00",
                    "lat": 10.7769,
                    "lon": 106.7009,
                    "mcc": 4829,
                    "amount": 325.0,
                    "error_type": "Bad PIN"
                }
            ]
        }
    }
    response = client.post("/api/v1/predict-risk", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["client_id"] == "HC-88204"
    assert data["risk_level"] in ["HIGH", "MEDIUM", "LOW"]
    assert "xai_diagnostic_report" in data
    assert "[SMARTSHIELD XAI RISK REPORT]" in data["xai_diagnostic_report"]
