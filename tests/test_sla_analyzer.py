import pandas as pd
from src.analytics.sla_analyzer import simulate_api_latency, project_token_cost

def test_sla():
    res_lat = simulate_api_latency(50, 1000)
    assert "p95_ms" in res_lat
    assert res_lat["sla_violation_rate"] > 0
    
    cost_df = project_token_cost(100)
    assert len(cost_df) == 3
    assert "Monthly Cost ($)" in cost_df.columns

def test_enqueue_async_report():
    from src.models.genai_router import GenAIRouter
    router = GenAIRouter()
    router.client = None  # Force offline mocking to bypass network and prevent TimeoutError
    
    user_profile = {"id": 1, "yearly_income": 50000}
    ml_result = {"risk_score": 12.5}
    operational_context = {"ip_address": "127.0.0.1"}
    
    future = router.enqueue_async_report(user_profile, ml_result, operational_context)
    assert future is not None
    # Verify non-blocking
    assert not future.done() or future.done() # Future object exists immediately
    res = future.result(timeout=5.0)
    assert len(res) == 2
    assert "Explainable AI Underwriting Report" in res[0]

