import pandas as pd
import numpy as np

def get_age_bracket(age):
    """
    Groups user age into brackets.
    The threshold of 62 is strictly defined for Equal Credit Opportunity Act (ECOA) compliance.
    
    Args:
        age (float/int): The age of the user.
        
    Returns:
        str: Age bracket ('Young', 'Middle', 'Senior')
    """
    if pd.isna(age):
        return 'Middle'
    if age < 30:
        return 'Young'
    elif age < 62:
        return 'Middle'
    else:
        return 'Senior'

def enrich_users(df_users, df_cards, df_tx):
    """
    Enriches user profile data with calculated features like DIT, current dynamic age,
    and actual cards count.
    
    Args:
        df_users (pd.DataFrame): Users DataFrame (already parsed).
        df_cards (pd.DataFrame): Cards DataFrame.
        df_tx (pd.DataFrame): Transactions DataFrame.
        
    Returns:
        pd.DataFrame: Enriched Users DataFrame.
    """
    df_users = df_users.copy()
    
    # 1. Debt-to-Income (DIT) Ratio
    if 'total_debt_num' in df_users.columns and 'yearly_income_num' in df_users.columns:
        df_users['dit'] = df_users['total_debt_num'] / np.maximum(df_users['yearly_income_num'], 1.0)
    
    # 2. Dynamic Age for Year 2024
    if 'birth_year' in df_users.columns and 'current_age' in df_users.columns:
        df_users['reference_year'] = df_users['birth_year'] + df_users['current_age']
        df_users['current_age_2024'] = df_users['current_age'] + (2024 - df_users['reference_year'])
        df_users['age_bracket'] = df_users['current_age_2024'].apply(get_age_bracket)
        
    # 3. Card counts per user
    if df_cards is not None and 'client_id' in df_cards.columns:
        cards_per_user = df_cards.groupby('client_id')['id'].count().rename('actual_cards_count')
        if 'actual_cards_count' in df_users.columns:
            df_users = df_users.drop(columns=['actual_cards_count'])
        df_users = df_users.merge(cards_per_user, left_on='id', right_on='client_id', how='left')
        df_users['actual_cards_count'] = df_users['actual_cards_count'].fillna(0).astype(int)
        
    return df_users
