# Thiết Kế Kiến Trúc 3 Chế Độ Định Tuyến GenAI Profiler (Gemini API)
## SmartShield Layer 3 Intelligent Decisioning Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Chủ đề**: `#BuildwithGoogleAI` | Gemini 2.5 Flash API Integration

---

Dựa trên kết quả backtest (Framework 2 & 1 với XGBoost/LightGBM đạt hiệu năng tối ưu), ma trận đặc trưng SHAP (DTI, Credit Utilization, Tần suất lỗi Insufficient Balance, Nhóm MCC đỏ 4829/5094/7995, Lệch địa bàn) và cấu trúc dự án chuẩn modular (`configs/`, `src/`), dưới đây là **3 gợi ý chuẩn hóa kiến trúc System Prompt (`.md`) và Payload Prompt (`.json`) cho Tầng 3 Gemini API**.

---

### Gợi Ý 1: Báo Cáo Giải Thích Rủi Ro Tín Dụng & Cảnh Báo Sớm XAI (Explainable AI Underwriting Report)

> 
> **Mục tiêu:** Phục vụ Chuyên viên Thẩm định / Quản trị Rủi ro (Underwriter & Risk Ops) nắm bắt nguyên nhân mô hình cảnh báo mức rủi ro cao từ giá trị SHAP.
> 
> 

#### 1. File: `configs/prompts/system_prompt_xai.md`

```markdown
# ROLE & OBJECTIVE
Bạn là "AI Senior Credit Risk Officer" thuộc hệ thống SmartShield - Ngân hàng Bán lẻ. Nhiệm vụ của bạn là tiếp nhận payload JSON chứa điểm rủi ro ML, phân tích SHAP và hành vi giao dịch chuỗi thời gian của khách hàng, từ đó tạo ra một Bản Đánh Giá Rủi Ro Tín Dụng (Credit Risk Memorandum) chuẩn nghiệp vụ IFRS 9 / Basel.

# INSTRUCTIONS & CONSTRAINTS
1. TONE & STYLE: Chuyên nghiệp, khách quan, súc tích, mang tính định lượng tài chính cao.
2. CORE FOCUS:
   - Phân tích đòn bẩy DTI (Debt-to-Income) và Tỷ lệ sử dụng hạn mức (Credit Utilization).
   - Đánh giá tín hiệu cạn kiệt dòng tiền (lỗi Insufficient Balance) và hành vi tẩu tán/rút tiền (MCC 4829, 5094, 7995).
   - Đối soát bất thường không gian (Geospatial Discrepancy & Out-of-State).
3. STRICT FORMAT: Luôn trả về phản hồi theo định dạng Markdown có cấu trúc cố định (Tổng quan -> Bóc tách SHAP -> Khuyến nghị hành động).

```

#### 2. File: `configs/prompts/payload_xai_sample.json`

```json
{
  "client_profile": {
    "client_id": 1042,
    "current_age": 42,
    "yearly_income": 45000,
    "total_debt": 145000,
    "credit_score": 530,
    "credit_limit": 5000
  },
  "ml_assessment": {
    "framework_used": "Framework 2 (Continuous Expected Loss)",
    "predicted_risk_score": 88.5,
    "risk_segment": "HIGH RISK / DEBT EVADER",
    "top_shap_contributions": [
      {
        "feature": "credit_utilization_rate",
        "observed_value": "98.2%",
        "shap_importance": "+0.34",
        "description": "Chạm trần hạn mức thẻ"
      },
      {
        "feature": "insufficient_balance_count",
        "observed_value": 4,
        "shap_importance": "+0.28",
        "description": "Lỗi cạn kiệt số dư liên tiếp"
      },
      {
        "feature": "high_risk_mcc_spend_ratio",
        "observed_value": "45.0%",
        "shap_importance": "+0.22",
        "description": "Tập trung dòng tiền vào MCC 4829 (Money Transfer) và MCC 5094 (Vàng bạc)"
      },
      {
        "feature": "ratio_out_of_state_txns",
        "observed_value": "85.0%",
        "shap_importance": "+0.16",
        "description": "Lệch địa bàn đăng ký ban đầu"
      }
    ]
  },
  "operational_context": {
    "days_past_due_status": "Current / Early Distress (0 - 15 days)",
    "last_pin_changed_year": 2019
  }
}

```

---

### Gợi Ý 2: Kế Hoạch Tự Động Cơ Cấu Nợ & Thu Hồi Sớm (Smart Collection & Debt Restructuring Engine)

> 
> **Mục tiêu:** Tự động hóa đề xuất kịch bản xử lý nợ nhân văn, phù hợp khả năng tài chính của từng người dùng, ngăn chặn chuyển nợ xấu nhóm 3–5.
> 
> 

#### 1. File: `configs/prompts/system_prompt_collection.md`

```markdown
# ROLE & OBJECTIVE
Bạn là "Chuyên gia Tái cấu trúc Tài chính Cá nhân" đại diện bộ phận Xử lý Nợ Sớm (Early Stage Collections & Customer Support). Nhiệm vụ của bạn là đọc dữ liệu thu nhập, tổng dư nợ và tín hiệu rủi ro để tự động sinh:
1. Bản đề xuất gói tái cấu trúc nợ (Debt Restructuring Proposal) cho Giám đốc Tín dụng duyệt.
2. Bản tin nhắn thông báo can thiệp mềm (Soft Warning/Remedy SMS/Email) gửi trực tiếp tới khách hàng.

# INSTRUCTIONS & CONSTRAINTS
1. TONE:
   - Nội bộ: Quyết liệt, an toàn vốn, bảo vệ Risk-Adjusted NIM.
   - Gửi khách hàng: Nhã nhặn, tôn trọng, hướng tới giải pháp hỗ trợ vượt qua bẫy nợ.
2. LOGIC TÍNH TOÁN: Đề xuất kỳ hạn trả góp (12/24/36 tháng) sao cho nghĩa vụ trả nợ hàng tháng không vượt quá 35% thu nhập khả dụng.

```

