"""
Module Kinematic Geofraud Detector
Tầng 2: Continuous Behavioral Engine
"""

from typing import Dict, Any, Optional
from datetime import datetime
from src.utils.geo_utils import haversine_distance

class KinematicGeofraudDetector:
    """
    Phát hiện bất thường vật lý (Kinematic Impossibility) trong chuỗi giao dịch liên tiếp.
    Ngưỡng vận tốc tối đa người bình thường có thể di chuyển thương mại: 800 km/h.
    """

    MAX_COMMERCIAL_SPEED_KMH = 800.0  # Vận tốc máy bay thương mại tối đa

    @classmethod
    def calculate_velocity(
        cls,
        prev_lat: float,
        prev_lon: float,
        prev_time: datetime,
        curr_lat: float,
        curr_lon: float,
        curr_time: datetime
    ) -> Dict[str, Any]:
        """
        Tính toán vận tốc di chuyển giữa 2 giao dịch liên tiếp.
        v = delta_distance (km) / delta_time (hours)
        """
        if None in (prev_lat, prev_lon, prev_time, curr_lat, curr_lon, curr_time):
            return {
                "velocity_kmh": 0.0,
                "distance_km": 0.0,
                "time_delta_seconds": 0.0,
                "is_kinematic_fraud": False
            }

        # 1. Tính khoảng cách Haversine
        distance_km = haversine_distance(prev_lat, prev_lon, curr_lat, curr_lon)

        # 2. Tính khoảng cách thời gian giữa 2 giao dịch (theo giờ)
        time_diff = (curr_time - prev_time).total_seconds()
        
        # Nếu thời gian âm hoặc giao dịch cùng lúc nhưng khác tọa độ
        if time_diff <= 0:
            if distance_km > 5.0:
                return {
                    "velocity_kmh": float("inf"),
                    "distance_km": round(distance_km, 2),
                    "time_delta_seconds": time_diff,
                    "is_kinematic_fraud": True,
                    "reason": "SIMULTANEOUS_TRANSACTIONS_DIFFERENT_LOCATIONS"
                }
            return {
                "velocity_kmh": 0.0,
                "distance_km": round(distance_km, 2),
                "time_delta_seconds": time_diff,
                "is_kinematic_fraud": False
            }

        time_hours = time_diff / 3600.0
        velocity_kmh = distance_km / time_hours

        is_fraud = velocity_kmh > cls.MAX_COMMERCIAL_SPEED_KMH

        return {
            "velocity_kmh": round(velocity_kmh, 2),
            "distance_km": round(distance_km, 2),
            "time_delta_seconds": round(time_diff, 1),
            "is_kinematic_fraud": is_fraud,
            "reason": "IMPOSSIBLE_SPEED" if is_fraud else "NORMAL_SPEED"
        }
