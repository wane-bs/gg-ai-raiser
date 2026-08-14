---
name: contest-doc-authoring
description: >-
  Hướng dẫn soạn thảo và chuẩn hóa hệ thống tài liệu kỹ thuật, báo cáo USP và hồ sơ dự thi cuộc thi GDG Cloud HCMC AI Riser 2026.
---

# Contest Documentation Authoring Guide

Skill này hướng dẫn quy trình cập nhật, biên soạn và chuẩn hóa các tài liệu dự thi của dự án `ai-riser` nhằm đạt điểm đánh giá cao nhất từ ban giám khảo cuộc thi GDG Cloud HCMC AI Riser 2026.

---

## 1. Hệ thống Tài liệu Dự thi (Documentation Index)

Bộ tài liệu dự thi được lưu trữ trong thư mục `docs/` và được đồng bộ hóa với tệp `README.md` chính:
- **`CONTEST_RULES_AND_EVENT.md`**: Quy chế dự thi, mốc thời gian và yêu cầu nộp bài.
- **`EXECUTIVE_PRODUCT_CONCEPT.md`**: Báo cáo mô tả ý tưởng sản phẩm trừu tượng dành cho cố vấn và ban giám khảo, làm rõ vấn đề xã hội và mô hình giải quyết.
- **`MARKET_USP_ANALYSIS.md`**: Phân tích thị trường tài chính, xác nhận điểm độc đáo (USP), đối tượng khách hàng mục tiêu và bài toán quy mô thương mại.

---

## 2. Tiêu chuẩn Trực quan hóa và Công thức Toán học

Ban giám khảo đánh giá cao tính khoa học và thực tiễn kỹ thuật. Do đó, các tài liệu cần áp dụng các chuẩn sau:

### Công thức Toán học (LaTeX/KaTeX):
Mọi mô hình toán học hoặc công thức chỉ số đánh giá phải được biểu diễn bằng ký pháp LaTeX chính xác:
- Viết inline với dấu `$`: Ví dụ: mô hình tối ưu chỉ số $F_\beta$ score với $\beta=2$.
- Viết block hiển thị với dấu `$$`:
  $$\text{PR-AUC} = \int_{0}^{1} p(r) \, dr$$

### Sơ đồ Kiến trúc & Luồng Dữ liệu (Mermaid):
Sử dụng Mermaid để vẽ luồng hoạt động trực quan ngay trong tài liệu Markdown:
```mermaid
graph TD
    A[Data Pipeline] -->|885 Features| B[LightGBM Model]
    B -->|Risk Score / Probability| C[Threshold Classifier]
    C -->|Top Features & Pay Trend| D[Gemini GenAI Profiler]
    D -->|Báo cáo chẩn đoán tiếng Việt| E[Chuyên viên Thu hồi nợ]
```

---

## 3. Cấu trúc Báo cáo Chẩn đoán Mẫu (Template)

Tài liệu mô tả sản phẩm cần minh họa rõ nét kết quả đầu ra của GenAI Profiler. Dưới đây là cấu trúc chuẩn của một báo cáo rủi ro mẫu được đưa vào tài liệu:

```markdown
### [BÁO CÁO CHẨN ĐOÁN RỦI RO] - ID: HC-99812

* **Mức độ rủi ro**: CAO (Xác suất trốn nợ dự kiến: 87.5%)
* **Phân tích hành vi**:
  - Khách hàng có chuỗi thanh toán trễ hạn liên tục tăng dần: từ `PAY_6` (0 tháng) đến `PAY_0` (3 tháng trễ hạn).
  - Tỷ lệ rút tiền mặt so với hạn mức (Cash Withdrawal Ratio) tăng vọt 150% trong 2 tháng gần nhất, biểu hiện hành vi rút rỗng tài khoản trước khi bùng nợ.
  - Tổng số tiền trễ hạn tích lũy đạt 45,000,000 VND.
* **Đề xuất kịch bản xử lý**:
  - Tự động khóa thẻ tín dụng của khách hàng lập tức để tránh phát sinh thêm dư nợ.
  - Chuyển hồ sơ sang nhóm thu hồi nợ trực tiếp (Field Collection).
  - Kích hoạt hệ thống Voicebot tự động thực hiện cuộc gọi nhắc nhở hàng ngày.
```