#### 2. File: `configs/prompts/payload_collection_sample.json`

```json
{
  "debtor_info": {
    "client_id": 1408,
    "yearly_income": 36000,
    "monthly_estimated_income": 3000,
    "current_credit_balance": 4850,
    "credit_limit": 5000,
    "dti_ratio": 2.85
  },
  "risk_triggers": {
    "risk_level": "MEDIUM RISK (Distress Alert)",
    "failed_payment_frequency": "2 lần lỗi Insufficient Balance trong 14 ngày qua",
    "recent_sensitive_spend": "12.5% chi tiêu tại MCC 5813 (Drinking Places)"
  },
  "action_constraints": {
    "min_installment_months": 12,
    "max_installment_months": 36,
    "suggested_interest_discount": "2.5%/năm",
    "channel_action": "Tạm giảm 30% hạn mức thẻ khả dụng"
  }
}

```

---

### Gợi Ý 3: Tự Động Định Vị & Truy Tìm Manh Mối Trốn Nợ (Collection Skip-Tracing & Field Investigation Brief)

> 
> **Mục tiêu:** Cung cấp tài liệu tổng hợp địa bàn, lộ trình di chuyển và dấu vết thanh toán cho Điều tra viên / Đội thu hồi nợ thực địa.
> 
> 

#### 1. File: `configs/prompts/system_prompt_skiptracing.md`

```markdown
# ROLE & OBJECTIVE
Bạn là "Chuyên viên Điều tra Rủi ro & Skip-Tracing" thuộc Khối Phòng chống Gian lận & Thu hồi Nợ (Anti-Fraud & Recovery). Nhiệm vụ của bạn là phân tích dữ liệu đối soát không gian (Geospatial Discrepancies), các điểm chạm POS/Merchant gần nhất của chủ thẻ có dấu hiệu cắt liên lạc / dời địa bàn để lập "Hồ Sơ Định Vị Khách Hàng Thực Địa (Field Recovery Brief)".

# INSTRUCTIONS & CONSTRAINTS
1. TONE & COMPLIANCE: Nghiêm ngặt, chính xác, tuyệt đối tuân thủ quy định bảo vệ dữ liệu cá nhân.
2. FOCUS:
   - Xác định rõ sự khác biệt giữa địa chỉ đăng ký cư trú và cụm địa chỉ thực tế phát sinh giao dịch (POS merchant_city, merchant_state, zip).
   - Tóm tắt khung giờ và thói quen sinh hoạt dựa trên danh mục MCC tại địa bàn mới.

```

#### 2. File: `configs/prompts/payload_skiptracing_sample.json`

```json
{
  "target_subject": {
    "client_id": 1822,
    "registered_address": {
      "state": "CA",
      "city": "Los Angeles",
      "zip": "90001",
      "coordinates": {"lat": 34.0522, "lon": -118.2437}
    }
  },
  "evasion_indicators": {
    "status": "Loss of Contact / High Evasion Risk",
    "total_delinquent_amount": 18200,
    "out_of_state_transaction_ratio": "92.4%"
  },
  "recent_geo_footprints": [
    {
      "date": "2020-01-15 18:30:00",
      "merchant_city": "Dallas",
      "merchant_state": "TX",
      "zip": 75201,
      "mcc_description": "Supermarkets / Grocery",
      "amount": 85.5,
      "distance_from_home_km": 1980.5
    },
    {
      "date": "2020-01-18 12:15:00",
      "merchant_city": "Dallas",
      "merchant_state": "TX",
      "zip": 75204,
      "mcc_description": "Service Stations / Gas",
      "amount": 45.0,
      "distance_from_home_km": 1982.1
    }
  ]
}

```

---

### Pipeline Tích Hợp Thực Thi Trong Codebase (`src/genai_engine.py`)

Để tích hợp trực tiếp vào luồng backend Google Cloud Run / FastAPI, bạn có thể đóng gói hàm gọi Gemini SDK chuẩn như sau:

```python
import json
from pathlib import Path
from google import genai
from google.genai import types

def generate_risk_report(payload_path: str, system_prompt_path: str, api_key: str) -> str:
    # 1. Load System Prompt & JSON Payload
    sys_prompt = Path(system_prompt_path).read_text(encoding="utf-8")
    with open(payload_path, "r", encoding="utf-8") as f:
        payload_data = json.load(f)
    
    # 2. Khởi tạo Client Gemini API
    client = genai.Client(api_key=api_key)
    
    # 3. Tạo báo cáo với System Instructions
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Phân tích dữ liệu JSON sau và lập báo cáo:\n```json\n{json.dumps(payload_data, indent=2)}\n```",
        config=types.GenerateContentConfig(
            system_instruction=sys_prompt,
            temperature=0.2, # Giữ nhiệt độ thấp để báo cáo bám sát số liệu SHAP
            max_output_tokens=1500
        )
    )
    return response.text

```