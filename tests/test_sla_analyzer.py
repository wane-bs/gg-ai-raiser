import pandas as pd
from src.analytics.sla_analyzer import simulate_api_latency, project_token_cost

def test_sla():
    res_lat = simulate_api_latency(50, 1000)
    assert "p95_ms" in res_lat
    assert res_lat["sla_violation_rate"] > 0
    
    cost_df = project_token_cost(100)
    assert len(cost_df) == 3
    assert "Monthly Cost ($)" in cost_df.columns
