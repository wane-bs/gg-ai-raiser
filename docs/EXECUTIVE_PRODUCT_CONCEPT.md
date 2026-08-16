# Executive Product Concept & Technical Architecture
## AI Debt Evader Tracking & Risk Warning System

> **Đơn vị dự thi**: GDG Cloud HCMC - AI Riser Vietnam 2026: Vibe Coding Day  
> **Chủ đề**: `#BuildwithGoogleAI` | `#VibeCoding`  
> **Tài liệu**: Bản đề xuất sản phẩm cấp quản lý & Kiến trúc sơ đồ dữ liệu thực thể (ERD)

---

## 1. 🎯 Tổng Quan Sản Phẩm & Tầm Nhìn Chiến Lược

Trong hệ thống ngân hàng và tín dụng cá nhân, hành vi cố ý trốn nợ và nợ xấu gây tổn thất tài chính nghiêm trọng. **AI Debt Evader Tracking & Risk Warning System** giải quyết triệt để vấn đề này thông qua mô hình lai (**Hybrid Architecture**):

1. **Predictive Analytics Engine**: Tự động trích xuất các chỉ số rủi ro tài chính ($\text{DTI}$, $\text{Credit Utilization}$) và hành vi bất thường (Transaction Errors, High-risk MCCs) từ dữ liệu Banking & Finance.
2. **Google GenAI Profiler Engine**: Tích hợp **Google Gemini API** để tự động chuyển đổi các chỉ số rủi ro phức tạp (SHAP feature importance) thành **Báo cáo Đánh giá Rủi ro bằng Tiếng Việt tự nhiên**, đồng thời tự động đề xuất phương án cơ cấu nợ hoặc thông báo can thiệp.

---

## 2. 🏗️ Sơ Đồ Mối Tương Quan Thực Thể (Entity Relationship Diagram - ERD)

Bộ dữ liệu cốt lõi của hệ thống bao gồm 4 thực thể chính liên kết chặt chẽ theo mô hình quan hệ (Relational Model):

```mermaid
erDiagram
    users_data ||--o{ cards_data : "sở hữu (1-N)"
    users_data ||--o{ transactions_data : "thực hiện (1-N)"
    cards_data ||--o{ transactions_data : "phát sinh (1-N)"
    mcc_codes ||--o{ transactions_data : "phân loại (1-N)"

    users_data {
        int id PK "Client ID"
        int current_age "Tuổi hiện tại"
        int retirement_age "Tuổi nghỉ hưu"
        int birth_year "Năm sinh"
        int birth_month "Tháng sinh"
        string gender "Giới tính"
        string address "Địa chỉ nhà"
        string latitude "Vĩ độ"
        float longitude "Kinh độ"
        string per_capita_income "Thu nhập bình quân đầu người USD"
        string yearly_income "Thu nhập hàng năm USD"
        string total_debt "Tổng dư nợ USD"
        int credit_score "Điểm tín dụng FICO"
        int num_credit_cards "Số lượng thẻ tín dụng"
    }

    cards_data {
        int id PK "Card ID"
        int client_id FK "users_data.id"
        string card_brand "Thương hiệu thẻ"
        string card_type "Loại thẻ"
        int card_number "Số thẻ"
        string expires "Ngày hết hạn"
        int cvv "Mã CVV"
        string has_chip "Trạng thái Chip"
        int num_cards_issued "Số thẻ đã phát hành"
        string credit_limit "Hạn mức tín dụng USD"
        string acct_open_date "Ngày mở tài khoản"
        int year_pin_last_changed "Năm đổi PIN gần nhất"
    }

    mcc_codes {
        int mcc_id PK "MCC ID"
        string Description "Mô tả ngành hàng"
    }

    transactions_data {
        int id PK "Transaction ID"
        string date "Thời gian giao dịch"
        int client_id FK "users_data.id"
        int card_id FK "cards_data.id"
        float amount "Số tiền giao dịch USD"
        string use_chip "Hình thức quẹt thẻ"
        int merchant_id "Merchant ID"
        string merchant_city "Thành phố merchant"
        string merchant_state "Bang merchant"
        float zip "Mã bưu chính zip"
        int mcc FK "mcc_codes.mcc_id"
        string errors "Lỗi giao dịch phát sinh"
    }
```

---

## 3. 📑 Chi Tiết Từ Điển Dữ Liệu (Data Dictionary)

