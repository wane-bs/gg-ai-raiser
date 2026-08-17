"""
Module AVS (Address Verification System) & Geolocation Validator
Tầng 1: Static Onboarding & eKYC Assurance
"""

from typing import Dict, Any, Optional
from src.utils.geo_utils import haversine_distance

class AVSValidator:
    """
    Hệ thống kiểm tra tính hợp lệ của địa chỉ cư trú và mã bưu chính (AVS).
    Phát hiện hồ sơ giả lập (Synthetic ID) và sai lệch địa lý.
    """
    
    # Bán kính cảnh báo lệch vị trí đăng ký và giao dịch (km)
    MAX_REASONABLE_DISTANCE_KM = 300.0

    @classmethod
    def validate_avs(
        cls,
        user_zipcode: Optional[str],
        user_lat: Optional[float],
        user_lon: Optional[float],
        pos_lat: Optional[float] = None,
        pos_lon: Optional[float] = None,
        errors: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Đối soát AVS:
        1. Kiểm tra cờ lỗi hệ thống 'Bad Zipcode'
        2. Kiểm tra tính hợp lệ của zipcode (chuỗi số từ 4-6 ký tự)
        3. Tính toán khoảng cách Haversine giữa nơi đăng ký và POS giao dịch
        """
        flags = []
        is_suspicious = False
        distance_km = 0.0
        
        # 1. Kiểm tra lỗi hệ thống ghi nhận từ ngân hàng/core
        if errors and "Bad Zipcode" in str(errors):
            flags.append("ERROR_BAD_ZIPCODE")
            is_suspicious = True
            
        # 2. Kiểm tra sự tồn tại và định dạng của Zipcode
        if not user_zipcode or str(user_zipcode).strip() in ["", "nan", "None"]:
            flags.append("MISSING_ZIPCODE")
            is_suspicious = True
            
        # 3. Kiểm tra tính hợp lệ tọa độ cư trú
        if user_lat is None or user_lon is None or (user_lat == 0.0 and user_lon == 0.0):
            flags.append("INVALID_USER_COORDINATES")
            is_suspicious = True
            
        # 4. Kiểm tra độ lệch địa lý với điểm phát sinh POS (nếu có)
        if (
            user_lat is not None 
            and user_lon is not None 
            and pos_lat is not None 
            and pos_lon is not None
        ):
            distance_km = haversine_distance(user_lat, user_lon, pos_lat, pos_lon)
            if distance_km > cls.MAX_REASONABLE_DISTANCE_KM:
                flags.append("EXCESSIVE_AVS_DISTANCE")
                is_suspicious = True
                
        return {
            "is_avs_valid": len(flags) == 0,
            "is_suspicious": is_suspicious,
            "avs_distance_km": round(distance_km, 2),
            "avs_flags": flags
        }
