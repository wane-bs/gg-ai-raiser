# 🛡️ SmartShield: Continuous Identity Assurance & Behavioral Risk Engine
### (Hệ thống Giám sát Rủi ro Đa tầng, eKYC Động & Agentic GenAI Profiler)

> **Sản phẩm dự thi AI Riser Vietnam 2026: Vibe Coding Day**  
> **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
> **Chủ đề chính**: `#BuildwithGoogleAI` | `#VibeCoding`

---

## 1. 🏗️ Kiến Trúc Hệ Thống & Luồng Xử Lý (End-to-End Pipeline)

SmartShield là hệ thống giám sát rủi ro 3 tầng kết hợp **Machine Learning truyền thống** và **Google GenAI Profiler (Gemini API)**:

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

## 📁 Cấu Trúc Thư Mục Dự Án (Project Directory Tree)

Dự án được tổ chức và chuẩn hóa theo mô hình phân tách rõ ràng giữa mã nguồn (`src/`), nghiên cứu tương tác (`notebooks/`), công cụ thực thi tự động (`scripts/`), tài liệu kỹ thuật (`docs/`) và bộ kiểm thử (`tests/`):

```text
ai-riser/
├── docs/                                 # Hệ thống tài liệu nghiệp vụ và kỹ thuật
│   ├── 01_strategy/                      # Tài liệu chiến lược & phân tích thị trường
│   ├── 02_architecture/                  # Đặc tả thiết kế kiến trúc hệ thống
│   ├── 03_analytics_experiments/         # Phân tích nhân khẩu học & kết quả backtest ML
│   ├── assets/                           # Sơ đồ và biểu đồ trực quan hóa
│   ├── index.md                          # Cổng thông tin tài liệu (Documentation Portal)
│   └── SMARTSHIELD_CONSOLIDATED_REPORT.md# Báo cáo công nghệ tổng hợp dự án (Master Report)
├── notebooks/                            # Thư mục nghiên cứu tương tác (Jupyter Notebooks)
│   ├── analyst.ipynb                     # Phân tích EDA và kiểm định giả thuyết ban đầu
│   ├── analyst.py                        # Script hỗ trợ chuyển đổi mã nguồn phân tích
│   ├── presentation_analyst.ipynb        # Notebook trình bày gốc
│   ├── presentation_analyst_v2.ipynb     # Notebook nâng cấp phân tích chuỗi thời gian & kiểm định Red MCC thực chứng
│   └── research.ipynb                    # Nghiên cứu thử nghiệm các mô hình phụ
├── scratch/                              # Thư mục chứa tệp nháp & kiểm thử tạm (bị Git ignore)
├── scripts/                              # Thư mục chứa kịch bản thực thi CLI tự động
│   ├── run_backtest.py                   # Chạy pipeline huấn luyện chéo & sinh Leaderboard ML
│   ├── run_genai_demo.py                 # Chạy kiểm thử định tuyến GenAI Router với Gemini API
│   ├── apply_system_optimizations.py     # Script áp dụng cấu hình và tối ưu hóa hệ thống
│   ├── optimize_presentation_notebook.py # Tối ưu hóa định dạng notebook trình bày
│   └── list_cells.py                     # Công cụ hiển thị và quản lý các cell notebook
├── src/                                  # Mã nguồn lõi của hệ thống SmartShield
│   ├── analytics/                        # Các helper phân tích thống kê và kiểm định
│   ├── api/                              # Giao diện lập trình FastAPI Web server & endpoints
│   ├── data/                             # Tầng 1: Demographic & AVS Checkers
│   ├── features/                         # Tầng 2: Geofraud, ATO, và Bust-Out Detectors
│   ├── models/                           # Tầng 3: Hybrid ML Model & GenAI Decision Router
│   ├── tracking/                         # Gemini Risk Profiler & XAI Report Generators
│   └── utils/                            # Các hàm bổ trợ (Haversine, cấu hình hệ thống)
└── tests/                                # Bộ kiểm thử tự động phân tách theo tầng rủi ro
    ├── test_api.py                       # Kiểm thử endpoints của FastAPI Web Server
    ├── test_layer1_onboarding.py         # Kiểm thử các logic thẩm định eKYC tĩnh Tầng 1
    ├── test_layer2_behavioral.py         # Kiểm thử động học hành vi và phát hiện lỗi Tầng 2
    ├── test_layer3_ml.py                 # Kiểm thử mô hình LightGBM và tối ưu ngưỡng Tầng 3
    └── test_layer3_genai.py              # Kiểm thử định tuyến và báo cáo Gemini API Tầng 3
```

