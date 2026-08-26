# 📁 Cấu Trúc Thư Mục Dự Án SmartShield (Project Directory Tree)

Dự án được tổ chức và chuẩn hóa theo mô hình phân tách rõ ràng giữa mã nguồn (`src/`), nghiên cứu tương tác (`notebooks/`), công cụ thực thi tự động (`scripts/`), tài liệu kỹ thuật (`docs/`) và bộ kiểm thử (`tests/`):

```text
ai-riser/
├── docs/                                 # Hệ thống tài liệu nghiệp vụ và kỹ thuật (Tái cấu trúc)
│   ├── 01_strategy/                      # Tài liệu chiến lược & phân tích thị trường
│   ├── 02_architecture/                  # Đặc tả thiết kế kiến trúc hệ thống (SMARTSHIELD_ARCHITECTURE)
│   ├── 03_analytics_experiments/         # Phân tích nhân khẩu học, backtest & thực nghiệm ML mới
│   ├── assets/                           # Sơ đồ và biểu đồ trực quan hóa
│   ├── index.md                          # Cổng thông tin tài liệu (Documentation Portal Gateway)
│   └── SMARTSHIELD_CONSOLIDATED_REPORT.md# Báo cáo công nghệ tổng hợp toàn diện (Master Report)
├── notebooks/                            # Thư mục nghiên cứu tương tác (Jupyter Notebooks)
│   ├── analyst.ipynb                     # Phân tích EDA và kiểm định giả thuyết ban đầu
│   ├── analyst.py                        # Script hỗ trợ chuyển đổi mã nguồn phân tích
│   ├── presentation_analyst_v2.ipynb     # Notebook trình bày chính thức (EDA mới, Red MCCs & Backtest Tầng 2 & Tầng 3)
│   ├── research.ipynb                    # Nghiên cứu thử nghiệm các mô hình phụ
│   └── og/                               # Thư mục lưu trữ các notebook phiên bản cũ (Được Git ignore)
├── scratch/                              # Thư mục chứa tệp nháp & kiểm thử tạm (bị Git ignore)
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
│   ├── features/                         # Tầng 2: Dynamic Velocity & Red MCC Detectors (Không Geofraud)
│   ├── models/                           # Tầng 3: Hybrid ML Model (LGBM Regressor Framework 4) & GenAI Router
│   ├── tracking/                         # Gemini Risk Profiler & XAI Report Generators
│   └── utils/                            # Các hàm bổ trợ (Cấu hình hệ thống)
└── tests/                                # Bộ kiểm thử tự động phân tách theo tầng rủi ro
    ├── test_api.py                       # Kiểm thử endpoints của FastAPI Web Server
    ├── test_layer1_onboarding.py         # Kiểm thử các logic thẩm định eKYC tĩnh Tầng 1
    ├── test_layer2_behavioral.py         # Kiểm thử động học hành vi và phát hiện lỗi Tầng 2
    ├── test_layer3_ml.py                 # Kiểm thử mô hình LightGBM và tối ưu ngưỡng Tầng 3
    └── test_layer3_genai.py              # Kiểm thử định tuyến và báo cáo Gemini API Tầng 3
```

---

## 💡 Giới Thiệu & Hiện Trạng Logic Từng Thư Mục

### 1. Phân Hệ Mã Nguồn Lõi (`src/`)
* **Tầng 1 (`src/data/`)**: Thẩm định eKYC tĩnh lúc đăng ký, chuẩn hóa tuổi động và phân lập để loại bỏ Ghost Users.
* **Tầng 2 (`src/features/`)**: Behavioral Risk Engine. Logic hiện tại đã **loại bỏ hoàn toàn Geofraud / Vận tốc di chuyển vật lý**, chuyển sang tập trung tính toán **Gia tốc rủi ro (Risk Velocity)** ngắn-dài hạn (`rolling_velocity_7_30`, `error_velocity_7_30`, `mcc_c1_velocity_7_90`) và phân cụm định lượng 21 Red MCCs.
* **Tầng 3 (`src/models/` & `src/tracking/`)**: Intelligent Decisioning. Model lõi sử dụng LightGBM Regressor (Framework 4 Continuous Risk Score) và GenAI Router (Gemini API) định tuyến 3 chế độ (XAI, Collection, Skip-Tracing) dựa trên điểm số rủi ro liên tục mà không có payload chứa tọa độ địa lý hay vận tốc không gian.

### 2. Nghiên Cứu Tương Tác & Thuyết Trình (`notebooks/`)
* **`presentation_analyst_v2.ipynb`**: Là **Ground Truth** chính thức của dự án. Chứa toàn bộ chuỗi phân tích, thống kê mô tả, kiểm định thực chứng, huấn luyện đối chứng chéo 64+ cấu hình và chạy mô phỏng GenAI Router Tầng 3.
* **`og/`**: Thư mục lưu trữ các notebook phiên bản cũ được tách biệt và bỏ qua bởi Git nhằm tránh gây rối mã nguồn chính.

### 3. Hệ Thống Tài Liệu (`docs/`)
* Đã được tái cấu trúc hoàn chỉnh thành 3 sub-folder phân tầng khoa học, xóa bỏ các tài liệu lẻ đứng ngoài thư mục gốc và khắc phục hoàn toàn 100% các liên kết đứt gãy (broken links).
