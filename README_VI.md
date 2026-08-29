<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](README.md)**

---

# 🛡️ SmartShield
### Continuous Identity Assurance & Behavioral Risk Engine
**Hệ thống Giám sát Rủi ro Đa tầng, eKYC Động & Agentic GenAI Profiler**

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![LightGBM](https://img.shields.io/badge/LightGBM-Hybrid%20ML-FF6F00?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-36%20Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

🏆 **Sản phẩm tham dự Cuộc thi GDG Cloud HCMC AI Riser 2026**  
**Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
**Chủ đề**: `#BuildwithGoogleAI` | `#VibeCoding` | `#FinTechRisk`

[📜 Báo Cáo Khoa Học](docs/final_report/INDEX_VI.md) • [🏗️ Cấu Trúc Thư Mục](PROJECT_STRUCTURE_VI.md) • [🌐 Web Dashboard UI](http://localhost:8080/dashboard) • [⚡ Swagger API](http://localhost:8080/docs)

---

</div>

## 🎯 1. Tổng Quan Sản Phầm (Executive Overview)

**SmartShield** là giải pháp công nghệ quản trị rủi ro tín dụng và phát hiện gian lận đa tầng thế hệ mới dành cho các Ngân hàng thương mại và Tổ chức Tài chính. Hệ thống giải quyết triệt để bài toán **"Điểm mù Cold-Start"** (khách hàng mới chưa có lịch sử tín dụng) và hiện tượng **"Credit Camouflage" / "Selective Bust-Out"** (hành vi ngụy trang thấu chi bằng nợ trên nhóm khách hàng điểm FICO cao).

SmartShield vận hành trên kiến trúc Kép kết hợp **Machine Learning truyền thống (LightGBM + Isolation Forest)** với thời gian xử lý cực nhanh ($\text{SLA} < 0.2\text{ms}$) và **Google GenAI Profiler (Gemini 2.5 Flash API)** để tự động giải trình nguyên nhân (XAI) và đề xuất kịch bản xử lý thông minh bất đồng bộ.

> [!IMPORTANT]
> **Điểm đột phá kỹ thuật**:
> - **SLA Real-time Blocking**: Ra quyết định chặn giao dịch gian lận dưới $0.2\text{ms}$ thông qua hàng đợi phi chặn `GenAIRouter`.
> - **DBSCAN MCC Outlier Clustering**: Phân cụm dị biệt MCC nâng Silhouette score lên **`0.6142`**, phát hiện chính xác **18 điểm dị biệt MCC**.
> - **Dual-Model Architecture**: Tách biệt luồng Cold-Start (eKYC Onboarding Tĩnh) và Warm Cohort (Behavioral Dynamics) bảo đảm Zero Target Leakage.

---

## 🏗️ 2. Kiến Trúc Hệ Thống & Luồng Xử Lý (End-to-End Architecture)

Sơ đồ tổng quan luồng dữ liệu 3 tầng kết hợp Engine Học máy Kép và Google Gemini GenAI Router:

```mermaid
graph TD
    A["🏦 Core Banking Data<br/>(Users + Cards + Txns + MCC)"] --> B

    subgraph L1 ["TẦNG 1: Static Onboarding & eKYC Assurance"]
        B["🛡️ Demographic & AVS Checker<br/>(Dynamic Age 2024, Ghost User Isolation)"]
    end

    L1 --> C

    subgraph L2 ["TẦNG 2: Continuous Behavioral Engine"]
        C["📊 Behavioral Risk Engine<br/>(Risk Velocity 7d/30d/90d, DBSCAN MCC Cluster)"]
    end

    L2 --> D

    subgraph L3 ["TẦNG 3: Hybrid Predictive Engine & GenAI Profiler"]
        D["⚡ DualModelEngine / Hybrid Model<br/>(LightGBM Regressor + Isolation Forest)"]
        D -->|Real-time Risk Score & SHAP| E{"🎯 Risk Threshold Classifier<br/>(SLA < 0.2ms)"}
        
        E -->|High / Medium / Low| F["🤖 Google Gemini API Router<br/>(enqueue_async_report background)"]
        
        F --> F1["🟢 Low Risk (< 35)<br/>Báo cáo XAI IFRS 9 Stage 1"]
        F --> F2["🟡 Medium Risk (35 - 70)<br/>Cơ cấu Trả góp Early Collection"]
        F --> F3["🔴 High Risk (>= 70)<br/>Khóa thẻ & Skip-Tracing Thực địa"]
    end

    style L1 fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff
    style L2 fill:#1e293b,stroke:#818cf8,stroke-width:2px,color:#fff
    style L3 fill:#1e293b,stroke:#f43f5e,stroke-width:2px,color:#fff
```

---

## 💡 3. Chi Tiết 3 Tầng Kiến Trúc Nghiệp Vụ

| Tầng Kiến Trúc | Phân Hệ Nghiệp Vụ | Mô Tả Kỹ Thuật & Thuật Toán | Chỉ Số KPI / Đột Phá |
| :--- | :--- | :--- | :--- |
| **Tầng 1** | **Static Onboarding & eKYC Assurance** | Đối soát nhân khẩu (`current_age`, `birth_year`, `retirement_age`) qua `DemographicChecker`, xác minh AVS địa chỉ qua `AVSValidator`. | Loại bỏ Ghost Users & sai lệch tuổi Onboarding. |
| **Tầng 2** | **Continuous Behavioral Engine** | Tính gia tốc rủi ro đa cửa sổ (`rolling_velocity_7_30`), đo độ lệch chi tiêu đa thẻ (`card_spending_skewness`), phân cụm DBSCAN phát hiện dị biệt MCC. | **Silhouette Score: `0.6142`** (Phân lập 18 mã MCC dị biệt). |
| **Tầng 3** | **Dual-Model ML & GenAI Profiler** | Mô hình Kép `DualModelEngine` tích hợp LightGBM + Isolation Forest, định tuyến Gemini API bất đồng bộ qua `GenAIRouter`. | **$\text{SLA} < 0.2\text{ms}$**, Chẩn đoán XAI chuẩn IFRS 9 tự động. |

---

## 💻 4. SmartShield Cyber-Glassmorphism Dashboard UI

Hệ thống cung cấp giao diện quản trị hiện đại, cho phép Chuyên viên Rủi ro quan sát trực quan trạng thái 3 tầng rủi ro và nhận báo cáo chẩn đoán GenAI thời gian thực:

* 🖥️ **Địa chỉ Web Dashboard**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
* 📖 **Tài liệu OpenAPI / Swagger**: [http://localhost:8080/docs](http://localhost:8080/docs)

---

## 📊 5. Bảng Điểm Hiệu Năng & Chỉ Số Đánh Giá (Key Metrics)

$$\text{Risk Score} = \alpha \cdot \mathcal{M}_{\text{LightGBM}}(X_{\text{Behavioral}}) + (1-\alpha) \cdot \mathcal{S}_{\text{IsolationForest}}(X_{\text{Anomaly}})$$

| Tiêu Chí Đánh Giá | Chỉ Số Thực Nghiệm | Phướng Pháp Xác Minh |
| :--- | :--- | :--- |
| **Độ trễ Ra quyết định Chặn (Sync SLA)** | $< 0.2\text{ms}$ | Measured via [`tests/test_sla_analyzer.py`](tests/test_sla_analyzer.py) |
| **DBSCAN Silhouette Score (MCC)** | `0.6142` | Cluster Audit via [`tests/test_clustering_auditor.py`](tests/test_clustering_auditor.py) |
| **Bộ Kiểm Thử Tự Động (Unit Tests)** | 36 / 36 Passing | Verified via `pytest tests/ -v` |
| **Bảo Đảm An Toàn Dữ Liệu (Target Leakage)** | Zero Leakage | Stripped `max_utilization_hist` from training matrix |

---

## 🚀 6. Hướng Dẫn Cài Đặt & Khởi Chạy (Quick Start)

### 1️⃣ Khởi Tạo Môi Trường Python
```bash
# Clone repository & di chuyển vào thư mục dự án
git clone https://github.com/your-org/ai-riser.git
cd ai-riser

# Cài đặt các thư viện phụ thuộc
pip install -r requirements.txt
```

### 2️⃣ Thiết Lập Biến Môi Trường Gemini API
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Linux / MacOS
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### 3️⃣ Khởi Chạy Web Dashboard & OpenAPI / Swagger
```bash
# Khởi chạy FastAPI local server trên cổng 8080
uvicorn src.api.main:app --host 127.0.0.1 --port 8080 --reload
```
Sau khi server khởi chạy thành công, truy cập các địa chỉ sau:
- 🖥️ **Web Dashboard UI**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
- 📖 **Tài liệu OpenAPI / Swagger**: [http://localhost:8080/docs](http://localhost:8080/docs)

### 4️⃣ Thao Tác CLI & Kiểm Thử Tự Động
```bash
# 🧪 1. Chạy toàn bộ suite 41 test cases hồi quy
python -m pytest -v

# 📈 2. Huấn luyện chéo & sinh ML Scorecard Leaderboard (Tầng 2)
python scripts/run_backtest.py

# 🤖 3. Chạy thực nghiệm GenAI Router & Gemini 2.5 Flash API (Tầng 3)
python scripts/run_genai_demo.py
```

---

## 📚 7. Cổng Tài Liệu Kỹ Thuật (Documentation Portal)

Hệ thống tài liệu dự thi và báo cáo khoa học được biên soạn chi tiết theo chuẩn mực nghiên cứu thực chứng:

- 🏆 **[BÁO CÁO KHOA HỌC TỔNG HỢP CUỐI CÙNG (MASTER REPORT)](docs/final_report/INDEX_VI.md)**: Tổng hợp phương pháp luận EDA, Danh mục đặc trưng, Phân tích đối kháng 5 lỗ hổng & Bảng điểm ML Scorecard v2.0.
- 📁 **[BẢN ĐỒ CẤU TRÚC THƯ MỤC (PROJECT_STRUCTURE.md)](PROJECT_STRUCTURE_VI.md)**: Chi tiết cấu trúc cây thư mục và chức năng từng module trong `src/`, `notebooks/`, `scripts/`, `docs/`, `tests/`.
- 📊 **[CÁC BÁO CÁO DỰ THI CHUYÊN ĐỀ (docs/index.md)](docs/index.md)**:
  - 📘 **[Báo cáo Phản biện Rủi ro Đối kháng](docs/phan_bien.md)**: Phân tích và định lượng hóa 5 lỗ hổng kiến trúc lớn & giải pháp vá lỗ hổng.
  - 📐 **[Sơ đồ Kiến trúc & Data Pipeline Diagram](docs/smartshield_pipeline_diagram.md)**: Sơ đồ luồng dữ liệu 3 tầng và tích hợp Gemini API Router.
  - 🔬 **[Báo cáo Tổng hợp SmartShield Research E2E](docs/SMARTSHIELD_RESEARCH_E2E_REPORT.md)**: Báo cáo nghiên cứu thực nghiệm E2E từ EDA đến Mô hình Kép.
  - 📑 **[Báo cáo Tổng hợp Dự án (Consolidated Report)](docs/SMARTSHIELD_CONSOLIDATED_REPORT.md)**: Tổng hợp kết quả tổng thể và lộ trình phát triển.

---

<div align="center">

**SmartShield — Continuous Identity Assurance & Behavioral Risk Engine**  
*Built with ❤️ for GDG Cloud HCMC AI Riser 2026*

</div>