---

## 💻 SmartShield Web Dashboard UI (Stitch Powered)
Hệ thống đã được tích hợp giao diện **Cyber-Glassmorphism UI** hiển thị trọn vẹn 3 tầng rủi ro:
* **Địa chỉ Dashboard**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
* **Swagger API Docs**: [http://localhost:8080/docs](http://localhost:8080/docs)

---

## 2. 💡 Chi Tiết 3 Tầng Kiến Trúc Nghiệp Vụ

### **Tầng 1: Static Onboarding Verification & eKYC Assurance (Risk Tech Engine)**
* **Mục tiêu**: Chặn đứng các hồ sơ giả lập (Synthetic ID) ngay tại bước đăng ký vay/mở thẻ tín dụng.
* **Module xử lý**:
  - `src.data.demographic_checker.DemographicChecker`: Đối soát tính hợp lý nhân khẩu (`current_age`, `birth_year`, `retirement_age`, `yearly_income`).
  - `src.data.avs_validator.AVSValidator`: Xác minh địa chỉ AVS (`errors = 'Bad Zipcode'`, tọa độ Haversine).

### **Tầng 2: Continuous eKYC & Transaction Monitoring (Behavioral Engine)**
* **Mục tiêu**: Phát hiện hành vi chiếm đoạt tài khoản (ATO) và bùng nợ/tẩu tán tài sản (Bust-Out).
* **Module xử lý**:
  - `src.features.kinematic_geofraud.KinematicGeofraudDetector`: Phát hiện khoảng cách và vận tốc bất khả thi $v = \frac{\Delta d}{\Delta t} > 800\text{ km/h}$.
  - `src.features.ato_velocity.ATOVelocityDetector`: Đếm chuỗi lỗi `Bad PIN`, `Bad CVV` trong cửa sổ trượt (15–60 phút) sau khi đổi PIN.
  - `src.features.bustout_detector.BustOutDetector`: Cảnh báo $\text{Credit Utilization} > 90\%$ + nhóm MCC rủi ro cao (**4829**, **5094**, **7995**).

### **Tầng 3: Intelligent Decisioning & XAI Dashboard (Analytics & BI Layer)**
* **Mục tiêu**: Phân loại rủi ro, giải trình nguyên nhân và tự động hóa kích hoạt vận hành.
* **Module xử lý**:
  - `src.models.hybrid_model.HybridRiskModel`: Supervised (LightGBM) + Unsupervised (Isolation Forest).
  - `src.models.shap_explainer.RiskSHAPExplainer`: Trích xuất Top 3–5 SHAP Contributors.
  - `src.models.cutoff_optimizer.CutoffOptimizer`: Tối ưu hóa $F_2$-score, PR-AUC & Dynamic Cut-offs ($\text{CLV} > \text{CAC}$).
  - `src.tracking.gemini_profiler.GeminiRiskProfiler`: Kết nối Google Gemini API (`gemini-2.5-flash`).
  - `src.tracking.xai_report_generator.XAIReportGenerator`: Báo cáo chẩn đoán bằng Tiếng Việt tự nhiên.
  - `src.tracking.smart_action_trigger.SmartActionTrigger`: Phân luồng hành động (Khóa thẻ / Thẩm định / STP).

---

## 3. 🚀 Hướng Dẫn Cài Đặt & Khởi Chạy

### 1. Cài đặt Môi trường
```bash
pip install -r requirements.txt
```

### 2. Thiết lập Biến Môi trường Gemini API
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Linux / MacOS
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### 3. Chạy Toàn Bộ Kiểm Thử (Automated Tests)
```bash
python -m pytest -v
```

### 4. Thực Thi Kịch Bản CLI Tự Động (Scripts Execution)
* **Huấn luyện chéo & sinh Leaderboard ML (Tầng 2)**:
  ```bash
  python scripts/run_backtest.py
  ```
* **Chạy thử nghiệm định tuyến GenAI Router & Gemini API (Tầng 3)**:
  ```bash
  python scripts/run_genai_demo.py
  ```

### 5. Khởi Chạy API Server (FastAPI)
```bash
uvicorn src.api.main:app --host 0.0.0.0 --port 8080 --reload
```
* **Swagger UI Documentation**: `http://localhost:8080/docs`
* **Health Check**: `http://localhost:8080/health`
* **Dashboard UI**: `http://localhost:8080/dashboard`

---

## 4. 📋 Mẫu Báo Cáo Chẩn Đoán XAI Tiếng Việt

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

---

## 5. 📚 Hệ Thống Tài Liệu Kỹ Thuật (Documentation Portal)

Toàn bộ tài liệu phân tích nghiệp vụ, kiến trúc, thực nghiệm ML và GenAI được lưu trữ và lập chỉ mục chi tiết tại **[docs/index.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md)**:

* 🏆 **[BÁO CÁO CÔNG NGHỆ TỔNG HỢP DỰ ÁN (MASTER REPORT)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/SMARTSHIELD_CONSOLIDATED_REPORT.md)**
* 📄 [Bản Đồ Chỉ Mục Toàn Diện (Documentation Portal)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md)

### 🏛️ Phân Hệ 1: Chiến Lược & Nghiệp Vụ (`docs/01_strategy/`)
* 📄 [Báo Cáo Ý Tưởng Sản Phẩm & ERD](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/EXECUTIVE_PRODUCT_CONCEPT.md)
* 📄 [Báo Cáo Phân Tích Thị Trường & USP](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/MARKET_USP_ANALYSIS.md)
* 📄 [Kế Hoạch Phát Triển Sản Phẩm (Data Analyst Track)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/PRODUCT_ROADMAP_DATA_ANALYST.md)
* 📄 [Quy Chế & Hướng Dẫn Nộp Bài GDG Cloud HCMC](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/01_strategy/GOAL.md)

### ⚙️ Phân Hệ 2: Kiến Trúc & Thiết Kế Kỹ Thuật (`docs/02_architecture/`)
* 📄 [Kiến Trúc & Luồng Dữ Liệu SmartShield](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/SMARTSHIELD_ARCHITECTURE.md)
* 📄 [Từ Điển Đặc Trưng & Cơ Chế Giám Sát Hành Vi (Tầng 1 & 2)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/feature_engineering.md)
* 📄 [Đặc Tả Kiến Trúc 3 Chế Độ Tầng 3 GenAI Profiler (Gemini API)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/02_architecture/tang3genapi.md)

### 📊 Phân Hệ 3: Phân Tích Dữ Liệu & Thực Nghiệm Mô Hình (`docs/03_analytics_experiments/`)
* 📄 [Báo Cáo Phân Tích Nhân Khẩu Học (Tầng 1 EDA)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/demographic_analysis.md)
* 📄 [Báo Cáo Tổng Hợp Đa Tầng Rủi Ro](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/integrated_risk_analysis.md)
* 📄 [Đặc Tả 3 Khung Phân Loại ML & Chiến Lược Backtest](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtestml.md)
* 📄 [Báo Cáo Kết Quả Thực Nghiệm Backtest ML (Leaderboard)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/backtest_results.md)
* 📄 [Báo Cáo Kiểm Thử Tự Động Định Tuyến GenAI](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/03_analytics_experiments/genai_demo_output.md)


