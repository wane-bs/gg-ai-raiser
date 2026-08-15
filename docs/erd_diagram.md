# Sơ Đồ Mối Tương Quan Thực Thể (Entity Relationship Diagram - ERD)

## Bộ Dữ Liệu Tín Dụng & Giao Dịch Ngân Hàng (Banking & Finance Dataset)

Tài liệu này mô tả chi tiết sơ đồ thực thể mối quan hệ (ERD), từ điển dữ liệu và kiến trúc liên kết giữa các bảng dữ liệu trong thư mục `dataset/Bài 7_ Banking & Finance`.

---

## 1. Sơ Đồ ERD (Mermaid Diagram)

```mermaid
erDiagram
    users_data ||--o{ cards_data : "sở hữu (1-N)"
    users_data ||--o{ transactions_data : "thực hiện (1-N)"
    cards_data ||--o{ transactions_data : "phát sinh (1-N)"
    mcc_codes ||--o{ transactions_data : "phân loại ngành hàng (1-N)"

    users_data {
        int id PK "Mã khách hàng (Client ID)"
        int current_age "Tuổi hiện tại"
        int retirement_age "Tuổi nghỉ hưu"
        int birth_year "Năm sinh"
        int birth_month "Tháng sinh"
        string gender "Giới tính"
        string address "Địa chỉ nhà"
        string latitude "Vĩ độ"
        float longitude "Kinh độ"
        string per_capita_income "Thu nhập bình quân đầu người ($)"
        string yearly_income "Thu nhập hàng năm ($)"
        string total_debt "Tổng dư nợ ($)"
        int credit_score "Điểm tín dụng (FICO)"
        int num_credit_cards "Số lượng thẻ tín dụng sở hữu"
    }

    cards_data {
        int id PK "Mã thẻ (Card ID)"
        int client_id FK "Mã khách hàng (Ref: users_data.id)"
        string card_brand "Thương hiệu thẻ (Visa/Mastercard/Amex/Discover)"
        string card_type "Loại thẻ (Debit/Credit/Prepaid)"
        int card_number "Số thẻ (Hashed/Truncated)"
        string expires "Ngày hết hạn (YYYY-MM-DD)"
        int cvv "Mã bảo mật CVV"
        string has_chip "Có gắn Chip không (YES/NO)"
        int num_cards_issued "Số thẻ đã phát hành"
        string credit_limit "Hạn mức tín dụng ($)"
        string acct_open_date "Ngày mở tài khoản thẻ (YYYY-MM-DD)"
        int year_pin_last_changed "Năm đổi mã PIN gần nhất"
    }

    mcc_codes {
        int mcc_id PK "Mã phân loại người bán (MCC ID)"
        string Description "Mô tả danh mục ngành hàng merchant"
    }

    transactions_data {
        int id PK "Mã giao dịch (Transaction ID)"
        string date "Thời gian giao dịch (YYYY-MM-DD HH:MM:SS)"
        int client_id FK "Mã khách hàng (Ref: users_data.id)"
        int card_id FK "Mã thẻ thực hiện (Ref: cards_data.id)"
        float amount "Số tiền giao dịch ($)"
        string use_chip "Hình thức quét thẻ (Chip/Swipe/Online)"
        int merchant_id "Mã định danh đơn vị chấp nhận thẻ"
        string merchant_city "Thành phố merchant"
        string merchant_state "Bang merchant"
        float zip "Mã bưu chính zip code"
        int mcc FK "Mã danh mục ngành hàng (Ref: mcc_codes.mcc_id)"
        string errors "Lỗi giao dịch phát sinh (nếu có)"
    }
```

---

## 2. Chi Tiết Mối Quan Hệ Giữa Các Bảng (Relationships & Foreign Keys)

| Bảng Gốc (Parent Entity) | Khóa Chính (PK) | Bảng Phụ (Child Entity)       | Khóa Ngoại (FK) | Loại Quan Hệ                  | Ý Nghĩa Nghiệp Vụ                                                               |
| :------------------------- | :---------------- | :------------------------------ | :---------------- | :------------------------------ | :---------------------------------------------------------------------------------- |
| **`users_data`**   | `id`            | **`cards_data`**        | `client_id`     | **1 : N** (Một - Nhiều) | Một khách hàng sở hữu một hoặc nhiều thẻ tín dụng/ghi nợ.               |
| **`users_data`**   | `id`            | **`transactions_data`** | `client_id`     | **1 : N** (Một - Nhiều) | Một khách hàng thực hiện nhiều giao dịch thanh toán qua thời gian.         |
| **`cards_data`**   | `id`            | **`transactions_data`** | `card_id`       | **1 : N** (Một - Nhiều) | Một thẻ thanh toán có thể phát sinh nhiều giao dịch.                        |
| **`mcc_codes`**    | `mcc_id`        | **`transactions_data`** | `mcc`           | **1 : N** (Một - Nhiều) | Một mã ngành hàng merchant (MCC) phân loại cho nhiều giao dịch thanh toán. |

---

## 3. Tổng Quan Dữ Liệu & Từ Điển Dữ Liệu (Data Dictionary)

### 3.1. Bảng `users_data` (Thông tin khách hàng)

- **Số lượng bản ghi**: 2,000 dòng.
- **Cột & Kiểu dữ liệu**: `id` (int64), `current_age` (int64), `retirement_age` (int64), `birth_year` (int64), `birth_month` (int64), `gender` (object), `address` (object), `latitude` (object), `longitude` (float64), `per_capita_income` (object), `yearly_income` (object), `total_debt` (object), `credit_score` (int64), `num_credit_cards` (int64).

### 3.2. Bảng `cards_data` (Thông tin thẻ)

- **Số lượng bản ghi**: 6,146 dòng.
- **Cột & Kiểu dữ liệu**: `id` (int64), `client_id` (int64), `card_brand` (object), `card_type` (object), `card_number` (int64), `expires` (object), `cvv` (int64), `has_chip` (object), `num_cards_issued` (int64), `credit_limit` (object), `acct_open_date` (object), `year_pin_last_changed` (int64).

### 3.3. Bảng `mcc_codes` (Danh mục ngành hàng Merchant)

- **Số lượng bản ghi**: 109 dòng.
- **Cột & Kiểu dữ liệu**: `mcc_id` (int64), `Description` (object).

### 3.4. Bảng `transactions_data` (Lịch sử giao dịch)

- **Số lượng bản ghi**: 157,224 dòng.
- **Cột & Kiểu dữ liệu**: `id` (int64), `date` (object), `client_id` (int64), `card_id` (int64), `amount` (float64), `use_chip` (object), `merchant_id` (int64), `merchant_city` (object), `merchant_state` (object), `zip` (float64), `mcc` (int64), `errors` (object).
