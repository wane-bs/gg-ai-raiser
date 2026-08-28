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


def plot_mcc_trends(df_users, df_tx_h2, tx_h2_age, df_mcc_cluster):
    """
    Plots ghost vs active age distribution and time-series trends for MCC clusters.
    """
    import matplotlib.pyplot as plt
    import seaborn as sns
    
    # 1. Split age distribution for Ghost and ACT
    fig_split, axes_split = plt.subplots(1, 2, figsize=(14, 5))
    
    # Ghost
    df_ghost_only = df_users[df_users['group'] == 'ghost']
    ghost_bracket_counts = df_ghost_only['age_bracket'].value_counts()
    ghost_sorted_brackets = sorted(ghost_bracket_counts.index, key=lambda x: int(x.split('-')[0]))
    sns.barplot(ax=axes_split[0], x=ghost_sorted_brackets, y=[ghost_bracket_counts[b] for b in ghost_sorted_brackets], palette='Purples_d')
    axes_split[0].set_title("Phân phối Độ tuổi - Tập GHOST (Không hoạt động)")
    axes_split[0].set_xticklabels(ghost_sorted_brackets, rotation=45)
    axes_split[0].set_ylabel("Số lượng khách hàng")
    
    # ACT
    df_act_only = df_users[df_users['group'] == 'act']
    act_bracket_counts = df_act_only['age_bracket'].value_counts()
    act_sorted_brackets = sorted(act_bracket_counts.index, key=lambda x: int(x.split('-')[0]))
    sns.barplot(ax=axes_split[1], x=act_sorted_brackets, y=[act_bracket_counts[b] for b in act_sorted_brackets], palette='Greens_d')
    axes_split[1].set_title("Phân phối Độ tuổi - Tập ACT (Hoạt động)")
    axes_split[1].set_xticklabels(act_sorted_brackets, rotation=45)
    axes_split[1].set_ylabel("Số lượng khách hàng")
    
    plt.tight_layout()
    plt.show()
    
    # 2. Time-series trends of 3 MCC clusters
    all_dates = pd.date_range(start=df_tx_h2['date_dt'].min(), end=df_tx_h2['date_dt'].max(), freq='D')
    fig, axes = plt.subplots(3, 3, figsize=(16, 12), sharex=True)
    cluster_names = {
        0: "Cụm 0: Tiêu dùng nợ cao (Y tế optical/Thời trang)",
        1: "Cụm 1: Rủi ro thanh khoản cao (Thuê xe/Chuyển tiền)",
        2: "Cụm 2: Phúc lợi nợ thấp (Y tế/Du lịch)"
    }
    
    for col_idx, c in enumerate([0, 1, 2]):
        df_c = tx_h2_age[tx_h2_age['mcc_cluster'] == c].copy()
        if len(df_c) == 0:
            continue
        df_daily = df_c.groupby('date_dt').agg(
            tx_cnt=('id_x', 'count'),
            amount_sum=('amount_num_success', 'sum'),
            error_cnt=('is_error', 'sum')
        ).reindex(all_dates, fill_value=0)
        df_daily.index.name = 'date_dt'
        
        for w in [7, 30, 60, 90]:
            df_daily[f'tx_cnt_{w}d'] = df_daily['tx_cnt'].rolling(w, min_periods=1).sum()
            df_daily[f'amount_sum_{w}d'] = df_daily['amount_sum'].rolling(w, min_periods=1).sum()
            df_daily[f'error_cnt_{w}d'] = df_daily['error_cnt'].rolling(w, min_periods=1).sum()
            df_daily[f'mean_amount_{w}d'] = (df_daily[f'amount_sum_{w}d'] / df_daily[f'tx_cnt_{w}d']).fillna(0)
            df_daily[f'error_rate_{w}d'] = (df_daily[f'error_cnt_{w}d'] / df_daily[f'tx_cnt_{w}d']).fillna(0)
            
        for w in [7, 30, 60, 90]:
            axes[0, col_idx].plot(df_daily.index, df_daily[f'tx_cnt_{w}d'], label=f'{w}d')
        axes[0, col_idx].set_title(f"Tần suất giao dịch\n{cluster_names[c]}", fontsize=10)
        axes[0, col_idx].set_ylabel("Số lượng giao dịch")
        axes[0, col_idx].legend(loc='upper left', fontsize=8)
        axes[0, col_idx].grid(True, linestyle='--', alpha=0.5)
        
        for w in [7, 30, 60, 90]:
            axes[1, col_idx].plot(df_daily.index, df_daily[f'mean_amount_{w}d'], label=f'{w}d')
        axes[1, col_idx].set_title(f"Giá trị giao dịch trung bình\n{cluster_names[c]}", fontsize=10)
        axes[1, col_idx].set_ylabel("Giá trị trung bình ($)")
        axes[1, col_idx].legend(loc='upper left', fontsize=8)
        axes[1, col_idx].grid(True, linestyle='--', alpha=0.5)
        
        for w in [7, 30, 60, 90]:
            axes[2, col_idx].plot(df_daily.index, df_daily[f'error_rate_{w}d'], label=f'{w}d')
        axes[2, col_idx].set_title(f"Tỷ lệ lỗi giao dịch\n{cluster_names[c]}", fontsize=10)
        axes[2, col_idx].set_ylabel("Tỷ lệ lỗi")
        axes[2, col_idx].legend(loc='upper left', fontsize=8)
        axes[2, col_idx].grid(True, linestyle='--', alpha=0.5)
        axes[2, col_idx].tick_params(axis='x', rotation=45)
        
    plt.suptitle("Xu hướng biến động chuỗi thời gian các cụm MCC trong H2/2024", fontsize=14, weight='bold')
    plt.tight_layout()
    plt.show()

