<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](PROJECT_STRUCTURE.md)**

</div>

# 📁 Cấu Trúc Thư Mục Dự Án SmartShield (Project Directory Tree)

Dự án được tổ chức và chuẩn hóa theo mô hình phân tách rõ ràng giữa mã nguồn (`src/`), nghiên cứu tương tác (`notebooks/`), công cụ thực thi tự động (`scripts/`), tài liệu kỹ thuật (`docs/`) và bộ kiểm thử (`tests/`):

```text
ai-riser/
├── docs/                                 # Hệ thống tài liệu nghiệp vụ và kỹ thuật
│   ├── 01_strategy/                      # Tài liệu chiến lược & phân tích thị trường
│   ├── 02_architecture/                  # Đặc tả thiết kế kiến trúc hệ thống
│   ├── 03_analytics_experiments/         # Phân tích nhân khẩu học, backtest & thực nghiệm ML
│   ├── final_report/                     # Báo cáo thu hoạch khoa học cuối cùng v2.0 (Phễu sàng lọc)
│   │   ├── INDEX.md                      # Executive Summary & Bản đồ chuyên đề (Bản tiếng Anh)
│   │   ├── INDEX_VI.md                   # Executive Summary & Bản đồ chuyên đề (Bản tiếng Việt)
│   │   ├── 01_METHODOLOGY.md             # Phương pháp luận EDA & Lọc Ghost Users
│   │   ├── 01_METHODOLOGY_VI.md          # Phương pháp luận EDA & Lọc Ghost Users (Tiếng Việt)
│   │   ├── 02_FEATURE_CATALOG.md         # Danh mục đặc trưng (Cold-Start vs Warm)
│   │   ├── 02_FEATURE_CATALOG_VI.md      # Danh mục đặc trưng (Cold-Start vs Warm) (Tiếng Việt)
│   │   ├── 03_ADVERSARIAL_AUDIT.md       # Báo cáo phản biện đối kháng 5 lỗ hổng
│   │   ├── 03_ADVERSARIAL_AUDIT_VI.md     # Báo cáo phản biện đối kháng 5 lỗ hổng (Tiếng Việt)
│   │   ├── 04_MODEL_SCORECARD.md         # Bảng điểm ML Scorecard so sánh v1.0 vs v2.0
│   │   ├── 04_MODEL_SCORECARD_VI.md      # Bảng điểm ML Scorecard so sánh v1.0 vs v2.0 (Tiếng Việt)
│   │   ├── 05_ARCHITECTURE_ADR.md        # Nhật ký quyết định kiến trúc ADRs 1-5
│   │   ├── 05_ARCHITECTURE_ADR_VI.md     # Nhật ký quyết định kiến trúc ADRs 1-5 (Tiếng Việt)
│   │   ├── 06_API_TESTING_REPORT.md      # Luồng API async & Báo cáo 36 ca unit test
│   │   └── 06_API_TESTING_REPORT_VI.md   # Luồng API async & Báo cáo 36 ca unit test (Tiếng Việt)
├── notebooks/                            # Thư mục nghiên cứu tương tác (Jupyter Notebooks)
│   ├── presentation_analyst_v2.ipynb     # Notebook trình bày chính thức (EDA mới, Red MCCs)
│   ├── 02_feature_backtest.ipynb         # Notebook thực nghiệm & so sánh mô hình ML
│   ├── phan_bien.ipynb                   # Notebook kiểm định phản biện đối kháng
├── scripts/                              # Thư mục chứa kịch bản thực thi CLI tự động
│   ├── run_backtest.py                   # Chạy pipeline huấn luyện chéo & sinh Leaderboard ML mới
│   ├── run_genai_demo.py                 # Chạy kiểm thử định tuyến GenAI Router với Gemini API
│   ├── apply_system_optimizations.py     # Script áp dụng cấu hình và tối ưu hóa hệ thống
│   ├── optimize_presentation_notebook.py # Tối ưu hóa định dạng notebook trình bày
│   └── list_cells.py                     # Công cụ hiển thị và quản lý các cell notebook
├── src/                                  # Mã nguồn lõi của hệ thống SmartShield
│   ├── analytics/                        # Các helper phân tích thống kê và kiểm định
│   ├── api/                              # Giao diện lập trình FastAPI Web server & endpoints
│   ├── data/                             # Tầng 1: Demographic & AVS Checkers
│   ├── features/                         # Tầng 2: Dynamic Velocity, Portfolio & Cold-Start Features
│   │   ├── ato_velocity.py
│   │   ├── bustout_detector.py
│   │   ├── card_portfolio_features.py    # Đặc trưng lệch đa thẻ & credit camouflage
│   │   ├── cold_start_features.py        # Đặc trưng onboarding eKYC tĩnh cho khách hàng mới
│   │   └── rolling_features.py
│   ├── models/                           # Tầng 3: Hybrid ML Model, Dual-Model Engine & GenAI Router
│   │   ├── backtest_engine.py
│   │   ├── dual_model_engine.py          # Lớp mô hình Kép DualModelEngine
│   │   ├── genai_router.py               # Lớp API GenAI Router bất đồng bộ
│   │   └── hybrid_model.py
│   ├── tracking/                         # Gemini Risk Profiler & XAI Report Generators
│   └── utils/                            # Các hàm bổ trợ (Cấu hình hệ thống)
└── tests/                                # Bộ kiểm thử tự động 36 ca hồi quy
    ├── test_api.py                       # Kiểm thử endpoints của FastAPI Web Server
    ├── test_card_portfolio_features.py   # Kiểm thử tính toán đặc trưng lệch đa thẻ
    ├── test_clustering_auditor.py        # Kiểm thử đối chứng DBSCAN vs KMeans
    ├── test_cold_start_analyzer.py       # Kiểm thử điểm mù Cold-Start
    ├── test_cold_start_features.py       # Kiểm thử đặc trưng onboarding eKYC tĩnh
    ├── test_dual_model_engine.py         # Kiểm thử lớp DualModelEngine
    ├── test_layer1_onboarding.py         # Kiểm thử các logic thẩm định eKYC tĩnh Tầng 1
    ├── test_layer2_behavioral.py         # Kiểm thử động học hành vi và phát hiện lỗi Tầng 2
    ├── test_layer3_ml.py                 # Kiểm thử mô hình LightGBM và tối ưu ngưỡng Tầng 3
    ├── test_layer3_genai.py              # Kiểm thử định tuyến và báo cáo Gemini API Tầng 3
    └── test_sla_analyzer.py              # Kiểm thử thời gian phản hồi API async
```

