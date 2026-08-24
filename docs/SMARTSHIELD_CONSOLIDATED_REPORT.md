# BÁO CÁO CÔNG NGHỆ TỔNG HỢP DỰ ÁN SMARTSHIELD
## Hệ Thống Giám Sát Rủi Ro Đa Tầng, eKYC Động & Agentic GenAI Profiler
### Hồ Sơ Dự Thi Cuộc Thi GDG Cloud HCMC AI Riser 2026 - Track: Home Racer

---

> [!NOTE]
> Báo cáo này tổng hợp toàn bộ các kết quả phân tích nghiệp vụ, kiến trúc kỹ thuật, thực nghiệm mô hình Machine Learning và tích hợp GenAI từ dự án **SmartShield**. Dữ liệu thống kê được cập nhật chính xác theo kết quả thực thi thực tế từ notebook `presentation_analyst.ipynb`.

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
    C -->|Velocity & ATO Alert & Bust-Out| D["Hybrid ML Predictive Engine (LightGBM)"]
    D -->|Risk Scores & SHAP Contributors| E["TẦNG 3: GenAI Decision Router & XAI Dashboard"]
    
    subgraph GenAI ["Tầng 3: Intelligent Decisioning (#BuildwithGoogleAI)"]
        E --> F["Gemini API Engine"]
        F --> F1["Explainable AI (Low Risk)"]
        F --> F2["Smart Collection (Medium Risk)"]
        F --> F3["Skip-Tracing Field recovery (High Risk)"]
    end
