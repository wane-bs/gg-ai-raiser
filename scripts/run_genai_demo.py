"""
Script demo kiểm thử Tầng 3 GenAI Router:
Nạp 3 kịch bản rủi ro tương ứng 3 lớp ML, tự động định tuyến và gọi Gemini API
để sinh báo cáo phân tích rủi ro tương ứng.
"""

import sys
import os

# Add base_dir to sys.path so 'src' module can be imported properly
base_dir = r"c:\Users\FUJITSU\Downloads\ai-riser"
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)
if os.path.join(base_dir, "src") not in sys.path:
    sys.path.insert(0, os.path.join(base_dir, "src"))

from src.models.genai_router import GenAIRouter


def main():
    print("=== STARTING TẦNG 3 GENAI ROUTER DEMO ===")
    
    # 1. Khởi tạo Router
    router = GenAIRouter(base_dir=base_dir)
    
    # Kiểm tra API Key
    if not router.api_key:
        print("[Lỗi] Biến môi trường GEMINI_API_KEY chưa được cấu hình!")
        print("Vui lòng chạy lệnh cấu hình trước: $env:GEMINI_API_KEY=\"api_key_cua_ban\"")
        sys.exit(1)

    # 2. Định nghĩa 3 kịch bản mẫu giả lập từ kết quả ML Tầng 2
    
    # Kịch bản 1: ML Class = 0 (Low Risk) -> Dự kiến đi vào XAI Underwriting
    profile_1 = {
        "id": 1042,
        "current_age": 35,
        "yearly_income_num": 65000.0,
        "total_debt_num": 12000.0,
        "credit_score": 710,
        "total_credit_limit": 10000.0,
        "year_pin_last_changed": 2021
    }
    ml_result_1 = {
        "predicted_class": 0,
        "framework": "Framework 1 (EWS Risk)",
        "risk_score": 12.5,
        "shap_contributions": [
            {"feature": "credit_utilization_rate", "observed_value": "15.0%", "shap_importance": "-0.18", "description": "Tỷ lệ sử dụng hạn mức thấp"},
            {"feature": "dit", "observed_value": "0.18", "shap_importance": "-0.12", "description": "Tỷ lệ nợ trên thu nhập an toàn"}
        ]
    }
    context_1 = {
        "dpd_status": "Current / No delinquency"
    }

    # Kịch bản 2: ML Class = 1 (Medium Risk) -> Dự kiến đi vào Smart Collection
    profile_2 = {
        "id": 1408,
        "current_age": 42,
        "yearly_income_num": 36000.0,
        "total_debt_num": 95000.0,
        "credit_score": 580,
        "total_credit_limit": 5000.0,
        "dit": 2.63,
        "total_spend": 4500.0,
        "insufficient_balance_count": 2,
        "red_mcc_spend_ratio": 0.15
    }
    ml_result_2 = {
        "predicted_class": 1,
        "framework": "Framework 1 (EWS Risk)",
        "risk_score": 58.0
    }
    context_2 = {
        "dpd_status": "1 - 15 days past due"
    }

    # Kịch bản 3: ML Class = 2 (High Risk) -> Dự kiến đi vào Skip-Tracing
    profile_3 = {
        "id": 1822,
        "current_age": 28,
        "yearly_income_num": 24000.0,
        "total_debt_num": 18200.0,
        "credit_score": 490,
        "address": "456 Main St, Los Angeles, CA 90001",
        "latitude": 34.0522,
        "longitude": -118.2437
    }
    ml_result_3 = {
        "predicted_class": 2,
        "framework": "Framework 3 (Behavioral Archetypes)",
        "risk_score": 92.0
    }
    context_3 = {
        "out_of_state_ratio": 0.92,
        "footprints": [
            {"date": "2020-01-15 18:30:00", "merchant_city": "Dallas", "merchant_state": "TX", "zip": 75201, "mcc_description": "Supermarkets", "amount": 85.5, "distance_from_home_km": 1980.5},
            {"date": "2020-01-18 12:15:00", "merchant_city": "Dallas", "merchant_state": "TX", "zip": 75204, "mcc_description": "Service Stations", "amount": 45.0, "distance_from_home_km": 1982.1}
        ]
    }

    scenarios = [
        ("KỊCH BẢN 1: LOW RISK", profile_1, ml_result_1, context_1),
        ("KỊCH BẢN 2: MEDIUM RISK", profile_2, ml_result_2, context_2),
        ("KỊCH BẢN 3: HIGH RISK", profile_3, ml_result_3, context_3)
    ]

    outputs = []
    
    for title, profile, ml_res, ctx in scenarios:
        print(f"\n>>> Đang xử lý {title}...")
        try:
            mode_name, response_text = router.route_and_generate(profile, ml_res, ctx)
            
            output_block = f"""## 📌 {title}
* **Chế độ định tuyến:** `{mode_name}`

### 📝 Kết quả báo cáo từ Gemini API:
{response_text}

---
"""
            outputs.append(output_block)
            print("[Thành công] Đã sinh báo cáo rủi ro.")
        except Exception as e:
            print(f"[Thất bại] Lỗi khi xử lý {title}: {e}")

    # 3. Xuất kết quả demo ra file docs/03_analytics_experiments/genai_demo_output.md
    docs_dir = os.path.join(base_dir, "docs", "03_analytics_experiments")
    os.makedirs(docs_dir, exist_ok=True)
    output_file = os.path.join(docs_dir, "genai_demo_output.md")
    
    md_header = f"""# BÁO CÁO KIỂM THỬ TỰ ĐỘNG ĐỊNH TUYẾN TẦNG 3 GENAI
> **Hệ thống:** SmartShield GenAI Decision Router  
> **Model sử dụng:** `gemini-3.6-flash`



Báo cáo này được sinh tự động bởi module `src/models/genai_router.py` sử dụng nhãn ML dự báo để định tuyến và gọi Gemini API với 3 hệ thống System Prompts khác nhau.

---
"""
    
    full_output = md_header + "\n".join(outputs)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(full_output)
        
    print(f"\n=== Đã lưu báo cáo kiểm thử demo tại {output_file} ===")


if __name__ == '__main__':
    main()
