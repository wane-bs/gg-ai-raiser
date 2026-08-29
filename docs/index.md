# 📚 SmartShield Documentation Portal & Knowledge Hub
### Hệ Thống Tài Liệu Kỹ Thuật, Nghiệp Vụ & Thực Nghiệm Rủi Ro Đa Tầng

> **Dự án:** SmartShield - Continuous Identity Assurance & Behavioral Risk Engine  
> **Cuộc thi:** AI Riser Vietnam 2026: Vibe Coding Day | **Chủ đề:** `#BuildwithGoogleAI` | `#VibeCoding`  
> **Candidate Positioning:** Triple-Core Data Strategist ($\text{Risk Tech} \times \text{Big Data} \times \text{Portfolio Analytics}$)

---

## 🧭 1. Bản Đồ Điều Hướng Hệ Thống (Documentation Architecture Map)

Toàn bộ hệ thống tài liệu của SmartShield được tổ chức thành 4 phân hệ chính theo cấu trúc thư mục rõ ràng:

```mermaid
graph TD
    Root["README.md<br/>(Tổng Quan Dự Án & Quickstart)"] --> Portal["docs/index.md<br/>(Documentation Portal)"]
    
    Portal --> FConsolidated["SMARTSHIELD_CONSOLIDATED_REPORT.md<br/>(Báo Cáo Tổng Hợp)"]
    Portal --> FDiagram["smartshield_pipeline_diagram.md<br/>(Sơ Đồ Pipeline & Benchmark)"]
    
    Portal --> Mod1["📁 01_strategy/<br/>(Chiến Lược & Nghiệp Vụ)"]
    Mod1 --> F1["EXECUTIVE_PRODUCT_CONCEPT.md"]
    Mod1 --> F2["MARKET_USP_ANALYSIS.md"]
    Mod1 --> F3["PRODUCT_ROADMAP_DATA_ANALYST.md"]
    Mod1 --> F4["GOAL.md"]
    
    Portal --> Mod2["📁 02_architecture/<br/>(Kiến Trúc & Thiết Kế Kỹ Thuật)"]
    Mod2 --> F5["SMARTSHIELD_ARCHITECTURE.md"]
    Mod2 --> F6["feature_engineering.md"]
    Mod2 --> F7["tang3genapi.md"]
    
    Portal --> Mod3["📁 03_analytics_experiments/<br/>(Phân Tích & Thực Nghiệm)"]
    Mod3 --> F8["demographic_analysis.md"]
    Mod3 --> F9["integrated_risk_analysis.md"]
    Mod3 --> F10["backtestml.md"]
    Mod3 --> F11["backtest_methodology.md"]
    Mod3 --> F12["backtest_results.md"]
    Mod3 --> F13["genai_demo_output.md"]
    Mod3 --> F14["hypothesis_validation_report.md"]
    Mod3 --> F15["cluster_fraud_validation_report.md"]
    
    Portal --> Mod4["📁 assets/images/<br/>(Kho Đồ Họa & Trực Quan)"]
    Mod4 --> I1["demographic_charts.png"]
    Mod4 --> I2["correlation_charts.png"]
    Mod4 --> I3["layer2_risk_charts.png"]
    Mod4 --> I4["backtest_leaderboard.png"]

    Portal --> Mod5["📁 final_report/<br/>(Báo Cáo Thu Hoạch Cuối Cùng)"]
    Mod5 --> F16["INDEX.md"]
    Mod5 --> F17["01_METHODOLOGY.md"]
    Mod5 --> F18["02_FEATURE_CATALOG.md"]
    Mod5 --> F19["03_ADVERSARIAL_AUDIT.md"]
    Mod5 --> F20["04_MODEL_SCORECARD.md"]
    Mod5 --> F21["05_ARCHITECTURE_ADR.md"]
    Mod5 --> F22["06_API_TESTING_REPORT.md"]
```

---

## 📑 2. Danh Mục Tài Liệu Theo Thư Mục Chức Năng

