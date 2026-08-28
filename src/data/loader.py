import os
import pandas as pd
import numpy as np

def load_raw_data(base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
    """
    Loads raw users, cards, and transactions CSV files.
    
    Args:
        base_dir (str): Base directory of the project.
        
    Returns:
        tuple: (df_users, df_cards, df_tx)
    """
    data_dir = os.path.join(base_dir, "dataset", "Bài 7_ Banking & Finance")
    users_file = os.path.join(data_dir, "users_data.csv")
    cards_file = os.path.join(data_dir, "cards_data.csv")
    tx_file = os.path.join(data_dir, "transactions_data.csv")
    
    df_users = pd.read_csv(users_file)
    df_cards = pd.read_csv(cards_file)
    df_tx = pd.read_csv(tx_file)
    
    return df_users, df_cards, df_tx

def parse_numeric_columns(df_users, df_tx):
    """
    Cleans monetary values (removes '$', ',') and parses dates.
    
    Args:
        df_users (pd.DataFrame): Users DataFrame.
        df_tx (pd.DataFrame): Transactions DataFrame.
        
    Returns:
        tuple: (df_users, df_tx)
    """
    df_users = df_users.copy()
    df_tx = df_tx.copy()
    
    if 'yearly_income' in df_users.columns:
        df_users['yearly_income_num'] = df_users['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    if 'total_debt' in df_users.columns:
        df_users['total_debt_num'] = df_users['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    if 'credit_score' in df_users.columns:
        df_users['credit_score'] = pd.to_numeric(df_users['credit_score'], errors='coerce').fillna(650)
        
    if 'amount' in df_tx.columns:
        df_tx['amount_num'] = df_tx['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    if 'date' in df_tx.columns:
        df_tx['date_dt'] = pd.to_datetime(df_tx['date'])
        
    return df_users, df_tx

def filter_active_users(df_users, df_tx):
    """
    Filters out ghost users (who have 0 transactions).
    
    Args:
        df_users (pd.DataFrame): Users DataFrame.
        df_tx (pd.DataFrame): Transactions DataFrame.
        
    Returns:
        pd.DataFrame: Filtered active users DataFrame.
    """
    active_client_ids = set(df_tx['client_id'].unique())
    df_users_active = df_users[df_users['id'].isin(active_client_ids)].copy()
    return df_users_active
