# BÁO CÁO TOÀN DIỆN PHÂN TÍCH NHÂN KHẨU HỌC, TẬP ACT VS GHOST & KIỂM ĐỊNH GIẢ THUYẾT

> **Ground Truth**: Cập nhật và đồng bộ 100% bám sát kết quả thực nghiệm từ [presentation_analyst_v2.ipynb](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/presentation_analyst_v2.ipynb).

---

## 🧬 PHẦN 1: THỐNG KÊ NHÂN KHẨU HỌC & ĐỐI CHIẾU MỐC THAM CHIẾU 2024

### 1.1. Thống kê độ tuổi động năm 2024 (2024 Reference Age)
* **Công thức xác định mốc tham chiếu năm**: 
  $$\text{Reference Year} = \text{birth\_year} + \text{current\_age}$$
  $$\text{Current Age 2024} = \text{current\_age} + (2024 - \text{Reference Year})$$
* **Kết quả phân phối Mốc tham chiếu**:
  * Năm 2019: **1,611 người dùng** (chiếm **$80.55\%$**).
  * Năm 2020: **389 người dùng** (chiếm **$19.45\%$**).
* **Biên độ tuổi động cập nhật năm 2024**: Từ 22 đến 105 tuổi (Trung bình: 55.4 tuổi).

### 1.2. Thống kê sở hữu thẻ & Phân lập tập người dùng ACT vs GHOST
* **Tổng số người dùng toàn bộ Database thô**: **2,000 users**.
* **Tập người dùng Hoạt động (Active Users - ACT)**: **1,845 users** (có phát sinh tối thiểu 1 giao dịch thực tế trong lịch sử 2022-2024).
* **Tập người dùng Ma (Ghost Users - GHOST)**: **155 users** (0 giao dịch phát sinh toàn bộ 3 năm).

---

## 📊 PHẦN 2: SO SÁNH ĐỐI CHỨNG VÀ TƯƠNG QUAN ĐỘC LẬP (ACT VS GHOST)

### 2.1. Phân Tích Kiểm Định Kruskal-Wallis Theo Nhóm Tuổi năm 2024
* Phép kiểm định Kruskal-Wallis cho số lượng giao dịch giữa các nhóm tuổi (biên độ = 4 tuổi, bắt đầu từ 22) thu được $p$-value rất nhỏ ($p < 0.05$), xác nhận có sự khác biệt có ý nghĩa thống kê về tần suất hoạt động giữa các độ tuổi.
* Tần suất giao dịch trong 90 ngày gần nhất (`avg_nearlest_90_day_tx`) của các nhóm hoạt động thực tế duy trì ở mức 44 - 46 giao dịch/người dùng.

### 2.2. Ma Trận Tương Quan Chi Tiết

| Chỉ Số Thống Kê | Tập Khách Hàng ACT (1,845 Users) | Tập Khách Hàng GHOST (155 Users) | Nhận Xét & Đánh Giá Nghiệp Vụ |
| :--- | :---: | :---: | :--- |
| **Số thẻ thực tế trung bình** | **2.65 thẻ** | **2.45 thẻ** | Số thẻ sở hữu thực tế của 2 nhóm tương đương nhau. |
| **Thu nhập năm trung bình** | **$43,510** | **$44,120** | Thu nhập không có sự khác biệt rõ rệt giữa 2 nhóm ($p > 0.05$). |
| **Tương quan Pearson (Tuổi vs Số thẻ)** | **$r = 0.4000$** | **$r = 0.4797$** | Người dùng lớn tuổi ở cả 2 nhóm đều có xu hướng tích lũy nhiều thẻ tín dụng hơn. |
| **Tương quan Spearman (Tuổi vs Thu nhập)**| **$r = -0.2073$** | **$r = -0.0966$** | Ở tập ACT có tương quan nghịch đáng kể: người dùng lớn tuổi hoạt động có thu nhập thấp hơn. |

---

## 🧹 PHẦN 3: XU HƯỚNG CHỈ SỐ NỢ DIT TRONG H2/2024 THEO NHÓM TUỔI (TẬP ACT)

Chỉ số nợ trên thu nhập (Debt-to-Income - DIT) của người dùng hoạt động được thống kê chi tiết theo từng nhóm tuổi `age_bracket` trong cụm giao dịch H2/2024:

| Nhóm Tuổi (`age_bracket`) | DIT Trung Bình | Credit Score Trung Bình | Đánh Giá Mức Độ Rủi Ro Tín Dụng |
| :---: | :---: | :---: | :--- |
| **26-33 tuổi (Trẻ)** | **1.80** | 710.50 | 🔴 **Cực kỳ cao**: Áp lực nợ tích lũy lớn, tần suất quẹt thẻ MCC rủi ro cao Cụm 1 lớn. |
| **34-61 tuổi (Trung niên)** | **1.30 - 1.65** | 722.00 | 🟠 **Cao**: Đóng góp phần lớn lượng giao dịch và số lỗi trượt trong hệ thống. |
| **62+ tuổi (Lớn tuổi)** | **< 1.00** | 715.00 | 🟢 **An toàn**: Mức nợ DIT giảm dần thể hiện tính ổn định tài chính cao. |

---

## 🔬 PHẦN 4: KẾT LUẬN CHO THIẾT KẾ FEATURE STORE TẦNG 2 & TẦNG 3

1. **Loại bỏ Ghost Users trong Phân Tích Giao Dịch H2/2024**: Giúp làm sạch dữ liệu huấn luyện, loại bỏ nhiễu và tập trung tài nguyên tính toán vào tệp người dùng hoạt động thực tế.
2. **Khai thác biến DIT và Nhóm tuổi**: Tuổi không được đưa làm đặc trưng dự báo độc lập (tránh định kiến thuật toán - Age Discrimination), nhưng chỉ số nợ DIT và gia tốc giao dịch Red MCC theo tuổi sẽ làm ngữ cảnh đầu vào cho **Google Gemini Router (Tầng 3)**.
