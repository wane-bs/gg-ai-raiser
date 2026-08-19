# Quy chế & Hướng dẫn Nộp bài Dự thi AI Riser Vietnam 2026: Vibe Coding Day
## SmartShield Product Submission & Evaluation Guide

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)

---

## 1. Thông Tin Ban Tổ Chức & Kênh Chính Thức
* **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC)
* **Trang chủ GDG Cloud HCMC**: [GDG Cloud HCMC Official Page](https://gdg.community.dev/gdg-cloud-hcmc/)
* **Đơn vị đồng hành & Bảo trợ**: Google for Developers, Google Cloud, SIHUB, ContextBoxAI, Nartus.
* **Tên dự án đăng ký**: **SmartShield - Digital Onboarding & Continuous Identity Assurance Engine**
* **Đơn vị ứng dụng thực tế**: Anti-Fraud | Risk Technology (Home Credit Vietnam)

---

## 2. Quy chế Bài Thi & Yêu Cầu Sản Phẩm (Project Deliverables)

Để đáp ứng tiêu chí đánh giá của GDG Cloud HCMC và các Chuyên gia Google (GDE), sản phẩm dự thi phải tuân thủ các quy chế sau:

### 2.1. Yêu cầu về Mã nguồn & Cấu trúc Dự án (Codebase Architecture)
1. **Quản lý Mã nguồn (Git)**:
   - Repository được quản lý bằng Git với lịch sử commit rõ ràng, thể hiện quy trình phát triển theo tinh thần **Vibe Coding**.
   - Tệp `.gitignore` loại trừ dữ liệu thô dung lượng lớn (`*.csv`, `*.xls`) và tệp môi trường cục bộ.
2. **Cấu trúc Thư mục chuẩn Modular**:
   - `src/`: Mã nguồn xử lý (Data loader, Feature Engineering 3 cụm, Hybrid ML Engine, Gemini API Profiler).
   - `configs/`: Tệp cấu hình tham số mô hình và hệ thống rule engine.
   - `docs/`: Hệ thống tài liệu kỹ thuật (`EXECUTIVE_PRODUCT_CONCEPT.md`, `SMARTSHIELD_ARCHITECTURE.md`, `MARKET_USP_ANALYSIS.md`, `feature_engineering.md`).
   - `notebooks/`: Thử nghiệm EDA, mô hình hóa LightGBM/XGBoost và đánh giá chỉ số PR-AUC / $F_2$-score.
3. **Tài liệu README.md**:
   - Mô tả bài toán SmartShield, giải pháp 3 tầng, cấu trúc 4 bảng dữ liệu Banking & Finance (`users_data`, `cards_data`, `transactions_data`, `mcc_codes`).
   - Hướng dẫn chi tiết cài đặt môi trường và khởi chạy sản phẩm (`python`, `pytest`, `fastapi`, ...).

### 2.2. Yêu cầu về Ứng dụng Công nghệ Google AI Ecosystem (#BuildwithGoogleAI)
1. **Predictive Analytics Engine**: Mô hình phân loại rủi ro (LightGBM/XGBoost) kết hợp Isolation Forest phân tích ma trận 3 cụm đặc trưng (Identity Assurance, ATO Velocity, Bust-Out Index).
2. **Google AI Integration**: Sử dụng **Gemini API** / **Google AI Studio** để tự động tổng hợp hồ sơ rủi ro và sinh **Báo cáo Chẩn đoán Explainable AI (XAI)** bằng tiếng Việt tự nhiên cho Fraud Ops & Underwriting.
3. **Triển khai (Deployment)**: Đóng gói container FastAPI sẵn sàng triển khai lên **Google Cloud Run** / Serverless Backend.

---

## 3. Quy trình Nộp bài & Đánh giá (Submission Procedure)

```mermaid
graph TD
    A["1. Hoàn thiện Codebase & Git Repo"] --> B["2. Đưa Repository lên GitHub"]
    B --> C["3. Đóng gói Video Demo & Slide Thuyết minh SmartShield"]
    C --> D["4. Điền Form Nộp bài chính thức của GDG Cloud HCMC"]
    D --> E["5. Trình diễn Vibe Coding & Thuyết minh trước Ban Giám khảo"]
```

---

## 4. Tiêu chí Đánh giá Bài thi (Scoring Criteria) & Kết Nối KPIs Nghiệp Vụ

| Tiêu chí | Trọng số | Mô tả kỹ thuật | Kết nối Chỉ số Nghiệp vụ Home Credit |
| :--- | :---: | :--- | :--- |
| **Google AI Integration** | **30%** | Khai thác Gemini API tự động sinh báo cáo XAI giải thích lý do cảnh báo rủi ro. | Tự động hóa báo cáo chẩn đoán, rút ngắn SLA phê duyệt $< 2\text{ phút}$. |
| **Technical Excellence** | **30%** | Mô hình ML đạt độ chính xác cao (PR-AUC, $F_2$-score với $\beta=2$), cấu trúc dự án sạch. | Hạ chỉ số $\text{Cost of Risk (CoR)}$, giảm tỷ lệ $\text{FPD} \le 1.0\%$. |
| **Real-world Impact** | **20%** | Tính thực tiễn của bài toán chống gian lận Onboarding & giám sát hành vi liên tục. | Tối ưu biên lợi nhuận thuần $\text{Risk-Adjusted NIM}$ và tỷ lệ duyệt $\ge 75\%$. |
| **Vibe Coding Execution** | **20%** | Tốc độ phát triển, ứng dụng AI trợ lý lập trình và tài liệu hóa dự án chuyên nghiệp. | Đảm bảo tính sẵn sàng Go-Live và chuẩn hóa tiêu chuẩn dữ liệu Governance Datasets. |
