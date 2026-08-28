import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from src.utils.geo_utils import haversine_distance

class ATOVelocityDetector:
    """
    Phát hiện hành vi chiếm đoạt tài khoản (Account Takeover - ATO) và Brute-force credentials.
    Giám sát chuỗi lỗi bảo mật trong cửa sổ trượt (15 - 60 phút).
    """

    SUSPICIOUS_ERROR_TYPES = {"Bad PIN", "Bad CVV", "Bad Expiration", "Bad PIN Attempt"}
    DEFAULT_ERROR_THRESHOLD = 3  # >= 3 lần lỗi trong cửa sổ trượt là bất thường
    DEFAULT_WINDOW_MINUTES = 60

    @classmethod
    def evaluate_ato_risk(
        cls,
        recent_events: List[Dict[str, Any]],
        current_time: datetime,
        year_pin_last_changed: Optional[int] = None,
        current_year: int = 2026,
        window_minutes: int = DEFAULT_WINDOW_MINUTES
    ) -> Dict[str, Any]:
        """
        Đánh giá nguy cơ ATO:
        1. Đếm số lần xuất hiện mã lỗi (Bad PIN, Bad CVV, Bad Expiration) trong window_minutes
        2. Kiểm tra nếu mã PIN vừa đổi gần đây (cùng năm hiện tại) kết hợp với lỗi phát sinh
        """
        if current_time.tzinfo is not None:
            current_time = current_time.replace(tzinfo=None)
            
        cutoff_time = current_time - timedelta(minutes=window_minutes)
        
        relevant_errors = []
        for event in recent_events:
            event_time = event.get("timestamp")
            if event_time is not None and event_time.tzinfo is not None:
                event_time = event_time.replace(tzinfo=None)
            error_code = event.get("error_type")
            
            if event_time and event_time >= cutoff_time and error_code in cls.SUSPICIOUS_ERROR_TYPES:
                relevant_errors.append(error_code)

        error_count = len(relevant_errors)
        is_pin_recently_changed = (
            year_pin_last_changed is not None 
            and (current_year - year_pin_last_changed) <= 0
        )

        is_ato_alert = False
        flags = []

        # Ngưỡng kích hoạt cảnh báo
        if error_count >= cls.DEFAULT_ERROR_THRESHOLD:
            is_ato_alert = True
            flags.append(f"HIGH_SECURITY_ERROR_VELOCITY ({error_count} errors in {window_minutes}m)")

        if is_pin_recently_changed and error_count >= 1:
            is_ato_alert = True
            flags.append("SUSPICIOUS_ACTIVITY_POST_PIN_CHANGE")

        return {
            "is_ato_alert": is_ato_alert,
            "error_count_in_window": error_count,
            "error_details": relevant_errors,
            "is_pin_recently_changed": is_pin_recently_changed,
            "ato_flags": flags
        }


