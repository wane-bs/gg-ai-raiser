import pandas as pd
import numpy as np

def build_optimal_config_report(df_bt, df_clust):
    """
    Computes composite scores and selects the best configurations for
    each framework (fraud, default, hybrid) and clustering.
    
    Args:
        df_bt (pd.DataFrame): Backtest results DataFrame.
        df_clust (pd.DataFrame): Clustering performance results DataFrame.
        
    Returns:
        dict: Dict containing Best Fraud per framework and Best Clustering configs.
    """
    results = {}
    
    # 1. Backtest Best Configurations
    if df_bt is not None and not df_bt.empty:
        df = df_bt.copy()
        # Compute CompositeScore
        df['CompositeScore'] = (
            0.40 * df.get('PR_AUC', 0) +
            0.30 * df.get('F2', 0) +
            0.20 * df.get('ROC_AUC', 0) +
            0.10 * df.get('Recall', 0)
        )
        # Sort and get the best per framework
        best_per_fw = df.sort_values('CompositeScore', ascending=False).groupby('Framework').first().reset_index()
        results['best_backtest'] = best_per_fw
    else:
        results['best_backtest'] = pd.DataFrame()

    # 2. Clustering Best Configuration
    if df_clust is not None and not df_clust.empty:
        df_c = df_clust.copy()
        if 'ClustScore' not in df_c.columns and 'silhouette' in df_c.columns:
            # Composite score for clustering if not present
            df_c['ClustScore'] = 0.5 * df_c['silhouette'] + 0.3 * (1 - df_c['db_index']/10.0) + 0.2 * (df_c['ch_index']/1000.0)
        best_c = df_c.sort_values(df_c.columns[-1], ascending=False).iloc[0] if not df_c.empty else pd.Series()
        results['best_clustering'] = best_c
    else:
        results['best_clustering'] = pd.Series()
        
    return results

def build_recommendation_report(df_bt, df_clust_n):
    """
    Generates a structured recommendation table for feature set configurations.
    
    Args:
        df_bt (pd.DataFrame): Backtest results.
        df_clust_n (pd.DataFrame): Normalized/scored clustering results.
        
    Returns:
        pd.DataFrame: Recommendation report DataFrame.
    """
    recommendations = []
    
    # Logic for recommendations
    if df_bt is not None and not df_bt.empty:
        best_fraud = df_bt.sort_values(by=df_bt.columns[-1], ascending=False).iloc[0]
        recommendations.append({
            '#': '🥇',
            'Recommendation': 'FRAUD DETECTION — Primary Algorithm',
            'Config Selected': f"{best_fraud.get('Algorithm', 'LGBM')} on {best_fraud.get('FeatureSet', 'all_feats')}",
            'Impact / Metric': f"PR-AUC: {best_fraud.get('PR_AUC', 0.0):.3f}, F-beta: {best_fraud.get('F2', 0.0):.3f}"
        })
        
    if df_clust_n is not None and not df_clust_n.empty:
        best_clust = df_clust_n.sort_values(by=df_clust_n.columns[-1], ascending=False).iloc[0]
        recommendations.append({
            '#': '🥈',
            'Recommendation': 'CUSTOMER PROFILING — Clustering Config',
            'Config Selected': str(best_clust.get('Key', 'KMeans_4')),
            'Impact / Metric': f"Silhouette: {best_clust.get('silhouette', 0.0):.3f}"
        })
        
    return pd.DataFrame(recommendations)
