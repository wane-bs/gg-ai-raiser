# Kiến Trúc Hệ Thống & Luồng Xử Lý SmartShield
## Continuous Identity Assurance & Behavioral Risk Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Sản phẩm**: SmartShield - Digital Onboarding & Continuous Identity Assurance Engine  
> **Định vị nghiệp vụ**: Hệ thống giám sát rủi ro 3 tầng kết hợp giữa **Machine Learning truyền thống** và **Google GenAI Profiler (Gemini API)**.

---

## 1. 🏗️ Kiến Trúc Hệ Thống & Luồng Dữ Liệu (End-to-End Pipeline)

```mermaid
graph TD
    A["Core Banking Data<br/>(Users + Cards + Txns + MCC)"] --> B["TẦNG 1: Static Onboarding & eKYC Assurance<br/>(AVS Match, Logic Nhân khẩu, Dynamic Age)"]
    B --> C["TẦNG 2: Continuous Behavioral Engine<br/>(Risk Velocity 7d/30d/90d, Red MCC K-Means, Framework 4 Score)"]
    C --> D["Hybrid Predictive Engine<br/>(LightGBM / XGBoost Regressor + Isolation Forest)"]
    D --> E["Continuous Risk Score & SHAP Top Features<br/>(Score in 0-100: HIGH / MEDIUM / LOW)"]
    
    subgraph GenAI ["TẦNG 3: Intelligent Decisioning & GenAI Profiler (#BuildwithGoogleAI)"]
        E --> F["Google Gemini API Router Engine"]
        F --> F1["XAI Underwriting Report<br/>(Low Risk < 35: Báo cáo IFRS 9 Stage 1)"]
        F --> F2["Smart Collection & Debt Restructuring<br/>(Medium Risk 35-70: Gói hỗ trợ trả góp < 35% income)"]
        F --> F3["Skip-Tracing & High Evasion Risk<br/>(High Risk >= 70: Khóa thẻ & Hồ sơ điều tra thực địa)"]
    end
```

---

## 2. 💡 Chi Tiết 3 Tầng Kiến Trúc Nghiệp Vụ

### **Tầng 1: Static Onboarding Verification & eKYC Assurance (Risk Tech Engine)**
* **Mục tiêu**: Chặn đứng các hồ sơ giả lập (Synthetic ID) ngay tại bước đăng ký vay/mở thẻ tín dụng.
* **Logic xử lý**:
  - Đối soát tính hợp lý của thông tin nhân khẩu: `current_age_2024`, `birth_year`, `reference_year` đối chiếu với thu nhập khai báo `yearly_income`.
  - Phân lập tập người dùng hoạt động thực tế (ACT) và lọc bỏ tập người dùng Ma (Ghost Users).
  - **Tuân thủ Tín dụng Bình đẳng (Fair Lending)**: Thực hiện **Fairness Exclusion** — loại bỏ thuộc tính nhạy cảm Giới tính (`gender`) và không thiết lập các luật tự động từ chối theo Độ tuổi (`current_age`), tuân thủ chuẩn **ECOA (Regulation B)** và **UK Equality Act 2010**.

### **Tầng 2: Continuous eKYC & Transaction Monitoring (Behavioral Engine)**
* **Mục tiêu**: Dự báo sớm nguy cơ bùng nợ (Bust-Out) và chiếm đoạt tài khoản (ATO).
* **Logic xử lý**:
  - **Risk Velocity & Multi-Window Interactions**: Tính toán toán tử gia tốc rủi ro ngắn hạn chia cho dài hạn (`rolling_velocity_7_30`, `error_velocity_7_30`, `mcc_c1_velocity_7_90`).
  - **Quantitative Red MCC Discovery**: Phân tích định lượng nhận diện 21 mã Red MCCs dựa trên Tỷ lệ lỗi giao dịch $> 3\%$ hoặc Điểm tín dụng $< 710$, gom cụm K-Means ($k=3$).
  - **Framework 4 Continuous Scoring**: Dự báo điểm rủi ro liên tục $Score \in [0, 100]$ thông qua thuật toán LightGBM Regressor (hoàn toàn không dùng `gender` hay chặn tuổi $\ge 62$ trong ma trận biến độc lập $X$).

### **Tầng 3: Intelligent Decisioning & XAI Dashboard (Analytics & BI Layer)**
* **Mục tiêu**: Định tuyến thông minh và sinh báo cáo tự động bằng tiếng Việt theo 3 phân nhóm rủi ro (Low Risk, Medium Risk, High Risk) mà không cần dùng thông tin vị trí không gian.
* **Mô hình Hybrid**:
  - **LightGBM / XGBoost Regressor**: Chấm điểm rủi ro liên tục.
  - **Isolation Forest**: Phát hiện bất thường giao dịch không giám sát.
  - **Google Gemini API Router**: Đọc JSON Payload và sinh báo cáo giải thích theo các System Prompt (.md) tương ứng.

---

## 3. 🎯 Phạm Vi Trách Nhiệm Trọng Tâm Của Data Analyst (DA Scope)

1. **Feature Engineering & Behavioral Analytics**: Trích xuất và chuẩn hóa các bộ đặc trưng gia tốc và tương tác đa thời gian.
2. **Scorecard Calibration & Rule Engine Design**: Phân tích ma trận đánh đổi giữa tỷ lệ phê duyệt và rủi ro để thiết lập **Dynamic Cut-offs** ($35.0$ và $70.0$).
3. **Performance Monitoring & Dashboarding**: Thiết kế Dashboard giám sát hiệu suất eKYC, chỉ số FPD/NPL và độ trễ SLA ($< 2\text{ phút}$).
