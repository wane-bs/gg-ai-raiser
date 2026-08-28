"""
Unit Tests for Layer 2: Continuous Behavioral Engine
"""

import pytest
from datetime import datetime, timedelta
from src.features.kinematic_geofraud import KinematicGeofraudDetector
from src.features.ato_velocity import ATOVelocityDetector
from src.features.bustout_detector import BustOutDetector

def test_kinematic_geofraud_impossible_speed():
    # Điểm 1: TP. Hồ Chí Minh (10.7769, 106.7009)
    # Điểm 2: Hà Nội (21.0285, 105.8542) ~ 1130 km
    # Thời gian giữa 2 giao dịch: 30 phút -> v ~ 2260 km/h > 800 km/h
    t1 = datetime(2026, 8, 17, 10, 0, 0)
    t2 = datetime(2026, 8, 17, 10, 30, 0)
    
    res = KinematicGeofraudDetector.calculate_velocity(
        prev_lat=10.7769,
        prev_lon=106.7009,
        prev_time=t1,
        curr_lat=21.0285,
        curr_lon=105.8542,
        curr_time=t2
    )
    assert res["is_kinematic_fraud"] is True
    assert res["velocity_kmh"] > 800.0

def test_kinematic_geofraud_normal_speed():
    # Di chuyển trong thành phố: 5 km trong 30 phút -> 10 km/h
    t1 = datetime(2026, 8, 17, 10, 0, 0)
    t2 = datetime(2026, 8, 17, 10, 30, 0)
    
    res = KinematicGeofraudDetector.calculate_velocity(
        prev_lat=10.7769,
        prev_lon=106.7009,
        prev_time=t1,
        curr_lat=10.8000,
        curr_lon=106.7200,
        curr_time=t2
    )
    assert res["is_kinematic_fraud"] is False
    assert res["velocity_kmh"] < 800.0

def test_ato_velocity_alert():
    now = datetime(2026, 8, 17, 12, 0, 0)
    events = [
        {"timestamp": now - timedelta(minutes=10), "error_type": "Bad PIN"},
        {"timestamp": now - timedelta(minutes=5), "error_type": "Bad CVV"},
        {"timestamp": now - timedelta(minutes=2), "error_type": "Bad PIN"}
    ]
    res = ATOVelocityDetector.evaluate_ato_risk(
        recent_events=events,
        current_time=now,
        year_pin_last_changed=2026
    )
    assert res["is_ato_alert"] is True
    assert res["error_count_in_window"] == 3

def test_bustout_detector_high_risk():
    # Credit Limit $5000, Balance $4800 (96% utilization), MCC 4829 (Money transfer)
    res = BustOutDetector.evaluate_bustout_risk(
        credit_limit=5000.0,
        current_balance=4800.0,
        recent_mccs=[4829],
        transaction_amount=4500.0
    )
    assert res["is_bustout_alert"] is True
    assert res["is_high_utilization"] is True
    assert 4829 in res["matched_high_risk_mccs"]

def test_rolling_features_and_cumsum():
    from src.features.rolling_features import build_rolling_features, build_cumsum_history
    import pandas as pd
    
    df_tx = pd.DataFrame({
        'id': [1, 2, 3],
        'client_id': [1, 1, 1],
        'amount_num': [10.0, 20.0, 30.0],
        'date_dt': pd.to_datetime(['2024-01-01', '2024-01-02', '2024-01-03']),
        'errors': [None, None, 'Bad PIN']
    })
    
    res_rolling = build_rolling_features(df_tx, windows=[7])
    assert 'rolling_tx_cnt_7d' in res_rolling.columns
    assert 'rolling_error_cnt_7d' in res_rolling.columns
    
    res_cumsum = build_cumsum_history(df_tx)
    assert list(res_cumsum['cumsum_amount'].values) == [10.0, 30.0, 60.0]

def test_df_ato_and_geofraud_flags():
    from src.features.ato_velocity import calculate_geofraud_flags, calculate_ato_alerts
    import pandas as pd
    
    df_tx = pd.DataFrame({
        'id': [1, 2, 3],
        'client_id': [1, 1, 1],
        'card_id': [101, 101, 101],
        'amount_num': [50.0, 50.0, 50.0],
        'amount': ['$50.0', '$50.0', '$50.0'],
        'date_dt': pd.to_datetime(['2024-01-01 10:00:00', '2024-01-01 10:15:00', '2024-01-01 10:30:00']),
        'date': ['2024-01-01 10:00:00', '2024-01-01 10:15:00', '2024-01-01 10:30:00'],
        'merchant_city': ['Hanoi', 'Hanoi', 'Hanoi'],
        'zip': [700000.0, 700000.0, 700000.0],
        'errors': ['Bad PIN', 'Bad PIN', 'Bad PIN']
    })
    
    df_users = pd.DataFrame({
        'id': [1],
        'latitude': [10.7769],
        'longitude': [106.7009],
        'address': ['123 Main St, 700000']
    })
    
    df_cards = pd.DataFrame({
        'id': [101],
        'year_pin_last_changed': [2024]
    })
    
    res_ato = calculate_ato_alerts(df_tx, df_cards)
    assert 'is_ato_alert' in res_ato.columns
    assert res_ato['is_ato_alert'].any()
    
    res_geo = calculate_geofraud_flags(df_tx, df_users)
    assert 'is_geofraud' in res_geo.columns

