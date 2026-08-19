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
$$\text{Reference Year} = \text{birth\_year} + \text{current\_age}$$

Thống kê giá trị năm tham chiếu trên toàn bộ người dùng:
| Reference Year | Số lượng bản ghi (Users) | Tỷ lệ (%) |
| :--- | :---: | :---: |
| 2019 | 1611 | 80.55% |
| 2020 | 389 | 19.45% |

**Kết luận:** Phân phối của $(\text{birth\_year} + \text{current\_age})$ cho thấy mốc thời gian tham chiếu của dataset phân bố ở 2 năm **2019 (chiếm 80.55%)** và **2020 (chiếm 19.45%)**. Mốc tham chiếu chính của tập dữ liệu này dao động xung quanh giai đoạn cuối năm 2019 - đầu năm 2020 (phụ thuộc vào tháng sinh của người dùng và thời điểm thu thập dữ liệu).

### 1.4. Phân tích tương quan
* **Hệ số tương quan (Tuổi vs Số thẻ thực tế):** 0.4842 (Mối liên hệ dương trung bình, người lớn tuổi sở hữu nhiều thẻ hơn).
* **Hệ số tương quan (Tuổi vs Thu nhập năm):** -0.1143 (Không có tương quan tuyến tính rõ rệt, thu nhập phân bố đều đặn).

---

## 🧹 PHẦN 2: PIPELINE LỌC DỮ LIỆU RÁC (JUNK CLEANING)

Các nhóm người dùng rác được loại bỏ khỏi dataset:
* **Nhóm 1: Tuổi > 80** (5.00%)
* **Nhóm 2: Sở hữu $\geq 7$ thẻ tín dụng** (3.00%)
* **Nhóm 3: Dưới 40 tuổi có thu nhập > $120,000** (0.40%)
* **Nhóm 4: Từ 40 đến 80 tuổi có thu nhập > $150,000** (0.45%)
* **Hợp của 4 nhóm trên (Full Outer Join / Union):** Loại bỏ **155 users (7.75%)**.

**Thống kê thay đổi giao dịch:**
* **Giao dịch ban đầu:** 157,224
* **Giao dịch sạch sau khi lọc:** 142,782 (Giảm 14,442 giao dịch)

**Thống kê lỗi giao dịch thực tế trên tập dữ liệu sạch:**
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

* **Tổng số lỗi giao dịch thực tế sau làm sạch:** 2,500 lỗi.

**Thống kê phân nhóm MCC Codes theo mức độ nguy hiểm trên tập dữ liệu sạch:**
| Mức Độ Nguy Hiểm | Mã MCC Đại Diện | Số Lượng Giao Dịch | Tỷ Lệ / Tổng Giao Dịch Sạch (%) |
| :--- | :--- | :---: | :---: |
| 🔴 **Rất Cao (Red)** | 4829 (Money Transfer), 7995 (Betting), 5094 (Precious Stones/Metals) | 7,087 | 4.96% |
| 🟠 **Cao (Orange)** | 5813 (Drinking Places), 5921 (Package Stores), 5816 (Digital Goods - Games) | 3,555 | 2.49% |
| 🟡 **Trung Bình (Yellow)** | 7393 (Detective/Security), 8111 (Legal Services) | 226 | 0.16% |

---

## 🛡️ PHẦN 3: KẾT QUẢ TÍNH TOÁN TẦNG 2 & PHÂN TÍCH TƯƠNG QUAN CHI TIẾT

### 3.1. Phân tích tương quan Vận tốc di chuyển & Geofraud
* **Số vụ phát hiện Geofraud ($v > 800\text{ km/h}$):** **1** giao dịch (~0.0007%).
* **Phân bổ số giao dịch theo dải vận tốc:**
  * **Dải 0 (Stationary):** 126,008.0 giao dịch (99.9841% trong tổng số giao dịch offline).
  * **Dải 0-50 (Urban):** 12.0 giao dịch (0.0095% trong tổng số giao dịch offline).
  * **Dải 50-100 (Highway):** 2.0 giao dịch (0.0016% trong tổng số giao dịch offline).
  * **Dải 100-500 (Express/Short-flight):** 5.0 giao dịch (0.0040% trong tổng số giao dịch offline).
  * **Dải 500-800 (Commercial Flight):** 0.0 giao dịch (0.0000% trong tổng số giao dịch offline).
  * **Dải >800 (Geofraud Alert):** 1.0 giao dịch (0.0008% trong tổng số giao dịch offline).

