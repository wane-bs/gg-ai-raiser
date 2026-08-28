import pandas as pd
import numpy as np

def build_rolling_features(df_tx, windows=[7, 30, 60, 90]):
    """
    Calculates rolling features (sum, mean, count) for error counts, transactions,
    and MCC categories using rolling windows with shift(1) to avoid temporal leakage.
    
    Args:
        df_tx (pd.DataFrame): Cleaned transactions DataFrame with 'date_dt' and 'client_id'.
        windows (list): Windows in days.
        
    Returns:
        pd.DataFrame: DataFrame containing client_id and rolling features.
    """
    df = df_tx.copy().sort_values(by=['client_id', 'date_dt'])
    
    # Pre-calculate indicators
    if 'is_error' not in df.columns:
        df['is_error'] = df['errors'].notna().astype(int)
        
    df_idx = df.set_index('date_dt')
    g = df_idx.groupby('client_id')
    
    for w in windows:

        w_str = f"{w}d"
        # Using rolling window on date index and shifting by 1 to prevent leakages
        df[f'rolling_tx_cnt_{w_str}'] = g['id'].rolling(w_str).count().shift(1).fillna(0).values
        df[f'rolling_error_cnt_{w_str}'] = g['is_error'].rolling(w_str).sum().shift(1).fillna(0).values
        df[f'rolling_mean_amount_{w_str}'] = g['amount_num'].rolling(w_str).mean().shift(1).fillna(0).values
        
        if 'is_mcc_c0' in df.columns:
            df[f'rolling_mcc_c0_cnt_{w_str}'] = g['is_mcc_c0'].rolling(w_str).sum().shift(1).fillna(0).values
        if 'is_mcc_c1' in df.columns:
            df[f'rolling_mcc_c1_cnt_{w_str}'] = g['is_mcc_c1'].rolling(w_str).sum().shift(1).fillna(0).values
        if 'is_mcc_c2' in df.columns:
            df[f'rolling_mcc_c2_cnt_{w_str}'] = g['is_mcc_c2'].rolling(w_str).sum().shift(1).fillna(0).values
            
    return df

def build_cumsum_history(df_tx):
    """
    Calculates the cumulative sum history of transactions per client.
    
    Args:
        df_tx (pd.DataFrame): Transactions DataFrame.
        
    Returns:
        pd.DataFrame: DataFrame with cumsum column added.
    """
    df = df_tx.copy().sort_values(by=['client_id', 'date_dt'])
    df['cumsum_amount'] = df.groupby('client_id')['amount_num'].cumsum()
    return df