### 3.1. Bảng `users_data` (Thông Tin Khách Hàng - 2,000 bản ghi)
Lưu trữ hồ sơ định danh, nhân khẩu học, thu nhập và điểm tín dụng FICO.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Nghiệp Vụ |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh duy nhất của khách hàng (Client ID). |
| `current_age` | `int64` | Not Null | Độ tuổi hiện tại của khách hàng. |
| `retirement_age` | `int64` | Not Null | Độ tuổi dự kiến nghỉ hưu. |
| `birth_year` | `int64` | Not Null | Năm sinh. |
| `birth_month` | `int64` | Not Null | Tháng sinh (1 - 12). |
| `gender` | `object` | Not Null | Giới tính (`Male` / `Female`). |
| `address` | `object` | Not Null | Địa chỉ cư trú. |
| `latitude` | `object` | Nullable | Vĩ độ nơi cư trú. |
| `longitude` | `float64` | Nullable | Kinh độ nơi cư trú. |
| `per_capita_income` | `object` | Not Null | Thu nhập bình quân đầu người tại khu vực (USD). |
| `yearly_income` | `object` | Not Null | Tổng thu nhập hàng năm (USD). |
| `total_debt` | `object` | Not Null | Tổng dư nợ hiện tại (USD). |
| `credit_score` | `int64` | Not Null | Điểm tín dụng cá nhân chuẩn FICO (300 - 850). |
| `num_credit_cards` | `int64` | Not Null | Tổng số lượng thẻ tín dụng đang sở hữu. |

---

### 3.2. Bảng `cards_data` (Thông Tin Thẻ - 6,146 bản ghi)
Quản lý chi tiết danh mục thẻ phát hành, loại thẻ và hạn mức tín dụng.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Nghiệp Vụ |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh duy nhất của thẻ phát hành (Card ID). |
| `client_id` | `int64` | **FK**, Not Null | Tham chiếu đến `users_data.id`. |
| `card_brand` | `object` | Not Null | Thương hiệu phát hành (`Visa`, `Mastercard`, `Amex`, `Discover`). |
| `card_type` | `object` | Not Null | Loại hình thẻ (`Debit`, `Credit`, `Prepaid`). |
| `card_number` | `int64` | Not Null | Dãy số thẻ (Đã qua xử lý mã hóa). |
| `expires` | `object` | Not Null | Ngày hết hạn thẻ. |
| `cvv` | `int64` | Not Null | Mã CVV bảo mật. |
| `has_chip` | `object` | Not Null | Trạng thái tích hợp chip EMV (`YES` / `NO`). |
| `num_cards_issued` | `int64` | Not Null | Số lượng thẻ liên kết. |
| `credit_limit` | `object` | Nullable | Hạn mức tín dụng tối đa (USD). |
| `acct_open_date` | `object` | Not Null | Ngày mở tài khoản thẻ. |
| `year_pin_last_changed` | `int64` | Not Null | Năm đổi PIN gần nhất. |

---

### 3.3. Bảng `mcc_codes` (Danh Mục Ngành Hàng Merchant - 109 bản ghi)
Tra cứu mã phân loại ngành hàng người bán theo tiêu chuẩn ISO 18245.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Nghiệp Vụ |
| :--- | :--- | :--- | :--- |
| `mcc_id` | `int64` | **PK**, Not Null | Mã định danh ngành hàng 4 chữ số (MCC ID). |
| `Description` | `object` | Not Null | Tên chi tiết và mô tả ngành nghề kinh doanh. |

---

### 3.4. Bảng `transactions_data` (Lịch Sử Giao Dịch - 157,224 bản ghi)
Ghi nhận toàn bộ lịch sử chi tiêu, phương thức quẹt thẻ và các lỗi giao dịch phát sinh (`errors`).

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Mô Tả Nghiệp Vụ |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh duy nhất của giao dịch (Transaction ID). |
| `date` | `object` | Not Null | Thời điểm phát sinh giao dịch (`YYYY-MM-DD HH:MM:SS`). |
| `client_id` | `int64` | **FK**, Not Null | Tham chiếu đến `users_data.id`. |
| `card_id` | `int64` | **FK**, Not Null | Tham chiếu đến `cards_data.id`. |
| `amount` | `float64` | Not Null | Giá trị tiền tệ giao dịch (USD). |
| `use_chip` | `object` | Not Null | Phương thức thanh toán (`Chip`, `Swipe`, `Online`). |
| `merchant_id` | `int64` | Not Null | Mã định danh duy nhất của merchant. |
| `merchant_city` | `object` | Nullable | Thành phố merchant. |
| `merchant_state` | `object` | Nullable | Bang merchant. |
| `zip` | `float64` | Nullable | Mã bưu chính ZIP. |
| `mcc` | `int64` | **FK**, Not Null | Tham chiếu đến `mcc_codes.mcc_id`. |
| `errors` | `object` | Nullable | Ghi nhận lỗi kỹ thuật hoặc từ chối nghiệp vụ (`Insufficient Balance`, `Bad PIN`,...). |