### 🏆 Báo Cáo Thu Hoạch Cuối Cùng (`docs/final_report/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [INDEX.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/INDEX.md) | Markdown | Cổng điều hướng & Báo cáo Tóm tắt (Executive Summary) của SmartShield v2.0. | Ban Giám Khảo, PO |
| [01_METHODOLOGY.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/01_METHODOLOGY.md) | Markdown | Chi tiết phương pháp luận EDA, loại bỏ Ghost Users, kiểm định phi tham số Mann-Whitney U và Chi-Square. | Data Scientist, Lead |
| [02_FEATURE_CATALOG.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/02_FEATURE_CATALOG.md) | Markdown | Bộ từ điển đặc trưng nạp học máy phân tách Onboarding Cold-Start vs Dòng tiền Warm. | ML Engineer, Feature Designer |
| [03_ADVERSARIAL_AUDIT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/03_ADVERSARIAL_AUDIT.md) | Markdown | Đo lường đối kháng và lượng hóa 5 lỗ hổng (Leakage, Cold-Start, SLA, Kmeans bias, Label contamination). | Model Validator, Auditor |
| [04_MODEL_SCORECARD.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/04_MODEL_SCORECARD.md) | Markdown | So sánh chi tiết hiệu năng giữa mô hình v1.0 (Leaky) và mô hình v2.0 (Dual-Model Engine). | Data Scientist, Validator |
| [05_ARCHITECTURE_ADR.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/05_ARCHITECTURE_ADR.md) | Markdown | Nhật ký Quyết định Thiết kế Kiến trúc (ADRs 1-5) của SmartShield v2.0. | Solution Architect, Lead |
| [06_API_TESTING_REPORT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/06_API_TESTING_REPORT.md) | Markdown | Báo cáo luồng API bất đồng bộ, cơ chế fallback an toàn và bảng log 36 ca kiểm thử đơn vị. | QA Engineer, Devops |

### 🏆 Các Báo Cáo Tổng Hợp Toàn Diện (Master Reports)


| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [SMARTSHIELD_CONSOLIDATED_REPORT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/SMARTSHIELD_CONSOLIDATED_REPORT.md) | Markdown | Báo cáo công nghệ tổng hợp toàn diện bám sát tất cả các tầng rủi ro, kết quả thực nghiệm EDA, leaderboard backtest ML và tích hợp Gemini API thực tế. | Toàn bộ thành viên, Ban Giám Khảo |
| [smartshield_pipeline_diagram.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/smartshield_pipeline_diagram.md) | Markdown | Sơ đồ Mermaid biểu diễn quy trình xử lý dữ liệu End-to-End, cấu trúc 3-Cell Pattern và 3 Tầng Kiến trúc của sản phẩm. | Solution Architect, Tech Lead |
| [phan_bien.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/phan_bien.md) | Markdown | Báo cáo phản biện chi tiết về chất lượng và định hướng dữ liệu ban đầu, các lỗi logic, data leakage và giải pháp sửa đổi. | Risk Analytics Lead, Tech Lead |

### 🏛️ Phân Hệ 1: Chiến Lược & Nghiệp Vụ Sản Phẩm (`docs/01_strategy/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [EXECUTIVE_PRODUCT_CONCEPT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/EXECUTIVE_PRODUCT_CONCEPT.md) | Markdown | Bản thuyết minh ý tưởng sản phẩm, mô hình bài toán kinh tế, sơ đồ thực thể ERD 4 bảng ngân hàng lõi và ma trận tác động kinh doanh ($\text{NIM}, \text{CoR}, \text{FPD}$). | Ban Giám Khảo, Cố Vấn, Product Owner |
| [MARKET_USP_ANALYSIS.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/MARKET_USP_ANALYSIS.md) | Markdown | Phân tích điểm nghẽn thị trường tài chính tiêu dùng, so sánh đối thủ cạnh tranh, xác lập 5 lợi thế độc quyền (USP) và công thức toán học tối ưu ($F_2$, PR-AUC). | Risk Tech Lead, Business Strategist |
| [PRODUCT_ROADMAP_DATA_ANALYST.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/PRODUCT_ROADMAP_DATA_ANALYST.md) | Markdown | Kế hoạch chi tiết phát triển sản phẩm SmartShield dưới góc nhìn Data Analyst / Risk Tech (Track Home Credit 2026): Lộ trình 4 giai đoạn và KPI vận hành. | Data Analyst, Risk Analytics Team |
| [GOAL.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/GOAL.md) | Markdown | Quy chế, quy chuẩn nộp bài cuộc thi GDG Cloud HCMC AI Riser 2026, ma trận trọng số chấm điểm và hướng dẫn chuẩn hóa deliverables. | Đội ngũ phát triển, Ban Tổ Chức |

---

