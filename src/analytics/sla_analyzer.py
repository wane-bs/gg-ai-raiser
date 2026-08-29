import numpy as np
import pandas as pd
import time

def simulate_api_latency(n_calls: int = 100, mock_latency_ms: float = 1500) -> dict:
    """Simulates API latency metrics and SLA budget violation rates."""
    # We generate a log-normal latency profile centered around mock_latency_ms
    # mimicking actual network + LLM generation times.
    np.random.seed(42)
    latencies = np.random.lognormal(mean=np.log(mock_latency_ms), sigma=0.25, size=n_calls)
    
    p50 = np.percentile(latencies, 50)
    p95 = np.percentile(latencies, 95)
    p99 = np.percentile(latencies, 99)
    
    sla_threshold = 200.0 # 200ms
    violation_rate = sum(latencies > sla_threshold) / n_calls
    
    return {
        "p50_ms": float(p50),
        "p95_ms": float(p95),
        "p99_ms": float(p99),
        "sla_threshold_ms": sla_threshold,
        "sla_violation_rate": float(violation_rate)
    }

def project_token_cost(n_tx_per_day: int, avg_tokens: int = 2000, price_per_1k: float = 0.00015) -> pd.DataFrame:
    """Projects Gemini token cost for synchronous high-risk calls under brute-force scaling."""
    scenarios = [
        {"Scenario": "Normal Operation", "High-Risk Scale": 1.0},
        {"Scenario": "Moderate Brute-force Attack", "High-Risk Scale": 10.0},
        {"Scenario": "Severe DDOS/ATO Attack", "High-Risk Scale": 100.0}
    ]
    
    results = []
    for sc in scenarios:
        scale = sc["High-Risk Scale"]
        daily_tx = n_tx_per_day * scale
        daily_cost = (daily_tx * avg_tokens / 1000.0) * price_per_1k
        monthly_cost = daily_cost * 30.0
        
        results.append({
            "Scenario": sc["Scenario"],
            "Scale Factor": scale,
            "Daily API Calls": int(daily_tx),
            "Daily Cost ($)": float(daily_cost),
            "Monthly Cost ($)": float(monthly_cost)
        })
        
    return pd.DataFrame(results)
