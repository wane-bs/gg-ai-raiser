<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](05_ARCHITECTURE_ADR.md)**

</div>

# CHUYÊN ĐỀ 5: NHẬT KÝ QUYẾT ĐỊNH KIẾN TRÚC (ARCHITECTURE DECISION RECORDS)
## Đặc Tả Các Lựa Chọn Kỹ Thuật Trọng Yếu Phân Hóa Theo Phễu Sàng Lọc
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Nhật Ký Kiến Trúc (Abstract)
Chuyên đề này ghi nhận các Quyết định Kiến trúc Thiết kế (Architecture Decision Records - ADRs 1-5) của hệ thống SmartShield v2.0. Mỗi quyết định được trình bày theo định dạng chuẩn công nghiệp (Bối cảnh → Giải pháp lựa chọn → Hệ quả) và được phân nhóm trực tiếp theo các tầng của **Phễu Sàng Lọc (Filtering Funnel)** nhằm phục vụ công tác kiểm duyệt giải pháp và mở rộng phát triển sau này.

---

## 1. 📂 Bản Đồ ADRs Theo Phễu Sàng Lọc

```
                     [Raw User & Transaction Stream]
                                    │
                                    ▼ (Top of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-001: Kế thừa class DualModelEngine       │
             │ ADR-004: Xử lý sentinel value GPS (-1.0)     │
             └──────────────────────────────────────────────┘
                                    │
                                    ▼ (Middle of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-002: Chọn DBSCAN thay thế KMeans         │
             │ ADR-005: Loại bỏ Target Leakage ML           │
             └──────────────────────────────────────────────┘
                                    │
                                    ▼ (Bottom of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-003: ThreadPoolExecutor Async GenAI      │
             └──────────────────────────────────────────────┘
```

---

## 2. 🛡️ Các Quyết Định Tại Đầu Phễu (Top of Funnel)

### 2.1. ADR-001: Hiện Thực Hóa Lớp `DualModelEngine` Bằng Kế Thừa Class
* **Bối cảnh**: Để giải quyết lỗ hổng Cold-Start trên người dùng mới có Tenure $\le 30$ ngày, hệ thống cần tích hợp song song mô hình tĩnh (Cold Model) và mô hình động (Warm Model).
* **Quyết định**: Tạo class `DualModelEngine` kế thừa trực tiếp từ `BacktestEngine` trong module [`src/models/dual_model_engine.py`](../../src/models/dual_model_engine.py).
* **Hệ quả**:
  - Đảm bảo tính đóng gói sạch sẽ (Clean Architecture), tách biệt hoàn toàn đặc trưng tĩnh và động.
  - Giữ nguyên cấu trúc pipeline backtest cũ để làm baseline đối chứng mà không làm loãng mã nguồn.

### 2.2. ADR-004: Xử Lý Sentinel Value Cho Giao Dịch Không Có GPS
* **Bối cảnh**: Các giao dịch thương mại điện tử (Online) hoặc POS mất định vị GPS không chứa tọa độ địa lý, gây lỗi khi tính khoảng cách Haversine.
* **Quyết định**: Gán giá trị sentinel **`-1.0`** cho đặc trưng `avs_distance_km` và tạo thêm cờ nhị phân `is_online_or_missing_geo = 1`.
* **Hệ quả**: Triệt tiêu hoàn toàn lỗi runtime và giúp thuật toán học máy phân biệt chính xác hành vi trực tuyến và trực tiếp.

---

## 3. 🛡️ Các Quyết Định Tại Thân Phễu (Middle of Funnel)

### 3.1. ADR-002: Thay Thế KMeans Bằng Thuật Toán Mật Độ DBSCAN Cho Phân Cụm MCC
* **Bối cảnh**: KMeans tối ưu hóa khoảng cách Euclidean bình phương nên có xu hướng ép các cụm về dạng hình cầu có kích thước đồng đều, gây sai lệch lớn trên tập dữ liệu phân phối lệch và có nhiều outliers như mã MCC chi tiêu.
* **Quyết định**: Chuyển sang sử dụng thuật toán **DBSCAN (eps=0.5, min_samples=5)**.
* **Hệ quả**:
  - Silhouette Score tăng vọt từ **`0.3899`** lên **`0.6142`**.
  - Tách biệt rõ nét 18 điểm dị biệt rủi ro cao làm danh sách ưu tiên giám sát đặc biệt.

### 3.2. ADR-005: Loại Bỏ max_utilization_hist Khỏi Feature Matrix
* **Bối cảnh**: Biến `max_utilization_hist` tính gộp dư nợ lớn nhất mà không áp dụng `shift(1)`, gây ra lỗi Target Leakage tương đương 0.9+ với nhãn rủi ro.
* **Quyết định**: Loại bỏ hoàn toàn đặc trưng này khỏi tập biến độc lập $X$.
* **Hệ quả**: Tái thiết lập baseline thực chứng sạch với PR-AUC đạt **`0.3420`**, loại bỏ hoàn toàn hiện tượng quá khớp ảo tưởng.

---

## 4. 🛡️ Các Quyết Định Tại Đáy Phễu (Bottom of Funnel)

### 4.1. ADR-003: Sử Dụng ThreadPoolExecutor Cho Async GenAI Decoupling
* **Bối cảnh**: Cuộc gọi đồng bộ sang Gemini API kéo dài hơn 2 giây, vi phạm SLA giao dịch (< 200ms) của Core Banking.
* **Quyết định**: Sử dụng `ThreadPoolExecutor(max_workers=2)` trong lớp `GenAIRouter` để thực thi cuộc gọi GenAI dưới luồng nền.
* **Hệ quả**:
  - Đưa thời gian xử lý chặn giao dịch ML & Rules về mức **`< 0.20 ms`**, đáp ứng xuất sắc SLA.
  - Tránh blocking luồng chính và ngăn ngừa thảm họa nghẽn giao dịch hệ thống.
