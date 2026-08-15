# Sơ Đồ Mối Tương Quan Thực Thể (Entity Relationship Diagram - ERD)

## Bộ Dữ Liệu Tín Dụng & Giao Dịch Ngân Hàng (Banking & Finance Dataset)

Tài liệu này mô tả chi tiết sơ đồ thực thể mối quan hệ (ERD), từ điển dữ liệu và kiến trúc liên kết giữa các bảng dữ liệu trong thư mục `dataset/Bài 7_ Banking & Finance`.

---

## 1. Sơ Đồ ERD (Mermaid Diagram)

```mermaid
erDiagram
    users_data ||--o{ cards_data : "so huu"
    users_data ||--o{ transactions_data : "thuc hien"
    cards_data ||--o{ transactions_data : "phat sinh"
    mcc_codes ||--o{ transactions_data : "phan loai nganh hang"

    users_data {
        int id PK "Client ID"
        int current_age "Tuoi hien tai"
        int retirement_age "Tuoi nghi huu"
        int birth_year "Nam sinh"
        int birth_month "Thang sinh"
        string gender "Gioi tinh"
        string address "Dia chi nha"
        string latitude "Vi do"
        float longitude "Kinh do"
        string per_capita_income "Thu nhap binh quan dau nguoi USD"
        string yearly_income "Thu nhap hang nam USD"
        string total_debt "Tong du no USD"
        int credit_score "Diem tin dung FICO"
        int num_credit_cards "So luong the tin dung"
    }

    cards_data {
        int id PK "Card ID"
        int client_id FK "users_data.id"
        string card_brand "Thuong hieu the"
        string card_type "Loai the"
        int card_number "So the"
        string expires "Ngay het han"
        int cvv "Ma CVV"
        string has_chip "Trang thai Chip"
        int num_cards_issued "So the da phat hanh"
        string credit_limit "Han muc tin dung USD"
        string acct_open_date "Ngay mo tai khoan"
        int year_pin_last_changed "Nam doi PIN gan nhat"
    }

    mcc_codes {
        int mcc_id PK "MCC ID"
        string Description "Mo ta nganh hang"
    }

    transactions_data {
        int id PK "Transaction ID"
        string date "Thoi gian giao dich"
        int client_id FK "users_data.id"
        int card_id FK "cards_data.id"
        float amount "So tien giao dich USD"
        string use_chip "Hinh thuc quet the"
        int merchant_id "Merchant ID"
        string merchant_city "Thanh pho merchant"
        string merchant_state "Bang merchant"
        float zip "Ma buu chinh zip"
        int mcc FK "mcc_codes.mcc_id"
        string errors "Loi giao dich phat sinh"
    }
```

---

## 2. Chi Tiết Mối Quan Hệ Giữa Các Bảng (Relationships & Foreign Keys)

| Bảng Gốc (Parent Entity) | Khóa Chính (PK) | Bảng Phụ (Child Entity) | Khóa Ngoại (FK) | Loại Quan Hệ | Ý Nghĩa Nghiệp Vụ |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`users_data`** | `id` | **`cards_data`** | `client_id` | **1 : N** (Một - Nhiều) | Một khách hàng có thể sở hữu một hoặc nhiều thẻ thanh toán (Credit, Debit, Prepaid). Khi một khách hàng bị xóa hoặc cập nhật thông tin định danh, các liên kết thẻ được duy trì đồng bộ. |
| **`users_data`** | `id` | **`transactions_data`** | `client_id` | **1 : N** (Một - Nhiều) | Một khách hàng thực hiện nhiều giao dịch thanh toán hoặc rút tiền theo chuỗi thời gian (Time-series). |
| **`cards_data`** | `id` | **`transactions_data`** | `card_id` | **1 : N** (Một - Nhiều) | Một thẻ thanh toán cụ thể phát sinh nhiều bản ghi giao dịch qua máy POS, ATM hoặc cổng trực tuyến E-commerce. |
| **`mcc_codes`** | `mcc_id` | **`transactions_data`** | `mcc` | **1 : N** (Một - Nhiều) | Một mã danh mục người bán (Merchant Category Code) phân loại lĩnh vực hoạt động cho nhiều giao dịch thanh toán khác nhau. |

---

## 3. Tổng Quan Dữ Liệu & Từ Điển Dữ Liệu Chi Tiết (Data Dictionary)

### 3.1. Bảng `users_data` (Thông Tin Khách Hàng)

