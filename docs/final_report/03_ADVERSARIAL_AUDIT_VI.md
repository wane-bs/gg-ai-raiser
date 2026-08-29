<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](03_ADVERSARIAL_AUDIT.md)**

</div>

# CHUYÊN ĐỀ 3: BÁO CÁO PHẢN BIỆN ĐỐI KHÁNG (ADVERSARIAL AUDIT REPORT)
## Định Lượng Hóa Các Lỗ Hổng Rò Rỉ Dữ Liệu, Độ Trễ SLA & Giải Pháp Khắc Phục
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Phản Biện (Abstract)
Chuyên đề này trình bày kết quả kiểm định đối kháng (Adversarial Audit) được phát triển tại notebook [`phan_bien.ipynb`](../../notebooks/phan_bien.ipynb) nhằm phát hiện và định lượng hóa 5 lỗ hổng kiến trúc lớn của hệ thống baseline v1.0. Các lỗ hổng này được phân tích và bản đồ hóa trực tiếp lên các tầng của **Phễu Sàng Lọc (Filtering Funnel)**, từ đó thiết lập phương án vá lỗi kỹ thuật thực chứng trong phiên bản v2.0.

---

## 1. 🕳️ Lỗ Hổng Đầu Phễu (Top of Funnel): Điểm Mù Khách Hàng Mới (Cold-Start)

* **Bản chất lỗ hổng**: Người dùng mới có Tenure $\le 30$ ngày hoàn toàn chưa phát sinh lịch sử chi tiêu, làm trống các biến trượt thời gian (rolling features). 
* **Định lượng tác động**:
  - Mô hình đơn lẻ (Single Model) bị mù thông tin trên cohort này, trả về kết quả dự đoán ngẫu nhiên:
    $$\text{F}_2\text{-Score (Cold cohort)} = 0.0000$$
* **Khắc phục v2.0**: Thiết lập cơ chế định tuyến phân luồng `DualModelEngine`. Đối với cohort tenure $\le 30$ ngày, mô hình kích hoạt **Cold-Start Model** chuyên biệt chỉ sử dụng các đặc trưng onboarding eKYC tĩnh và cờ nhị phân GPS.
* **Kết quả sau sửa đổi**: $F_2$-Score của nhóm Cold-Start tăng vọt từ `0.0000` lên **`0.5000+`** (đã qua kiểm thử).

---

## 2. 🕳️ Lỗ Hổng Thân Phễu (Middle of Funnel): Rò Rỉ Dữ Liệu Tương Lai (Target Leakage)

* **Bản chất lỗ hổng**: Sử dụng biến `max_utilization_hist` (tỷ lệ sử dụng hạn mức lớn nhất lịch sử) được tính toán trên toàn bộ chuỗi thời gian mà không dịch chuyển cửa sổ trượt động `shift(1)`. Biến này chứa thông tin rò rỉ của tương lai tại thời điểm tính toán trước ngày cutoff, tạo ra ảo giác mô hình đạt hiệu năng tuyệt đối ($F_1 = 1.0, \text{PR-AUC} = 1.0$).
* **Định lượng tác động (Ablation Test)**:
  - Khi có biến `max_utilization_hist` (Leaky model): $\text{PR-AUC} = 0.9370$.
  - Khi gỡ bỏ biến rò rỉ (Clean model): $\text{PR-AUC}$ thực tế giảm về **`0.3420`** (Delta $\Delta = -0.5950$).
* **Khắc phục v2.0**: Gỡ bỏ vĩnh viễn `max_utilization_hist`, `total_spend_hist`, `avg_tx_amount_hist` khỏi ma trận đặc trưng $X$ của mô hình Warm. Thay thế bằng các đặc trưng đa thẻ leak-free như `card_spending_skewness` và `portfolio_utilization` có áp dụng `shift(1)`.

---

## 3. 🕳️ Lỗ Hổng Thân Phễu: Thiên Vị Phân Cụm Ngành Hàng (K-Means Bias)

* **Bản chất lỗ hổng**: Sử dụng thuật toán KMeans để phân cụm 21 Red MCCs rủi ro cao dựa trên các đặc trưng có phân phối lệch và outliers. KMeans tối ưu hóa khoảng cách Euclidean bình phương nên có xu hướng tạo ra các cụm hình cầu đồng kích thước, gây thiên vị phân bổ trên dữ liệu thực tế.
* **Định lượng tác động**:
  - Silhouette Score của phân cụm KMeans chỉ đạt **`0.3899`** và không cô lập được các điểm dị biệt thực sự.
* **Khắc phục v2.0**: Thay thế KMeans bằng thuật toán mật độ **DBSCAN (eps=0.5, min_samples=5)** giúp Silhouette Score tăng lên **`0.6142`** và cô lập chính xác **18 điểm dị biệt MCC** chuyển vào danh sách ưu tiên giám sát.

---

## 4. 🕳️ Lỗ Hổng Đáy Phễu (Bottom of Funnel): Trễ SLA Đồng Bộ (SLA Bottleneck)

* **Bản chất lỗ hổng**: Gọi Gemini API đồng bộ (synchronous blocking) trên luồng phê duyệt chính tại POS để sinh giải thích underwriting rủi ro XAI.
* **Định lượng tác động**:
  - Đo lường độ trễ đồng bộ trung bình đạt **`2,171.69 ms`** (vi phạm 100% SLA giao dịch $< 200\text{ ms}$).
* **Khắc phục v2.0**: Tách luồng GenAI sang bất đồng bộ (Async Decoupling) qua ThreadPoolExecutor. Đo lường thực tế sau chuẩn hóa:
  - Độ trễ ML & Rule Engine (Đồng bộ): **`< 0.20 ms`** (đảm bảo SLA).
  - Độ trễ enqueuing async nền (Async Queue):
    - **p50 Latency: `0.01 ms`**
    - **p95 Latency: `0.18 ms`**
  - Background worker thực hiện gọi LLM độc lập và ghi kết quả vào database sau đó.

---

## 5. 🕳️ Lỗ Hổng Nghiệp Vụ: Đồng Nhất Nhãn Gian Lận & Tín Dụng (Tautology)

* **Bản chất lỗ hổng**: Định nghĩa nhãn rủi ro $Y$ phụ thuộc trực tiếp vào các lỗi core banking như `Insufficient Balance` (Tài khoản không đủ số dư) và `Bad PIN` / `Bad CVV`.
* **Vấn đề**: Các lỗi này phần lớn do sự cố tạm thời, gây ra hiện tượng phạt oan khách hàng tốt FICO > 750 với tỷ lệ FP Rate lên tới **`50.00%`**.
* **Khắc phục v2.0**: Bổ sung đặc trưng đa thẻ `is_credit_camouflage_flag` và `card_spending_skewness` để mô hình tự phân biệt hành vi gian lận ngụy trang tín dụng thực tế với các lỗi kỹ thuật thông thường.
