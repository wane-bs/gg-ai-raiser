# Thiết Kế Kiến Trúc 3 Chế Độ Định Tuyến GenAI Profiler (Gemini API)
## SmartShield Layer 3 Intelligent Decisioning Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Chủ đề**: `#BuildwithGoogleAI` | Gemini 2.5 Flash API Integration

---

Dựa trên kết quả backtest ML Tầng 2 (LightGBM Framework 4 Continuous Risk Score đạt hiệu năng tối ưu), ma trận đặc trưng SHAP (DTI, Credit Utilization, Tần suất lỗi Insufficient Balance/PIN/CVV, Nhóm Red MCCs) và cấu trúc dự án chuẩn modular (`configs/`, `src/`), dưới đây là **3 gợi ý chuẩn hóa kiến trúc System Prompt (`.md`) và Payload Prompt (`.json`) cho Tầng 3 Gemini API**.

---

### Gợi Ý 1: Báo Cáo Giải Thích Rủi Ro Tín Dụng & Cảnh Báo Sớm XAI (Explainable AI Underwriting Report)

> **Mục tiêu:** Phục vụ Chuyên viên Thẩm định / Quản trị Rủi ro (Underwriter & Risk Ops) nắm bắt nguyên nhân mô hình cảnh báo cho nhóm Low Risk ($Score < 35.0$).

#### 1. File: `configs/prompts/system_prompt_xai.md`
Phân tích điểm rủi ro liên tục dưới lăng kính IFRS 9 (Stage 1: Nợ đủ tiêu chuẩn), giải thích tính an toàn dựa trên đòn bẩy tài chính thấp và gia tốc giao dịch ổn định.

#### 2. Payload mẫu (`payload_xai_sample.json`)
```json
{
  "client_profile": {
    "client_id": 1042,
    "current_age_2024": 35,
    "credit_limit": 10000,
    "max_utilization_hist": 0.15
  },
  "ml_assessment": {
    "framework_used": "Framework 4 (Continuous expected loss score)",
    "predicted_risk_score": 12.5,
    "risk_segment": "LOW RISK / AUTO APPROVE",
    "top_shap_contributions": [
      {
        "feature": "max_utilization_hist",
        "observed_value": "15.0%",
        "shap_importance": "-0.18",
        "description": "Tỷ lệ sử dụng hạn mức thấp"
      },
      {
        "feature": "rolling_velocity_7_30",
        "observed_value": "1.0",
        "shap_importance": "-0.12",
        "description": "Gia tốc giao dịch bình thường"
      }
    ]
  },
  "operational_context": {
    "rolling_velocity_7_30": 1.0,
    "error_velocity_7_30": 0.0,
    "mcc_c1_velocity_7_90": 0.0
  }
}
```

---

### Gợi Ý 2: Kế Hoạch Tự Động Cơ Cấu Nợ & Thu Hồi Sớm (Smart Collection & Debt Restructuring Engine)

> **Mục tiêu:** Tự động hóa đề xuất kịch bản xử lý nợ nhân văn cho nhóm Medium Risk ($35.0 \le Score < 70.0$), phù hợp khả năng tài chính của từng người dùng, ngăn chặn chuyển nợ xấu nhóm 3–5 (Stage 2 IFRS 9).

#### 1. File: `configs/prompts/system_prompt_collection.md`
Tự động tính toán gói cơ cấu nợ (kỳ hạn 12/24/36 tháng) sao cho số tiền gốc + lãi mỗi tháng không vượt quá **35% thu nhập khả dụng hàng tháng**.

#### 2. Payload mẫu (`payload_collection_sample.json`)
```json
{
  "client_info": {
    "client_id": 1408,
    "yearly_income": 36000,
    "credit_limit": 5000,
    "max_utilization_hist": 0.78
  },
  "risk_triggers": {
    "risk_level": "MEDIUM RISK (Suspicious Velocity / MCC Warning)",
    "predicted_risk_score": 45.0,
    "rolling_velocity_7_30": "2.50x",
    "error_velocity_7_30": "1.00x"
  },
  "debt_restructuring_constraints": {
    "recommended_action": "Tạm dừng giao dịch mở rộng & Yêu cầu xác thực OTP 2 lớp (MFA)",
    "channel_trigger": "Gửi đề xuất hỗ trợ cơ cấu kỳ hạn 12-36 tháng soft collections"
  }
}
```

---

### Gợi Ý 3: Báo Cáo Cảnh Báo Khẩn Cấp & Thu Hồi Nợ Thực Địa (Skip-Tracing & High Evasion Risk Brief)

> **Mục tiêu:** Cung cấp tài liệu tổng hợp rủi ro tẩu tán tài sản / trốn nợ cho nhóm High Risk ($Score \ge 70.0$, Stage 3 IFRS 9) gửi Đội thu hồi nợ thực địa.

#### 1. File: `configs/prompts/system_prompt_skiptracing.md`
Phân tích hành vi quẹt thẻ cạn hạn mức sát nút (> 95%), gia tốc chi tiêu ngắn hạn và gia tốc quẹt thẻ Red MCC Cụm 1 (Chuyển tiền / Thuê xe) tăng vọt để đề xuất phong tỏa thẻ tự động.

#### 2. Payload mẫu (`payload_skiptracing_sample.json`)
```json
{
  "target_subject": {
    "client_id": 2085,
    "yearly_income": 55000,
    "credit_limit": 10000,
    "max_utilization_hist": 0.95
  },
  "evasion_indicators": {
    "status": "CRITICAL RISK / HIGH EVASION & BUST-OUT ALERT",
    "predicted_risk_score": 88.5,
    "rolling_velocity_7_30": "4.50x",
    "mcc_c1_velocity_7_90": "5.00x",
    "error_velocity_7_30": "3.00x"
  },
  "top_shap_features": [
    {"feature": "max_utilization_hist", "importance": 0.52},
    {"feature": "mcc_c1_velocity_7_90", "importance": 0.38},
    {"feature": "rolling_velocity_7_30", "importance": 0.29}
  ],
  "recommended_action": "Khóa thẻ tức thì (Card Block) & Chuyển hồ sơ phòng chống gian lận tẩu tán tài sản thực địa"
}
```

---

### Pipeline Tích Hợp Thực Thi Trong Codebase (`src/models/genai_router.py`)

Để tích hợp trực tiếp vào luồng backend Google Cloud Run / FastAPI, bạn có thể đóng gói hàm gọi Gemini SDK chuẩn như sau:

```python
import json
from pathlib import Path
from google import genai
from google.genai import types

def generate_risk_report(payload: dict, system_prompt_path: str, api_key: str) -> str:
    # 1. Load System Prompt
    sys_prompt = Path(system_prompt_path).read_text(encoding="utf-8")
    
    # 2. Khởi tạo Client Gemini API
    client = genai.Client(api_key=api_key)
    
    # 3. Tạo báo cáo với System Instructions
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=f"Phân tích dữ liệu JSON sau và lập báo cáo rủi ro chi tiết:\n```json\n{json.dumps(payload, indent=2)}\n```",
        config=types.GenerateContentConfig(
            system_instruction=sys_prompt,
            temperature=0.2, # Giữ nhiệt độ thấp để báo cáo bám sát số liệu SHAP
            max_output_tokens=1500
        )
    )
    return response.text
```