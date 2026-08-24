# BÁO CÁO TOÀN DIỆN PHÂN TÍCH NHÂN KHẨU HỌC & TẦNG 2 SMARTSHIELD SYSTEM

---

## 🧬 PHẦN 1: THỐNG KÊ NHÂN KHẨU HỌC & ĐỐI CHIẾU MỐC THAM CHIẾU

### 1.1. Thống kê độ tuổi người dùng
* **Biên độ tuổi hiện tại:** 18 - 101 tuổi.
* **Độ tuổi trung bình:** 45.39 tuổi.

### 1.2. Thống kê sở hữu thẻ
* **Trung vị số thẻ khai báo (users_data):** 3 thẻ/user.
* **Trung vị số thẻ thực tế (cards_data):** 3 thẻ/user.

### 1.3. Xác định mốc thời gian tham chiếu của dataset
Công thức tính năm tham chiếu của mỗi người dùng: 
$$\text{Reference Year} = \text{birth\_year} + \text{current\_age}"$$
Thống kê giá trị năm tham chiếu trên toàn bộ người dùng:
| Reference Year | Số lượng bản ghi (Users) | Tỷ lệ (%) |
| :--- | :---: | :---: |
| 2019 | 1611 | 80.55% |
| 2020 | 389 | 19.45% |

**Kết luận:** Mốc thời gian tham chiếu của dataset phân bố ở 2 năm 2019 và 2020.

### 1.4. Phân tích tương quan
* **Hệ số tương quan (Tuổi vs Số thẻ thực tế):** 0.4842
* **Hệ số tương quan (Tuổi vs Thu nhập năm):** -0.1143

---

## 🧹 PHẦN 2: PIPELINE LỌC DỮ LIỆU RÁC (JUNK CLEANING)

Các nhóm người dùng rác được loại bỏ khỏi dataset:
* **Nhóm 1 (Tuổi > 80):** 5.00%
* **Nhóm 2 (Sở hữu >= 7 thẻ):** 3.00%
* **Nhóm 3 (Dưới 40 tuổi & Thu nhập > $120k):** 0.40%
* **Nhóm 4 (40-80 tuổi & Thu nhập > $150k):** 0.45%
* **Hợp của 4 nhóm trên (Union):** Loại bỏ **155 users (7.75%)**.

**Thống kê thay đổi giao dịch:**
* Giao dịch ban đầu: 157,224
* Giao dịch sạch sau khi lọc: 142,782 (Giảm 14,442)

**Thống kê lỗi giao dịch sạch:**
| Loại Lỗi (`errors`) | Số Lần Xuất Hiện (Sạch) | Tỷ lệ (%) / Tổng Lỗi |
| :--- | :---: | :---: |
| `Insufficient Balance` | 1,605 | 64.20% |
| `Bad PIN` | 349 | 13.96% |
| `Technical Glitch` | 300 | 12.00% |
| `Bad Card Number` | 85 | 3.40% |
| `Bad Expiration` | 66 | 2.64% |
| `Bad CVV` | 61 | 2.44% |
| `Bad Zipcode` | 16 | 0.64% |
| `Bad PIN,Insufficient Balance` | 6 | 0.24% |
| `Bad CVV,Insufficient Balance` | 3 | 0.12% |
| `Insufficient Balance,Technical Glitch` | 3 | 0.12% |
| `Bad Card Number,Bad CVV` | 2 | 0.08% |
| `Bad Card Number,Technical Glitch` | 1 | 0.04% |
| `Bad Expiration,Bad CVV` | 1 | 0.04% |
| `Bad Card Number,Insufficient Balance` | 1 | 0.04% |
| `Bad PIN,Technical Glitch` | 1 | 0.04% |

* **Tổng số lỗi giao dịch:** 2,500 lỗi.

**Thống kê phân nhóm MCC Codes:**
- 🔴 **Rất Cao (Red):** 7,087 (4.96%)
- 🟠 **Cao (Orange):** 3,555 (2.49%)
- 🟡 **Trung Bình (Yellow):** 226 (0.16%)

---

## 🛡️ PHẦN 3: KẾT QUẢ TÍNH TOÁN TẦNG 2 & PHÂN TÍCH CHI TIẾT

### 3.1. Phân tích tương quan Vận tốc & Geofraud
* **Số vụ phát hiện Geofraud ($v > 800	ext{ km/h}$):** **1** giao dịch (~0.0007%).
* **Phân bổ số giao dịch theo dải vận tốc:**
  * **Dải 0 (Stationary):** 126,008.0 giao dịch (99.9841%)
  * **Dải 0-50 (Urban):** 12.0 giao dịch (0.0095%)
  * **Dải 50-100 (Highway):** 2.0 giao dịch (0.0016%)
  * **Dải 100-500 (Express/Short-flight):** 5.0 giao dịch (0.0040%)
  * **Dải 500-800 (Commercial Flight):** 0.0 giao dịch (0.0000%)
  * **Dải >800 (Geofraud Alert):** 1.0 giao dịch (0.0008%)

### 3.2. Phân tích tương quan Lỗi giao dịch & ATO Alerts
* **Số thẻ bị cảnh báo chiếm quyền (ATO):** **0** thẻ.
* **Tương quan giao dịch có lỗi liên tiếp:**
  * **Chuỗi lỗi liên tiếp độ dài 1:** 2,363 lần xuất hiện.
  * **Chuỗi lỗi liên tiếp độ dài 2:** 67 lần xuất hiện.
  * **Chuỗi lỗi liên tiếp độ dài 3:** 1 lần xuất hiện.

### 3.3. Tương quan sử dụng hạn mức trên MCC rủi ro
| Mã MCC | Tên Ngành Hàng | Số lượng giao dịch | Credit Utilization Trung Bình |
| :--- | :--- | :---: | :---: |
| `4829` | Money Transfer | 6,572 | 202.08% |
| `5094` | Precious Stones/Metals | 69 | 445.86% |
| `5813` | Drinking Places | 2,478 | 453.71% |
| `5816` | Digital Goods - Games | 17 | 68.98% |
| `5921` | Package Stores | 1,060 | 364.45% |
| `7393` | Detective/Security | 158 | 168.99% |
| `7995` | Betting/Gambling | 446 | 51.93% |
| `8111` | Legal Services | 68 | 63.52% |

### 3.4. Phân tích tương quan Debt-to-Income (DIT)
* **Tương quan DIT vs Tuổi:** r = -0.2355
* **Tương quan DIT và Thu nhập theo Tuổi:** r = 0.0159