---

## 💡 Giới Thiệu & Hiện Trạng Logic Từng Thư Mục

### 1. Phân Hệ Mã Nguồn Lõi (`src/`)
* **Tầng 1 (`src/data/`)**: Thẩm định eKYC tĩnh lúc đăng ký, chuẩn hóa tuổi động và phân lập để loại bỏ Ghost Users.
* **Tầng 2 (`src/features/`)**: Behavioral Risk Engine. Logic hiện tại tích hợp **Portfolio spending skewness** và **Credit Camouflage flag** để phân biệt chính xác gian lận trên tệp điểm FICO > 750, loại bỏ hoàn toàn Geofraud vận tốc vật lý.
* **Tầng 3 (`src/models/` & `src/tracking/`)**: Phân tách luồng thông minh qua **`DualModelEngine`** (Cold-Start eKYC tĩnh vs Warm Behavioral động) và **`GenAIRouter`** bất đồng bộ qua `ThreadPoolExecutor` bảo đảm độ trễ chặn giao dịch chính đạt SLA dưới 0.2ms.

### 2. Nghiên Cứu Tương Tác & Thuyết Trình (`notebooks/`)
* **`presentation_analyst_v2.ipynb`**: EDA nền tảng, khảo sát Red MCCs và năm tham chiếu.
* **`02_feature_backtest.ipynb`**: ML Backtesting, benchmark và tối ưu hóa ngưỡng phân lớp.
* **`phan_bien.ipynb`**: Báo cáo phân tích đối kháng lượng hóa 5 lỗ hổng lớn và đề xuất phương án vá.

### 3. Hệ Thống Tài Liệu (`docs/`)
* Hệ thống tài liệu đã được tổ chức lại theo cấu trúc phân tầng khoa học và bổ sung thư mục **`docs/final_report/`** đóng vai trò là Báo cáo khoa học tổng hợp thực chứng cuối cùng của dự án.
