import pytest
import pandas as pd
from src.analytics.report_builder import build_optimal_config_report, build_recommendation_report

def test_build_optimal_config_report():
    df_bt = pd.DataFrame({
        'Framework': ['Framework 1', 'Framework 2'],
        'Algorithm': ['LGBM', 'XGBoost'],
        'FeatureSet': ['baseline', 'all_feats'],
        'PR_AUC': [0.85, 0.90],
        'F2': [0.80, 0.88],
        'ROC_AUC': [0.92, 0.95],
        'Recall': [0.78, 0.85]
    })
    
    df_clust = pd.DataFrame({
        'silhouette': [0.45, 0.52],
        'db_index': [1.2, 0.9],
        'ch_index': [1500, 2200]
    })
    
    reports = build_optimal_config_report(df_bt, df_clust)
    assert 'best_backtest' in reports
    assert 'best_clustering' in reports
    assert not reports['best_backtest'].empty
    assert reports['best_clustering'] is not None

def test_build_recommendation_report():
    df_bt = pd.DataFrame({
        'Framework': ['Framework 1'],
        'Algorithm': ['LGBM'],
        'FeatureSet': ['all_feats'],
        'PR_AUC': [0.90],
        'F2': [0.88],
        'ROC_AUC': [0.95],
        'Recall': [0.85],
        'CompositeScore': [0.90] # We pass composite score pre-calculated or last col
    })
    
    df_clust_n = pd.DataFrame({
        'silhouette': [0.52],
        'Key': ['KMeans_4']
    })
    
    rec_report = build_recommendation_report(df_bt, df_clust_n)
    assert len(rec_report) == 2
    assert rec_report.iloc[0]['Recommendation'] == 'FRAUD DETECTION — Primary Algorithm'
