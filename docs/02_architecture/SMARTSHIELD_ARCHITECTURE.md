# Kiến Trúc Hệ Thống & Luồng Xử Lý SmartShield
## Continuous Identity Assurance & Behavioral Risk Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Sản phẩm**: SmartShield - Digital Onboarding & Continuous Identity Assurance Engine  
> **Định vị nghiệp vụ**: Hệ thống giám sát rủi ro 3 tầng kết hợp giữa **Machine Learning truyền thống** và **Google GenAI Profiler (Gemini API)**.

---

## 1. 🏗️ Kiến Trúc Hệ Thống & Luồng Dữ Liệu (End-to-End Pipeline)

```mermaid
graph TD
    A["Core Banking Data<br/>(Users + Cards + Txns + MCC)"] --> B["TẦNG 1: Static Onboarding & eKYC Assurance<br/>(AVS Match, Logic Nhân khẩu, Haversine Distance)"]
    B --> C["TẦNG 2: Continuous Behavioral Engine<br/>(Kinematic Geofraud, ATO Velocity, Bust-Out Index)"]
    C --> D["Hybrid Predictive Engine<br/>(LightGBM / XGBoost + Isolation Forest)"]
    D --> E["Risk Score & SHAP Top Features<br/>(Risk Level: HIGH / MEDIUM / LOW)"]
    
    subgraph GenAI ["TẦNG 3: Intelligent Decisioning & GenAI Profiler (#BuildwithGoogleAI)"]
        E --> F["Google Gemini API Engine"]
        F --> F1["XAI Report Generator<br/>(Báo cáo chẩn đoán bằng Tiếng Việt tự nhiên)"]
        F --> F2["Dynamic Cut-off Scoring<br/>(Tự động điều chỉnh ngưỡng duyệt vay CLV > CAC)"]
        F --> F3["Smart Action & Fraud Ops Alert<br/>(Tạm khóa thẻ / Chuyển hồ sơ Thẩm định)"]
    end
```

---

## 2. 💡 Chi Tiết 3 Tầng Kiến Trúc Nghiệp Vụ

### **Tầng 1: Static Onboarding Verification & eKYC Assurance (Risk Tech Engine)**
* **Mục tiêu**: Chặn đứng các hồ sơ giả lập (Synthetic ID) ngay tại bước đăng ký vay/mở thẻ tín dụng.
* **Logic xử lý**:
  - Đối soát tính hợp lý của thông tin nhân khẩu: `current_age`, `birth_year`, `retirement_age` đối chiếu với thu nhập khai báo `yearly_income`.
  - Xác minh địa chỉ AVS: Kiểm tra lỗi `errors = 'Bad Zipcode'`, so khớp mã bưu chính zip code với tọa độ cư trú (`latitude`, `longitude`).

### **Tầng 2: Continuous eKYC & Transaction Monitoring (Behavioral Engine)**
* **Mục tiêu**: Phát hiện hành vi chiếm đoạt tài khoản (ATO) và bùng nợ/tẩu tán tài sản (Bust-Out).
* **Logic xử lý**:
  - **Kinematic Geofraud**: Phát hiện khoảng cách và vận tốc di chuyển bất khả thi giữa 2 giao dịch liên tiếp $v = \frac{\Delta d}{\Delta t} > 800\text{ km/h}$.
  - **Brute-force & ATO Alert**: Đếm tần suất xuất hiện chuỗi lỗi `Bad PIN`, `Bad CVV`, `Bad Expiration` trong cửa sổ trượt 15–60 phút, đặc biệt ngay sau khi đổi mã PIN (`year_pin_last_changed`).
  - **Bust-Out Detector**: Cảnh báo khi tỷ lệ sử dụng hạn mức $\text{Credit Utilization} > 90\%$ đi kèm các giao dịch tại mọi nhóm MCC có rủi ro (**4829** Chuyển tiền, **5094** Vàng bạc, **7995** Cờ bạc, 7393 (Detective/Security), 8111 (Legal Services), 5813 (Drinking Places), 5921 (Package Stores), 5816 (Digital Goods - Games)).

### **Tầng 3: Intelligent Decisioning & XAI Dashboard (Analytics & BI Layer)**
* **Mục tiêu**: Chuyển hóa điểm rủi ro phức tạp thành hành động vận hành thực tế và báo cáo bằng tiếng Việt tự nhiên.
* **Mô hình Hybrid**:
  - **LightGBM / XGBoost**: Phân loại mức độ rủi ro (Low / Medium / High Risk).
  - **Isolation Forest**: Phát hiện bất thường giao dịch không giám sát (Unsupervised Anomaly Detection).
  - **SHAP (SHapley Additive exPlanations)**: Trích xuất 3–5 tính năng đóng góp lớn nhất vào điểm rủi ro.
  - **Google Gemini API**: Đọc đầu ra SHAP và lịch sử giao dịch để sinh báo cáo chẩn đoán Explainable AI (XAI).

---

## 3. 🎯 Phạm Vi Trách Nhiệm Trọng Tâm Của Data Analyst (DA Scope)

1. **Feature Engineering & Behavioral Analytics**: Trích xuất và chuẩn hóa 3 cụm biến đặc trưng lõi từ dữ liệu thô.
2. **Scorecard Calibration & Rule Engine Design**: Phân tích ma trận đánh đổi (Trade-off Analysis) giữa tỷ lệ phê duyệt (Approval Rate) và tỷ lệ gian lận (Fraud Rate) để thiết lập **Dynamic Cut-offs** dựa trên bài toán $\text{CLV} > \text{CAC}$.
3. **Performance Monitoring & Dashboarding**: Thiết kế Dashboard Power BI thời gian thực giám sát phễu Onboarding, hiệu suất eKYC, chỉ số FPD/NPL và độ trễ SLA ($< 2\text{ phút}$).

---

## 4. 📋 Mẫu Báo Cáo Chẩn Đoán Rủi Ro Từ Google Gemini API (XAI Sample Report)

```markdown
### [SMARTSHIELD XAI RISK REPORT] - ID Khách hàng: HC-88204

* **Mức độ rủi ro**: CAO (Cảnh báo Đỏ - Xác suất FPD/Bust-Out: 91.2%)
* **Phân tích nguyên nhân rủi ro hàng đầu (Top SHAP Contributors)**:
  1. Tỷ lệ sử dụng hạn mức thẻ (Credit Utilization) tăng đột biến lên 96.5% trong vòng 24 giờ qua.
  2. Giao dịch phát sinh tại Merchant MCC 4829 (Money Transfer / Chuyển tiền) với số tiền $4,500.
  3. Xuất hiện chuỗi 3 giao dịch liên tiếp bị lỗi `Bad PIN` trong cửa sổ trượt 15 phút.
  4. Khoảng cách Haversine giữa tọa độ POS giao dịch và địa chỉ đăng ký cư trú vượt quá 450 km.
* **Đề xuất hành động nghiệp vụ (Recommended Actions)**:
  - Tự động kích hoạt quy trình tạm khóa chiều thanh toán xuất (Outgoing Txn) của thẻ tín dụng.
  - Chuyển hồ sơ sang Đội điều tra Gian lận (Fraud Operations) xác minh liveness eKYC nâng cao.
  - Gửi SMS/Email xác thực sinh trắc học bổ sung qua ứng dụng Home Credit App.
```
