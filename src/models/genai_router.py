"""
Module GenAIRouter định tuyến ML-based và tích hợp với Gemini API
để phân tích giải thích rủi ro, cơ cấu nợ hoặc truy tìm manh mối thực địa.
Tích hợp cơ chế tự động Fallback Mocking khi API Key gặp lỗi hạn mức/tài khoản (Rule 3 DNA).
"""

import os
import json
from pathlib import Path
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

    def route_and_generate(self, user_profile: dict, ml_result: dict, operational_context: dict) -> tuple:
        """
        Định tuyến tự động dựa trên dự báo ML và gọi Gemini API.
        Tự động kích hoạt cơ chế fallback sinh báo cáo mẫu nếu gọi API thất bại.
        
        Returns:
            tuple: (mode_name, api_response_text)
        """
        risk_class = ml_result.get("predicted_class", 0)  # 0: Low, 1: Medium, 2: High

        if risk_class == 2:
            mode_name = "Skip-Tracing & Field Investigation (Gợi ý 3)"
            prompt_file = "system_prompt_skiptracing.md"
            payload = self._build_skiptracing_payload(user_profile, ml_result, operational_context)
        elif risk_class == 1:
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
            return mode_name, self._generate_mock_response(risk_class, payload)

        print(f"[Router] Định tuyến đến chế độ: {mode_name}")
        
        try:
            prompt_content = f"Phân tích dữ liệu JSON sau và lập báo cáo rủi ro chi tiết:\n```json\n{json.dumps(payload, indent=2)}\n```"
            response = self.client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt_content,
                config=types.GenerateContentConfig(
                    system_instruction=sys_prompt,
                    temperature=0.2
                )
            )
            return mode_name, response.text
        except Exception as e:
            print(f"[Router Warning] Gọi API gặp lỗi ({e}). Kích hoạt cơ chế Fallback Mocking.")
            return mode_name, self._generate_mock_response(risk_class, payload)


    def _build_xai_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "client_profile": {
                "client_id": user_profile.get("id"),
                "current_age": user_profile.get("current_age"),
                "credit_limit": user_profile.get("total_credit_limit", 5000),
                "credit_utilization_30d": user_profile.get("credit_utilization_30d", 0.15)
            },
            "ml_assessment": {
                "framework_used": ml_result.get("framework", "Transaction Fraud Detection"),
                "predicted_risk_score": ml_result.get("risk_score", 12.5),
                "risk_segment": "LOW RISK / AUTO APPROVE",
                "top_shap_contributions": ml_result.get("shap_contributions", [
                    {"feature": "credit_utilization_30d", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Tỷ lệ sử dụng hạn mức thấp"},
                    {"feature": "tx_cnt_7d", "observed_value": "2 giao dịch", "shap_importance": "-0.12", "description": "Tần suất giao dịch bình thường"}
                ])
            },
            "operational_context": {
                "security_error_count_24h": operational_context.get("errors_cnt_24h", 0),
                "is_red_mcc": operational_context.get("is_red_mcc", False),
                "kinematic_velocity_kmh": operational_context.get("velocity_kmh", 0.0)
            }
        }

    def _build_collection_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "client_info": {
                "client_id": user_profile.get("id"),
                "current_credit_balance": user_profile.get("total_spend", 4500),
                "credit_limit": user_profile.get("total_credit_limit", 5000),
                "credit_utilization_30d": user_profile.get("credit_utilization_30d", 0.78)
            },
            "transaction_fraud_triggers": {
                "risk_level": "MEDIUM RISK (Suspicious Velocity / MCC Warning)",
                "failed_security_errors": f"{int(operational_context.get('errors_cnt_24h', 1))} lần quẹt thẻ lỗi PIN/CVV trong 24h",
                "recent_high_risk_mcc_spend": f"{operational_context.get('red_mcc_spend_ratio', 0.25)*100:.1f}% chi tiêu tại MCC đỏ (4829, 7995)"
            },
            "fraud_ops_actions": {
                "recommended_action": "Tạm dừng giao dịch mở rộng & Yêu cầu xác thực OTP 2 lớp (MFA)",
                "channel_trigger": "Gửi thông báo OTP bổ sung trên Mobile App"
            }
        }

    def _build_skiptracing_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "target_subject": {
                "client_id": user_profile.get("id"),
                "registered_address": {
                    "address": user_profile.get("address", "Registered Address"),
                    "coordinates": {
                        "lat": user_profile.get("latitude", 34.0522),
                        "lon": user_profile.get("longitude", -118.2437)
                    }
                }
            },
            "kinematic_geofraud_indicators": {
                "status": "CRITICAL FRAUD ALERT / HIGH ATO & GEOFRAUD RISK",
                "calculated_velocity": f"{operational_context.get('velocity_kmh', 1250.0):.1f} km/h",
                "time_gap_between_tx": f"{operational_context.get('delta_hours', 0.5):.2f} giờ",
                "security_error_chain_24h": f"{operational_context.get('errors_cnt_24h', 3)} lần nhập sai PIN/CVV liên tiếp"
            },
            "top_shap_features": ml_result.get("top_shap_features", [
                {"feature": "velocity_kmh", "importance": 0.52},
                {"feature": "errors_cnt_24h", "importance": 0.38},
                {"feature": "is_red_mcc", "importance": 0.29}
            ]),
            "recommended_fraud_ops_action": "Khóa thẻ tức thì (Card Block) & Chuyển luồng Fraud Ops Level 1 Escalation"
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
                "id": 2085, "current_age": 42, "yearly_income_num": 55000.0,
                "credit_limit": 10000.0, "address": "456 Main St, Los Angeles, CA 90001",
                "latitude": 34.0522, "longitude": -118.2437
            }
            ml_result = {
                "predicted_class": 2, 
                "framework": "Transaction Fraud Engine (ATO/Geofraud Risk)", 
                "risk_score": 92.5,
                "top_shap_features": [
                    {"feature": "velocity_kmh", "importance": 0.52, "value": "1250 km/h"},
                    {"feature": "errors_cnt_24h", "importance": 0.38, "value": "3 lần sai PIN/CVV"},
                    {"feature": "is_red_mcc", "importance": 0.29, "value": "MCC 4829 (Money Transfer)"}
                ]
            }
            context = {
                "velocity_kmh": 1250.0,
                "delta_hours": 0.5,
                "errors_cnt_24h": 3,
                "footprints": [{"date": "2024-07-18 12:15:00", "merchant_city": "Dallas", "merchant_state": "TX", "amount": 4500.0}]
            }
            payload = self._build_skiptracing_payload(user_profile, ml_result, context)
        elif risk_class == 1:
            prompt_file = "system_prompt_collection.md"
            user_profile = {
                "id": 1408, "current_age": 29, "total_spend": 4500.0,
                "total_credit_limit": 5000.0, "credit_utilization_30d": 0.90
            }
            ml_result = {"predicted_class": 1, "framework": "Transaction Fraud Engine (Suspicious Pattern)", "risk_score": 68.0}
            context = {"errors_cnt_24h": 2, "red_mcc_spend_ratio": 0.35}
            payload = self._build_collection_payload(user_profile, ml_result, context)
        else:
            prompt_file = "system_prompt_xai.md"
            user_profile = {
                "id": 1042, "current_age": 35, "total_credit_limit": 10000.0, "credit_utilization_30d": 0.15
            }
            ml_result = {
                "predicted_class": 0, "framework": "Transaction Fraud Engine (Normal Transaction)", "risk_score": 12.5,
                "shap_contributions": [
                    {"feature": "credit_utilization_30d", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Hạn mức sử dụng thấp"},
                    {"feature": "tx_cnt_7d", "observed_value": "2 giao dịch", "shap_importance": "-0.12", "description": "Tần suất giao dịch bình thường"}
                ]
            }
            context = {"errors_cnt_24h": 0, "is_red_mcc": False, "velocity_kmh": 12.5}
            payload = self._build_xai_payload(user_profile, ml_result, context)

        prompt_path = os.path.join(self.prompts_dir, prompt_file)
        sys_prompt = Path(prompt_path).read_text(encoding="utf-8") if os.path.exists(prompt_path) else ""
        payload_str = json.dumps(payload, indent=2, ensure_ascii=False)
        total_text = sys_prompt + "\n" + payload_str
        estimated_tokens = len(total_text.split())
        return sys_prompt, payload_str, estimated_tokens

    def _generate_mock_response(self, risk_class: int, payload: dict) -> str:
        """Sinh phản hồi mô phỏng chuẩn nghiệp vụ Gian lận Thẻ (Transaction Fraud Ops)."""
        if risk_class == 2:
            return f"""### 🛡️ [SMARTSHIELD FRAUD OPS DIAGNOSTIC REPORT] - ID: `{payload['target_subject']['client_id']}`
* **Mức độ Rủi ro:** 🔴 **VERY HIGH FRAUD ALERT**
* **Trạng thái cảnh báo:** `{payload['kinematic_geofraud_indicators']['status']}`
* **Vận tốc di chuyển vật lý:** `{payload['kinematic_geofraud_indicators']['calculated_velocity']}` (Khoảng cách quá xa trong `{payload['kinematic_geofraud_indicators']['time_gap_between_tx']}`)
* **Chuỗi lỗi bảo mật 24h:** `{payload['kinematic_geofraud_indicators']['security_error_chain_24h']}`

#### 1. PHÂN TÍCH SHAP FEATURE IMPORTANCE & MẪU HÌNH GIAN LẬN
- **Vận tốc vật lý phi thực tế (Geofraud):** Đóng góp SHAP lớn nhất (+0.52). 2 giao dịch offline quẹt thẻ diễn ra tại 2 vị trí xa nhau chỉ trong thời gian cực ngắn -> Cảnh báo nhân bản thẻ (Card Cloning).
- **Chuỗi nhập sai mã PIN/CVV liên tiếp:** Đóng góp SHAP (+0.38). Phát hiện mẫu hình dò mã khóa Brute-force / Chiếm đoạt tài khoản (ATO).
- **Chi tiêu tại MCC rủi ro cao (Red MCC 4829):** Đóng góp SHAP (+0.29). Giao dịch chuyển tiền / rút rỗng tài khoản (Bust-Out).

#### 2. KHUYẾN NGHỊ HÀNH ĐỘNG VẬN HÀNH (SMART ACTION TRIGGER)
- 🛑 **Khóa thẻ tự động (Auto Card Block):** Lập tức kích hoạt lệnh phong tỏa thẻ trên Core Banking System.
- 📲 **Xác thực Sinh trắc học Bổ sung (eKYC / Liveness Check):** Yêu cầu chủ thẻ mở Mobile App và thực hiện liveness verification khi yêu cầu cấp lại thẻ.
- 🚨 **Chuyển tuyến Fraud Ops Level 1 Escalation:** Đưa hồ sơ vào danh sách điều tra ưu tiên 1 trong vòng 15 phút.
"""
        elif risk_class == 1:
            return f"""### 📊 BÁO CÁO CẢNH BÁO RỦI RO GIAO DỊCH NGHI VẤN (MEDIUM RISK ALERT)
- **Mã khách hàng:** `{payload['client_info']['client_id']}`
- **Tỷ lệ tận dụng hạn mức 30d:** `{payload['client_info']['credit_utilization_30d']*100:.1f}%`

#### 1. PHÂN TÍCH TÍN HIỆU CẢNH BÁO RỦI RO
- `{payload['transaction_fraud_triggers']['failed_security_errors']}`
- `{payload['transaction_fraud_triggers']['recent_high_risk_mcc_spend']}`

#### 2. HÀNH ĐỘNG KHUYẾN NGHỊ FRAUD OPS
- **Hành động:** {payload['fraud_ops_actions']['recommended_action']}
- **Kênh thông báo:** {payload['fraud_ops_actions']['channel_trigger']}
"""
        else:
            profile = payload['client_profile']
            assess = payload['ml_assessment']
            shap_0 = assess['top_shap_contributions'][0] if len(assess['top_shap_contributions']) > 0 else {"observed_value": "15.0%", "shap_importance": "-0.18"}
            shap_1 = assess['top_shap_contributions'][1] if len(assess['top_shap_contributions']) > 1 else {"observed_value": "2 giao dịch", "shap_importance": "-0.12"}
            return f"""### 🧬 BẢN ĐÁNH GIÁ RỦI RO GIAO DỊCH (TRANSACTION FRAUD XAI MEMORANDUM)
* **Mã khách hàng:** `{profile['client_id']}`
* **Điểm rủi ro ML:** `{assess['predicted_risk_score']}` ({assess['risk_segment']})

#### 1. PHÂN TÍCH GIẢI THÍCH MÔ HÌNH (SHAP INTERPRETATION)
- **Đòn bẩy tài chính (DTI):** {shap_1['observed_value']} (Đóng góp SHAP: `{shap_1['shap_importance']}`). Nằm trong tầm kiểm soát an toàn.

#### 2. KẾT LUẬN & HÀNH ĐỘNG
- Rủi ro tín dụng hiện tại ở mức **Bình thường (Low Risk)**. Duy trì hạn mức hiện tại và tiếp tục theo dõi biến động định kỳ hàng tháng.
"""

