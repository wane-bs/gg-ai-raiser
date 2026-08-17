"""
Module ATO (Account Takeover) & Brute-Force Velocity Detector
Tầng 2: Continuous Behavioral Engine
"""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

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
