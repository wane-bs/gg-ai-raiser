# 📚 SmartShield Documentation Portal & Knowledge Hub
### Hệ Thống Tài Liệu Kỹ Thuật, Nghiệp Vụ & Thực Nghiệm Rủi Ro Đa Tầng

> **Dự án:** SmartShield - Continuous Identity Assurance & Behavioral Risk Engine  
> **Cuộc thi:** AI Riser Vietnam 2026: Vibe Coding Day | **Đơn vị:** GDG Cloud HCMC & Google for Developers  
> **Chủ đề:** `#BuildwithGoogleAI` | `#VibeCoding`

---

## 🧭 1. Bản Đồ Điều Hướng Hệ Thống (Documentation Architecture Map)

Toàn bộ hệ thống tài liệu của SmartShield được tổ chức thành 4 phân hệ chính theo cấu trúc thư mục rõ ràng:

```mermaid
graph TD
    Root["README.md<br/>(Tổng Quan Dự Án & Quickstart)"] --> Portal["docs/index.md<br/>(Documentation Portal)"]
    
    Portal --> FConsolidated["SMARTSHIELD_CONSOLIDATED_REPORT.md<br/>(Báo Cáo Tổng Hợp)"]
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
    Mod3 --> F11["backtest_results.md"]
    Mod3 --> F12["genai_demo_output.md"]
    
    Portal --> Mod4["📁 assets/images/<br/>(Kho Đồ Họa & Trực Quan)"]
    Mod4 --> I1["demographic_charts.png"]
    Mod4 --> I2["correlation_charts.png"]
    Mod4 --> I3["layer2_risk_charts.png"]
    Mod4 --> I4["backtest_leaderboard.png"]
```

---

## 📑 2. Danh Mục Tài Liệu Theo Thư Mục Chức Năng

### 🏆 Báo Cáo Tổng Hợp Toàn Diện (Master Report)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [SMARTSHIELD_CONSOLIDATED_REPORT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/SMARTSHIELD_CONSOLIDATED_REPORT.md) | Markdown | Báo cáo công nghệ tổng hợp toàn diện bám sát tất cả các tầng rủi ro, kết quả thực nghiệm EDA, leaderboard backtest ML và tích hợp Gemini API thực tế. | Toàn bộ thành viên, Ban Giám Khảo |

### 🏛️ Phân Hệ 1: Chiến Lược & Nghiệp Vụ Sản Phẩm (`docs/01_strategy/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [EXECUTIVE_PRODUCT_CONCEPT.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/EXECUTIVE_PRODUCT_CONCEPT.md) | Markdown | Bản thuyết minh ý tưởng sản phẩm, mô hình bài toán kinh tế, sơ đồ thực thể ERD 4 bảng ngân hàng lõi và ma trận tác động kinh doanh ($\text{NIM}, \text{CoR}, \text{FPD}$). | Ban Giám Khảo, Cố Vấn, Product Owner |
| [MARKET_USP_ANALYSIS.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/MARKET_USP_ANALYSIS.md) | Markdown | Phân tích điểm nghẽn thị trường tài chính tiêu dùng, so sánh đối thủ cạnh tranh, xác lập 5 lợi thế độc quyền (USP) và công thức toán học tối ưu ($F_2$, PR-AUC, Haversine). | Risk Tech Lead, Business Strategist |
| [PRODUCT_ROADMAP_DATA_ANALYST.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/PRODUCT_ROADMAP_DATA_ANALYST.md) | Markdown | Kế hoạch chi tiết phát triển sản phẩm SmartShield dưới góc nhìn Data Analyst / Risk Tech (Track Home Racer 2026): Lộ trình 3 giai đoạn và KPI vận hành. | Data Analyst, Risk Analytics Team |
| [GOAL.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/GOAL.md) | Markdown | Quy chế, quy chuẩn nộp bài cuộc thi GDG Cloud HCMC AI Riser 2026, ma trận trọng số chấm điểm và hướng dẫn chuẩn hóa deliverables. | Đội ngũ phát triển, Ban Tổ Chức |

---

### ⚙️ Phân Hệ 2: Kiến Trúc & Thiết Kế Kỹ Thuật (`docs/02_architecture/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [SMARTSHIELD_ARCHITECTURE.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/SMARTSHIELD_ARCHITECTURE.md) | Markdown | Kiến trúc toàn diện 3 tầng: Tầng 1 Static eKYC Assurance $\rightarrow$ Tầng 2 Continuous Behavioral Engine $\rightarrow$ Tầng 3 GenAI Decision Router & XAI Dashboard. | Solution Architect, Tech Lead |
| [feature_engineering.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/feature_engineering.md) | Markdown | Từ điển đặc trưng chi tiết cho 15+ biến phái sinh: Kinematic Geofraud ($v > 800\text{ km/h}$), ATO Brute-force Error Sequence, Bust-Out Velocity & MCC rủi ro cao. | Data Engineer, ML Engineer |
| [tang3genapi.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/tang3genapi.md) | Markdown | Đặc tả thiết kế 3 chế độ định tuyến thông minh kết nối Google Gemini API (`gemini-2.5-flash`), cấu trúc System Prompts (`.md`) và Payload Prompts (`.json`). | GenAI Engineer, Prompt Specialist |

---

### 📊 Phân Hệ 3: Phân Tích Dữ Liệu & Thực Nghiệm Mô Hình (`docs/03_analytics_experiments/`)