* **Mô tả bảng (Table Description)**: Bảng lưu trữ hồ sơ định danh, nhân khẩu học, dữ liệu tài chính cá nhân và mức độ tín nhiệm (Creditworthiness) của khách hàng. Phục vụ việc phân khúc khách hàng (Customer Segmentation), đánh giá rủi ro tín dụng (Credit Risk Scoring) và xây dựng mô hình dự báo khả năng chi trả hoặc vỡ nợ.
* **Số lượng bản ghi**: 2,000 dòng.

| Tên Trường (Field Name) | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Ý Nghĩa Nghiệp Vụ (Field Description) |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Khóa chính, mã định danh duy nhất của từng khách hàng (Client ID). |
| `current_age` | `int64` | Not Null | Độ tuổi hiện tại của khách hàng tại thời điểm ghi nhận dữ liệu. |
| `retirement_age` | `int64` | Not Null | Độ tuổi dự kiến nghỉ hưu của khách hàng. |
| `birth_year` | `int64` | Not Null | Năm sinh của khách hàng. |
| `birth_month` | `int64` | Not Null | Tháng sinh của khách hàng (1 - 12). |
| `gender` | `object` | Not Null | Giới tính của khách hàng (`Male` / `Female`). |
| `address` | `object` | Not Null | Địa chỉ cư trú chi tiết của khách hàng (Tên đường, số nhà). |
| `latitude` | `object` | Nullable | Tọa độ vĩ độ địa lý nơi cư trú của khách hàng (Dạng chuỗi, cần ép kiểu float khi xử lý phân tích không gian Geospatial). |
| `longitude` | `float64` | Nullable | Tọa độ kinh độ địa lý nơi cư trú của khách hàng. |
| `per_capita_income` | `object` | Not Null | Thu nhập bình quân đầu người tại khu vực hoặc hộ gia đình của khách hàng (Kèm ký tự tiền tệ `$`). |
| `yearly_income` | `object` | Not Null | Tổng thu nhập hàng năm của cá nhân khách hàng (Kèm ký tự tiền tệ `$`). |
| `total_debt` | `object` | Not Null | Tổng dư nợ hiện tại của khách hàng trên toàn hệ thống tín dụng (Kèm ký tự tiền tệ `$`). |
| `credit_score` | `int64` | Not Null | Điểm tín dụng cá nhân theo thang đo chuẩn FICO (300 - 850), phản ánh mức độ rủi ro tín dụng. |
| `num_credit_cards` | `int64` | Not Null | Tổng số lượng thẻ tín dụng mà khách hàng đang sở hữu. |

---

### 3.2. Bảng `cards_data` (Thông Tin Thẻ Thanh Toán)

* **Mô tả bảng (Table Description)**: Bảng quản lý chi tiết danh mục các thẻ thanh toán do ngân hàng hoặc tổ chức tài chính phát hành cho khách hàng, bao gồm các thuộc tính kỹ thuật thẻ, hạn mức tín dụng và trạng thái bảo mật vận hành.
* **Số lượng bản ghi**: 6,146 dòng.

| Tên Trường (Field Name) | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Ý Nghĩa Nghiệp Vụ (Field Description) |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Khóa chính, mã định danh duy nhất của thẻ phát hành (Card ID). |
| `client_id` | `int64` | **FK**, Not Null | Khóa ngoại tham chiếu đến `users_data.id`, xác định chủ sở hữu hợp pháp của thẻ. |
| `card_brand` | `object` | Not Null | Thương hiệu hoặc tổ chức phát hành thẻ quốc tế (`Visa`, `Mastercard`, `Amex`, `Discover`). |
| `card_type` | `object` | Not Null | Loại hình nghiệp vụ của thẻ (`Debit`, `Credit`, `Prepaid`). |
| `card_number` | `int64` | Not Null | Dãy số thẻ (Đã qua xử lý mã hóa bảo mật, băm hoặc làm mờ PAN). |
| `expires` | `object` | Not Null | Ngày hoặc tháng thẻ hết hạn hiệu lực (Định dạng `YYYY-MM-DD` hoặc `MM/YYYY`). |
| `cvv` | `int64` | Not Null | Mã xác thực bảo mật gồm 3 hoặc 4 chữ số (Card Verification Value). |
| `has_chip` | `object` | Not Null | Trạng thái tích hợp chip bảo mật vi mạch EMV trên thẻ vật lý (`YES` / `NO`). |
| `num_cards_issued` | `int64` | Not Null | Số lượng thẻ phôi hoặc thẻ phụ đã từng được phát hành liên kết với tài khoản thẻ này. |
| `credit_limit` | `object` | Nullable | Hạn mức tín dụng tối đa được cấp cho thẻ (Áp dụng đối với Credit Card, kèm ký tự tiền tệ `$`). |
| `acct_open_date` | `object` | Not Null | Ngày mở hoặc kích hoạt tài khoản thẻ (Định dạng `YYYY-MM-DD`). |
| `year_pin_last_changed` | `int64` | Not Null | Năm gần nhất khách hàng thực hiện cập nhật hoặc đổi mã PIN thẻ. |

