# Executive Product Concept & Technical Architecture
## SmartShield - Digital Onboarding & Continuous Identity Assurance Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Target Team**: Anti-Fraud | Risk Technology (Home Credit Vietnam)  
> **Position Track**: Data Analyst (Home Racer 2026)  
> **Candidate Positioning**: Triple-Core Data Strategist ($\text{Risk Tech} \times \text{Big Data} \times \text{Portfolio Analytics}$)  
> **Cuộc thi đồng hành**: GDG Cloud HCMC - AI Riser Vietnam 2026 (`#BuildwithGoogleAI` | `#VibeCoding`)

---

## 1. 🎯 Tổng Quan Sản Phẩm & Tầm Nhìn Chiến Lược (Executive Summary)

Hệ sinh thái tài chính số của Home Credit Vietnam (Digital Lending, BNPL, Thẻ tín dụng, Cash Loan) đòi hỏi quy trình tiếp nhận khách hàng mới (Onboarding) diễn ra tức thì với **SLA dưới 2 phút**. Tuy nhiên, việc mở rộng kênh số hóa đối mặt với các hình thức gian lận tinh vi:
- **Synthetic Identity Fraud**: Chắp vá thông tin nhân thân để tạo hồ sơ ảo mở thẻ/khoản vay.
- **First-Payment Default (FPD)**: Bùng nợ ngay kỳ đầu tiên do gian lận eKYC hoặc xù nợ có chủ đích.
- **Account Takeover (ATO) & Bust-Out Fraud**: Đổi PIN, chiếm quyền kiểm soát thẻ rồi quẹt rút toàn bộ hạn mức tín dụng trước khi cắt liên lạc.

**SmartShield** được thiết kế như một **Continuous Identity & Behavioral Engine** bám sát mục tiêu **North Star Metric**:

$$\text{Risk-Adjusted NIM} = \text{Portfolio Yield} - \text{Cost of Funds (CoF)} - \text{Cost of Risk (CoR)} - \text{OpEx}$$

### Các Chỉ Số Mục Tiêu Nghiệp Vụ (Target KPIs):
- **Kiểm soát rủi ro**: Giảm tỷ lệ $\text{FPD} \le 1.0\%$ (so với baseline $1.8\%$), hạ chỉ số $\text{Cost of Risk (CoR)}$.
- **Hiệu quả vận hành**: SLA định danh & tự động phê duyệt $< 2\text{ phút}$, duy trì tỷ lệ phê duyệt sai (False Positive Rate) $< 3\%$.
- **Tự động duyệt vay**: Đạt tỷ lệ tự động duyệt (Straight-Through Processing - STP) $\ge 75\%$.

---

## 2. 🏗️ Kiến Trúc Sản Phẩm 3 Tầng (3-Tier Engine Architecture)

SmartShield kết hợp giữa **Kiểm soát Danh tính Tĩnh (Static Verification)** tại bước Onboarding và **Giám sát Hành vi Động (Continuous Monitoring)** trong suốt vòng đời tài khoản:

