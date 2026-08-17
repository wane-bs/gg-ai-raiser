"""
Pydantic Schemas for SmartShield API
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class OnboardingVerifyRequest(BaseModel):
    client_id: str = Field(..., json_schema_extra={"example": "HC-88204"})
    current_age: int = Field(..., json_schema_extra={"example": 35})
    birth_year: int = Field(..., json_schema_extra={"example": 1991})
    retirement_age: Optional[int] = Field(65, json_schema_extra={"example": 65})
    yearly_income: float = Field(..., json_schema_extra={"example": 120_000_000.0})
    user_zipcode: Optional[str] = Field("700000", json_schema_extra={"example": "700000"})
    user_lat: Optional[float] = Field(10.7769, json_schema_extra={"example": 10.7769})
    user_lon: Optional[float] = Field(106.7009, json_schema_extra={"example": 106.7009})
    errors: Optional[str] = Field(None, json_schema_extra={"example": None})

class TransactionEvent(BaseModel):
    timestamp: str = Field(..., json_schema_extra={"example": "2026-08-17T14:30:00"})
    lat: float = Field(..., json_schema_extra={"example": 10.7769})
    lon: float = Field(..., json_schema_extra={"example": 106.7009})
    mcc: int = Field(..., json_schema_extra={"example": 4829})
    amount: float = Field(..., json_schema_extra={"example": 4500.0})
    error_type: Optional[str] = Field(None, json_schema_extra={"example": "Bad PIN"})

class BehavioralMonitorRequest(BaseModel):
    client_id: str = Field(..., json_schema_extra={"example": "HC-88204"})
    credit_limit: float = Field(..., json_schema_extra={"example": 5000.0})
    current_balance: float = Field(..., json_schema_extra={"example": 4825.0})
    year_pin_last_changed: Optional[int] = Field(2026, json_schema_extra={"example": 2026})
    recent_transactions: List[TransactionEvent] = Field(default_factory=list)

class FullRiskAssessmentRequest(BaseModel):
    client_id: str = Field(..., json_schema_extra={"example": "HC-88204"})
    onboarding_data: OnboardingVerifyRequest
    behavioral_data: BehavioralMonitorRequest
    credit_features: Optional[Dict[str, Any]] = Field(default_factory=dict)

class RiskAssessmentResponse(BaseModel):
    client_id: str
    risk_level: str
    risk_probability: float
    is_approved: bool
    flags: List[str]
    top_shap_features: List[Dict[str, Any]]
    recommended_actions: List[str]
    xai_diagnostic_report: str
