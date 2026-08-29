import pandas as pd
import numpy as np

def audit_label_source(df: pd.DataFrame, target_col: str) -> dict:
    """Audits the distribution and rates of a target label."""
    if target_col not in df.columns:
        return {"error": f"Column {target_col} not found"}
        
    counts = df[target_col].value_counts().to_dict()
    total = len(df)
    positive_rate = float(counts.get(1, 0) / total) if total > 0 else 0.0
    
    # Calculate false positive proxy (e.g. high credit score users flagged as risky)
    # Using credit_score > 750 as a proxy for 'unlikely to default/fraud'
    fp_proxy_rate = 0.0
    if 'credit_score' in df.columns:
        high_credit = df[df['credit_score'] > 750]
        if len(high_credit) > 0:
            fp_proxy_rate = float(sum(high_credit[target_col] == 1) / len(high_credit))
            
    return {
        "label": target_col,
        "total_records": total,
        "class_counts": counts,
        "positive_rate": positive_rate,
        "fp_proxy_rate_high_credit": fp_proxy_rate
    }

def sensitivity_table(df_tx: pd.DataFrame, thresholds: list) -> pd.DataFrame:
    """Analyzes label sensitivity to incident thresholds."""
    results = []
    for th in thresholds:
        # Reconstruct insufficient balance count
        # In a real environment we count per client
        if 'is_insufficient_balance' in df_tx.columns:
            g = df_tx.groupby('client_id')['is_insufficient_balance'].sum()
            flagged = sum(g >= th)
            total = len(g)
            rate = flagged / total if total > 0 else 0.0
            results.append({
                "Threshold (>= N incidents)": th,
                "Flagged Users": flagged,
                "Flagged Rate": rate
            })
    return pd.DataFrame(results)
