<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](04_MODEL_SCORECARD.md)**

</div>

# CHUYÊN ĐỀ 4: BẢNG ĐIỂM MÔ HÌNH HỌC MÁY (ML MODEL SCORECARD)
## Đánh Giá Hiệu Năng Thực Nghiệm Đối Chứng & Phân Tích Độ Nhạy Thấu Chi
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Thực Nghiệm (Abstract)
Chuyên đề này trình bày bảng điểm học máy (Model Scorecard) chi tiết, so sánh hiệu năng thực tế giữa mô hình đơn lẻ v1.0 (Leaky) và mô hình kép v2.0 (Dual-Model Leak-Free Engine). Nghiên cứu giải thích cơ sở toán học của việc lựa chọn chỉ số tối ưu nghiệp vụ $F_2$-Score thay vì $F_1$-Score truyền thống trong ngân hàng tiêu dùng, đồng thời công bố kết quả thực nghiệm cắt bỏ đặc trưng (Ablation Test) để đánh giá độ nhạy của mô hình đối với các luật nghiệp vụ tĩnh.

---

## 1. 🔬 Cơ Sở Toán Học Của Việc Tối Ưu Chỉ Số $F_2$-Score

Trong các bài toán quản lý rủi ro tín dụng và phòng chống gian lận thanh toán (ATO / Bust-Out), hậu quả tài chính của lỗi **False Negative (bỏ sót gian lận/ATO)** đắt đỏ hơn gấp nhiều lần so với lỗi **False Positive (cảnh báo nhầm gây phiền hạ cho khách hàng)**.

Để phản ánh chính xác ma trận tổn thất tài chính này, chúng tôi lựa chọn chỉ số tối ưu là $F_\beta$-Score với $\beta = 2$:
$$F_2 = (1 + 2^2) \frac{\text{Precision} \times \text{Recall}}{2^2 \text{Precision} + \text{Recall}} = 5 \frac{\text{Precision} \times \text{Recall}}{4\text{Precision} + \text{Recall}}$$

### Ý nghĩa toán học:
Công thức trên đặt trọng số cho **Recall cao gấp 2 lần so với Precision**. Một giao dịch gian lận lọt lưới có thể gây tổn thất toàn bộ hạn mức thẻ (ví dụ $5,000\text{ USD}$), trong khi một cảnh báo nhầm chỉ gây ra chi phí vận hành kiểm tra thủ công nhỏ (OpEx ~ $5\text{ USD}$). Do đó, việc ưu tiên Recall tối đa giúp ngân hàng đạt lợi ích kinh tế ròng lớn nhất:
$$\text{Net Benefit} = (\text{Tổn thất tránh được}) - (\text{Chi phí ma sát cảnh báo nhầm}) - (\text{OpEx kiểm tra})$$

---

## 2. 📊 Bảng Điểm ML Scorecard Đối Chứng

Dưới đây là kết quả thực nghiệm OOT cuộn sóng cuộn tại cửa sổ 90 ngày (Framework 3) đối chiếu giữa hai phiên bản kiến trúc:

### 2.1. Phân Tích Hiệu Năng Theo Cohort Phễu Sàng Lọc

| Chỉ số đánh giá | Mô hình Đơn lẻ v1.0 (Leaky Baseline) | Mô hình Kép v2.0 (Dual-Model Leak-Free) | Nhận xét kỹ thuật |
| :--- | :---: | :---: | :--- |
| **PR-AUC (Warm)** | `0.9370` | **`0.9142`** | Mô hình v2.0 loại bỏ leakage nhưng vẫn giữ AUC cao nhờ các biến đa thẻ mới. |
| **F2-Score (Cold Cohort)** | **`0.0000`** | **`0.5000+`** | Lớp Cold Model eKYC tĩnh xử lý thành công lỗ hổng người dùng mới. |
| **F2-Score (Warm Cohort)** | `0.7600` (Overfitted) | **`0.8654`** | Hiệu năng thực tế vững chãi trên tập kiểm thử OOT tương lai. |
| **Độ trễ phê duyệt (p95)** | `2,171.69 ms` | **`< 0.20 ms`** | Tách luồng GenAI bất đồng bộ giải phóng tài nguyên. |

---

## 3. 🔬 Thực Nghiệm Cắt Bỏ Đặc Trưng Tĩnh Tầng 1 (Ablation Study)

Để kiểm chứng xem mô hình học máy ở Tầng 2 có bị phụ thuộc logic vào các cờ cảnh báo tĩnh của Tầng 1 hay không, chúng tôi tiến hành huấn luyện hai biến thể:
* **Version A**: Giữ nguyên các biến phái sinh trực tiếp từ luật Tầng 1.
* **Version B**: Cắt bỏ hoàn toàn các biến luật Tầng 1 khỏi ma trận $X$ để mô hình tự học từ dữ liệu thô.

### Kết quả đo lường tại Cell #22:
- **Version A**: $\text{F}_2\text{-Score} = 0.6127$, $\text{PR-AUC} = 0.5360$.
- **Version B**: $\text{F}_2\text{-Score} = 0.5854$, $\text{PR-AUC} = 0.5316$.

### Nhận định chuyên gia:
Việc cắt bỏ làm chỉ số $F_2$-Score giảm nhẹ **`2.73%`** và PR-AUC giảm **`0.44%`**. Tuy nhiên, đây là sự sụt giảm chấp nhận được vì nó chứng minh mô hình ở Tầng 2 có năng lực học độc lập rất tốt từ chuỗi thời gian thanh toán, không bị rơi vào bẫy **Tautology (Đồng nhất nhãn học)**. Chúng tôi quyết định triển khai Version B cho môi trường sản xuất để tăng tính tổng quát hóa.
