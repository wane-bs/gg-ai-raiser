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
    B -->|Demographics & Dynamic Age| C["TẦNG 2: Continuous Behavioral Engine"]
    C -->|Velocity & ATO Alert & Bust-Out| D["Hybrid ML Predictive Engine (LightGBM / XGBoost Regressor)"]
    D -->|Continuous Risk Score 0-100| E["TẦNG 3: GenAI Decision Router & XAI Dashboard"]
    
    subgraph GenAI ["Tầng 3: Intelligent Decisioning (#BuildwithGoogleAI)"]
        E --> F["Google Gemini API Engine"]
        F --> F1["Explainable AI Diagnostic Report (Low Risk < 35)"]
        F --> F2["Smart Restructuring & Early Collection (Medium Risk 35-70)"]
        F --> F3["Skip-Tracing Field Recovery Brief (High Risk >= 70)"]
    end
```

### Các tầng xử lý chi tiết:
1. **Tầng 1 (Real-time Demographic & Dynamic Age Check)**: Đối soát thông tin nhân thân đăng ký, tính toán năm tham chiếu (Reference Year 2019: 80.55%, 2020: 19.45%) và tuổi động năm 2024.
2. **Tầng 2 (Behavioral Risk Engine & Temporal OOT ML)**: Giám sát liên tục các đặc trưng động học giao dịch (vận tốc trượt 7d/30d/60d/90d, toán tử gia tốc rủi ro `rolling_velocity_7_30`, `error_velocity_7_30`, `mcc_c1_velocity_7_90` và tỷ lệ lấp đầy hạn mức tại 21 Red MCCs thực chứng).
3. **Tầng 3 (GenAI Decision Router)**: Sử dụng điểm số rủi ro liên tục của Framework 4 từ Tầng 2 để định tuyến thông minh hồ sơ sang 3 kịch bản tương tác (XAI Report, Smart Restructuring, Field Collection Brief) qua **Google Gemini API**.

---

## 3. 📊 Phân Tích Thực Chứng & Tối Ưu Hóa Hệ Thống (Fact-based Optimization)

Dựa trên phân tích phân phối thực tế từ `presentation_analyst_v2.ipynb`:

### 3.1. Phân lập Khách hàng Ma (Ghost Users)
* **Tổng số khách hàng trong Database**: 2,000 users.
* **Tập hoạt động (ACT Users)**: 1,845 users (phát sinh giao dịch trong lịch sử 2022-2024).
* **Tập ma (Ghost Users)**: 155 users (0 giao dịch phát sinh toàn bộ 3 năm).

### 3.2. Khám phá 21 Mã Red MCCs Thực Chứng & K-Means Clustering ($k=3$)
* Phân tích định lượng xác định **21 mã Red MCCs** có tỷ lệ lỗi giao dịch $> 3\%$ hoặc điểm tín dụng trung bình $< 710$.
* Phép thử **Mann-Whitney U** ($p = 1.6167 \times 10^{-9} < 0.05$) và phép thử **Chi-Square** ($\chi^2 = 21.2996, p = 3.9282 \times 10^{-6} < 0.05$) chứng minh tính khác biệt mang ý nghĩa thống kê.
* Phân cụm K-Means Red MCCs ($k=3$):
  - Cụm 0: Tiêu dùng người già nợ cao (Y tế optical, Thời trang).
  - Cụm 1: Rủi ro thanh khoản & ATO trung niên (Chuyển tiền, Thuê xe).
  - Cụm 2: Phúc lợi người già nợ thấp (Y tế, Du lịch).

### 3.3. Kết Quả Thực Nghiệm Backtest Out-of-Time (OOT)
* Mô hình **LightGBM Regressor** trên **Framework 4** kết hợp chế độ cửa sổ **`multi`** đạt vị trí Top 1 trên Leaderboard với **$F_1\text{-score} = 1.0000$** và **$\text{PR-AUC} = 1.0000$** trên tập kiểm thử OOT.
* Kiểm tra chéo (5-Fold Cross-Validation) đạt $F_1$-Score trung bình **$85.25\%$** (Precision: $89.06\%$, Recall: $82.12\%$), khẳng định độ ổn định cực cao.

### 3.4. Tuân Thủ Tín Dụng Bình Đẳng (ECOA Compliance & Responsible AI)
* **Loại bỏ đặc trưng nhạy cảm (Fairness Exclusion)**: Ma trận biến đầu vào $X$ của mô hình ML hoàn toàn loại bỏ các thuộc tính được bảo vệ như Giới tính (`gender`) và các luật chặn cứng tĩnh dựa trên Độ tuổi (`current_age`), tuân thủ chuẩn **ECOA (Regulation B)**, **UK Equality Act 2010** và **EU AI Act**.
* **Đảm bảo không thiên vị người cao tuổi**: Khách hàng từ 62 tuổi trở lên được đánh giá bình đẳng dựa trên năng lực tài chính và lịch sử hành vi dòng tiền, không bị áp đặt điểm rủi ro bất lợi do tuổi tác.

---

## 4. 🚀 Tích Hợp GenAI Router Tầng 3 & Hướng Phát Triển

Module `GenAIRouter` triển khai thành công 3 chế độ phản ứng tự động dựa trên `gemini-2.5-flash`:
1. **Explainable AI (Low Risk < 35.0)**: Báo cáo IFRS 9 Stage 1.
2. **Smart Collection (Medium Risk 35-70)**: Gói trả góp nhân văn $< 35\%$ thu nhập khả dụng.
3. **Skip-Tracing (High Risk >= 70.0)**: Hồ sơ cảnh báo Evasion & Bust-Out cho đội điều tra thực địa.
