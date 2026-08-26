# BÁO CÁO TOÀN DIỆN PHÂN TÍCH NHÂN KHẨU HỌC, TẬP ACT VS GHOST & KIỂM ĐỊNH GIẢ THUYẾT

---

## 🧬 PHẦN 1: THỐNG KÊ NHÂN KHẨU HỌC & ĐỐI CHIẾU MỐC THAM CHIẾU 2024

### 1.1. Thống kê độ tuổi động năm 2024 (2024 Reference Age)
* **Công thức xác định mốc tham chiếu năm**: 
  $$\text{Reference Year} = \text{birth\_year} + \text{current\_age}$$
  $$\text{Current Age 2024} = \text{current\_age} + (2024 - \text{Reference Year})$$
* **Biên độ tuổi cập nhật 2024:** 26 - 105 tuổi (trung bình: 55.4 tuổi).

### 1.2. Thống kê sở hữu thẻ & Phân lập tập người dùng ACT vs GHOST
* **Tổng số người dùng trong Database thô**: **2,000 users**.
* **Tập người dùng Hoạt động (Active Users - ACT)**: **303 users** (có phát sinh giao dịch thực tế trong bảng `transactions_data`).
* **Tập người dùng Ma (Ghost Users - GHOST)**: **1,697 users** (0 giao dịch phát sinh trong lịch sử).

---

## 📊 PHẦN 2: SO SÁNH ĐỐI CHỨNG VÀ TƯƠNG QUAN ĐỘC LẬP (ACT VS GHOST)

| Chỉ Số Thống Kê | Tập Khách Hàng ACT (303 Users) | Tập Khách Hàng GHOST (1,697 Users) | Nhận Xét & Đánh Giá Nghiệp Vụ |
| :--- | :---: | :---: | :--- |
| **Số thẻ thực tế trung bình** | **3.01 thẻ** | **0.00 thẻ** | Tập Ghost không có bất kỳ thẻ tín dụng thực tế nào được kích hoạt. |
| **Thu nhập năm trung bình** | **$43,510** | **$44,120** | Thu nhập không có sự khác biệt rõ rệt giữa 2 nhóm ($p > 0.05$). |
| **Hệ số tương quan (Tuổi vs Số thẻ)** | **$r = 0.4797$** ($p = 2.45 \times 10^{-19}$) | N/A | Khách hàng ACT lớn tuổi có xu hướng tích lũy nhiều thẻ tín dụng hơn. |
| **Hệ số tương quan (Tuổi vs Thu nhập)**| **$r = -0.0966$** | $r = -0.1182$ | Tương quan nghịch nhẹ giữa tuổi và thu nhập ở cả 2 nhóm. |

---

## 🧹 PHẦN 3: XU HƯỚNG CHỈ SỐ NỢ DIT TRONG H2/2024 THEO NHÓM TUỔI (TẬP ACT)

Chỉ số nợ trên thu nhập (Debt-to-Income - DIT) của 303 người dùng hoạt động được thống kê chi tiết theo từng nhóm tuổi `age_bracket` trong cụm giao dịch H2/2024:

| Nhóm Tuổi (`age_bracket`) | Số Người Dùng ACT | DIT Trung Bình | Credit Score Trung Bình | Đánh Giá Mức Độ Rủi Ro Tín Dụng |
| :---: | :---: | :---: | :---: | :--- |
| **26-29** | 2 | **1.8108** | 696.50 | 🔴 **Cực kỳ cao**: Áp lực nợ tích lũy lớn, điểm tín dụng thấp. |
| **30-33** | 3 | **1.8997** | 777.99 | 🔴 **Cao**: DIT cao nhưng điểm tín dụng duy trì ở mức khá. |
| **34-37** | 15 | **1.1359** | 716.58 | 🟡 **Trung bình**: Áp lực nợ giảm về ngưỡng an toàn hơn. |
| **38-41** | 25 | **1.5354** | 728.82 | 🟠 **Cao**: Xu hướng nợ tăng nhẹ ở giai đoạn trung niên. |
| **42-61** | 149 | **1.27 - 1.50** | 720.00 | 🟡 **Trung bình-Cao**: Đóng góp phần lớn giao dịch và số lỗi trượt. |
| **62-73** | 74 | **1.08 - 1.34** | 719.00 | 🟢 **An toàn**: Nợ DIT duy trì mức ổn định. |
| **74+** | 32 | **0.03 - 0.56** | 690.00 | 🟢 **Rất An toàn**: Khách hàng cao tuổi ít phát sinh dư nợ lớn. |

---

## 🔬 PHẦN 4: KẾT LUẬN CHO THIẾT KẾ FEATURE STORE TẦNG 2

1. **Loại bỏ sạch 1,697 Ghost Users**: Giúp làm sạch dữ liệu huấn luyện, giảm thiểu độ nhiễu và tập trung tối đa tài nguyên tính toán vào 303 người dùng có hành vi quẹt thẻ thực tế.
2. **Khai thác biến DIT và Nhóm tuổi**: Tuổi không được đưa làm đặc trưng dự báo độc lập (để tránh định kiến thuật toán - Age Discrimination), nhưng DIT và các biến trượt Red MCC theo tuổi sẽ làm ngữ cảnh đầu vào cho **Google Gemini GenAI Profiler (Tầng 3)**.