### 3.2. Phân tích tương quan Lỗi giao dịch & ATO Alerts
* **Số thẻ tín dụng bị cảnh báo chiếm quyền kiểm soát (ATO):** **0** thẻ.
* **Tương quan số giao dịch gặp nhiều lỗi cùng lúc:**
  * **Giao dịch có 0 lỗi đồng thời:** 140,282 giao dịch (98.25%).
  * **Giao dịch có 1 lỗi đồng thời:** 2,482 giao dịch (1.74%).
  * **Giao dịch có 2 lỗi đồng thời:** 18 giao dịch (0.01%).

* **Tương quan số giao dịch liên tiếp gặp lỗi (Error Runs):**
  * **Chuỗi lỗi liên tiếp độ dài 1:** 2,363 lần xuất hiện.
  * **Chuỗi lỗi liên tiếp độ dài 2:** 67 lần xuất hiện.
  * **Chuỗi lỗi liên tiếp độ dài 3:** 1 lần xuất hiện.

* **Nhận xét:** Đa phần các lỗi giao dịch xảy ra đơn lẻ (run length = 1). Các chuỗi lỗi liên tiếp lớn hơn hoặc bằng 3 chỉ xuất hiện 1 lần, phản ánh chính xác xu hướng các cuộc dò mã PIN (Brute-force) hoặc ATO.

### 3.3. Tương quan tỷ lệ sử dụng hạn mức trên các mã MCC rủi ro
| Mã MCC | Tên Ngành Hàng | Số lượng giao dịch | Credit Utilization Trung Bình | Credit Utilization Trung Vị | Độ lệch chuẩn (Std) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| `4829` | Money Transfer | 6,572 | 202.08% | 45.03% | 900.09% |
| `5094` | Precious Stones/Metals | 69 | 445.86% | 29.99% | 1490.18% |
| `5813` | Drinking Places | 2,478 | 453.71% | 26.10% | 4721.64% |
| `5816` | Digital Goods - Games | 17 | 68.98% | 50.06% | 66.04% |
| `5921` | Package Stores | 1,060 | 364.45% | 25.44% | 1557.13% |
| `7393` | Detective/Security | 158 | 168.99% | 33.58% | 785.18% |
| `7995` | Betting/Gambling | 446 | 51.93% | 33.00% | 125.14% |
| `8111` | Legal Services | 68 | 63.52% | 44.30% | 56.02% |

### 3.4. Phân tích tương quan mức DIT (Debt-to-Income) của người dùng
* **Tương quan DIT vs Độ tuổi:** Hệ số tương quan Pearson là **-0.2355**. Điều này chỉ ra mối quan hệ tuyến tính vô cùng yếu giữa tuổi và tỷ lệ nợ trên thu nhập, cho thấy mức nợ phân phối tự do trên các nhóm tuổi khác nhau.
* **Tương quan DIT và Thu nhập theo Độ tuổi:** Sự kết hợp giữa tỷ lệ nợ trên thu nhập (DIT) trung bình và Tổng thu nhập năm thực tế trung bình theo từng độ tuổi (Pearson r = 0.0159) được minh họa chi tiết ở biểu đồ dưới. Biểu đồ combo cho thấy mối quan hệ tương hỗ giữa thu nhập tích lũy và mức độ nợ qua các nhóm tuổi khác nhau của khách hàng.


---

## 📊 PHẦN 4: HÌNH ẢNH TRỰC QUAN HÓA CÁC CHỈ SỐ

### 4.1. Thống kê tổng quan và tương quan nhân khẩu học
* **Biểu đồ nhân khẩu học tổng quan:** [demographic_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/demographic_charts.png)
* **Biểu đồ phân tích tương quan:** [correlation_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/correlation_charts.png)

![Demographic Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/demographic_charts.png)
![Correlation Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/correlation_charts.png)

### 4.2. Biểu đồ chỉ số rủi ro & tương quan Tầng 2 (SmartShield Behavioral)
* **Biểu đồ chỉ số rủi ro Tầng 2:** [layer2_risk_charts.png](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/layer2_risk_charts.png)

![Layer 2 Risk Charts](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/layer2_risk_charts.png)