| Tài liệu | Định dạng | Tóm tắt nội dung chính | Đối tượng độc giả |
| :--- | :---: | :--- | :--- |
| [demographic_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/demographic_analysis.md) | Markdown | Báo cáo phân tích EDA nhân khẩu học (1,845 khách hàng, 142,782 giao dịch): Độ tuổi, thu nhập, điểm tín dụng, đối soát mốc tham chiếu và phân loại nghề nghiệp. | Data Analyst, Credit Underwriter |
| [integrated_risk_analysis.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/integrated_risk_analysis.md) | Markdown | Báo cáo tổng hợp đa tầng rủi ro, phân tích tương quan đặc trưng nhân khẩu vs hành vi quẹt thẻ và bảng bóc tách các mẫu gian lận thực tế. | Risk Analytics, Fraud Ops |
| [backtestml.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtestml.md) | Markdown | Đặc tả thiết kế 3 khung phân loại logic ML (EWS Early-Warning, Multi-Stage Pipeline, Extreme Anomaly) và 2 chiến lược chia tập Data Split (User Time vs Txn Time). | ML Researcher, Quantitative Analyst |
| [backtest_results.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtest_results.md) | Markdown | Kết quả kiểm thử thực nghiệm đối chứng mô hình Machine Learning: Bảng Leaderboard so sánh LightGBM, XGBoost, Isolation Forest theo PR-AUC và $F_2$-score. | Data Scientist, Model Validator |
| [genai_demo_output.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/genai_demo_output.md) | Markdown | Báo cáo kết quả kiểm thử tự động của module `genai_router.py` khi sinh phản hồi từ Gemini API trên 3 kịch bản: Báo cáo XAI, Hồ sơ Đánh giá Tín dụng và Cảnh báo Khẩn cấp. | QA Engineer, Fraud Operations |
---

### 🖼️ Phân Hệ 4: Kho Lưu Trữ Đồ Họa & Trực Quan Hóa (`docs/assets/images/`)

* 📈 [demographic_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/demographic_charts.png): Biểu đồ phân bố nhân khẩu học, thu nhập, điểm tín dụng và phân loại hưu trí/lao động.
* 📈 [correlation_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/correlation_charts.png): Ma trận tương quan đặc trưng rủi ro và các chỉ số tài chính.
* 📈 [layer2_risk_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/layer2_risk_charts.png): Biểu đồ trực quan hóa tín hiệu hành vi Tầng 2 (ATO, Bust-Out, Tỷ lệ sử dụng hạn mức theo tuổi).
* 📈 [backtest_leaderboard.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/backtest_leaderboard.png): Bảng xếp hạng trực quan so sánh hiệu năng các mô hình ML trên tập kiểm thử độc lập.

---

## 🎯 3. Lộ Trình Đọc Tài Liệu Khuyến Nghị (Recommended Reading Paths)

```mermaid
graph LR
    subgraph Path1 ["Dành Cho Ban Giám Khảo & Quản Lý"]
        A1["01_strategy/GOAL.md"] --> A2["01_strategy/EXECUTIVE_PRODUCT_CONCEPT.md"]
        A2 --> A3["01_strategy/MARKET_USP_ANALYSIS.md"]
        A3 --> A4["03_analytics_experiments/backtest_results.md"]
    end
```

```mermaid
graph LR
    subgraph Path2 ["Dành Cho Kỹ Sư AI / Machine Learning"]
        B1["02_architecture/SMARTSHIELD_ARCHITECTURE.md"] --> B2["02_architecture/feature_engineering.md"]
        B2 --> B3["03_analytics_experiments/backtestml.md"]
        B3 --> B4["02_architecture/tang3genapi.md"]
    end
```

```mermaid
graph LR
    subgraph Path3 ["Dành Cho Chuyên Viên Phân Tích (Data Analyst)"]
        C1["01_strategy/PRODUCT_ROADMAP_DATA_ANALYST.md"] --> C2["03_analytics_experiments/demographic_analysis.md"]
        C2 --> C3["03_analytics_experiments/integrated_risk_analysis.md"]
        C3 --> C4["03_analytics_experiments/genai_demo_output.md"]
    end
```

---

## 🔗 4. Liên Kết Nhanh Đến Mã Nguồn (Source Code Quick Links)

* 🖥️ **Giao diện Web & API**: [src/api/main.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/api/main.py) | [Web Dashboard UI](http://localhost:8080/dashboard)
* 🧬 **Tầng 1 (eKYC & Static Logic)**: [src/data/demographic_checker.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/data/demographic_checker.py) | [src/data/avs_validator.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/data/avs_validator.py)
* ⚡ **Tầng 2 (Behavioral Engine)**: [src/features/kinematic_geofraud.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/features/kinematic_geofraud.py) | [src/features/ato_velocity.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/features/ato_velocity.py) | [src/features/bustout_detector.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/features/bustout_detector.py)
* 🤖 **Tầng 3 (ML & GenAI Router)**: [src/models/hybrid_model.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/models/hybrid_model.py) | [src/models/genai_router.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/models/genai_router.py) | [src/tracking/gemini_profiler.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/tracking/gemini_profiler.py)
* 📓 **Notebooks & Pipeline Chạy Tự Động**: [notebooks/analyst.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/analyst.py) | [notebooks/run_backtest.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/run_backtest.py) | [notebooks/run_genai_demo.py](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/run_genai_demo.py)
