import pandas as pd
import numpy as np

def build_card_portfolio_features(df_tx: pd.DataFrame, df_cards: pd.DataFrame, cutoff: pd.Timestamp) -> pd.DataFrame:
    """
    Computes per-user multi-card features up to the cutoff date:
    - card_spending_skewness: Spend_max_card / Total_spend
    - max_single_card_utilization: Max(spend_30d_per_card / credit_limit)
    - portfolio_utilization: Total_spend_30d_all_cards / Total_credit_limit
    - is_credit_camouflage_flag: 1 if max_single_card_utilization > 0.95 and portfolio_utilization < 0.20 else 0
    """
    df_tx_hist = df_tx[df_tx['date_dt'] <= cutoff].copy()
    
    # 1. Parse limits and create mappings
    df_cards_cp = df_cards.copy()
    df_cards_cp['credit_limit_num'] = df_cards_cp['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    card_limits = df_cards_cp.set_index('id')['credit_limit_num'].to_dict()
    card_users = df_cards_cp.set_index('id')['client_id'].to_dict()
    
    # Map users and limits
    df_tx_hist['card_limit'] = df_tx_hist['card_id'].map(card_limits).fillna(5000)
    df_tx_hist['client_id'] = df_tx_hist['card_id'].map(card_users)
    
    # Remove rows where client_id is missing
    df_tx_hist = df_tx_hist.dropna(subset=['client_id'])
    df_tx_hist['client_id'] = df_tx_hist['client_id'].astype(int)
    
    # 2. Cumulative Card Spendings for Skewness (using all historical transactions before cutoff)
    card_spends = df_tx_hist.groupby(['client_id', 'card_id'])['amount_num'].sum().reset_index()
    
    def get_skewness(group):
        total = group['amount_num'].sum()
        if total <= 0:
            return 0.0
        max_card = group['amount_num'].max()
        return max_card / total
        
    user_skewness = card_spends.groupby('client_id').apply(lambda x: get_skewness(x), include_groups=False).rename('card_spending_skewness').reset_index()
    
    # 3. 30-day spendings per card immediately before cutoff
    start_30d = cutoff - pd.Timedelta(days=30)
    tx_30d = df_tx_hist[df_tx_hist['date_dt'] > start_30d]
    
    # Spend per card in 30d
    card_30d_spends = tx_30d.groupby(['client_id', 'card_id'])['amount_num'].sum().reset_index()
    card_30d_spends['card_limit'] = card_30d_spends['card_id'].map(card_limits).fillna(5000)
    card_30d_spends['card_utilization'] = card_30d_spends['amount_num'] / np.maximum(card_30d_spends['card_limit'], 1.0)
    
    max_util = card_30d_spends.groupby('client_id')['card_utilization'].max().rename('max_single_card_utilization').reset_index()
    
    # Portfolio utilization: total 30d spend / total portfolio limit
    # First, get total limit per user
    user_limits = df_cards_cp.groupby('client_id')['credit_limit_num'].sum().rename('portfolio_limit')
    
    # Total 30d spend per user
    user_30d_spend = tx_30d.groupby('client_id')['amount_num'].sum().rename('portfolio_spend')
    
    portfolio_df = pd.DataFrame(index=df_cards_cp['client_id'].unique())
    portfolio_df = portfolio_df.join(user_limits, how='left').join(user_30d_spend, how='left').fillna(0)
    portfolio_df['portfolio_utilization'] = portfolio_df['portfolio_spend'] / np.maximum(portfolio_df['portfolio_limit'], 1.0)
    portfolio_df = portfolio_df.reset_index().rename(columns={'index': 'client_id'})
    
    # Merge everything
    all_users = pd.DataFrame({'client_id': df_cards_cp['client_id'].unique()})
    res = all_users.merge(user_skewness, on='client_id', how='left')
    res = res.merge(max_util, on='client_id', how='left')
    res = res.merge(portfolio_df[['client_id', 'portfolio_utilization']], on='client_id', how='left')
    res = res.fillna(0)
    
    res['is_credit_camouflage_flag'] = (
        (res['max_single_card_utilization'] > 0.95) & (res['portfolio_utilization'] < 0.20)
    ).astype(int)
    
    return res