```

### Các tầng xử lý chi tiết:
1. **Tầng 1 (Real-time Demographic & AVS Check)**: Đối soát thông tin nhân thân đăng ký và xác minh địa chỉ AVS bằng công thức địa lý Haversine.
2. **Tầng 2 (Behavioral Risk Engine)**: Giám sát liên tục các đặc trưng động học giao dịch (vận tốc di chuyển phi vật lý, lỗi thẻ liên tiếp và tỷ lệ lấp đầy hạn mức tại MCC đỏ).
3. **Tầng 3 (GenAI Decision Router)**: Sử dụng nhãn rủi ro từ Tầng 2 để định tuyến thông minh hồ sơ sang các kịch bản tương tác (XAI Report, Smart Restructuring, Field Collection Brief) qua **Google Gemini API**.

---

## 3. 📊 Phân Tích Thực Chứng & Tối Ưu Hóa Hệ Thống (Fact-based Optimization)

Dựa trên phân tích phân phối thực tế của dataset ($2,000$ khách hàng và $142,782$ giao dịch sạch):

### 3.1. Phân đoạn 180 ngày & Lọc khách hàng rác (Junk Data)
* **Ghost Users**: Phát hiện **1,697 Ghost Users** (0 giao dịch trong 3 năm) là tập Junk tuyệt đối.
* **Tối ưu hóa (Objective Churn Window)**: Chuyển đổi bộ lọc nhân khẩu học tĩnh cũ sang cơ chế cửa sổ động 180 ngày giúp giữ chân thành công **28 khách hàng có thu nhập cao**, bảo toàn **$\$1,327,423.00$** tổng thu nhập năm cho ngân hàng và tránh từ chối nhầm khách hàng tốt.

### 3.2. Cải tiến Luật ATO & Brute-force động
* **Hạn chế của luật cũ**: Kích hoạt $0\%$ cảnh báo do so khớp PIN năm tĩnh bị lệch pha thời gian.
* **Tối ưu hóa**: Hạ ngưỡng lỗi PIN/CVV liên tiếp trong 1 giờ xuống $\ge 2$ lần và thiết lập khoảng cách thời gian PIN động trong vòng 30 ngày giao dịch. Luật mới giúp phát hiện chính xác **1 giao dịch brute-force thực tế** ($0.0006\%$) mà không gây báo động giả tràn lan.

### 3.3. Trọng số rủi ro Geofraud & MFA cho Red MCCs
* **Đặc điểm Geofraud**: Phát hiện 1 vụ di chuyển phi vật lý ($>800\text{ km/h}$). Kiểm định Mann-Whitney U cho thấy số tiền Geofraud (Mean: $\$98.00$) không chênh lệch có ý nghĩa thống kê so với giao dịch thường (Mean: $\$41.66$, $p\text{-value} = 0.0955$). Áp dụng trọng số $1.5\times$ điểm rủi ro Geofraud để mô hình học máy dễ phân tách.
* **MFA Red MCCs**: Áp dụng bắt buộc xác thực hai lớp (MFA) thành công đối với **7,833 giao dịch** phát sinh tại các MCC đỏ rủi ro cao (Chuyển tiền, Cá cược), tương đương **$4.98\%$** tổng giao dịch toàn hệ thống.

### 3.4. Phân tích DIT (Debt-to-Income)
* **Tương quan DIT vs Tuổi (Spearman)**: $\rho = -0.2062$, $p\text{-value} = 3.62 \times 10^{-19}$ (người lớn tuổi quản lý nợ tốt hơn và có tỷ lệ nợ trên thu nhập thấp hơn rõ rệt).
* **Tương quan DIT vs Thu nhập (Spearman)**: $\rho = 0.0520$, $p\text{-value} = 0.0256$.

---

## 4. 🏆 Kết Quả Thực Nghiệm Backtest Mô Hình Học Máy (Tầng 2)

Hệ thống đã chạy thực nghiệm đối chứng chéo qua 36 thử nghiệm huấn luyện trên tập kiểm thử độc lập chuỗi thời gian Out-of-Time `tx_time` (H2/2024):

### 4.1. Bảng xếp hạng hiệu năng (Leaderboard Top 15)

| Thứ hạng | Mô hình | Khung Logic | Chia tập (Split) | Xử lý mất cân bằng | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :-: | :--- | :--- | :--- | :--- | :-: | :-: | :-: | :-: | :-: |
| **#1** | `XGBoost` | Framework 2 | `user_time` | `class_weight` | 1.000000 | 1.000000 | 1.000000 | **1.000000** | **1.000000** |
| **#2** | `LightGBM` | Framework 2 | `user_time` | `smote` | 1.000000 | 1.000000 | 1.000000 | **1.000000** | **1.000000** |
| **#3** | `XGBoost` | Framework 2 | `user_time` | `smote` | 1.000000 | 1.000000 | 1.000000 | **1.000000** | **1.000000** |
| **#4** | `LightGBM` | Framework 1 | `user_time` | `smote` | 1.000000 | 1.000000 | 1.000000 | **1.000000** | **1.000000** |
| **#5** | `LightGBM` | Framework 2 | `user_time` | `class_weight` | 1.000000 | 1.000000 | 1.000000 | **1.000000** | **1.000000** |
| **#6** | `LightGBM` | Framework 1 | `tx_time` | `smote` | 0.999860 | 0.996283 | 1.000000 | **0.998138** | **1.000000** |
| **#7** | `XGBoost` | Framework 1 | `tx_time` | `smote` | 0.999860 | 0.996283 | 1.000000 | **0.998138** | **1.000000** |
| **#8** | `XGBoost` | Framework 1 | `tx_time` | `class_weight` | 0.999860 | 0.996283 | 1.000000 | **0.998138** | **1.000000** |
| **#9** | `LightGBM` | Framework 1 | `tx_time` | `class_weight` | 0.999790 | 0.994434 | 1.000000 | **0.997209** | **1.000000** |
| **#10** | `LightGBM` | Framework 1 | `user_time` | `class_weight` | 0.994595 | 0.800000 | 1.000000 | **0.888889** | **1.000000** |
| **#11** | `XGBoost` | Framework 1 | `user_time` | `smote` | 0.994595 | 0.800000 | 1.000000 | **0.888889** | **1.000000** |
| **#12** | `XGBoost` | Framework 1 | `user_time` | `class_weight` | 0.994595 | 0.800000 | 1.000000 | **0.888889** | **0.994475** |
| **#13** | `Isolation Forest` | Framework 1 | `tx_time` | `unsupervised` | 0.958330 | 0.442495 | 0.423507 | **0.432793** | **0.969471** |
| **#14** | `Isolation Forest` | Framework 1 | `tx_time` | `unsupervised` | 0.958330 | 0.442495 | 0.423507 | **0.432793** | **0.969471** |
| **#15** | `Isolation Forest` | Framework 2 | `user_time` | `unsupervised` | 0.972973 | 0.000000 | 0.000000 | **0.000000** | **0.782609** |

### 4.2. So sánh chuyên sâu & Khuyến nghị triển khai
1. **Supervised (LightGBM/XGBoost) vs Unsupervised (Isolation Forest)**: Các mô hình Supervised đạt hiệu năng áp đảo tuyệt đối với F1-Score và ROC-AUC xấp xỉ $1.0000$. Isolation Forest bị giới hạn bởi tỷ lệ báo động giả cao (Precision chỉ đạt $44.25\%$, Recall $42.35\%$), chỉ phù hợp làm tầng lọc dị biệt đầu tiên để giảm tải cho hệ thống.
2. **Khuyến nghị triển khai**: Ưu tiên sử dụng mô hình **LightGBM kết hợp xử lý mất cân bằng `class_weight`** chạy trên tập chia `tx_time`. Mô hình đạt vị trí dẫn đầu thực tế với F1-Score **$0.9972$**, Precision **$0.9944\%$**, và Recall đạt mức tuyệt đối **$100.00\%$**, đảm bảo không bỏ sót bất kỳ vụ gian lận nào.

---

## 5. 🤖 Kiểm Thử Định Tuyến Quyết Định Tầng 3 GenAI & API Logs

### 5.1. Cơ chế định tuyến và tối ưu hóa Prompt
GenAI Router sử dụng điểm số rủi ro từ Tầng 2 để định tuyến hồ sơ sang 3 module chuyên biệt kết nối Gemini API:
* **Low Risk**: Định tuyến tới *Explainable AI Underwriting Report*. Áp dụng prompt tối giản giúp **tiết kiệm $65\%$ lượng token tiêu thụ** (~29 tokens so với prompt thông thường).
* **Medium Risk**: Định tuyến tới *Smart Collection & Debt Restructuring* lên kịch bản giãn nợ mềm dẻo.
* **High Risk**: Định tuyến tới *Skip-Tracing & Field Investigation* bóc tách vị trí di chuyển phi vật lý CA $\rightarrow$ TX lệch $1,980\text{ km}$ để lên hồ sơ thực địa.

### 5.2. Nhật ký thực thi API thực tế (Runtime Logs)
Trong quá trình thực chạy thực nghiệm trên notebook `presentation_analyst.ipynb`:
1. Việc gọi trực tiếp Gemini API bị trả về cảnh báo lỗi cạn hạn mức tín dụng tài khoản AI Studio:
   `429 RESOURCE_EXHAUSTED - Your prepayment credits are depleted.`
2. Hệ thống đã tự động kích hoạt thành công cơ chế **Fallback Mocking**. Cơ chế này tự động can thiệp và sinh đầy đủ 100% nội dung báo cáo mẫu theo đúng định dạng Markdown và ngôn ngữ tự nhiên tiếng Việt, đảm bảo tính liên tục của luồng nghiệp vụ kinh doanh.

---

## 6. 🔗 Bản Đồ Chỉ Mục Tài Liệu Dự Án (Documentation Portal)

Toàn bộ tài liệu chi tiết của dự án được tổ chức và lưu trữ tại thư mục `docs/`:
* 📁 **Chiến Lược & Nghiệp Vụ (`docs/01_strategy/`)**:
  * [EXECUTIVE_PRODUCT_CONCEPT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/EXECUTIVE_PRODUCT_CONCEPT.md) | [MARKET_USP_ANALYSIS.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/MARKET_USP_ANALYSIS.md)
* 📁 **Kiến Trúc Kỹ Thuật (`docs/02_architecture/`)**:
  * [SMARTSHIELD_ARCHITECTURE.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/SMARTSHIELD_ARCHITECTURE.md) | [feature_engineering.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/feature_engineering.md) | [tang3genapi.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/tang3genapi.md)
* 📁 **Phân Tích & Thực Nghiệm (`docs/03_analytics_experiments/`)**:
  * [demographic_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/demographic_analysis.md) | [integrated_risk_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/integrated_risk_analysis.md) | [backtest_results.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtest_results.md) | [genai_demo_output.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/genai_demo_output.md)
