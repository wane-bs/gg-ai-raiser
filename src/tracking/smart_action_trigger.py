"""
Module Smart Action & Fraud Ops Alert Trigger
Tầng 3B: Smart Action & Fraud Ops Alert (Tự động hóa hành động vận hành)
"""

from typing import List, Dict, Any

class SmartActionTrigger:
    """
    Quy tắc kích hoạt hành động vận hành tự động (Action Dispatcher)
    dựa trên phân tầng rủi ro và các cờ cảnh báo hành vi.
    """

    @classmethod
    def determine_actions(
        cls,
        risk_tier: str,
        behavioral_flags: List[str]
    ) -> List[str]:
        """
        Xác định danh mục hành động nghiệp vụ khuyến nghị.
        """
        actions = []

        if risk_tier == "HIGH":
            actions.append("Tự động kích hoạt quy trình tạm khóa chiều thanh toán xuất (Outgoing Txn) của thẻ tín dụng.")
            actions.append("Chuyển hồ sơ sang Đội điều tra Gian lận (Fraud Operations) xác minh liveness eKYC nâng cao.")
            actions.append("Gửi SMS/Email cảnh báo và yêu cầu xác thực sinh trắc học bổ sung qua ứng dụng Home Credit App.")
        elif risk_tier == "MEDIUM":
            actions.append("Yêu cầu khách hàng thực hiện xác thực sinh trắc học khuôn mặt bổ sung (Step-up Liveness Check).")
            actions.append("Tạm thời áp dụng trần hạn mức giao dịch đơn lẻ tối đa $500 trong vòng 24 giờ.")
        else: # LOW
            actions.append("Tự động phê duyệt hồ sơ/giao dịch tức thì qua luồng Straight-Through Processing (STP).")
            actions.append("Duy trì giám sát hành vi liên tục ngầm trong nền (Continuous Background Monitoring).")

        # Bổ sung hành động đặc thù nếu có flag ATO hoặc Geofraud
        for flag in behavioral_flags:
            if "GEOFRAUD" in flag or "IMPOSSIBLE_SPEED" in flag:
                if "Khóa phiên giao dịch tại POS nghi vấn do vi phạm khoảng cách vật lý." not in actions:
                    actions.append("Khóa phiên giao dịch tại POS nghi vấn do vi phạm khoảng cách vật lý.")
            if "ATO" in flag or "BAD_PIN" in flag:
                if "Yêu cầu đặt lại mã PIN và mật khẩu qua kênh xác thực 2 lớp (2FA)." not in actions:
                    actions.append("Yêu cầu đặt lại mã PIN và mật khẩu qua kênh xác thực 2 lớp (2FA).")

        return actions
