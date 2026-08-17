"""
Module Demographic & Synthetic ID Checker
Tầng 1: Static Onboarding & eKYC Assurance
"""

from typing import Dict, Any, Optional

class DemographicChecker:
    """
    Kiểm tra tính nhất quán của thông tin nhân khẩu học và phát hiện hồ sơ giả mạo (Synthetic ID).
    """

    REFERENCE_YEAR = 2026
    MIN_LEGAL_AGE = 18
    MAX_REASONABLE_AGE = 100

    @classmethod
    def validate_demographics(
        cls,
        current_age: Optional[int],
        birth_year: Optional[int],
        retirement_age: Optional[int],
        yearly_income: Optional[float],
        current_year: int = 2026
    ) -> Dict[str, Any]:
        """
        Đối soát tính hợp lý của thông tin nhân khẩu:
        1. Tuổi hợp pháp (>= 18 và <= 100)
        2. Tính khớp giữa birth_year và current_age (cho phép sai lệch tối đa 1 năm)
        3. Logic tuổi nghỉ hưu (retirement_age) so với current_age
        4. Logic thu nhập yearly_income tương xứng với độ tuổi
        """
        flags = []
        is_synthetic = False

        if current_age is None or birth_year is None:
            flags.append("MISSING_AGE_OR_BIRTH_YEAR")
            return {
                "is_demographics_valid": False,
                "is_synthetic_id": True,
                "flags": flags
            }

        # 1. Kiểm tra giới hạn tuổi pháp lý
        if current_age < cls.MIN_LEGAL_AGE or current_age > cls.MAX_REASONABLE_AGE:
            flags.append("ILLEGAL_AGE_RANGE")
            is_synthetic = True

        # 2. Kiểm tra độ khớp giữa năm sinh và tuổi
        calculated_age = current_year - birth_year
        if abs(calculated_age - current_age) > 1:
            flags.append("AGE_BIRTH_YEAR_MISMATCH")
            is_synthetic = True

        # 3. Kiểm tra logic tuổi nghỉ hưu
        if retirement_age is not None:
            if retirement_age < cls.MIN_LEGAL_AGE or retirement_age > 80:
                flags.append("ABNORMAL_RETIREMENT_AGE")
            if current_age >= retirement_age and (yearly_income is not None and yearly_income > 500_000_000):
                # Khách hàng đã nghỉ hưu nhưng khai báo thu nhập lao động đột biến cực cao
                flags.append("HIGH_INCOME_POST_RETIREMENT")

        # 4. Kiểm tra logic thu nhập bất thường với độ tuổi trẻ
        if yearly_income is not None:
            if yearly_income < 0:
                flags.append("NEGATIVE_INCOME")
                is_synthetic = True
            elif current_age <= 20 and yearly_income > 1_000_000_000:
                # Dưới 20 tuổi khai báo thu nhập > 1 tỷ đồng/năm cần xác minh kỹ
                flags.append("ANOMALOUS_HIGH_INCOME_YOUNG_AGE")

        return {
            "is_demographics_valid": len(flags) == 0,
            "is_synthetic_id": is_synthetic,
            "flags": flags,
            "calculated_age": calculated_age
        }
