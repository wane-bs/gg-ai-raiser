# Báo cáo Trừu tượng hóa Ý tưởng & Định hướng Phát triển Sản phẩm

## Dự án: AI Debt Evader Tracking & Risk Scoring System

## 1. Bối cảnh & Tầm nhìn Sản phẩm (Executive Summary)

Trong lĩnh vực Tài chính cá nhân và Tín dụng (Fintech/Banking), **nợ xấu (Bad Debt)** và đặc biệt là **hành vi cố ý trốn nợ (Credit Evading Behavior)** gây ra thiệt hại tài chính nghiêm trọng cho các tổ chức cho vay.

Sản phẩm được định vị là **Hệ thống AI Phân tích Rủi ro & Theo dõi Dấu hiệu Trốn nợ Tín dụng**, giải quyết bài toán cốt lõi:

> *Làm thế nào để chuyển đổi dữ liệu giao dịch lịch sử và chuỗi thời gian thanh toán thành điểm số rủi ro trốn nợ thực thời (Real-time Evader Risk Score) và tự động xuất hồ sơ giải thích rủi ro bằng trí tuệ nhân tạo (GenAI Natural Language Profiling)?*

Sản phẩm được thiết kế tham gia cuộc thi **AI Riser Vietnam 2026: Vibe Coding Day** (Do **GDG Cloud HCMC** và **Google for Developers** bảo trợ), tuân thủ định hướng `#BuildwithGoogleAI`.

---

## 2. Kiến trúc Giải pháp & Trừu tượng hóa Công nghệ

Sản phẩm bao gồm 3 tầng kiến trúc độc lập và tương hỗ:

```mermaid
graph TD
    subgraph Tầng Dữ liệu & Đặc trưng
        A1["UCI Credit Card (30k rows - 24 features)"]
        A2["Home Credit Spec Matrix (885 features)"]
    end

    subgraph Tầng Core ML Engine
        B1["Pipeline Tiền xử lý & Outlier Handling"]
        B2["LightGBM / XGBoost Predictor"]
        B3["Phân tầng Rủi ro: Low / Medium / High / Critical"]
    end

    subgraph Tầng Google GenAI & Deployment
        C1["Google Gemini API / AI Studio"]
        C2["Natural Language Risk Report Generator"]
        C3["FastAPI / Cloud Run Serverless Service"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> C1
    C1 --> C2
    C2 --> C3
```

### 2.1. Tầng Core ML Predictor (Engine Dự báo & Phân loại)

* **Bài toán**: Phân loại nhị phân trên dữ liệu mất cân bằng nghiêm trọng (Imbalanced Data).
* **Thuật toán**: Ensemble Gradient Boosting (LightGBM & XGBoost).
* **Tiêu chí Đánh giá**: Tối ưu chỉ số **PR-AUC** (Precision-Recall Area Under Curve) và $F_\beta$ score với $\beta = 2$:

  $$
  F_2 = 5 \cdot \frac{\text{Precision} \cdot \text{Recall}}{(4 \cdot \text{Precision}) + \text{Recall}}
  $$

  *(Ý nghĩa toán học: Đặt trọng số cao gấp 2 lần cho Recall nhằm hạn chế tối đa việc bỏ sót ca trốn nợ - False Negative).*

### 2.2. Tầng GenAI & Explainable AI (#BuildwithGoogleAI)

* **Vấn đề**: Các mô hình Machine Learning truyền thống là "Hộp đen" (Black-box), chuyên viên thẩm định khó hiểu lý do vì sao một khách hàng bị gắn cờ trốn nợ.
* **Giải pháp GenAI**: Tích hợp **Google Gemini API** nhận đầu vào là điểm số rủi ro, SHAP values và 885 đặc trưng hành vi để tự động tạo:
  - **Hồ sơ Hành vi Rủi ro (Risk Profile Summary)** bằng tiếng Việt tự nhiên.
  - **Khuyến nghị Hành động (Actionable Recommendations)** cho bộ phận thu hồi nợ/thẩm định.

---

## 3. Lộ trình Phát triển 2 Giai đoạn (Product Roadmap)

| Giai đoạn                                          | Mục tiêu Kỹ thuật                                                                                                                                                      | Sản phẩm Đầu ra (Deliverables)                                                                                           |
| :--------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------- |
| **Giai đoạn 1** *(Baseline Engine)*        | Nạp & tiền xử lý tập dữ liệu**UCI Credit Card** (30,000 bản ghi). Trích xuất chuỗi đặc trưng trễ hạn 6 tháng (`PAY_0` $\rightarrow$ `PAY_6`). | - Pipeline nạp dữ liệu sạch.- Mô hình LightGBM Baseline.- Đánh giá ROC-AUC / PR-AUC chuẩn.                         |
| **Giai đoạn 2** *(Advanced GenAI & Cloud)* | Khai thác ma trận**Home Credit Spec** (885 features). Tích hợp **Gemini API** xuất báo cáo ngôn ngữ tự nhiên.                                       | - Engine phân tích 885 đặc trưng.- Module tự động tạo báo cáo Gemini.- Sẵn sàng đóng gói Docker / Cloud Run. |

---

## 4. Điểm Cần Góp ý & Định hướng Lại (Key Feedback Request Points)

Nhờ Anh tham khảo và cho ý kiến định hướng ở 3 góc nhìn sau:

1. **Góc nhìn Bài toán Kinh doanh (Business Value Fit)**:

   - Hướng đi tập trung vào **phát hiện & theo dõi dấu hiệu trốn nợ (Evader Tracking)** có đủ khác biệt và ấn tượng so với các bài toán chấm điểm tín dụng (Credit Scoring) thông thường trên thị trường hiện nay không?
2. **Góc nhìn Công nghệ Google (#BuildwithGoogleAI)**:

   - Việc kết hợp **ML Engine (LightGBM)** với **GenAI (Google Gemini API)** để làm phần Explainable AI & Natural Language Reporting đã đủ bật lên yếu tố "Build with Google AI" cho bài thi chưa, hay nên bổ sung thêm thành phần GenAI/Agentic AI khác?
3. **Tối ưu hóa Tài nguyên & Phạm vi Demo tại Vibe Coding Day**:

   - Để demo trực quan và thuyết phục nhất trong thời gian ngắn tại sự kiện, nên ưu tiên tập trung hoàn thiện sâu phần **GenAI Risk Report** hay phần **Web Dashboard giao diện trực quan**?
