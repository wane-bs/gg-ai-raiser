# 🚀 AI Debt Evader Tracking & Risk Scoring System
### (Hệ thống AI Phân loại Rủi ro & Theo dõi Dấu hiệu Trốn nợ Tín dụng)

> **Sản phẩm dự thi AI Riser Vietnam 2026: Vibe Coding Day**  
> **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
> **Chủ đề chính**: `#BuildwithGoogleAI` | `#VibeCoding`

---

## 1. 📌 Giới thiệu Dự án (Project Overview)

Trong tài chính cá nhân và tín dụng (Fintech/Banking), hành vi cố ý trốn nợ (Bad Debt Evading) gây thiệt hại tài chính rất lớn. Các mô hình chấm điểm tín dụng truyền thống thường dừng lại ở dạng "Hộp đen" (Black-box) với chỉ số rủi ro khô khan, khiến bộ phận thu hồi nợ khó đưa ra hành động kịp thời.

**AI Debt Evader Tracking System** giải quyết bài toán này bằng kiến trúc **Hybrid**:
1. **Core Machine Learning Engine**: Phân tích 885 chiều đặc trưng hành vi tài chính đa tầng (Home Credit DFS Matrix & UCI Credit Card) để phân loại nguy cơ trốn nợ và dự báo trễ hạn.
2. **Google GenAI Profiler Engine (#BuildwithGoogleAI)**: Tích hợp **Google Gemini API** tự động đọc ma trận đặc trưng và xuất **Hồ sơ Chẩn đoán Rủi ro bằng Tiếng Việt tự nhiên**, giải thích lý do rủi ro và đề xuất kịch bản xử lý tự động.

---

## 2. 🌟 Điểm Độc đáo (USP - Unique Selling Proposition)

$$\text{USP} = \text{Deep Behavioral Mining (LightGBM/885 features)} + \text{Agentic GenAI Profiler (Google Gemini API)}$$

* **Chuyển từ "Scorecard" sang "Evader Behavioral Tracking"**: Khai thác chuỗi thời gian trễ hạn 6 tháng (`PAY_0` $\rightarrow$ `PAY_6`) kết hợp các biến động dư nợ/rút tiền mặt bất thường.
* **Explainable AI bằng Ngôn ngữ Tự nhiên**: Gemini API giải thích rõ ràng *vì sao khách hàng bị gắn cờ rủi ro* cho chuyên viên thu hồi nợ.
* **Tối ưu theo chỉ số $F_\beta$ score ($\beta=2$) & PR-AUC**: Đặt trọng số cao gấp 2 lần cho Recall nhằm hạn chế tối đa việc bỏ sót ca trốn nợ (False Negative).

---

## 3. 📂 Cấu trúc Thư mục Dự án (Repository Structure)

```
ai-riser/
├── configs/             # Các tệp cấu hình tham số mô hình và hệ thống (.yaml, .json)
├── dataset/             # Thư mục lưu trữ bộ dữ liệu (Đã được ignore trong .gitignore)
│   ├── Default of Credit Card Clients/       # UCI Dataset (30,000 bản ghi, 24 đặc trưng)
│   └── Home Credit Default Risk Feature Tools/ # Kaggle Dataset (~14.1 GB, 885-3,596 features)
├── docs/                # Hệ thống tài liệu kỹ thuật & quy chế dự thi
│   ├── CONTEST_RULES_AND_EVENT.md   # Quy chế, chương trình & hướng dẫn nộp bài GDG
│   ├── EXECUTIVE_PRODUCT_CONCEPT.md # Bản báo cáo trừu tượng hóa ý tưởng gửi cố vấn
│   └── MARKET_USP_ANALYSIS.md       # Phân tích thị trường, USP & giá trị thương mại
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

| Bộ Dữ liệu | Quy mô | Đặc trưng | Mục đích Sử dụng |
| :--- | :--- | :--- | :--- |
| **[UCI Credit Card Clients](file:///c:/Users/FUJITSU/Downloads/ai-riser/dataset/Default%20of%20Credit%20Card%20Clients/README.md)** | 30,000 bản ghi | 24 biến | Huấn luyện **Phase 1 Baseline Model** dự báo trễ hạn 6 tháng. |
| **[Home Credit Feature Tools](file:///c:/Users/FUJITSU/Downloads/ai-riser/dataset/Home%20Credit%20Default%20Risk%20Feature%20Tools/README.md)** | ~14.1 GB (10 CSVs) | 885 - 3,596 biến | Huấn luyện **Phase 2 Advanced Engine** với ma trận `feature_matrix_spec.csv`. |

---

## 5. 🗺️ Lộ trình Phát triển 2 Giai đoạn (Roadmap)

- [x] **Khởi tạo Dự án & Git Repository**: Thiết lập cây thư mục chuẩn, cấu hình `.gitignore` và quản lý phiên bản Git.
- [x] **Hồ sơ Dự thi & Phân tích Thị trường**: Xây dựng tài liệu quy chế dự thi, trừu tượng hóa ý tưởng và xác định USP.
- [ ] **Phase 1: Baseline Engine (UCI Dataset)**:
  - [ ] Nạp và tiền xử lý dữ liệu chuỗi thời gian thanh toán `PAY_0` $\rightarrow$ `PAY_6`.
  - [ ] Huấn luyện mô hình LightGBM / XGBoost Baseline.
  - [ ] Đánh giá chỉ số ROC-AUC & PR-AUC.
- [ ] **Phase 2: Advanced Tracking & GenAI Integration (Home Credit + Gemini API)**:
  - [ ] Nạp ma trận `feature_matrix_spec.csv` (885 đặc trưng).
  - [ ] Tích hợp **Google Gemini API** tự động xuất báo cáo ngôn ngữ tự nhiên.
  - [ ] Đóng gói Docker / Cloud Run Backend.

---

## 📚 Tài liệu Tham khảo Kỹ thuật (Documentation Index)

* 📄 [Quy chế & Hướng dẫn Nộp bài GDG Cloud HCMC](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/CONTEST_RULES_AND_EVENT.md)
* 📄 [Báo cáo Trừu tượng hóa Ý tưởng (Executive Proposal)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/EXECUTIVE_PRODUCT_CONCEPT.md)
* 📄 [Phân tích Thị trường & Xác nhận Giá trị USP](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/MARKET_USP_ANALYSIS.md)
