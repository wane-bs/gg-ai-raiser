"""
Module Geo Utilities
Cung cấp các hàm toán học tính toán khoảng cách địa lý theo tọa độ GPS.
"""

import math
from typing import Tuple, Optional

EARTH_RADIUS_KM = 6371.0088

def haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Tính khoảng cách mặt cầu (Haversine formula) giữa 2 điểm tọa độ GPS (km).
    
    Công thức:
    d = 2 * R * arcsin(sqrt(sin^2(Δlat/2) + cos(lat1) * cos(lat2) * sin^2(Δlon/2)))
    """
    if None in (lat1, lon1, lat2, lon2):
        return 0.0
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)
    
    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    # Tránh sai số dấu phẩy động vượt quá 1.0
    a = min(1.0, max(0.0, a))
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    
    return float(EARTH_RADIUS_KM * c)
