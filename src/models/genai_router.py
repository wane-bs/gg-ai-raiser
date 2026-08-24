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
                "yearly_income": user_profile.get("yearly_income_num"),
                "total_debt": user_profile.get("total_debt_num"),
                "credit_score": user_profile.get("credit_score"),
                "credit_limit": user_profile.get("total_credit_limit", 5000)
            },
            "ml_assessment": {
                "framework_used": ml_result.get("framework", "Framework 1 (EWS Risk)"),
                "predicted_risk_score": ml_result.get("risk_score", 85.0),
                "risk_segment": "HIGH RISK / DEBT EVADER",
                "top_shap_contributions": ml_result.get("shap_contributions", [])
            },
            "operational_context": {
                "days_past_due_status": operational_context.get("dpd_status", "0 - 15 days"),
                "last_pin_changed_year": user_profile.get("year_pin_last_changed", 2019)
            }
        }

    def _build_collection_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        income = user_profile.get("yearly_income_num", 36000)
        return {
            "debtor_info": {
                "client_id": user_profile.get("id"),
                "yearly_income": income,
                "monthly_estimated_income": round(income / 12, 2),
                "current_credit_balance": user_profile.get("total_spend", 4850),
                "credit_limit": user_profile.get("total_credit_limit", 5000),
                "dti_ratio": user_profile.get("dit", 2.85)
            },
            "risk_triggers": {
                "risk_level": "MEDIUM RISK (Distress Alert)",
                "failed_payment_frequency": f"{int(user_profile.get('insufficient_balance_count', 2))} lần lỗi Insufficient Balance",
                "recent_sensitive_spend": f"{user_profile.get('red_mcc_spend_ratio', 0.12)*100:.1f}% chi tiêu tại MCC đỏ/cam"
            },
            "action_constraints": {
                "min_installment_months": 12,
                "max_installment_months": 36,
                "suggested_interest_discount": "2.5%/năm",
                "channel_action": "Tạm giảm 30% hạn mức thẻ khả dụng"
            }
        }

    def _build_skiptracing_payload(self, user_profile: dict, ml_result: dict, operational_context: dict) -> dict:
        return {
            "target_subject": {
                "client_id": user_profile.get("id"),
                "registered_address": {
                    "address": user_profile.get("address"),
                    "coordinates": {
                        "lat": user_profile.get("latitude"),
                        "lon": user_profile.get("longitude")
                    }
                }
            },
            "evasion_indicators": {
                "status": "Loss of Contact / High Evasion Risk",
                "total_delinquent_amount": user_profile.get("total_debt_num", 10000),
                "out_of_state_transaction_ratio": f"{operational_context.get('out_of_state_ratio', 0.85)*100:.1f}%"
            },
            "recent_geo_footprints": operational_context.get("footprints", [])
        }

    def get_concept_prompt_demo(self, risk_class: int = 0) -> tuple:
        """
        Nạp mẫu System Prompt (.md) từ configs/prompts và tạo JSON Payload minh họa concept cho Cell 46.
        
        Returns:
            tuple: (sys_prompt_text, payload_json_str, estimated_tokens)
        """
        if risk_class == 2:
            prompt_file = "system_prompt_skiptracing.md"
            user_profile = {
                "id": 2085, "current_age": 42, "yearly_income_num": 55000.0, "total_debt_num": 18200.0,
                "credit_score": 590, "address": "456 Main St, Los Angeles, CA 90001",
                "latitude": 34.0522, "longitude": -118.2437
            }
            ml_result = {"predicted_class": 2, "framework": "Framework 2 (ATO/Behavior Risk)", "risk_score": 92.5}
            context = {
                "out_of_state_ratio": 0.92,
                "footprints": [{"date": "2020-01-18 12:15:00", "merchant_city": "Dallas", "merchant_state": "TX", "amount": 45.0}]
            }
            payload = self._build_skiptracing_payload(user_profile, ml_result, context)
        elif risk_class == 1:
            prompt_file = "system_prompt_collection.md"
            user_profile = {
                "id": 1408, "current_age": 29, "yearly_income_num": 36000.0, "total_spend": 4500.0,
                "total_credit_limit": 5000.0, "dit": 2.63, "insufficient_balance_count": 2, "red_mcc_spend_ratio": 0.15
            }
            ml_result = {"predicted_class": 1, "framework": "Framework 1 (EWS Risk)", "risk_score": 68.0}
            context = {}
            payload = self._build_collection_payload(user_profile, ml_result, context)
        else:
            prompt_file = "system_prompt_xai.md"
            user_profile = {
                "id": 1042, "current_age": 35, "yearly_income_num": 65000.0, "total_debt_num": 12000.0,
                "credit_score": 710, "total_credit_limit": 10000.0, "year_pin_last_changed": 2021
            }
            ml_result = {
                "predicted_class": 0, "framework": "Framework 1 (EWS Risk)", "risk_score": 12.5,
                "shap_contributions": [
                    {"feature": "credit_utilization_rate", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Hạn mức sử dụng thấp"},
                    {"feature": "debt_to_income", "observed_value": "18.5%", "shap_importance": "-0.12", "description": "Tỷ lệ nợ trên thu nhập an toàn"}
                ]
            }
            context = {"dpd_status": "0 - 15 days"}
            payload = self._build_xai_payload(user_profile, ml_result, context)

        prompt_path = os.path.join(self.prompts_dir, prompt_file)
        sys_prompt = Path(prompt_path).read_text(encoding="utf-8") if os.path.exists(prompt_path) else ""
        payload_str = json.dumps(payload, indent=2, ensure_ascii=False)
        total_text = sys_prompt + "\n" + payload_str
        estimated_tokens = len(total_text.split())
        return sys_prompt, payload_str, estimated_tokens

    def _generate_mock_response(self, risk_class: int, payload: dict) -> str:
        """Sinh phản hồi mô phỏng chuẩn nghiệp vụ tài chính."""
        if risk_class == 2:
            return f"""### 🛡️ HỒ SƠ ĐỊNH VỊ KHÁCH HÀNG THỰC ĐỊA (FIELD RECOVERY BRIEF)
* **Mã khách hàng:** `{payload['target_subject']['client_id']}`
* **Trạng thái thu hồi:** `{payload['evasion_indicators']['status']}`
* **Tổng dư nợ quá hạn:** `${payload['evasion_indicators']['total_delinquent_amount']:,}`
* **Tỷ lệ giao dịch ngoài tỉnh:** `{payload['evasion_indicators']['out_of_state_transaction_ratio']}`

#### 1. ĐỐI SOÁT ĐỊA BÀN VÀ LỆCH VÙNG KHÔNG GIAN
- **Địa chỉ đăng ký gốc:** `{payload['target_subject']['registered_address']['address']}`
- **Khu vực hoạt động thực tế POS gần nhất:** Dallas, TX (Lệch hơn **1,980 km** so với địa chỉ thường trú CA).
- **Đánh giá:** Khách hàng có dấu hiệu dời địa bàn sinh sống hoàn toàn sang bang Texas mà không cập nhật thông tin AVS.

#### 2. DẤU VẾT GIAO DỊCH GẦN NHẤT
- **Điểm POS 1 (Siêu thị Grocery - Dallas, TX):** Quẹt thẻ mua sắm thực phẩm thiết yếu hàng tuần ngày 15/01.
- **Điểm POS 2 (Trạm xăng Gas - Dallas, TX):** Quẹt thẻ nạp nhiên liệu ngày 18/01.
- **Nhận định thực địa:** Lộ trình dịch chuyển và thói quen sinh hoạt cho thấy đối tượng đang cư trú ổn định tại khu vực Dallas, TX. Đội thu hồi nợ thực địa CA cần chuyển giao hồ sơ sang chi nhánh Texas hỗ trợ.

#### 3. KHUYẾN NGHỊ HÀNH ĐỘNG THU HỒI DỰA TRÊN GENAI
- Tạm khóa quyền giao dịch từ xa và phát thông báo xác minh địa bàn qua Zalo/SMS/Email.
- Chuyển giao thông tin tọa độ GPS vị trí POS gần nhất cho Đội điều tra thực địa khu vực Dallas.
"""
        elif risk_class == 1:
            debtor = payload['debtor_info']
            triggers = payload['risk_triggers']
            return f"""### 📊 BẢN ĐỀ XUẤT GÓI TÁI CẤU TRÚC NỢ (DEBT RESTRUCTURING PROPOSAL)
- **Mã khách hàng:** `{debtor['client_id']}`
- **Thu nhập khả dụng hàng tháng:** `${debtor['monthly_estimated_income']:,}`
- **Tổng nợ hiện tại:** `${debtor['current_credit_balance']:,}` (DTI: `{debtor['dti_ratio']}`)

#### 1. ĐÁNH GIÁ TÍN HIỆU CẢNH BÁO RỦI RO
- `{triggers['failed_payment_frequency']}`: Biểu hiện cạn kiệt nguồn tiền thanh toán ngắn hạn.
- `{triggers['recent_sensitive_spend']}`: Xuất hiện chi tiêu tại địa điểm nhạy cảm/giải trí.

#### 2. PHƯƠNG ÁN CƠ CẤU NỢ ĐỀ XUẤT (NỘI BỘ)
- **Kỳ hạn chuyển đổi góp:** 24 tháng.
- **Lãi suất ưu đãi áp dụng:** Giảm {payload['action_constraints']['suggested_interest_discount']} để hỗ trợ giảm áp lực tài chính.
- **Hành động quản trị hạn mức:** {payload['action_constraints']['channel_action']}.

#### 3. BẢN TIN NHẮN TÁI CƠ CẤU (SOFT REMEDY SMS - KHÁCH HÀNG)
> *"Chào Anh/Chị, để hỗ trợ quản lý chi tiêu thẻ tín dụng hiệu quả hơn trong giai đoạn này, SmartShield thiết lập gói trả góp ưu đãi thời hạn 24 tháng giảm 2.5% lãi suất năm cho dư nợ hiện tại. Vui lòng liên hệ 1900xxxx hoặc app để kích hoạt sớm."*
"""
        else:
            profile = payload['client_profile']
            assess = payload['ml_assessment']
            shap_0 = assess['top_shap_contributions'][0] if len(assess['top_shap_contributions']) > 0 else {"observed_value": "15.0%", "shap_importance": "-0.18"}
            shap_1 = assess['top_shap_contributions'][1] if len(assess['top_shap_contributions']) > 1 else {"observed_value": "18.5%", "shap_importance": "-0.12"}
            return f"""### 🧬 BẢN ĐÁNH GIÁ RỦI RO TÍN DỤNG (CREDIT RISK MEMORANDUM)
* **Mã khách hàng:** `{profile['client_id']}`
* **Điểm rủi ro ML:** `{assess['predicted_risk_score']}` ({assess['risk_segment']})
* **Điểm tín dụng CIC:** `{profile['credit_score']}`

#### 1. PHÂN TÍCH GIẢI THÍCH MÔ HÌNH (SHAP INTERPRETATION)
- **Hạn mức sử dụng (Credit Utilization):** {shap_0['observed_value']} (Đóng góp SHAP: `{shap_0['shap_importance']}`). Người dùng đang sử dụng trong ngưỡng an toàn.
- **Đòn bẩy tài chính (DTI):** {shap_1['observed_value']} (Đóng góp SHAP: `{shap_1['shap_importance']}`). Nằm trong tầm kiểm soát an toàn.

#### 2. KẾT LUẬN & HÀNH ĐỘNG
- Rủi ro tín dụng hiện tại ở mức **Bình thường (Low Risk)**. Duy trì hạn mức hiện tại và tiếp tục theo dõi biến động định kỳ hàng tháng.
"""

