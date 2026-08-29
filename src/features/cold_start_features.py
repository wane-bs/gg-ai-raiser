import pandas as pd
import numpy as np
from src.utils.geo_utils import haversine_distance

def build_cold_start_features(df_users: pd.DataFrame, df_cards: pd.DataFrame, df_tx: pd.DataFrame, cutoff: pd.Timestamp) -> pd.DataFrame:
    """
    Computes static onboarding features for Cold-Start Engine up to cutoff:
    - dti: total_debt_num / yearly_income_num
    - num_cards_issued: count of cards per client
    - avs_distance_km: Haversine distance between user address coordinates and first transaction.
      If first transaction is online or coordinates are missing, set to -1.0.
    - is_online_or_missing_geo: 1 if first transaction is online or coordinates are missing, 0 otherwise.
    """
    df_users_cp = df_users.copy()
    
    # 1. Basic columns
    if 'yearly_income_num' not in df_users_cp.columns:
        df_users_cp['yearly_income_num'] = df_users_cp['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    if 'total_debt_num' not in df_users_cp.columns:
        df_users_cp['total_debt_num'] = df_users_cp['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    if 'credit_score' not in df_users_cp.columns:
        df_users_cp['credit_score'] = pd.to_numeric(df_users_cp['credit_score'], errors='coerce').fillna(650)
        
    df_users_cp['dti'] = df_users_cp['total_debt_num'] / np.maximum(df_users_cp['yearly_income_num'], 1.0)
    
    # 2. Card counts
    cards_per_user = df_cards.groupby('client_id')['id'].count().rename('num_cards_issued')
    df_users_cp = df_users_cp.merge(cards_per_user, left_on='id', right_on='client_id', how='left').fillna({'num_cards_issued': 0})
    df_users_cp['num_cards_issued'] = df_users_cp['num_cards_issued'].astype(int)
    
    # 3. eKYC Geolocation AVS check
    hist_tx = df_tx[df_tx['date_dt'] <= cutoff].copy()
    if not hist_tx.empty:
        # Group by client_id and get row of min date_dt
        first_txs = hist_tx.sort_values(by='date_dt').groupby('client_id').first()
    else:
        first_txs = pd.DataFrame(columns=['latitude', 'longitude', 'merchant_latitude', 'merchant_longitude'])
        
    avs_distances = []
    is_online_flags = []
    
    for idx, row in df_users_cp.iterrows():
        client_id = row['id']
        u_lat = row.get('latitude', None)
        u_lon = row.get('longitude', None)
        
        dist = -1.0
        is_online = 1
        
        if client_id in first_txs.index:
            tx = first_txs.loc[client_id]
            m_lat = tx.get('merchant_latitude', None)
            m_lon = tx.get('merchant_longitude', None)
            
            if pd.notna(u_lat) and pd.notna(u_lon) and pd.notna(m_lat) and pd.notna(m_lon):
                try:
                    u_lat_f = float(u_lat)
                    u_lon_f = float(u_lon)
                    m_lat_f = float(m_lat)
                    m_lon_f = float(m_lon)
                    
                    if u_lat_f != 0.0 and u_lon_f != 0.0 and m_lat_f != 0.0 and m_lon_f != 0.0:
                        dist = haversine_distance(u_lat_f, u_lon_f, m_lat_f, m_lon_f)
                        is_online = 0
                except (ValueError, TypeError):
                    pass
                    
        avs_distances.append(dist)
        is_online_flags.append(is_online)
        
    df_users_cp['avs_distance_km'] = avs_distances
    df_users_cp['is_online_or_missing_geo'] = is_online_flags
    
    return df_users_cp[['id', 'dti', 'num_cards_issued', 'credit_score', 'yearly_income_num', 'total_debt_num', 'avs_distance_km', 'is_online_or_missing_geo']].rename(columns={'id': 'client_id'})
