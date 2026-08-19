# BÁO CÁO TỔNG HỢP PHÂN TÍCH NHÂN KHẨU HỌC & ĐA TẦNG RỦI RO SMARTSHIELD

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)

---

## 🧬 PHẦN 1: THỐNG KÊ NHÂN KHẨU HỌC & ĐỐI CHIẾU MỐC THAM CHIẾU

### 1.1. Thống kê độ tuổi người dùng
* **Biên độ tuổi hiện tại:** 18 - 101 tuổi.
* **Độ tuổi trung bình:** 45.39 tuổi.

### 1.2. Thống kê sở hữu thẻ
* **Trung vị số thẻ khai báo (users_data):** 3 thẻ/user.
* **Trung vị số thẻ thực tế (cards_data):** 3 thẻ/user.

### 1.3. Xác định mốc thời gian tham chiếu của dataset
Công thức đối chiếu: $\text{Reference Year} = \text{birth\_year} + \text{current\_age}$

| Reference Year | Số lượng bản ghi (Users) | Tỷ lệ (%) |
| :--- | :---: | :---: |
| 2019 | 1611 | 80.55% |
| 2020 | 389 | 19.45% |

**Kết luận:** Phân phối chỉ ra dữ liệu tham chiếu chính xác tại 2 mốc thời gian cuối **2019 (chiếm 80.55%)** và đầu **2020 (chiếm 19.45%)**.

### 1.4. Phân tích tương quan
* **Hệ số tương quan (Tuổi vs Số thẻ thực tế):** 0.4842 (Mối liên hệ dương trung bình, người lớn tuổi sở hữu nhiều thẻ hơn).
* **Hệ số tương quan (Tuổi vs Thu nhập năm):** -0.1143 (Không có tương quan tuyến tính rõ rệt, thu nhập phân bố đều đặn).

---

## 🧹 PHẦN 2: PIPELINE LỌC DỮ LIỆU RÁC (JUNK CLEANING)

Các nhóm người dùng rác được loại bỏ khỏi dataset:
* Nhóm 1: Tuổi > 80 (5.00%).
* Nhóm 2: Sở hữu $\geq 7$ thẻ tín dụng (3.00%).
* Nhóm 3: Dưới 40 tuổi có thu nhập > $120,000 (0.40%).
* Nhóm 4: Từ 40 đến 80 tuổi có thu nhập > $150,000 (0.45%).
* **Tổng hợp (Full Outer Join / Union):** loại bỏ **155 users (7.75%)**.

**Thống kê thay đổi giao dịch:**
* **Giao dịch ban đầu:** 157,224
* **Giao dịch sạch sau khi lọc:** 142,782

---

## 🛡️ PHẦN 3: KẾT QUẢ TÍNH TOÁN TẦNG 2 (CONTINUOUS BEHAVIORAL RISK ENGINE)

### 3.1. Kinematic Geofraud
* **Số vụ phát hiện Geofraud ($v > 800\text{ km/h}$):** **1** giao dịch.
* **Tỷ lệ trên tổng giao dịch sạch:** **0.0007%**
* **Nhận xét:** Đây là các giao dịch ngoại tuyến phát sinh tại các vị trí có khoảng cách địa lý quá xa trong khoảng thời gian quá ngắn, thể hiện nguy cơ dùng thẻ giả mạo hoặc thông tin thẻ bị nhân bản.

### 3.2. Brute-force & ATO Alert
* **Số thẻ tín dụng bị cảnh báo chiếm quyền kiểm soát (ATO):** **0** thẻ.
* **Tiêu chí:** Tích lũy $\geq 3$ lỗi nhập sai (`Bad PIN`, `Bad CVV`, `Bad Expiration`) trong vòng 1 giờ trượt.

### 3.3. Bust-Out Detector
* **Số vụ cảnh báo bùng nợ/rút ruột thẻ:** **80** giao dịch.
* **Tỷ lệ trên tổng giao dịch sạch:** **0.0560%**
* **Tiêu chí:** Tỷ lệ sử dụng hạn mức $\text{Credit Utilization} > 90\%$ tại các mã ngành hàng rủi ro:
  * 🔴 Rất Cao: 4829 (Money Transfer), 7995 (Betting), 5094 (Precious Stones/Metals).
  * 🟠 Cao: 5813 (Drinking Places), 5921 (Package Stores), 5816 (Digital Goods - Games).
  * 🟡 Trung bình: 7393 (Detective/Security), 8111 (Legal Services).

---

## 📊 PHẦN 4: HÌNH ẢNH TRỰC QUAN HÓA CÁC CHỈ SỐ

### 4.1. Thống kê tổng quan và tương quan
![Demographic Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/demographic_charts.png)
![Correlation Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/correlation_charts.png)

### 4.2. Biểu đồ chỉ số rủi ro Tầng 2 (SmartShield Behavioral)
![Layer 2 Risk Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/assets/images/layer2_risk_charts.png)

