# BÁO CÁO TỔNG HỢP TỔNG THỂ RỦI RO, KHÁM PHÁ RED MCC VÀ PHÂN CỤM K-MEANS

> **Ground Truth**: Cập nhật và đồng bộ 100% bám sát kết quả thực nghiệm từ [presentation_analyst_v2.ipynb](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/presentation_analyst_v2.ipynb).

---

## 🎯 1. PHÂN TÍCH ĐỊNH LƯỢNG MÃ MCC RỦI RO CAO (RED MCC THỰC CHỨNG)

Để tránh định tính cảm quan, hệ thống phân tích định lượng trên toàn bộ các mã ngành MCC trong cụm giao dịch H2/2024 (sau khi lọc bỏ tập Ghost Users).

### 1.1. Tiêu chí Định lượng Nhận diện Red MCC:
Một mã MCC được tự động xác định là **Red MCC** nếu thỏa mãn tối thiểu một trong hai điều kiện:
1. **Tỷ lệ lỗi giao dịch (Error Rate) $> 3.0\%$**.
2. **Điểm tín dụng trung bình của khách hàng giao dịch $< 710$**.

### 1.2. Danh sách 21 Mã Red MCCs Thực Chứng được Phát Hiện:
* **Nhóm Thuê xe / Du lịch**: `3359` (Payless), `3389` (Avis), `3395` (Thrifty - Tỷ lệ lỗi **18.18%**), `3640` (National), `3722` (Rent-A-Wreck), `3771` (Show Car - Tỷ lệ lỗi **8.33%**), `4722` (Đại lý du lịch).
* **Nhóm Chuyển tiền & Dịch vụ công cộng**: `4829` (Money Transfer - 836 giao dịch, lỗi 3.23%), `4784` (Phí cầu đường - 992 giao dịch), `4121` (Taxi/Limousine).
* **Nhóm Y tế & Thời trang**: `8041` (Trị liệu xương khớp - Lỗi **8.33%**), `8043` (Nhãn khoa), `8099` (Y tế khác), `5621` (Thời trang nữ - Lỗi **4.76%**).
* **Nhóm Giải trí & Bách hóa**: `7922` (Vé sự kiện - Lỗi **6.00%**), `7996` (Công viên giải trí - Lỗi **4.55%**), `4899` (Truyền hình trả tiền), `5311` (Bách hóa tổng hợp).

---

## 🔬 2. KIỂM ĐỊNH GIẢ THUYẾT THỐNG KÊ THỰC CHỨNG (FACT-BASED HYPOTHESIS TESTING)

### Phép thử 1: Kiểm định Mann-Whitney U So Sánh Điểm Tín Dụng
* **Giả thuyết**: Nhóm Red MCC thu hút khách hàng có điểm tín dụng thấp hơn so với nhóm MCC bình thường.
* **Kết quả**: $U\text{-stat}$, $p\text{-value} = 1.6167 \times 10^{-9} < 0.05$.
* **Kết luận**: Bác bỏ giả thuyết H0, xác nhận Red MCC thực sự là nơi tập trung chủ thẻ có rủi ro tín dụng cao hơn.

### Phép thử 2: Kiểm định Chi-Square So Sánh Tỷ Lệ Lỗi Giao Dịch
* **Giả thuyết**: Các giao dịch phát sinh tại Red MCC có khả năng bị lỗi bảo mật (Bad PIN/CVV/Insufficient Balance) cao hơn hẳn.
* **Kết quả**: $\chi^2 = 21.2996$, $p\text{-value} = 3.9282 \times 10^{-6} < 0.05$.
* **Kết luận**: Mối quan hệ giữa Red MCC và lỗi giao dịch có ý nghĩa thống kê cực kỳ mạnh mẽ.

---

## 🧩 3. PHÂN CỤM K-MEANS 21 MÃ RED MCCs ($k=3$)

Áp dụng thuật toán K-Means Clustering trên 21 mã Red MCCs dựa trên hai đặc trưng: `mean_age` (Độ tuổi trung bình) và `mean_dit` (Tỷ lệ DIT trung bình):

```mermaid
graph TD
    RedMCC[21 Mã Red MCCs Thực Chứng] --> K3[K-Means Clustering k=3]
    K3 --> C0["Cụm 0: Tiêu dùng nợ cao (Y tế optical 8043, Thời trang 5621)<br/>Mean Age: ~62 tuổi, Mean DIT: ~1.47"]
    K3 --> C1["Cụm 1: Rủi ro thanh khoản & ATO (Chuyển tiền 4829, Thuê xe 3395/3359)<br/>Mean Age: ~55.7 tuổi, Mean DIT: ~1.30 (ATO & Evasion Alert)"]
    K3 --> C2["Cụm 2: Phúc lợi nợ thấp (Y tế 8041/8099, Du lịch 4722)<br/>Mean Age: ~63.4 tuổi, Mean DIT: ~0.97 (An toàn)"]
```

---

## 📈 4. BỘ ĐẶC TRƯNG GIA TỐC RỦI RO DÙNG CHO TẦNG 2 & TẦNG 3

Dựa trên các phân tích chuỗi thời gian H2/2024, bộ 3 đặc trưng gia tốc động được tích hợp vào `BacktestEngine`:
1. **`rolling_velocity_7_30`**: Tỷ lệ gia tốc tần suất giao dịch 7d so với 30d $\rightarrow$ Bắt trúng dấu hiệu bùng nợ/Bust-Out.
2. **`error_velocity_7_30`**: Tỷ lệ gia tốc lỗi bảo mật 7d so with 30d $\rightarrow$ Bắt trúng nguy cơ chiếm đoạt thẻ ATO.
3. **`mcc_c1_velocity_7_90`**: Tỷ lệ gia tốc quẹt thẻ Red MCC Cụm 1 7d so với 90d $\rightarrow$ Bắt trúng hành vi tẩu tán tài sản / trốn nợ.