---

### 3.3. Bảng `mcc_codes` (Danh Mục Ngành Hàng Merchant)

* **Mô tả bảng (Table Description)**: Bảng tra cứu (Lookup Table) danh mục mã phân loại người bán (Merchant Category Code - MCC) theo tiêu chuẩn quốc tế ISO 18245, dùng để định danh nhóm ngành nghề kinh doanh, sản phẩm dịch vụ và mục đích chi tiêu của merchant.
* **Số lượng bản ghi**: 109 dòng.

| Tên Trường (Field Name) | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Ý Nghĩa Nghiệp Vụ (Field Description) |
| :--- | :--- | :--- | :--- |
| `mcc_id` | `int64` | **PK**, Not Null | Khóa chính, mã định danh ngành hàng gồm 4 chữ số tiêu chuẩn (MCC ID). |
| `Description` | `object` | Not Null | Tên chi tiết và mô tả ngành nghề kinh doanh của đơn vị chấp nhận thanh toán (Ví dụ: Siêu thị, Vé máy bay, Nhà hàng, Khách sạn, Dịch vụ tiện ích,...). |

---

### 3.4. Bảng `transactions_data` (Lịch Sử Giao Dịch)

* **Mô tả bảng (Table Description)**: Bảng dữ liệu sự kiện giao dịch (Fact / Transaction Table) ghi nhận toàn bộ lịch sử chi tiêu, rút tiền, quẹt thẻ và thanh toán trực tuyến. Dữ liệu này là nền tảng phục vụ phát hiện gian lận (Fraud Detection), phân tích thói quen tiêu dùng khách hàng, tối ưu hóa hạn mức tín dụng và kiểm toán nghiệp vụ ngân hàng.
* **Số lượng bản ghi**: 157,224 dòng.

| Tên Trường (Field Name) | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Ý Nghĩa Nghiệp Vụ (Field Description) |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Khóa chính, mã định danh duy nhất của giao dịch thanh toán (Transaction ID). |
| `date` | `object` | Not Null | Thời điểm phát sinh giao dịch (Định dạng chuẩn `YYYY-MM-DD HH:MM:SS`). |
| `client_id` | `int64` | **FK**, Not Null | Khóa ngoại tham chiếu đến `users_data.id`, xác định khách hàng thực hiện giao dịch. |
| `card_id` | `int64` | **FK**, Not Null | Khóa ngoại tham chiếu đến `cards_data.id`, xác định thẻ vật lý hoặc phi vật lý được sử dụng. |
| `amount` | `float64` | Not Null | Giá trị tiền tệ của giao dịch (Đơn vị: USD; giá trị dương đại diện cho giao dịch mua hàng/rút tiền, giá trị âm đại diện cho hoàn tiền/refund). |
| `use_chip` | `object` | Not Null | Phương thức truyền tải thông tin thanh toán (`Chip Transaction`, `Swipe Transaction`, `Online Transaction`). |
| `merchant_id` | `int64` | Not Null | Mã số định danh duy nhất của đơn vị chấp nhận thẻ (Merchant ID). |
| `merchant_city` | `object` | Nullable | Tên thành phố nơi đặt trụ sở hoặc thiết bị POS của merchant (`ONLINE` nếu là giao dịch thương mại điện tử). |
| `merchant_state` | `object` | Nullable | Tên bang nơi merchant đăng ký hoạt động. |
| `zip` | `float64` | Nullable | Mã bưu chính (ZIP code) tại địa điểm vật lý diễn ra giao dịch. |
| `mcc` | `int64` | **FK**, Not Null | Khóa ngoại tham chiếu đến `mcc_codes.mcc_id`, xác định phân loại ngành nghề chi tiêu của giao dịch. |
| `errors` | `object` | Nullable | Ghi nhận lỗi kỹ thuật hoặc từ chối nghiệp vụ phát sinh trong quá trình xử lý giao dịch (Ví dụ: `Insufficient Balance`, `Bad PIN`, `Technical Error`, hoặc `NULL` nếu thành công). |