# BÁO CÁO CÔNG NGHỆ TỔNG HỢP DỰ ÁN SMARTSHIELD
## Hệ Thống Giám Sát Rủi Ro Đa Tầng, eKYC Động & Agentic GenAI Profiler
### Hồ Sơ Dự Thi Cuộc Thi GDG Cloud HCMC AI Riser 2026 - Track: Home Racer

---

> [!NOTE]
> Báo cáo này tổng hợp toàn bộ các kết quả phân tích nghiệp vụ, kiến trúc kỹ thuật, thực nghiệm mô hình Machine Learning và tích hợp GenAI từ dự án **SmartShield**. Dữ liệu thống kê được cập nhật chính xác theo kết quả thực thi thực tế từ notebook [`presentation_analyst_v2.ipynb`](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/presentation_analyst_v2.ipynb) và pipeline Backtest [`src/models/backtest_engine.py`](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/models/backtest_engine.py).

---

## 1. 🌐 Tổng Quan Ý Tưởng & Bài Toán Kinh Tế (Executive Summary)

### 1.1. Bối cảnh & Điểm nghẽn thị trường
Thị trường tài chính tiêu dùng và ngân hàng số đối mặt với các hình thức gian lận tinh vi:
* **Synthetic Identity Fraud**: Kẻ gian tạo hồ sơ giả từ thông tin nhân khẩu và địa chỉ không nhất quán nhằm vượt qua eKYC tĩnh lúc đăng ký.
* **Account Takeover (ATO)**: Chiếm quyền kiểm soát thẻ tín dụng thông qua dò mã PIN, CVV và thực hiện giao dịch bất thường.
* **Bust-Out Fraud**: Rút rỗng hạn mức thẻ tín dụng tại các mã ngành hàng rủi ro cao trước khi biến mất hoàn toàn.

### 1.2. Bài toán kinh tế
SmartShield hướng tới tối ưu hóa chỉ số **Risk-Adjusted NIM (Net Interest Margin)**:
$$\text{Risk-Adjusted NIM} = \text{Portfolio Yield} - \text{Cost of Funds (CoF)} - \text{Cost of Risk (CoR)} - \text{OpEx}$$
Mục tiêu là hạ chỉ số rủi ro trốn nợ/FPD để giảm thiểu **Cost of Risk (CoR)** thông qua các mục tiêu KPIs:
* **Kiểm soát rủi ro**: Giảm tỷ lệ trễ hạn kỳ đầu tiên $\text{FPD} \le 1.0\%$ (baseline $1.8\%$).
* **Hiệu quả vận hành**: SLA phê duyệt tự động $< 2\text{ phút}$, tỷ lệ duyệt sai (False Positive Rate) $< 3\%$.
* **Tự động duyệt vay**: Đạt tỷ lệ tự động duyệt (Straight-Through Processing - STP) $\ge 75\%$.

---

## 2. 🏗️ Kiến Trúc Hệ Thống Đa Tầng (3-Tier Risk Engine)

SmartShield triển khai cơ chế phòng thủ 3 tầng kết hợp kiểm soát danh tính tĩnh và động học hành vi liên tục:

```mermaid
graph TD
    A["Core Banking Data (Users, Cards, Txns)"] --> B["TẦNG 1: Static Onboarding & eKYC Assurance"]
    B -->|AVS Match & Demographics| C["TẦNG 2: Continuous Behavioral Engine"]
    C -->|Velocity & ATO Alert & Bust-Out| D["Hybrid ML Predictive Engine (LightGBM / XGBoost)"]
    D -->|Risk Scores & PR-AUC / F1 Optimization| E["TẦNG 3: GenAI Decision Router & XAI Dashboard"]
    
    subgraph GenAI ["Tầng 3: Intelligent Decisioning (#BuildwithGoogleAI)"]
        E --> F["Google Gemini API Engine"]
        F --> F1["Explainable AI Diagnostic Report (Low Risk)"]
        F --> F2["Smart Restructuring & Early Collection (Medium Risk)"]
        F --> F3["Skip-Tracing Field Recovery Brief (High Risk)"]
    end
```

### Các tầng xử lý chi tiết:
1. **Tầng 1 (Real-time Demographic & AVS Check)**: Đối soát thông tin nhân thân đăng ký và xác minh địa chỉ AVS bằng công thức địa lý Haversine.
2. **Tầng 2 (Behavioral Risk Engine & Temporal OOT ML)**: Giám sát liên tục các đặc trưng động học giao dịch (vận tốc trượt 7d/30d/60d/90d, lỗi thẻ liên tiếp và tỷ lệ lấp đầy hạn mức tại 21 Red MCCs thực chứng).
3. **Tầng 3 (GenAI Decision Router)**: Sử dụng nhãn rủi ro từ Tầng 2 để định tuyến thông minh hồ sơ sang các kịch bản tương tác (XAI Report, Smart Restructuring, Field Collection Brief) qua **Google Gemini API**.

---

## 3. 📊 Phân Tích Thực Chứng & Tối Ưu Hóa Hệ Thống (Fact-based Optimization)

Dựa trên phân tích phân phối thực tế từ `presentation_analyst_v2.ipynb`:

### 3.1. Phân lập Khách hàng Ma (Ghost Users)
* **Ghost Users**: Phát hiện **1,697 Ghost Users** (0 giao dịch trong 3 năm) là tập Junk tuyệt đối.
* **Active Users (ACT)**: Giữ lại **303 khách hàng hoạt động thực tế** để tập trung xây dựng tập đặc trưng trượt động và huấn luyện mô hình.

### 3.2. Định danh & Phân cụm 21 Mã Red MCCs Thực Chứng (Mann-Whitney U & Chi-Square)
* **21 Mã Red MCCs**: Được tự động lọc qua thuật toán ($p < 0.05$):
  $$[3359, 3389, 3395, 3640, 3722, 3771, 4121, 4722, 4784, 4829, 4899, 5311, 5621, 5655, 7349, 7922, 7996, 8041, 8043, 8099, 8931]$$
* **Kiểm định Mann-Whitney U (Credit Score)**: $U = 22,786,416.0$, $p = 1.6167 \times 10^{-9} < 0.05$.
* **Kiểm định Chi-Square (Error Rate)**: $\chi^2 = 21.2996$, $p = 3.9282 \times 10^{-6} < 0.05$.
* **3 Cụm K-Means Red MCC (Cell 24)**:
  - **Cụm 0**: Ngành hàng tiêu dùng người già nợ cao (Thời trang nữ `5621`, Kính mắt `8043`).
  - **Cụm 1**: Ngành rủi ro thanh khoản & chuyển tiền cao nhất (Thuê xe `3395`, Chuyển tiền `4829`).
  - **Cụm 2**: Ngành dịch vụ y tế & du lịch nợ thấp (`4722`, `8041`, `8931`).

---

## 4. 🏆 Kết Quả Thực Nghiệm Backtest Mô Hình ML Dự Báo Out-of-Time (H2/2024)

Hệ thống đã triển khai pipeline kiểm thử dự báo Out-of-Time (X từ lịch sử H1/2022-H1/2024, Y từ tương lai H2/2024) để đối chiếu hiệu năng 4 cửa sổ trượt:

### 4.1. Bảng xếp hạng Leaderboard Out-of-Time

| Thứ hạng | Mô hình | Khung Logic | Cửa sổ trượt | Xử lý mất cân bằng | Accuracy | Precision | Recall | F1-Score | PR-AUC | ROC-AUC |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: |
| **#1** | `XGBoost` | Framework 3 | **30d** | `smote` | 0.9032 | 0.8421 | 0.8421 | **0.8421** | **0.9257** | 0.8684 |
| **#2** | `XGBoost` | Framework 3 | **7d** | `class_weight` | 0.8871 | 0.8000 | 0.8421 | **0.8205** | **0.9279** | 0.8553 |
| **#3** | `LightGBM` | Framework 3 | **90d** | `class_weight` | 0.8710 | 0.7200 | 0.9474 | **0.8182** | **0.9197** | 0.8553 |
| **#4** | `LightGBM` | Framework 3 | **7d** | `class_weight` | 0.8710 | 0.7391 | 0.8947 | **0.8095** | **0.9148** | 0.8509 |
| **#5** | `LightGBM` | Framework 3 | **30d** | `smote` | 0.8387 | 0.6552 | 1.0000 | **0.7917** | **0.9470** | 0.9079 |
| **#12** | `Isolation Forest` | Framework 3 | **30d** | `unsupervised` | 0.6129 | **0.8571** | 0.3158 | **0.4615** | **0.7288** | 0.6009 |

---

## 5. 🤖 Tích Hợp Google Gemini GenAI Profiler (#BuildwithGoogleAI)

### 5.1. Định tuyến thông minh theo khung rủi ro
* **Low Risk Profile**: Sinh báo cáo giải trình XAI minh bạch giải thích cho khách hàng về lý do phê duyệt tín dụng.
* **Medium Risk Profile**: Kích hoạt tư vấn cơ cấu lại khoản nợ (Debt Restructuring Options).
* **High Risk Profile**: Trích xuất hồ sơ khẩn cấp (Skip-Tracing Recovery Brief) cho chuyên viên thu hồi nợ trực tiếp.

### 5.2. Kết quả minh họa báo cáo chẩn đoán GenAI
```markdown
### [SMARTSHIELD GENAI DIAGNOSTIC REPORT] - ID: ACT-USER-303

* **Mức độ rủi ro**: HIGH RISK (Xác suất vỡ nợ dự báo H2/2024: 84.2%)
* **Chỉ số hành vi cốt lõi**:
  - Tần suất giao dịch tại MCC Cụm 1 (Thuê xe / Chuyển tiền 4829) trượt 30 ngày tăng vọt lên 21.65 lần.
  - Số lần phát sinh lỗi quẹt thẻ trượt 90 ngày đạt 2.24 lần.
  - Chỉ số nợ trên thu nhập DIT đạt 1.81 (ngưỡng rủi ro nợ nần cao).
* **Đề xuất kịch bản xử lý tự động**:
  1. Lập tức kích hoạt yêu cầu xác thực MFA cho toàn bộ giao dịch tại mã MCC 4829.
  2. Tạm khóa hạn mức rút tiền mặt qua cổng POS.
  3. Chuyển hồ sơ sang hệ thống nhắc nợ tự động Voicebot và nhóm thẩm định chuyên sâu.
```