def calculate_geofraud_flags(df_tx, df_users):
    """
    Computes geofraud velocities for transaction DataFrame based on Haversine distance.
    Matches logic in presentation_analyst_v2.ipynb Cell #24.
    """
    txs = df_tx.copy()
    users = df_users.copy()
    
    txs_geo = txs[txs['merchant_city'] != 'ONLINE'].copy()
    txs_geo = txs_geo.sort_values(by=['client_id', 'date_dt'])
    
    users['latitude_num'] = pd.to_numeric(users['latitude'], errors='coerce')
    users_valid_coords = users.dropna(subset=['latitude_num', 'longitude']).copy()
    users_valid_coords.loc[:, 'zip_extracted'] = users_valid_coords['address'].str.extract(r'\b(\d{5})\b')[0].astype(float)
    
    zip_coords_map = users_valid_coords.dropna(subset=['zip_extracted']).groupby('zip_extracted')[['latitude_num', 'longitude']].mean().reset_index()
    zip_coords_map = zip_coords_map.rename(columns={'zip_extracted': 'zip', 'latitude_num': 'tx_lat', 'longitude': 'tx_lon'})
    
    txs_geo = txs_geo.merge(zip_coords_map, on='zip', how='left')
    client_coords = users[['id', 'latitude_num', 'longitude']].rename(columns={'id': 'client_id', 'latitude_num': 'client_lat', 'longitude': 'client_lon'})
    txs_geo = txs_geo.merge(client_coords, on='client_id', how='left')
    
    txs_geo['tx_lat'] = txs_geo['tx_lat'].fillna(txs_geo['client_lat'])
    txs_geo['tx_lon'] = txs_geo['tx_lon'].fillna(txs_geo['client_lon'])
    
    global_lat = users_valid_coords['latitude_num'].mean()
    global_lon = users_valid_coords['longitude'].mean()
    txs_geo['tx_lat'] = txs_geo['tx_lat'].fillna(global_lat)
    txs_geo['tx_lon'] = txs_geo['tx_lon'].fillna(global_lon)
    
    txs_geo['prev_lat'] = txs_geo.groupby('client_id')['tx_lat'].shift(1)
    txs_geo['prev_lon'] = txs_geo.groupby('client_id')['tx_lon'].shift(1)
    txs_geo['prev_time'] = txs_geo.groupby('client_id')['date_dt'].shift(1)
    
    def haversine_np(lon1, lat1, lon2, lat2):
        lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = np.sin(dlat/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2.0)**2
        c = 2 * np.arcsin(np.sqrt(a))
        km = 6367 * c
        return km

    txs_geo['distance_km'] = haversine_np(txs_geo['prev_lon'], txs_geo['prev_lat'], txs_geo['tx_lon'], txs_geo['tx_lat'])
    txs_geo['time_diff_hours'] = (txs_geo['date_dt'] - txs_geo['prev_time']).dt.total_seconds() / 3600.0
    txs_geo['speed_kmh'] = np.where(txs_geo['time_diff_hours'] > 0, txs_geo['distance_km'] / txs_geo['time_diff_hours'], 0)
    txs_geo['is_geofraud'] = txs_geo['speed_kmh'] > 800
    
    return txs_geo

def calculate_ato_alerts(df_tx, df_cards):
    """
    Computes ATO alerts on a transaction DataFrame.
    Matches logic in presentation_analyst_v2.ipynb Cell #24.
    """
    txs = df_tx.copy()
    cards = df_cards.copy()
    
    txs = txs.sort_values(by=['card_id', 'date_dt'])
    target_errors = ['Bad PIN', 'Bad CVV', 'Bad Expiration']
    txs['is_target_error'] = txs['errors'].apply(lambda x: any(err in str(x) for err in target_errors) if pd.notna(x) else False)
    
    df_errors = txs[txs['is_target_error'] == True].copy()
    df_errors = df_errors.set_index('date_dt')
    df_errors['rolling_error_count_1h'] = df_errors.groupby('card_id')['is_target_error'].rolling('1h').sum().reset_index(level=0, drop=True)
    df_errors = df_errors.reset_index()
    
    txs = txs.merge(df_errors[['id', 'rolling_error_count_1h']], on='id', how='left')
    txs['rolling_error_count_1h'] = txs['rolling_error_count_1h'].fillna(0)
    
    cards_pin = cards[['id', 'year_pin_last_changed']].rename(columns={'id': 'card_id'})
    txs = txs.merge(cards_pin, on='card_id', how='left')
    txs['year_pin_last_changed'] = pd.to_numeric(txs['year_pin_last_changed'], errors='coerce')
    is_pin_recently_changed = txs['year_pin_last_changed'] >= txs['date_dt'].dt.year
    txs['is_ato_alert'] = (txs['rolling_error_count_1h'] >= 3) | (is_pin_recently_changed & (txs['rolling_error_count_1h'] >= 1))
    
    return txs
