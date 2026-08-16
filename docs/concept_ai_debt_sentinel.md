# Concept Chủ Đạo: AI Debt Sentinel & Early-Warning Recovery

*(Hệ thống AI Tự động Giám sát Hành vi Tín dụng & Cảnh báo Sớm Dấu hiệu Rủi ro/Trốn nợ)*

> **Định vị:** Sản phẩm bám sát đề tài đăng ký **"AI Debt Tracking & Risk Warning System"**, kết hợp giữa **Machine Learning truyền thống** (phát hiện bất thường/phân loại rủi ro trên dữ liệu Banking & Finance) và **Generative AI - Gemini** (tổng hợp hồ sơ, giải thích nguyên nhân và tự động soạn thảo hành động can thiệp).

---

## 1. 🏗️ Kiến Trúc Hệ Thống & Luồng Xử Lý Dữ Liệu

```mermaid
graph TD
    A["Banking & Finance Dataset<br/>(Users + Cards + Transactions + MCC)"] --> B["Feature Engineering Engine<br/>(DTI ratio, Tần suất Error, Đột biến MCC, Credit Utilization)"]
    B --> C["ML Predictive Model<br/>(LightGBM / XGBoost / Isolation Forest)"]
    C --> D["Risk Score & Trigger<br/>(High / Medium / Low + Top SHAP Features)"]
    D --> E["Google AI - Gemini API / Gemma"]
    
    subgraph GenAI ["Google GenAI Profiler Engine (#BuildwithGoogleAI)"]
        E --> E1["Tự động tạo Báo cáo Đánh giá Rủi ro (XAI)"]
        E --> E2["Đề xuất Kế hoạch Can thiệp / Cơ cấu nợ"]
        E --> E3["Tạo Email/SMS thông báo thông minh cho User"]
    end
```

---

## 2. 💡 Chi Tiết Các Trụ Cột Tính Năng

### 1. Feature Engineering Từ Dataset Để Bắt Trọn Hành Vi

* **Chỉ số Sức khỏe Tài chính (Financial Distress):**
  * $\text{DTI (Debt-to-Income)} = \frac{\text{total\_debt}}{\text{yearly\_income}}$
  * $\text{Credit Utilization Rate} = \frac{\sum \text{amount giao dịch kỳ hiện tại}}{\text{credit\_limit}}$
* **Dấu hiệu Hành vi Bất Thường (Behavioral Signals):**
  * Tần suất xuất hiện errors (ví dụ: *Insufficient Balance*, *Bad PIN*) trong chuỗi thời gian gần nhất.
  * Tần suất chi tiêu đột biến ở các nhóm ngành rủi ro (`mcc_codes` liên quan đến chuyển tiền `4829`, cờ bạc `7995`, đá quý `5094`).

### 2. Mô Hình Phân Loại Rủi Ro (Predictive Engine)

* Sử dụng **LightGBM / XGBoost** để phân loại khách hàng vào 3 phân khúc rủi ro: **Bình thường (Low)**, **Cảnh báo sớm (Medium)**, và **Nguy cơ cao/Dấu hiệu trốn nợ (High)**.
* Sử dụng **SHAP (SHapley Additive exPlanations)** để trích xuất top 3–5 lý do hàng đầu khiến hệ thống chấm điểm rủi ro cao.

### 3. Tự Động Hóa Với Gemini API (Google AI Integration - Trọng số 30%)

* **Explainable AI Report Generator:** Gemini đọc các features quan trọng và lịch sử giao dịch gần nhất để sinh bản tóm tắt tự nhiên:
  > *"Khách hàng ID 1042: Cảnh báo mức ĐỎ. Lý do: Tỷ lệ sử dụng hạn mức thẻ đạt 98%, phát sinh 4 lần lỗi Insufficient Balance trong tuần qua, phát sinh giao dịch chuyển tiền đột biến. Khuyến nghị: Tạm khóa thẻ tín dụng phụ và kích hoạt quy trình liên hệ xác minh."*
* **Smart Collection / Restructuring Action:** Tự động tạo văn bản đề xuất gói cơ cấu lại kỳ hạn trả nợ phù hợp với mức thu nhập `yearly_income` của khách hàng.
