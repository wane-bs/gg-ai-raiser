# Feature Engineering & Behavioral Analysis (Banking & Finance Dataset)

### 1. 📊 Phân Tích & Trích Xuất Transaction Errors (Lỗi Giao Dịch)

* **Tình trạng định nghĩa**: Trong bảng `transactions_data`, hệ thống ghi nhận các lỗi giao dịch phát sinh qua trường `errors`.
* **Tổng số giao dịch bị lỗi**: **2,738 / 157,224** giao dịch (chiếm ~1.74% tổng giao dịch).
* **Số loại Error**: Có tổng cộng **7 loại lỗi nguyên bản (Atomic Error Types)**. Một số giao dịch có thể phát sinh đồng thời nhiều lỗi (ví dụ: `Bad PIN, Insufficient Balance`).

#### 📑 Thống kê Chi tiết 7 Loại Lỗi Giao dịch:

| STT | Loại Error (`errors`) | Số lần xuất hiện | Tỷ lệ / Tổng lỗi | Ý Nghĩa Nghiệp Vụ & Rủi Ro |
| :-: | :--- | :-: | :-: | :--- |
| 1 | **`Insufficient Balance`** | **1,773** | **64.7%** | **Cực kỳ nguy hiểm**: Dấu hiệu cạn kiệt tài chính, không đủ dư nợ/số dư thanh toán. |
| 2 | **`Bad PIN`** | **395** | **14.4%** | Nhập sai mã PIN (nguy cơ giao dịch không chính chủ hoặc cố ý thử PIN). |
| 3 | **`Technical Glitch`** | **329** | **12.0%** | Lỗi kỹ thuật kết nối hệ thống POS/Payment Gateway. |
| 4 | **`Bad Card Number`** | **97** | **3.5%** | Nhập sai số thẻ. |
| 5 | **`Bad Expiration`** | **74** | **2.7%** | Nhập sai ngày hết hạn thẻ. |
| 6 | **`Bad CVV`** | **71** | **2.6%** | Nhập sai mã CVV bảo mật. |
| 7 | **`Bad Zipcode`** | **17** | **0.6%** | Nhập sai mã bưu chính xác thực địa chỉ (AVS). |

---

### 2. 🏪 Phân Tích MCC Codes (Merchant Category Codes) Nguy Cơ Cao

* **Tổng số MCC trong Database**: **109 mã MCC** (được quản lý trong bảng `mcc_codes`).
* **Các nhóm MCC nguy hiểm / rủi ro cao (High-Risk MCCs)** đối với bài toán phân loại trốn nợ & tín dụng:

| Mã MCC | Tên Ngành Hàng (`Description`) | Mức Độ Rủi Ro | Lý Do Đánh Giá Rủi Ro Tín Dụng |
| :-: | :--- | :-: | :--- |
| **`4829`** | **Money Transfer** | 🔴 **Rất Cao** | Chuyển tiền / rút tiền nhanh – Dấu hiệu tẩu tán tài sản, đáo hạn hoặc vay nóng. |
| **`7995`** | **Betting (Lottery Tickets, Casinos)** | 🔴 **Rất Cao** | Cờ bạc, cá độ, sòng bài – Nguyên nhân hàng đầu dẫn đến vỡ nợ & trốn nợ. |
| **`5094`** | **Precious Stones and Metals** | 🔴 **Rất Cao** | Giao dịch vàng bạc, đá quý – Hành vi quy đổi hạn mức thẻ tín dụng thành tài sản có thanh khoản cao để rút tiền mặt. |
| **`5813`** | **Drinking Places (Alcoholic Beverages)** | 🟠 **Cao** | Quán rượu, vũ trường – Chi tiêu sinh hoạt ngoài kiểm soát (Discretionary spend). |
| **`5921`** | **Package Stores, Beer, Wine, Liquor** | 🟠 **Cao** | Mua bán rượu bia số lượng lớn. |
| **`5816`** | **Digital Goods - Games** | 🟠 **Cao** | Vật phẩm game online – Dễ phát sinh giao dịch gian lận/nạp tiền quy đổi. |
| **`7393`** | **Detective Agencies, Security Services** | 🟡 **Trung Bình** | Dịch vụ thám tử / an ninh. |
| **`8111`** | **Legal Services and Attorneys** | 🟡 **Trung Bình** | Chi phí dịch vụ pháp lý / tranh chấp. |
