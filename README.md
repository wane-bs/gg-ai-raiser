# 🚀 AI Debt Evader Tracking & Risk Scoring System
### (Hệ thống AI Phân loại Rủi ro & Theo dõi Dấu hiệu Trốn nợ Tín dụng)

> **Sản phẩm dự thi AI Riser Vietnam 2026: Vibe Coding Day**  
> **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
> **Chủ đề chính**: `#BuildwithGoogleAI` | `#VibeCoding`

---

## 1. 📌 Giới thiệu Dự án (Project Overview)

Trong tài chính cá nhân và tín dụng (Fintech/Banking), hành vi cố ý trốn nợ (Bad Debt Evading) gây thiệt hại tài chính rất lớn. Các mô hình chấm điểm tín dụng truyền thống thường dừng lại ở dạng "Hộp đen" (Black-box) với chỉ số rủi ro khô khan, khiến bộ phận thu hồi nợ khó đưa ra hành động kịp thời.

**AI Debt Evader Tracking System** giải quyết bài toán này bằng kiến trúc **Hybrid**:
1. **Core Machine Learning Engine**: Phân tích ma trận đặc trưng hành vi tài chính và lịch sử giao dịch (DTI, Credit Utilization Rate, Transaction Errors & High-Risk MCC Codes) để phân loại nguy cơ trốn nợ và dự báo rủi ro tín dụng.
2. **Google GenAI Profiler Engine (#BuildwithGoogleAI)**: Tích hợp **Google Gemini API** tự động đọc ma trận đặc trưng và xuất **Hồ sơ Chẩn đoán Rủi ro bằng Tiếng Việt tự nhiên**, giải thích lý do rủi ro và đề xuất kịch bản xử lý tự động.

---

## 2. 🌟 Điểm Độc đáo (USP - Unique Selling Proposition)

$$\text{USP} = \text{Banking Behavioral Mining (LightGBM/Behavioral Features)} + \text{Agentic GenAI Profiler (Google Gemini API)}$$

* **Chuyển từ "Scorecard" sang "Evader Behavioral Tracking"**: Khai thác tần suất lỗi giao dịch (`Insufficient Balance`, `Bad PIN`), tỷ lệ sử dụng hạn mức và biến động giao dịch các ngành hàng rủi ro (`Money Transfer`, `Betting`, `Precious Metals`).
* **Explainable AI bằng Ngôn ngữ Tự nhiên**: Gemini API giải thích rõ ràng *vì sao khách hàng bị gắn cờ rủi ro* cho chuyên viên thu hồi nợ.
* **Tối ưu theo chỉ số $F_\beta$ score ($\beta=2$) & PR-AUC**: Đặt trọng số cao gấp 2 lần cho Recall nhằm hạn chế tối đa việc bỏ sót ca trốn nợ (False Negative).

---

## 3. 📂 Cấu trúc Thư mục Dự án (Repository Structure)

```
ai-riser/
├── configs/             # Các tệp cấu hình tham số mô hình và hệ thống (.yaml, .json)
├── dataset/             # Thư mục lưu trữ bộ dữ liệu Banking & Finance (Đã ignore trong .gitignore)
│   └── Banking & Finance/ # Bảng dữ liệu users, cards, transactions & mcc_codes
├── docs/                # Hệ thống tài liệu kỹ thuật & quy chế dự thi
│   ├── EXECUTIVE_PRODUCT_CONCEPT.md # Bản báo cáo ý tưởng sản phẩm & Sơ đồ ERD
│   ├── concept_ai_debt_sentinel.md  # Concept chủ đạo AI Debt Sentinel & Early-Warning
│   ├── feature_engineering.md       # Phân tích đặc trưng errors & MCC rủi ro
│   └── GOAL.md                      # Quy chế, chương trình & hướng dẫn nộp bài GDG
├── notebooks/           # Jupyter Notebooks phục vụ EDA và thử nghiệm mô hình
├── src/                 # Mã nguồn chính của hệ thống
│   ├── api/             # API Service (FastAPI / Cloud Run Backend)
│   ├── data/            # Pipelines nạp và tiền xử lý dữ liệu
│   ├── features/        # Feature Engineering & Feature Selection
│   ├── models/          # Huấn luyện, đánh giá & suy luận mô hình ML/DL
│   ├── tracking/        # Logic phân tầng & phát hiện dấu hiệu trốn nợ
│   └── utils/           # Helper utilities & logging
├── tests/               # Automated Unit tests & Integration tests
├── .gitignore           # Cấu hình bỏ qua tệp lớn và dữ liệu cục bộ
└── README.md            # Tài liệu tổng quan dự án
```

---

## 4. 📊 Thông tin Bộ dữ liệu (Dataset Summary)

| Bộ Dữ liệu | Quy mô | Các Bảng Thành Phần | Mục đích Sử dụng |
| :--- | :--- | :--- | :--- |
| **Banking & Finance Dataset** | 4 Bảng dữ liệu | `users_data` (2,000 dòng)<br/>`cards_data` (6,146 dòng)<br/>`transactions_data` (157,224 dòng)<br/>`mcc_codes` (109 dòng) | Bộ dữ liệu Core chính thức phục vụ trích xuất đặc trưng rủi ro tài chính, giao dịch bị lỗi (Errors) và phân loại ngành hàng rủi ro (MCC Codes). |

---

## 5. 🗺️ Lộ trình Phát triển (Roadmap)

- [x] **Khởi tạo Dự án & Git Repository**: Thiết lập cây thư mục chuẩn, cấu hình `.gitignore` và quản lý phiên bản Git.
- [x] **Hồ sơ Dự thi & Tài liệu hóa**: Xây dựng tài liệu quy chế dự thi, sơ đồ ERD và chuẩn hóa tài liệu kỹ thuật `docs/`.
- [ ] **Phase 1: Feature Engineering & Baseline Model (Banking & Finance Dataset)**:
  - [ ] Nạp và tiền xử lý ma trận `users`, `cards`, `transactions`, `mcc_codes`.
  - [ ] Tính toán DTI, Credit Utilization, tần suất lỗi giao dịch & tổng tiền tại các MCC nguy cơ cao.
  - [ ] Huấn luyện mô hình LightGBM / XGBoost Baseline.
  - [ ] Đánh giá chỉ số ROC-AUC & PR-AUC, $F_2$-score.
- [ ] **Phase 2: Advanced Tracking & GenAI Integration (Gemini API + Cloud Run)**:
  - [ ] Tích hợp **Google Gemini API** tự động xuất báo cáo ngôn ngữ tự nhiên (Explainable AI).
  - [ ] Đóng gói Docker / Cloud Run Backend.

---

## 📚 Tài liệu Tham khảo Kỹ thuật (Documentation Index)

* 📄 [Quy chế & Hướng dẫn Nộp bài GDG Cloud HCMC](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/GOAL.md)
* 📄 [Báo cáo Ý tưởng Sản phẩm & Sơ đồ ERD (Executive Proposal)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/EXECUTIVE_PRODUCT_CONCEPT.md)
* 📄 [Concept Chủ Đạo: AI Debt Sentinel](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/concept_ai_debt_sentinel.md)
* 📄 [Feature Engineering: Transaction Errors & MCC Codes](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/feature_engineering.md)
