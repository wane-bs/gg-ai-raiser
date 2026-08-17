"""
Module XAI Report Generator
Tầng 3B: Báo cáo chẩn đoán giải thích AI (XAI) bằng Tiếng Việt tự nhiên
"""

from typing import Dict, Any, List, Optional
from src.tracking.gemini_profiler import GeminiRiskProfiler

class XAIReportGenerator:
    """
    Sinh báo cáo Explainable AI (XAI) kết hợp giữa Gemini API và Fallback Deterministic Template.
    """

    def __init__(self, gemini_profiler: Optional[GeminiRiskProfiler] = None):
        self.profiler = gemini_profiler or GeminiRiskProfiler()

    def generate_report(
        self,
        client_id: str,
        risk_tier: str,
        risk_probability: float,
        top_shap_features: List[Dict[str, Any]],
        behavioral_flags: List[str],
        recommended_actions: List[str]
    ) -> str:
        """
        Tạo báo cáo XAI Tiếng Việt chuẩn 3 phần theo kiến trúc SmartShield.
        """
        # Thử gọi Google Gemini API nếu có cấu hình
        if self.profiler.is_configured:
            prompt = self._build_gemini_prompt(
                client_id=client_id,
                risk_tier=risk_tier,
                risk_probability=risk_probability,
                top_shap_features=top_shap_features,
                behavioral_flags=behavioral_flags,
                recommended_actions=recommended_actions
            )
            ai_response = self.profiler.generate_content_with_retry(prompt)
            if ai_response:
                return ai_response

        # Fallback Template chuẩn kiến trúc
        return self._generate_fallback_template(
            client_id=client_id,
            risk_tier=risk_tier,
            risk_probability=risk_probability,
            top_shap_features=top_shap_features,
            behavioral_flags=behavioral_flags,
            recommended_actions=recommended_actions
        )

    def _build_gemini_prompt(
        self,
        client_id: str,
        risk_tier: str,
        risk_probability: float,
        top_shap_features: List[Dict[str, Any]],
        behavioral_flags: List[str],
        recommended_actions: List[str]
    ) -> str:
        return f"""
Bạn là chuyên gia phân tích rủi ro tín dụng cao cấp của hệ thống SmartShield (Continuous Identity Assurance & Behavioral Risk Engine).
Hãy tạo một báo cáo chẩn đoán Explainable AI (XAI) bằng Tiếng Việt tự nhiên theo đúng định dạng mẫu dưới đây:

Dữ liệu đầu vào:
- ID Khách hàng: {client_id}
- Mức độ rủi ro: {risk_tier} (Xác suất rủi ro: {risk_probability:.1%})
- Các yếu tố rủi ro hành vi: {', '.join(behavioral_flags) if behavioral_flags else 'Không ghi nhận bất thường'}
- Top SHAP Features: {top_shap_features}
- Đề xuất hành động: {recommended_actions}

Định dạng đầu ra bắt buộc:
### [SMARTSHIELD XAI RISK REPORT] - ID Khách hàng: {client_id}

* **Mức độ rủi ro**: [CAO / TRUNG BÌNH / THẤP] (Cảnh báo [Đỏ/Vàng/Xanh] - Xác suất FPD/Bust-Out: [XX.X]%)
* **Phân tích nguyên nhân rủi ro hàng đầu (Top SHAP Contributors)**:
  1. [Giải thích chi tiết đặc trưng 1]
  2. [Giải thích chi tiết đặc trưng 2]
  ...
* **Đề xuất hành động nghiệp vụ (Recommended Actions)**:
  - [Hành động 1]
  - [Hành động 2]
"""

    def _generate_fallback_template(
        self,
        client_id: str,
        risk_tier: str,
        risk_probability: float,
        top_shap_features: List[Dict[str, Any]],
        behavioral_flags: List[str],
        recommended_actions: List[str]
    ) -> str:
        color_map = {
            "HIGH": "Đỏ",
            "MEDIUM": "Vàng",
            "LOW": "Xanh"
        }
        tier_vn_map = {
            "HIGH": "CAO",
            "MEDIUM": "TRUNG BÌNH",
            "LOW": "THẤP"
        }
        color = color_map.get(risk_tier, "Vàng")
        tier_vn = tier_vn_map.get(risk_tier, risk_tier)

        report_lines = [
            f"### [SMARTSHIELD XAI RISK REPORT] - ID Khách hàng: {client_id}",
            "",
            f"* **Mức độ rủi ro**: {tier_vn} (Cảnh báo {color} - Xác suất FPD/Bust-Out: {risk_probability:.1%})",
            "* **Phân tích nguyên nhân rủi ro hàng đầu (Top SHAP Contributors)**:"
        ]

        if top_shap_features:
            for idx, item in enumerate(top_shap_features, 1):
                feat = item.get("feature", "N/A")
                val = item.get("value", "N/A")
                report_lines.append(f"  {idx}. Đặc trưng `{feat}` ghi nhận giá trị `{val}` (Độ đóng góp SHAP: {item.get('shap_value', 0.0):+.4f}).")
        else:
            report_lines.append("  1. Hồ sơ duy trì các chỉ số thanh toán và nhân khẩu ổn định, không có biến động rủi ro tiêu cực.")

        if behavioral_flags:
            report_lines.append(f"  * Cảnh báo hành vi phát hiện: {', '.join(behavioral_flags)}.")

        report_lines.append("* **Đề xuất hành động nghiệp vụ (Recommended Actions)**:")
        if recommended_actions:
            for act in recommended_actions:
                report_lines.append(f"  - {act}")
        else:
            report_lines.append("  - Tiếp tục duy trì theo dõi và phê duyệt tự động.")

        return "\n".join(report_lines)
