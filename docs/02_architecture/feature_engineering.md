# Feature Engineering & Behavioral Analysis (Risk Tech Data Pipeline)
## SmartShield Feature Architecture & Error Analysis

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Tài liệu**: Thiết kế tập đặc trưng nghiệp vụ phục vụ mô hình phân loại rủi ro và luật cảnh báo gian lận.  
> **Nguồn dữ liệu thô**: Bộ dữ liệu Banking & Finance (4 bảng: `users_data`, `cards_data`, `transactions_data`, `mcc_codes`).

---

## 1. 🧬 Kiến Trúc 3 Cụm Đặc Trưng Risk Tech Lõi (Core Feature Clusters)

| Cụm Đặc Trưng | Trường Dữ Liệu Sử Dụng | Công Thức / Logic Xử Lý Của Data Analyst | Ý Nghĩa Rủi Ro Trong Risk Tech |
| :---- | :---- | :---- | :---- |
| **1. Identity & AVS Assurance** | `users_data.latitude`, `longitude`, `zip`, `transactions_data.errors` | • Đối soát `errors = 'Bad Zipcode'`. <br>• Khoảng cách Haversine giữa tọa độ cư trú và POS: $d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$. | Phát hiện hồ sơ giả lập (Synthetic ID), thông tin đăng ký không chính chủ hoặc sử dụng proxy/thẻ đánh cắp. |
| **2. Account Takeover (ATO) Velocity** | `cards_data.year_pin_last_changed`, `num_cards_issued`, `transactions_data.errors` | • Rolling Count (15–60 phút): Đếm tần suất xuất hiện `Bad PIN`, `Bad CVV`, `Bad Card Number`. <br>• Tần suất phát sinh lỗi ngay sau khi đổi mã PIN (`year_pin_last_changed`). | Bắt các cuộc tấn công dò mã (Brute-force) hoặc chiếm quyền kiểm soát thẻ của kẻ gian. |
| **3. Bust-Out & Leakage Index** | `cards_data.credit_limit`, `transactions_data.amount`, `mcc_codes.mcc_id` | • $\text{Credit Utilization} = \frac{\sum \text{amount}}{\text{credit\_limit}}$. <br>• Tỷ trọng chi tiêu đổ vào nhóm MCC rủi ro cao: **MCC 4829** (Chuyển tiền), **MCC 5094** (Vàng bạc), **MCC 7995** (Cờ bạc). | Nhận diện hành vi nuôi hạn mức rồi quẹt rút toàn bộ tài sản trước khi cắt đứt liên lạc. |

---

## 2. 📊 Phân Tích Thực Nghiệm Transaction Errors (2,738 Lỗi Giao Dịch)

* **Tổng số giao dịch bị lỗi trong Database**: **2,738 / 157,224** giao dịch (chiếm ~1.74% tổng số giao dịch).
* **Số loại lỗi nguyên bản (Atomic Error Types)**: Có tổng cộng **7 loại lỗi**. Giao dịch có thể phát sinh lỗi kép (ví dụ: `Bad PIN, Insufficient Balance`).

### 📑 Thống Kê Chi Tiết 7 Loại Lỗi Giao Dịch:

| STT | Loại Error (`errors`) | Số lần xuất hiện | Tỷ lệ / Tổng lỗi | Ý Nghĩa Nghiệp Vụ & Cảnh Báo Rủi Ro |
| :-: | :--- | :-: | :-: | :--- |
| 1 | **`Insufficient Balance`** | **1,773** | **64.7%** | 🔴 **Cực kỳ nguy hiểm**: Dấu hiệu cạn kiệt tài chính, không đủ dư nợ/số dư thanh toán. |
| 2 | **`Bad PIN`** | **395** | **14.4%** | 🔴 **Cảnh báo ATO**: Nhập sai mã PIN (nguy cơ giao dịch không chính chủ hoặc dò PIN). |
| 3 | **`Technical Glitch`** | **329** | **12.0%** | 🟡 **Lỗi hệ thống**: Lỗi kết nối cổng thanh toán POS/Payment Gateway. |
| 4 | **`Bad Card Number`** | **97** | **3.5%** | 🟠 **Cảnh báo gian lận**: Nhập sai số thẻ. |
| 5 | **`Bad Expiration`** | **74** | **2.7%** | 🟠 **Cảnh báo gian lận**: Nhập sai ngày hết hạn thẻ. |
| 6 | **`Bad CVV`** | **71** | **2.6%** | 🔴 **Cảnh báo gian lận Online**: Nhập sai mã CVV bảo mật. |
| 7 | **`Bad Zipcode`** | **17** | **0.6%** | 🔴 **Cảnh báo AVS**: Nhập sai mã bưu chính xác thực địa chỉ cư trú. |

---

## 3. 🏪 Danh Mục MCC Codes (Merchant Category Codes) Nguy Cơ Cao

Hệ thống ghi nhận **109 mã MCC** (trong bảng `mcc_codes`). Dưới đây là các nhóm MCC nguy cơ cao cần đưa vào tập đặc trưng:

| Mã MCC | Tên Ngành Hàng (`Description`) | Mức Độ Rủi Ro | Lý Do Đánh Giá Rủi Ro Tín Dụng & Anti-Fraud |
| :-: | :--- | :-: | :--- |
| **`4829`** | **Money Transfer** | 🔴 **Rất Cao** | Chuyển tiền / rút tiền nhanh – Dấu hiệu tẩu tán tài sản, đáo hạn hoặc vay nóng. |
| **`7995`** | **Betting (Lottery Tickets, Casinos)** | 🔴 **Rất Cao** | Cờ bạc, cá độ, sòng bài – Nguyên nhân hàng đầu dẫn đến vỡ nợ & trốn nợ. |
| **`5094`** | **Precious Stones and Metals** | 🔴 **Rất Cao** | Giao dịch vàng bạc, đá quý – Hành vi quy đổi hạn mức thẻ tín dụng thành tài sản thanh khoản cao. |
| **`5813`** | **Drinking Places (Alcoholic Beverages)** | 🟠 **Cao** | Quán rượu, vũ trường – Chi tiêu sinh hoạt ngoài kiểm soát. |
| **`5921`** | **Package Stores, Beer, Wine, Liquor** | 🟠 **Cao** | Mua bán rượu bia số lượng lớn. |
| **`5816`** | **Digital Goods - Games** | 🟠 **Cao** | Vật phẩm game online – Dễ phát sinh giao dịch gian lận/nạp tiền quy đổi. |
| **`7393`** | **Detective Agencies, Security Services** | 🟡 **Trung Bình** | Dịch vụ thám tử / an ninh. |
| **`8111`** | **Legal Services and Attorneys** | 🟡 **Trung Bình** | Chi phí dịch vụ pháp lý / tranh chấp. |