```text
                  [Dữ liệu Onboarding (eKYC, OCR, Biometrics)] + [4 Bảng Core Data: Users, Cards, Txns, MCC]  
                                                              │  
                                                              ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 1: STATIC ONBOARDING VERIFICATION & eKYC ASSURANCE (Risk Tech Engine)                     │  
│ • Đối soát logic nhân khẩu học: current_age, birth_year, retirement_age vs yearly_income       │  
│ • Xác minh AVS: errors = 'Bad Zipcode', so khớp zip code với tọa độ nhà (latitude, longitude)   │  
└───────────────────────────────────────────┬─────────────────────────────────────────────────────┘  
                                            │  
                                            ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 2: CONTINUOUS eKYC & TRANSACTION MONITORING (Behavioral Engine)                           │  
│ • Kinematic Geofraud: Vận tốc di chuyển bất khả thi giữa 2 giao dịch v = Δd / Δt > 800 km/h    │  
│ • Brute-force & ATO Alert: Chuỗi lỗi Bad PIN / Bad CVV / Bad Expiration trong cửa sổ trượt 15p │  
│ • Bust-Out Detector: Credit Utilization > 90% tại MCC Rủi ro cao (4829, 5094, 7995)            │  
└───────────────────────────────────────────┬─────────────────────────────────────────────────────┘  
                                            │  
                                            ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 3: INTELLIGENT DECISIONING & XAI DASHBOARD (Analytics & BI Layer)                         │  
│ • Dynamic Cut-off Scoring: Điều chỉnh ngưỡng duyệt dựa trên nhóm CLV > CAC                     │  
│ • Power BI Centralized Monitoring & XAI Report Generator cho Fraud Ops / Underwriting           │  
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. 🗄️ Sơ Đồ Mối Tương Quan Thực Thể (ERD & Relational Model)

Bộ dữ liệu cốt lõi của SmartShield gồm 4 thực thể chính trong ngành Banking & Finance:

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
        string per_capita_income "Thu nhập bình quân USD"
        string yearly_income "Thu nhập hàng năm USD"
        string total_debt "Tổng dư nợ USD"
        int credit_score "Điểm FICO"
        int num_credit_cards "Số thẻ tín dụng"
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

## 4. 📑 Từ Điển Dữ Liệu Nghiệp Vụ (Data Dictionary)

### 4.1. Bảng `users_data` (2,000 bản ghi - Hồ sơ Khách hàng)
Lưu trữ thông tin định danh, nhân khẩu học, thu nhập và điểm tín dụng FICO.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ Trong Risk Tech |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh duy nhất của khách hàng (Client ID). |
| `current_age` | `int64` | Not Null | Độ tuổi hiện tại. Đối soát với `birth_year` để phát hiện thông tin mâu thuẫn. |
| `retirement_age` | `int64` | Not Null | Độ tuổi dự kiến nghỉ hưu. |
| `birth_year` | `int64` | Not Null | Năm sinh khách hàng. |
| `birth_month` | `int64` | Not Null | Tháng sinh (1 - 12). |
| `gender` | `object` | Not Null | Giới tính (`Male` / `Female`). |
| `address` | `object` | Not Null | Địa chỉ cư trú đăng ký. |
| `latitude` | `object` | Nullable | Vĩ độ nơi cư trú (Dùng tính khoảng cách Haversine đến POS). |
| `longitude` | `float64` | Nullable | Kinh độ nơi cư trú. |
| `per_capita_income` | `object` | Not Null | Thu nhập bình quân đầu người tại địa bàn (USD). |
| `yearly_income` | `object` | Not Null | Tổng thu nhập hàng năm (USD). Tính chỉ số $\text{DTI} = \frac{\text{total\_debt}}{\text{yearly\_income}}$. |
| `total_debt` | `object` | Not Null | Tổng dư nợ hiện tại (USD). |
| `credit_score` | `int64` | Not Null | Điểm tín dụng cá nhân chuẩn FICO (300 - 850). |
| `num_credit_cards` | `int64` | Not Null | Tổng số lượng thẻ tín dụng đang sở hữu. |

---

### 4.2. Bảng `cards_data` (6,146 bản ghi - Danh Mục Thẻ)
Quản lý trạng thái phát hành thẻ, hạn mức tín dụng và lịch sử an toàn tài khoản.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ Trong Risk Tech |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh thẻ (Card ID). |
| `client_id` | `int64` | **FK**, Not Null | Tham chiếu `users_data.id`. |
| `card_brand` | `object` | Not Null | Thương hiệu phát hành (`Visa`, `Mastercard`, `Amex`, `Discover`). |
| `card_type` | `object` | Not Null | Loại hình thẻ (`Debit`, `Credit`, `Prepaid`). |
| `card_number` | `int64` | Not Null | Dãy số thẻ (Đã qua xử lý mã hóa). |
| `expires` | `object` | Not Null | Ngày hết hạn thẻ. |
| `cvv` | `int64` | Not Null | Mã CVV bảo mật. |
| `has_chip` | `object` | Not Null | Trạng thái chip EMV (`YES` / `NO`). |
| `num_cards_issued` | `int64` | Not Null | Số thẻ đã phát hành. Số thẻ vọt tăng là dấu hiệu mở hồ sơ ảo liên tục. |
| `credit_limit` | `object` | Nullable | Hạn mức tín dụng tối đa (USD). Mẫu số tính $\text{Credit Utilization}$. |
| `acct_open_date` | `object` | Not Null | Ngày mở tài khoản thẻ. |
| `year_pin_last_changed` | `int64` | Not Null | Năm đổi PIN gần nhất. Đổi PIN gần thời điểm giao dịch lỗi là dấu hiệu ATO. |

---

### 4.3. Bảng `transactions_data` (157,224 bản ghi - Lịch Sử Giao Dịch)
Ghi nhận chi tiết các giao dịch phát sinh, phương thức thanh toán và các lỗi phát sinh.

| Tên Trường | Kiểu Dữ Liệu | Ràng Buộc | Ý Nghĩa Nghiệp Vụ Trong Risk Tech |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | **PK**, Not Null | Mã định danh giao dịch (Transaction ID). |
| `date` | `object` | Not Null | Thời điểm giao dịch (`YYYY-MM-DD HH:MM:SS`). Dùng tính vận tốc Kinematic Geofraud. |
| `client_id` | `int64` | **FK**, Not Null | Tham chiếu `users_data.id`. |
| `card_id` | `int64` | **FK**, Not Null | Tham chiếu `cards_data.id`. |
| `amount` | `float64` | Not Null | Số tiền giao dịch (USD). |
| `use_chip` | `object` | Not Null | Phương thức quẹt (`Chip`, `Swipe`, `Online`). |
| `merchant_id` | `int64` | Not Null | Mã merchant. |
| `merchant_city` | `object` | Nullable | Thành phố merchant. |
| `merchant_state` | `object` | Nullable | Bang merchant. |
| `zip` | `float64` | Nullable | Mã bưu chính POS. So khớp AVS với `users_data.zip`. |
| `mcc` | `int64` | **FK**, Not Null | Mã ngành hàng merchant (Tham chiếu `mcc_codes.mcc_id`). |
| `errors` | `object` | Nullable | Lỗi giao dịch phát sinh (`Insufficient Balance`, `Bad PIN`, `Bad Zipcode`,...). |

---

### 4.4. Bảng `mcc_codes` (109 bản ghi - Danh Mục Ngành Hàng Merchant)
Mã phân loại ngành hàng người bán theo tiêu chuẩn ISO 18245 dùng nhận diện các điểm chi tiêu rủi ro cao:
- **MCC 4829**: Money Transfer (Chuyển tiền / Đáo hạn).
- **MCC 5094**: Precious Stones and Metals (Vàng bạc đá quý / Quy đổi thanh khoản).
- **MCC 7995**: Betting / Casino (Cờ bạc, cá độ).