### ⚙️ Phân Hệ 2: Kiến Trúc & Thiết Kế Kỹ Thuật (`docs/02_architecture/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [SMARTSHIELD_ARCHITECTURE.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/SMARTSHIELD_ARCHITECTURE.md) | Markdown | Kiến trúc toàn diện 3 tầng: Tầng 1 Static Onboarding $\rightarrow$ Tầng 2 Continuous Behavioral Engine $\rightarrow$ Tầng 3 GenAI Decision Router & XAI Dashboard. | Solution Architect, Tech Lead |
| [feature_engineering.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/feature_engineering.md) | Markdown | Từ điển đặc trưng chi tiết cho 15+ biến phái sinh: Dynamic Age, ATO Error Velocity, Risk Velocity & 21 mã Red MCCs. | Data Engineer, ML Engineer |
| [tang3genapi.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/tang3genapi.md) | Markdown | Đặc tả thiết kế 3 chế độ định tuyến thông minh kết nối Google Gemini API (`gemini-2.5-flash`), cấu trúc System Prompts (`.md`) và Payload Prompts (`.json`). | GenAI Engineer, Prompt Specialist |

---

### 📊 Phân Hệ 3: Phân Tích Dữ Liệu & Thực Nghiệm Mô Hình (`docs/03_analytics_experiments/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [hypothesis_validation_report.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/hypothesis_validation_report.md) | Markdown | Báo cáo kiểm định giả thuyết thống kê thực chứng (Kruskal-Wallis, Chi-Square, Wilcoxon, Spearman) giải quyết 7 điểm mâu thuẫn nghiệp vụ ban đầu trong notebook. | Risk Analytics Lead, Data Scientist |
| [cluster_fraud_validation_report.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/cluster_fraud_validation_report.md) | Markdown | Ma trận giao điểm chéo rủi ro đa chiều kết hợp 4 Cụm User x 3 Cụm Red MCC x Velocity Spike Triggers để tìm ra tế bào rủi ro tổn thất cao nhất. | Risk Analytics Team, Underwriter |
| [demographic_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/demographic_analysis.md) | Markdown | Báo cáo phân tích EDA nhân khẩu học (2,000 khách hàng, 1,845 ACT vs 155 Ghost): Độ tuổi động 2024, kiểm định Kruskal-Wallis, hệ số tương quan Pearson & Spearman. | Data Analyst, Credit Underwriter |
| [integrated_risk_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/integrated_risk_analysis.md) | Markdown | Báo cáo tổng hợp đa tầng rủi ro, phân tích định lượng 21 Red MCCs, phép thử Mann-Whitney U, Chi-Square và phân cụm K-Means Red MCCs ($k=3$). | Risk Analytics, Fraud Ops |
| [backtestml.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtestml.md) | Markdown | Đặc tả thiết kế 3 khung phân loại logic ML (EWS Early-Warning, Multi-Stage Pipeline, Extreme Anomaly) và 2 chiến lược chia tập Data Split (User Time vs Txn Time). | ML Researcher, Quantitative Analyst |
| [backtest_methodology.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtest_methodology.md) | Markdown | Phương pháp luận chi tiết kiểm định Backtest Out-of-Time (OOT) cuộn sóng H1/2022 - H2/2024 cho Tầng 2 và chống target leakage. | Quantitative Analyst, ML Engineer |
| [backtest_results.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtest_results.md) | Markdown | Kết quả kiểm thử thực nghiệm đối chứng mô hình Machine Learning 64+ cấu hình: Leaderboard so sánh LightGBM, XGBoost, Isolation Forest theo PR-AUC và F1-Score. | Data Scientist, Model Validator |
| [genai_demo_output.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/genai_demo_output.md) | Markdown | Báo cáo kết quả kiểm thử tự động của module `genai_router.py` khi sinh phản hồi từ Gemini API trên 3 kịch bản: Báo cáo XAI, Smart Collection và Skip-Tracing. | QA Engineer, Fraud Operations |

---

### 🖼️ Phân Hệ 4: Kho Lưu Trữ Đồ Họa & Trực Quan Hóa (`docs/assets/images/`)

* 📈 [demographic_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/demographic_charts.png): Biểu đồ phân bố nhân khẩu học, thu nhập, điểm tín dụng và phân loại hưu trí/lao động.
* 📈 [correlation_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/correlation_charts.png): Ma trận tương quan đặc trưng rủi ro và các chỉ số tài chính.
* 📈 [layer2_risk_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/layer2_risk_charts.png): Biểu đồ trực quan hóa tín hiệu hành vi Tầng 2 (ATO, Bust-Out, Tỷ lệ sử dụng hạn mức theo tuổi).
* 📈 [backtest_leaderboard.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/backtest_leaderboard.png): Bảng xếp hạng trực quan so sánh hiệu năng các mô hình ML trên tập kiểm thử độc lập.
