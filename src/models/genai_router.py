"""
Module GenAIRouter định tuyến ML-based và tích hợp với Gemini API
để phân tích giải thích rủi ro, cơ cấu nợ hoặc truy tìm manh mối thực địa.
Tích hợp cơ chế tự động Fallback Mocking khi API Key gặp lỗi hạn mức/tài khoản (Rule 3 DNA).
"""

import os
import json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from google import genai
from google.genai import types


class GenAIRouter:
    def __init__(self, base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
        self.base_dir = base_dir
        self.prompts_dir = os.path.join(base_dir, "configs", "prompts")
        self.api_key = os.environ.get("GEMINI_API_KEY")
        self.client = None
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        self.executor = ThreadPoolExecutor(max_workers=2)

    def enqueue_async_report(self, user_profile: dict, ml_result: dict, operational_context: dict):
        """
        Xếp hàng bất đồng bộ cho việc định tuyến GenAI và tạo báo cáo vào một nhóm luồng nền, đảm bảo các yêu cầu giao dịch không bị chặn và đáp ứng SLA < 50ms.
        """
        future = self.executor.submit(self.route_and_generate, user_profile, ml_result, operational_context)
        return future

    def route_and_generate(self, user_profile: dict, ml_result: dict, operational_context: dict) -> tuple:

        """
        Định tuyến tự động dựa trên dự báo ML và gọi Gemini API.
        Tự động kích hoạt cơ chế fallback sinh báo cáo mẫu nếu gọi API thất bại.
        
        Returns:
            tuple: (mode_name, api_response_text)
        """
        risk_score = ml_result.get("risk_score", 0.0)

        # Định tuyến theo ngưỡng điểm rủi ro liên tục của Framework 4
        if risk_score >= 70.0:
            mode_name = "Skip-Tracing & High Evasion Risk (Gợi ý 3)"
            prompt_file = "system_prompt_skiptracing.md"
            payload = self._build_skiptracing_payload(user_profile, ml_result, operational_context)
        elif risk_score >= 35.0:
            mode_name = "Smart Collection & Debt Restructuring (Gợi ý 2)"
            prompt_file = "system_prompt_collection.md"
            payload = self._build_collection_payload(user_profile, ml_result, operational_context)
        else:
            mode_name = "Explainable AI Underwriting Report (Gợi ý 1)"
            prompt_file = "system_prompt_xai.md"
            payload = self._build_xai_payload(user_profile, ml_result, operational_context)

        # Đọc System Prompt tương ứng
        prompt_path = os.path.join(self.prompts_dir, prompt_file)
        if not os.path.exists(prompt_path):
            raise FileNotFoundError(f"Không tìm thấy file System Prompt tại: {prompt_path}")
        
        sys_prompt = Path(prompt_path).read_text(encoding="utf-8")

        # Gọi Gemini API
        if not self.api_key or not self.client:
            print("[Router Warning] Không tìm thấy GEMINI_API_KEY hoặc client chưa khởi tạo. Kích hoạt chế độ Mocking.")
            return mode_name, self._generate_mock_response(risk_score, payload)

        print(f"[Router] Định tuyến đến chế độ: {mode_name}")
        
        try:
            prompt_content = f"Phân tích dữ liệu JSON sau và lập báo cáo rủi ro chi tiết:\n```json\n{json.dumps(payload, indent=2)}\n```"
            response = self.client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt_content,
                config=types.GenerateContentConfig(
                    system_instruction=sys_prompt,
                    temperature=0.2
                )
            )
            return mode_name, response.text
        except Exception as e:
            print(f"[Router Warning] Gọi API gặp lỗi ({e}). Kích hoạt cơ chế Fallback Mocking.")
            return mode_name, self._generate_mock_response(risk_score, payload)

    def _build_xai_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "client_profile": {
                "client_id": user_profile.get("id"),
                "current_age_2024": user_profile.get("current_age_2024", 35),
                "credit_limit": user_profile.get("credit_limit", 5000),
                "max_utilization_hist": user_profile.get("max_utilization_hist", 0.15)
            },
            "ml_assessment": {
                "framework_used": "Framework 4 (Continuous expected loss score)",
                "predicted_risk_score": ml_result.get("risk_score", 12.5),
                "risk_segment": "LOW RISK / AUTO APPROVE",
                "top_shap_contributions": ml_result.get("shap_contributions", [
                    {"feature": "max_utilization_hist", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Tỷ lệ sử dụng hạn mức thấp"},
                    {"feature": "rolling_velocity_7_30", "observed_value": "1.0", "shap_importance": "-0.12", "description": "Gia tốc giao dịch bình thường"}
                ])
            },
            "operational_context": {
                "rolling_velocity_7_30": operational_context.get("rolling_velocity_7_30", 1.0),
                "error_velocity_7_30": operational_context.get("error_velocity_7_30", 0.0),
                "mcc_c1_velocity_7_90": operational_context.get("mcc_c1_velocity_7_90", 0.0)
            }
        }

    def _build_collection_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "client_info": {
                "client_id": user_profile.get("id"),
                "yearly_income": user_profile.get("yearly_income_num", 36000),
                "credit_limit": user_profile.get("credit_limit", 5000),
                "max_utilization_hist": user_profile.get("max_utilization_hist", 0.78)
            },
            "risk_triggers": {
                "risk_level": "MEDIUM RISK (Suspicious Velocity / MCC Warning)",
                "predicted_risk_score": ml_result.get("risk_score", 45.0),
                "rolling_velocity_7_30": f"{operational_context.get('rolling_velocity_7_30', 2.5):.2f}x",
                "error_velocity_7_30": f"{operational_context.get('error_velocity_7_30', 1.0):.2f}x"
            },
            "debt_restructuring_constraints": {
                "recommended_action": "Tạm dừng giao dịch mở rộng & Yêu cầu xác thực OTP 2 lớp (MFA)",
                "channel_trigger": "Gửi đề xuất hỗ trợ cơ cấu kỳ hạn 12-36 tháng soft collections"
            }
        }

    def _build_skiptracing_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "target_subject": {
                "client_id": user_profile.get("id"),
                "yearly_income": user_profile.get("yearly_income_num", 36000),
                "credit_limit": user_profile.get("credit_limit", 5000),
                "max_utilization_hist": user_profile.get("max_utilization_hist", 0.95)
            },
            "evasion_indicators": {
                "status": "CRITICAL RISK / HIGH EVASION & BUST-OUT ALERT",
                "predicted_risk_score": ml_result.get("risk_score", 88.5),
                "rolling_velocity_7_30": f"{operational_context.get('rolling_velocity_7_30', 4.5):.2f}x",
                "mcc_c1_velocity_7_90": f"{operational_context.get('mcc_c1_velocity_7_90', 5.0):.2f}x",
                "error_velocity_7_30": f"{operational_context.get('error_velocity_7_30', 3.0):.2f}x"
            },
            "top_shap_features": ml_result.get("top_shap_features", [
                {"feature": "max_utilization_hist", "importance": 0.52},
                {"feature": "mcc_c1_velocity_7_90", "importance": 0.38},
                {"feature": "rolling_velocity_7_30", "importance": 0.29}
            ]),
            "recommended_action": "Khóa thẻ tức thì (Card Block) & Chuyển hồ sơ phòng chống gian lận tẩu tán tài sản thực địa"
        }

    def get_concept_prompt_demo(self, risk_class: int = 0) -> tuple:
        """
        Nạp mẫu System Prompt (.md) từ configs/prompts và tạo JSON Payload minh họa concept cho Cell 48.
        
        Returns:
            tuple: (sys_prompt_text, payload_json_str, estimated_tokens)
        """
        if risk_class == 2:
            prompt_file = "system_prompt_skiptracing.md"
            user_profile = {
                "id": 2085, "current_age_2024": 42, "yearly_income_num": 55000.0,
                "credit_limit": 10000.0, "max_utilization_hist": 0.95
            }
            ml_result = {
                "risk_score": 88.5,
                "top_shap_features": [
                    {"feature": "max_utilization_hist", "importance": 0.52, "value": "95% utilization"},
                    {"feature": "mcc_c1_velocity_7_90", "importance": 0.38, "value": "5.0x"},
                    {"feature": "rolling_velocity_7_30", "importance": 0.29, "value": "4.5x"}
                ]
            }
            context = {
                "rolling_velocity_7_30": 4.5,
                "mcc_c1_velocity_7_90": 5.0,
                "error_velocity_7_30": 3.0
            }
            payload = self._build_skiptracing_payload(user_profile, ml_result, context)
        elif risk_class == 1:
            prompt_file = "system_prompt_collection.md"
            user_profile = {
                "id": 1408, "current_age_2024": 29, "yearly_income_num": 36000.0,
                "credit_limit": 5000.0, "max_utilization_hist": 0.78
            }
            ml_result = {"risk_score": 45.0}
            context = {
                "rolling_velocity_7_30": 2.5,
                "error_velocity_7_30": 1.0
            }
            payload = self._build_collection_payload(user_profile, ml_result, context)
        else:
            prompt_file = "system_prompt_xai.md"
            user_profile = {
                "id": 1042, "current_age_2024": 35, "credit_limit": 10000.0, "max_utilization_hist": 0.15
            }
            ml_result = {
                "risk_score": 12.5,
                "shap_contributions": [
                    {"feature": "max_utilization_hist", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Hạn mức sử dụng thấp"},
                    {"feature": "rolling_velocity_7_30", "observed_value": "1.0", "shap_importance": "-0.12", "description": "Gia tốc giao dịch bình thường"}
                ]
            }
            context = {
                "rolling_velocity_7_30": 1.0,
                "error_velocity_7_30": 0.0,
                "mcc_c1_velocity_7_90": 0.0
            }
            payload = self._build_xai_payload(user_profile, ml_result, context)

        prompt_path = os.path.join(self.prompts_dir, prompt_file)
        sys_prompt = Path(prompt_path).read_text(encoding="utf-8") if os.path.exists(prompt_path) else ""
        payload_str = json.dumps(payload, indent=2, ensure_ascii=False)
        total_text = sys_prompt + "\n" + payload_str
        estimated_tokens = len(total_text.split())
        return sys_prompt, payload_str, estimated_tokens

    def _generate_mock_response(self, risk_score: float, payload: dict) -> str:
        """Sinh phản hồi mô phỏng chuẩn nghiệp vụ Gian lận Thẻ (Transaction Fraud Ops)."""
        if risk_score >= 70.0:
            return f"""### 🛡️ [SMARTSHIELD HIGH EVASION DIAGNOSTIC REPORT] - ID: `{payload['target_subject']['client_id']}`
* **Mức độ Rủi ro:** 🔴 **VERY HIGH RISK / EVASION & BUST-OUT ALERT**
* **Trạng thái cảnh báo:** `{payload['evasion_indicators']['status']}`
* **Gia tốc giao dịch 7d/30d:** `{payload['evasion_indicators']['rolling_velocity_7_30']}`
* **Gia tốc lỗi bảo mật 7d:** `{payload['evasion_indicators']['error_velocity_7_30']}`
* **Gia tốc quẹt thẻ rủi ro (Red MCC C1):** `{payload['evasion_indicators']['mcc_c1_velocity_7_90']}`

#### 1. PHÂN TÍCH SHAP FEATURE IMPORTANCE & MẪU HÌNH GIAN LẬN
- **Chạm trần hạn mức thẻ (max_utilization_hist):** Đóng góp SHAP lớn nhất (+0.52). Lịch sử chi tiêu quẹt cạn thẻ sát hạn mức cực đoan.
- **Tăng tốc quẹt thẻ Red MCC Cụm 1 (Chuyển tiền/Thuê xe):** Đóng góp SHAP (+0.38). Phát hiện hành vi tẩu tán tài sản nhanh trước khi trốn nợ.
- **Tăng tốc số giao dịch ngắn hạn (rolling_velocity_7_30):** Đóng góp SHAP (+0.29). Gia tốc chi tiêu tăng vọt báo hiệu mất khả năng thanh toán.

#### 2. KHUYẾN NGHỊ HÀNH ĐỘNG VẬN HÀNH (SMART ACTION TRIGGER)
- 🛑 **Khóa thẻ tự động (Auto Card Block):** Lập tức kích hoạt lệnh phong tỏa thẻ trên Core Banking System để bảo vệ dòng tiền.
- 🚨 **Chuyển hồ sơ phòng chống gian lận thực địa:** Đưa khách hàng vào diện theo dõi khẩn cấp và chuyển thông tin cho đội thu hồi thực địa.
"""
        elif risk_score >= 35.0:
            return f"""### 📊 BÁO CÁO CẢNH BÁO RỦI RO GIAO DỊCH NGHI VẤN (MEDIUM RISK ALERT)
- **Mã khách hàng:** `{payload['client_info']['client_id']}`
- **Gia tốc giao dịch:** `{payload['risk_triggers']['rolling_velocity_7_30']}`
- **Gia tốc lỗi bảo mật:** `{payload['risk_triggers']['error_velocity_7_30']}`

#### 1. PHÂN TÍCH TÍN HIỆU CẢNH BÁO RỦI RO
- Phát hiện gia tốc chi tiêu ngắn hạn có dấu hiệu bất thường.
- Tỷ lệ lỗi bảo mật nhập sai thông tin tăng đột ngột trong 7 ngày qua.

#### 2. HÀNH ĐỘNG KHUYẾN NGHỊ FRAUD OPS
- **Hành động:** {payload['debt_restructuring_constraints']['recommended_action']}
- **Kênh thông báo:** {payload['debt_restructuring_constraints']['channel_trigger']}
"""
        else:
            profile = payload['client_profile']
            assess = payload['ml_assessment']
            shap_0 = assess['top_shap_contributions'][0] if len(assess['top_shap_contributions']) > 0 else {"observed_value": "15.0%", "shap_importance": "-0.18"}
            shap_1 = assess['top_shap_contributions'][1] if len(assess['top_shap_contributions']) > 1 else {"observed_value": "1.0", "shap_importance": "-0.12"}
            return f"""### 🧬 BẢN ĐÁNH GIÁ RỦI RO GIAO DỊCH (TRANSACTION FRAUD XAI MEMORANDUM)
* **Mã khách hàng:** `{profile['client_id']}`
* **Điểm rủi ro ML:** `{assess['predicted_risk_score']}` ({assess['risk_segment']})

#### 1. PHÂN TÍCH GIẢI THÍCH MÔ HÌNH (SHAP INTERPRETATION)
- **Tỷ lệ sử dụng hạn mức (max_utilization_hist):** {shap_0['observed_value']} (Đóng góp SHAP: `{shap_0['shap_importance']}`).
- **Gia tốc giao dịch (rolling_velocity_7_30):** {shap_1['observed_value']} (Đóng góp SHAP: `{shap_1['shap_importance']}`).

#### 2. KẾT LUẬN & HÀNH ĐỘNG
- Rủi ro tín dụng hiện tại ở mức **Bình thường (Low Risk)**. Duy trì hạn mức hiện tại và tiếp tục theo dõi biến động định kỳ hàng tháng.
- Rủi ro tín dụng hiện tại ở mức **Bình thường (Low Risk)**. Duy trì hạn mức hiện tại và tiếp tục theo dõi biến động định kỳ hàng tháng.
"""


def run_router_demo(router):
    """
    Runs the GenAI routing demonstration scenarios.
    
    Args:
        router (GenAIRouter): Initialized GenAIRouter instance.
    """
    print("=== BẮT ĐẦU CHẠY THỬ NGHIỆM ĐỊNH TUYẾN TẦNG 3 (GEMINI API ROUTER) ===\n")

    # 1. High Risk Scenario (risk_score >= 70)
    profile_high = {
        "id": 2085, "current_age": 29, "yearly_income_num": 35000.0,
        "total_debt_num": 28000.0, "credit_score": 590, "total_credit_limit": 30000.0
    }
    ml_high = {
        "predicted_class": 1, "framework": "Framework 4 (Continuous Loss)", "risk_score": 85.5,
        "shap_contributions": [
            {"feature": "max_utilization_hist", "observed_value": "95.0%", "shap_importance": "+0.52", "description": "Lịch sử chi tiêu quẹt cạn thẻ sát hạn mức cực đoan"},
            {"feature": "red_mcc_ratio", "observed_value": "68.0%", "shap_importance": "+0.38", "description": "Tập trung chi tiêu ngành Red MCC (Chuyển tiền/Thuê xe)"},
            {"feature": "rolling_velocity_7_30", "observed_value": "4.5x", "shap_importance": "+0.29", "description": "Gia tốc giao dịch đột biến ngắn hạn"}
        ]
    }
    context_high = {"dpd_status": "30 DPD / Rapid Utilization Spike"}

    print("[DEMO HIGH RISK >= 70]")
    mode_high, report_high = router.route_and_generate(profile_high, ml_high, context_high)
    print(f"-> Chế độ định tuyến: {mode_high}")
    print(report_high)
    print("-" * 80 + "\n")

    # 2. Medium Risk Scenario (35 <= risk_score < 70)
    profile_med = {
        "id": 1408, "current_age": 42, "yearly_income_num": 50000.0,
        "total_debt_num": 25000.0, "credit_score": 640, "total_credit_limit": 20000.0
    }
    ml_med = {
        "predicted_class": 1, "framework": "Framework 2 (Bust-Out Risk)", "risk_score": 52.0,
        "shap_contributions": [
            {"feature": "rolling_velocity_7_30", "observed_value": "2.5x", "shap_importance": "+0.25", "description": "Gia tốc chi tiêu tăng nhanh"},
            {"feature": "error_velocity_7_30", "observed_value": "3.0", "shap_importance": "+0.18", "description": "Lỗi nhập sai PIN/CVV ngắn hạn"}
        ]
    }
    context_med = {"dpd_status": "Current / Soft Delinquency Risk"}

    print("[DEMO MEDIUM RISK 35-70]")
    mode_med, report_med = router.route_and_generate(profile_med, ml_med, context_med)
    print(f"-> Chế độ định tuyến: {mode_med}")
    print(report_med)
    print("-" * 80 + "\n")

    # 3. Low Risk Scenario (risk_score < 35)
    profile_low = {
        "id": 1042, "current_age": 35, "yearly_income_num": 65000.0,
        "total_debt_num": 12000.0, "credit_score": 710, "total_credit_limit": 10000.0
    }
    ml_low = {
        "predicted_class": 0, "framework": "Framework 1 (EWS Risk)", "risk_score": 12.5,
        "shap_contributions": [
            {"feature": "max_utilization_hist", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Tỷ lệ sử dụng hạn mức thấp"},
            {"feature": "rolling_velocity_7_30", "observed_value": "1.0", "shap_importance": "-0.12", "description": "Vận tốc giao dịch bình thường"}
        ]
    }
    context_low = {"dpd_status": "Current / No delinquency"}

    print("[DEMO LOW RISK < 35]")
    mode_low, report_low = router.route_and_generate(profile_low, ml_low, context_low)
    print(f"-> Chế độ định tuyến: {mode_low}")
    print(report_low)

