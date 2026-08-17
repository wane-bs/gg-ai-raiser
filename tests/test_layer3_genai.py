"""
Unit Tests for Layer 3B: GenAI Profiler, XAI Report & Smart Actions
"""

import pytest
from src.tracking.xai_report_generator import XAIReportGenerator
from src.tracking.smart_action_trigger import SmartActionTrigger
from src.tracking.gemini_profiler import GeminiRiskProfiler

def test_smart_action_trigger_high_risk():
    actions = SmartActionTrigger.determine_actions(
        risk_tier="HIGH",
        behavioral_flags=["GEOFRAUD_DETECTED", "ATO_ALERT"]
    )
    assert any("tạm khóa chiều thanh toán" in a for a in actions)
    assert any("Đội điều tra Gian lận" in a for a in actions)
    assert any("2FA" in a for a in actions)

def test_xai_report_generator_fallback():
    generator = XAIReportGenerator(gemini_profiler=GeminiRiskProfiler(api_key=None))
    
    top_shap = [
        {"feature": "credit_utilization", "value": 0.965, "shap_value": 0.35},
        {"feature": "mcc_4829_money_transfer", "value": 4500.0, "shap_value": 0.28}
    ]
    behavioral_flags = ["High Credit Utilization (96.5%)", "ATO Brute-force Alert"]
    recommended_actions = ["Tạm khóa thẻ tín dụng", "Chuyển thẩm định nâng cao"]

    report = generator.generate_report(
        client_id="HC-88204",
        risk_tier="HIGH",
        risk_probability=0.912,
        top_shap_features=top_shap,
        behavioral_flags=behavioral_flags,
        recommended_actions=recommended_actions
    )

    assert "[SMARTSHIELD XAI RISK REPORT] - ID Khách hàng: HC-88204" in report
    assert "**Mức độ rủi ro**: CAO" in report
    assert "Top SHAP Contributors" in report
    assert "Recommended Actions" in report
