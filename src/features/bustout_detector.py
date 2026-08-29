"""
Module Bust-Out & High-Risk MCC Detector
Tầng 2: Continuous Behavioral Engine
"""

from typing import Dict, Any, List, Optional

class BustOutDetector:
    """
    Phát hiện hành vi tẩu tán tài sản / bùng nợ có chủ đích (Bust-Out Fraud).
    Đặc điểm: Đẩy hạn mức sử dụng thẻ lên sát trần kết hợp giao dịch tại các nhóm MCC thanh khoản nhanh.
    """

    # Nhóm ngành rủi ro cao:
    # 4829: Money Transfer / Wire
    # 5094: Precious Stones and Metals, Watches and Jewelry
    # 7995: Betting, Casino, Gambling
    # 6011: Financial Institutions - Automated Cash Disbursements
    HIGH_RISK_MCCS = {4829, 5094, 7995, 6011}
    HIGH_UTILIZATION_THRESHOLD = 0.90  # 90%

    @classmethod
    def evaluate_bustout_risk(
        cls,
        credit_limit: float,
        current_balance: float,
        recent_mccs: List[int],
        transaction_amount: float = 0.0
    ) -> Dict[str, Any]:
        """
        Đánh giá rủi ro Bust-out:
        1. Tính tỷ lệ sử dụng hạn mức (Credit Utilization)
        2. So khớp MCC giao dịch với danh mục rủi ro cao
        3. Cảnh báo khi hội tụ đồng thời 2 yếu tố
        """
        if credit_limit <= 0:
            utilization = 1.0 if current_balance > 0 else 0.0
        else:
            utilization = current_balance / credit_limit

        matched_high_risk_mccs = [mcc for mcc in recent_mccs if mcc in cls.HIGH_RISK_MCCS]
        has_high_risk_mcc = len(matched_high_risk_mccs) > 0
        is_high_utilization = utilization >= cls.HIGH_UTILIZATION_THRESHOLD

        flags = []
        is_bustout_alert = False

        if is_high_utilization:
            flags.append(f"HIGH_CREDIT_UTILIZATION ({utilization:.1%})")

        if has_high_risk_mcc:
            flags.append(f"HIGH_RISK_MCC_DETECTED ({matched_high_risk_mccs})")

        if is_high_utilization and has_high_risk_mcc:
            is_bustout_alert = True
            flags.append("CRITICAL_BUSTOUT_PATTERN_MATCH")
        elif is_high_utilization and (transaction_amount / (credit_limit + 1e-5)) > 0.4:
            # Giao dịch đơn lẻ chiếm > 40% hạn mức khi dư nợ đã cao
            is_bustout_alert = True
            flags.append("LARGE_TRANSACTION_NEAR_CREDIT_LIMIT")

        return {
            "is_bustout_alert": is_bustout_alert,
            "credit_utilization": round(utilization, 4),
            "is_high_utilization": is_high_utilization,
            "matched_high_risk_mccs": matched_high_risk_mccs,
            "bustout_flags": flags
        }

    @classmethod
    def compute_card_spending_skewness(cls, card_spends: dict) -> dict:
        """
        Calculates card spending skewness and detects credit camouflage pattern.
        """
        if not card_spends:
            return {
                "card_spending_skewness": 0.0,
                "is_credit_camouflage": False
            }
        
        amounts = list(card_spends.values())
        total_spend = sum(amounts)
        max_spend = max(amounts) if amounts else 0.0
        
        skewness = max_spend / total_spend if total_spend > 0 else 0.0
        return {
            "card_spending_skewness": round(skewness, 4),
            "is_credit_camouflage": skewness > 0.95
        }

