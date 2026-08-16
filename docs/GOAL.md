# Quy chế & Hướng dẫn Nộp bài Dự thi AI Riser Vietnam 2026: Vibe Coding Day

## 1. Thông tin Ban Tổ chức & Kênh Chính thức
* **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC)
* **Trang chủ GDG Cloud HCMC**: [GDG Cloud HCMC Official Page](https://gdg.community.dev/gdg-cloud-hcmc/)
* **Đơn vị đồng hành & Bảo trợ**: Google for Developers, Google Cloud, SIHUB, ContextBoxAI, Nartus.
* **Tên dự án đăng ký**: **AI Debt Tracking & Risk Warning System** *(Hệ thống AI Phân loại Rủi ro & Theo dõi Dấu hiệu Trốn nợ Tín dụng)*

---

## 2. Quy chế Bài thi & Yêu cầu Sản phẩm (Project Deliverables)

Để đáp ứng tiêu chí đánh giá của GDG Cloud HCMC và Google for Developers, sản phẩm dự thi phải tuân thủ các quy chế sau:

### 2.1. Yêu cầu về Mã nguồn & Cấu trúc Dự án (Codebase & Architecture)
1. **Quản lý Mã nguồn (Git)**:
   - Repository phải được quản lý bằng Git với lịch sử commit rõ ràng, thể hiện quy trình phát triển theo tinh thần Vibe Coding.
   - Tệp `.gitignore` phải loại trừ toàn bộ dữ liệu thô dung lượng lớn (`*.csv`, `*.xls`) và các tệp môi trường cục bộ.
2. **Cấu trúc Thư mục chuẩn Modular**:
   - `src/`: Chứa mã nguồn logic xử lý (Data loader, Feature engineering, Model training, Risk tracking).
   - `configs/`: Tệp cấu hình tham số mô hình và hệ thống.
   - `docs/`: Tài liệu kỹ thuật, quy chế và báo cáo thiết kế.
   - `notebooks/`: Thử nghiệm EDA và đánh giá mô hình.
3. **Tài liệu README.md**:
   - Mô tả bài toán, giải pháp kỹ thuật, cấu trúc bộ dữ liệu Banking & Finance (`users_data`, `cards_data`, `transactions_data`, `mcc_codes`).
   - Hướng dẫn chi tiết cách cài đặt môi trường và khởi chạy sản phẩm (`python`, `pytest`, `fastapi`, ...).

### 2.2. Yêu cầu về Ứng dụng Công nghệ Google AI Ecosystem (#BuildwithGoogleAI)
1. **ML/DL Engine**: Mô hình phân loại rủi ro (LightGBM/XGBoost) kết hợp phân tích ma trận đặc trưng tài chính (DTI, Utilization Rate, Transaction Errors, High-Risk MCCs).
2. **Google AI Integration**: Sử dụng **Gemini API** / **Google AI Studio** hoặc **Gemma** để tổng hợp hồ sơ rủi ro, tự động tạo báo cáo giải thích lý do cảnh báo trốn nợ (Explainable AI / Natural Language Report).
3. **Triển khai (Deployment)**: Sẵn sàng đóng gói container hoặc dịch vụ API để đưa lên **Google Cloud Run** / Serverless Backend.

---

## 3. Quy trình Nộp bài & Đánh giá (Submission Procedure)

### 📋 Các bước Nộp bài Dự thi:

```mermaid
graph TD
    A["1. Hoàn thiện Code & Git Repo"] --> B["2. Đưa Repository lên GitHub/GitLab"]
    B --> C["3. Đóng gói Video Demo / Presentation Slide"]
    C --> D["4. Điền Form Nộp bài chính thức của GDG Cloud HCMC"]
    D --> E["5. Trình diễn Vibe Coding & Thuyết minh trước Ban Giám khảo"]
```

1. **Bước 1: Khai báo Kho chứa Mã nguồn (Remote Repository)**:
   - Đưa repository cục bộ lên GitHub public/private repo theo yêu cầu BTC.
2. **Bước 2: Chuẩn bị Hồ sơ Nộp bài (Submission Package)**:
   - Đường link GitHub Repository.
   - Tệp [README.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md) mô tả tổng quan sản phẩm.
   - Video Demo ngắn (1-3 phút) hoặc Slide trình bày giải pháp.
3. **Bước 3: Nộp bài tại Sự kiện Vibe Coding Day**:
   - Thực hiện gửi link qua Form Nộp bài do Ban tổ chức GDG Cloud HCMC công bố tại phiên **Hands-on Vibe Coding Session** (15:30 - 16:30, Ngày 09/08/2026).
4. **Bước 4: Chấm điểm & Trình diễn (Awards Ceremony)**:
   - Ban Giám khảo (Google Developer Experts & Google Engineers) sẽ đánh giá dựa trên:
     - **Tính sáng tạo & Giá trị thực tế** (Solve Real-world Problem).
     - **Mức độ hoàn thiện Kỹ thuật** (Code Quality, Model Accuracy - PR-AUC/F2-score).
     - **Khả năng khai thác Google AI Ecosystem** (Gemini/Google Cloud).

---

## 4. Tiêu chí Đánh giá Bài thi (Scoring Criteria)

| Tiêu chí | Trọng số | Mô tả chi tiết |
| :--- | :---: | :--- |
| **Google AI Integration** | **30%** | Khai thác hiệu quả Gemini API, Google AI Studio hoặc Gemma trong luồng xử lý/báo cáo. |
| **Technical Excellence** | **30%** | Mô hình ML có độ chính xác cao (PR-AUC, F-beta), mã nguồn chuẩn hóa, cấu trúc dự án sạch. |
| **Real-world Impact** | **20%** | Tính thực tiễn của bài toán AI Tracking User Trốn Nợ trong quản trị rủi ro tài chính / Fintech. |
| **Vibe Coding Execution** | **20%** | Tốc độ xây dựng, khả năng ứng dụng AI trợ lý lập trình và tài liệu hóa dự án chuyên nghiệp. |
