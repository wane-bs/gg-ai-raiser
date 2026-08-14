---
name: gemini-genai-profiler
description: >-
  Hướng dẫn tích hợp Google Gemini API để sinh hồ sơ đánh giá rủi ro tín dụng tiếng Việt tự nhiên tự động giải thích kết quả mô hình Machine Learning.
---

# Google Gemini API Integration & Risk Profiler Guide

Skill này hướng dẫn quy trình kết nối và tối ưu hóa hệ thống xuất hồ sơ phân tích hành vi trốn nợ tự động (GenAI Profiler Engine) sử dụng **Google Gemini API** (`#BuildwithGoogleAI`).

---

## 1. Nguyên lý Thiết kế Prompt cho Lĩnh vực Tín dụng

Để đảm bảo kết quả phân tích có tính thuyết phục cao đối với chuyên viên thu hồi nợ, prompt cần tuân thủ cấu trúc sau:
1. **Vai trò (Role)**: Hệ thống Phân tích Rủi ro Tín dụng Cao cấp.
2. **Đầu vào (Input Data)**:
   - Chỉ số điểm rủi ro (Risk Probability) từ mô hình LightGBM.
   - Các đặc trưng tài chính biến động mạnh (Top SHAP values hoặc đặc trưng trễ hạn cực đại).
   - Chuỗi lịch sử thanh toán `PAY_0` $\rightarrow$ `PAY_6` và biến động nợ.
3. **Định dạng Đầu ra (Format)**:
   - Phân tích bằng tiếng Việt tự nhiên, trực quan, chuyên nghiệp.
   - Đề xuất giải pháp hành động cụ thể (Ví dụ: Chuyển nhóm nợ, thực hiện cuộc gọi nhắc nhở tự động, gửi cảnh báo pháp lý).

---

## 2. Mã mẫu Tích hợp Google Gemini API (Python SDK)

Sử dụng thư viện chính thức `google-generativeai` để kết nối với mô hình `gemini-2.5-flash` (hoặc phiên bản mới nhất).

```python
import os
import google.generativeai as genai
from typing import Dict, Any

# Cấu hình API Key thông qua biến môi trường bảo mật
API_KEY = os.getenv("GEMINI_API_KEY")
if not API_KEY:
    raise ValueError("GEMINI_API_KEY is not set in environment variables.")

genai.configure(api_key=API_KEY)

def generate_risk_profile(client_data: Dict[str, Any], shap_features: Dict[str, float]) -> str:
    model = genai.GenerativeModel("gemini-2.5-flash")
    
    # Thiết kế prompt chi tiết
    prompt = f"""
    Bạn là trợ lý AI chuyên nghiệp phân tích rủi ro tín dụng của ngân hàng. 
    Hãy phân tích hành vi của khách hàng dưới đây và viết một báo cáo chẩn đoán rủi ro trốn nợ bằng Tiếng Việt.

    Dữ liệu khách hàng:
    - Trạng thái thanh toán gần nhất (PAY_0): {client_data.get('PAY_0')} (Tháng trễ hạn)
    - Trạng thái thanh toán cách đây 6 tháng (PAY_6): {client_data.get('PAY_6')}
    - Số tháng trễ hạn tối đa: {client_data.get('pay_max')}
    - Xác suất trốn nợ dự báo từ mô hình ML: {client_data.get('ml_probability'):.2%}
    
    Đặc trưng biến động đóng góp chính vào rủi ro (SHAP Values):
    {shap_features}

    Yêu cầu báo cáo bao gồm:
    1. Đánh giá mức độ rủi ro (Cao / Trung bình / Thấp).
    2. Giải thích rõ ràng nguyên nhân chính dẫn đến rủi ro trốn nợ dựa trên dữ liệu.
    3. Đề xuất kịch bản xử lý tự động phù hợp cho bộ phận thu hồi nợ.
    """
    
    response = model.generate_content(
        prompt,
        generation_config=genai.types.GenerationConfig(
            temperature=0.2, # Đặt nhiệt độ thấp để có tính chính xác cao, khoa học
            max_output_tokens=800
        )
    )
    return response.text
```

---

## 3. Quản lý Lỗi và Giới hạn Tần suất (Rate Limiting)

Khi tích hợp trong các ứng dụng thực tế quy mô lớn (ví dụ nạp lô lớn hồ sơ):
- **Rate Limit Handling**: Sử dụng kỹ thuật Exponential Backoff để thử lại khi gặp mã lỗi `429` (Rate limit exceeded).
- **Fallback**: Nếu Gemini API không khả dụng, hệ thống phải tự động chuyển sang fallback xuất báo cáo theo template định dạng sẵn dựa trên ngưỡng đặc trưng toán học.
- **Bảo mật**: Tuyệt đối không gửi thông tin định danh trực tiếp của khách hàng (như Họ tên, Số CMT, Số điện thoại) lên API. Chỉ gửi các mã ID nội bộ (`SK_ID_CURR`) đã ẩn danh hóa.
