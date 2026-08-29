# CHUYÊN ĐỀ 2: BỘ TỪ ĐIỂN ĐẶC TRƯNG HỌC MÁY (ML FEATURE CATALOG)
## Đặc Tả Hệ Thống Đặc Trưng Phân Cấp Theo Phễu Sàng Lọc (Filtering Funnel Stages)
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Đặc Trưng (Abstract)
Chuyên đề này cung cấp tài liệu chi tiết về bộ danh mục đặc trưng học máy ($X$) của SmartShield v2.0. Để tối ưu hóa hiệu năng tính toán và khả năng chặn đứng rủi ro, toàn bộ các biến độc lập được cấu trúc hóa theo từng tầng của **Phễu Sàng Lọc (Filtering Funnel)**. Việc phân cấp này giúp tối thiểu hóa thời gian tính toán cho các giao dịch hợp lệ và tập trung tài nguyên xử lý chuyên sâu cho các giao dịch có độ nghi ngờ cao.

---

## 1. 📂 Phân Cấp Đặc Trưng Theo Từng Giai Đoạn Phễu Sàng Lọc

Bộ đặc trưng được phân chia làm 3 nhóm chính tương ứng với 3 tầng lọc của phễu:

```
[Raw User/Txn Data]
        │
        ▼ (Stage 1: Top of Funnel)
┌────────────────────────────────────────────────────────┐
│ Onboarding eKYC Features (Static & GPS Distance)       │ ──► Phê duyệt danh tính & eKYC
└────────────────────────────────────────────────────────┘
        │
        ▼ (Stage 2: Middle of Funnel)
┌────────────────────────────────────────────────────────┐
│ Behavioral Dynamics & Portfolio Features               │ ──► Phát hiện chiếm đoạt (ATO) & Bust-Out
└────────────────────────────────────────────────────────┘
        │
        ▼ (Stage 3: Bottom of Funnel)
┌────────────────────────────────────────────────────────┐
│ Target Framework Labels & Continuous Scores            │ ──► Định tuyến GenAI & Ra quyết định
└────────────────────────────────────────────────────────┘
```

---

## 2. 🛡️ Tầng 1: Đặc Trưng Sàng Lọc eKYC (Top of Funnel)

Các đặc trưng tĩnh thu thập từ thời điểm đăng ký hồ sơ khách hàng và giao dịch đầu tiên phát sinh. Mục tiêu là sàng lọc hồ sơ rác và kiểm tra tính nhất quán vị trí địa lý của chủ thẻ.

### 2.1. Tỷ Lệ Nợ trên Thu Nhập (Debt-to-Income - DTI)
* **Ý nghĩa nghiệp vụ**: Xác định năng lực tài chính nền tảng trước khi cấp tín dụng.
* **Công thức**:
  $$\text{DTI} = \frac{\text{Total Debt}}{\max(\text{Yearly Income}, 1.0)}$$

### 2.2. Khoảng Cách GPS Giao Dịch Đầu Tiên (AVS GPS Distance)
* **Ý nghĩa nghiệp vụ**: Đối soát địa lý giữa địa chỉ cư trú đăng ký lúc eKYC và tọa độ của POS phát sinh giao dịch đầu tiên. Khoảng cách quá lớn cảnh báo việc mua bán/mượn tài khoản hoặc thiết lập Synthetic ID.
* **Công thức Haversine**:
  $$d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \varphi}{2}\right) + \cos(\varphi_1)\cos(\varphi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$$
  Trong đó $R = 6371.0088\text{ km}$, $\varphi$ là vĩ độ, $\lambda$ là kinh độ.
* **Sentinel Value xử lý giao dịch Online**:
  - Giao dịch thương mại điện tử không có định vị GPS được gán giá trị đặc biệt:
    $$\text{avs\_distance\_km} = -1.0$$
  - Đi kèm chỉ báo nhị phân để mô hình tự học hành vi online:
    $$\text{is\_online\_or\_missing\_geo} = 1$$

---

## 3. 🛡️ Tầng 2: Đặc Trưng Hành Vi Dòng Tiền & Đa Thẻ (Middle of Funnel)

Các đặc trưng động đo lường gia tốc dòng tiền, sự tích tụ rủi ro và các cờ ngụy trang tín dụng để phát hiện ATO và Bust-Out.

### 3.1. Độ Lệch Chi Tiêu Đa Thẻ (Card Spending Skewness)
* **Ý nghĩa nghiệp vụ**: Phát hiện hành vi dồn toàn bộ hạn mức thấu chi vào một thẻ đơn lẻ của nhóm tội phạm nuôi điểm tín dụng FICO ảo.
* **Công thức**:
  $$\text{Card Spending Skewness} = \frac{\text{Spend}_{\text{Max Card}}}{\sum_{i} \text{Spend}_i}$$

### 3.2. Tỷ Lệ Thâm Dụng Hạn Mức Toàn Diện (Portfolio Utilization)
* **Ý nghĩa nghiệp vụ**: Tỷ số thấu chi tổng hợp trên toàn bộ hạn mức tín dụng được cấp.
* **Công thức**:
  $$\text{Portfolio Utilization} = \frac{\sum_{i} \text{Spend}_{30\text{d}, i}}{\sum_{i} \text{Credit Limit}_i}$$

### 3.3. Cờ Ngụy Trang Tín Dụng (Credit Camouflage Flag)
* **Ý nghĩa nghiệp vụ**: Nhận diện thông minh hành vi ngụy trang thấu chi thầm lặng (FICO cao nhưng max utilization 1 thẻ đơn lẻ > 95% trong khi tổng portfolio utilization < 20%).
* **Công thức logic**:
  $$\text{Credit Camouflage} = \mathbb{1}\left[\max(\text{Card Util}_i) > 95\% \cap \text{Portfolio Util} < 20\%\right]$$

### 3.4. Toán Tử Gia Tốc Rủi Ro (Dynamic Velocity Features)
* **Ý nghĩa nghiệp vụ**: Tốc độ đột biến về số lần giao dịch hoặc tần suất lỗi trong cửa sổ ngắn (7 ngày) so với cửa sổ dài (30 ngày) có shift(1) để chống rò rỉ.
* **Công thức**:
  $$\text{rolling\_velocity\_7\_30} = \frac{\text{rolling\_tx\_cnt\_7d} \times 4.0}{\max(\text{rolling\_tx\_cnt\_30d}, 1.0)}$$
  $$\text{error\_velocity\_7\_30} = \frac{\text{rolling\_error\_cnt\_7d} \times 4.0}{\max(\text{rolling\_error\_cnt\_30d}, 1.0)}$$

---

## 4. 🛡️ Tầng 3: Nhãn Mục Tiêu Phục Vụ Quyết Định (Bottom of Funnel)

Các nhãn mục tiêu xác định đầu ra của hệ thống để định tuyến GenAI hoặc ra quyết định khóa/mở thẻ:
* **target_fw1**: Sự kiện gian lận giao dịch/ATO xảy ra trong tương lai (H2/2024).
* **target_fw2**: Rủi ro nợ xấu thấu chi hạn mức xảy ra trong tương lai (H2/2024).
* **target_fw3 (Hybrid Score)**: Kết hợp đồng thời sự kiện ATO hoặc thấu chi quá hạn.
* **target_fw4 (Continuous Expected Loss Score)**: Điểm số rủi ro tổn thất kỳ vọng liên tục chạy từ 0 đến 100 phục vụ phân phối cho GenAI Router:
  $$\text{Target FW4} = 0.4 \times \text{Max Util Future} + 0.3 \times \text{Insufficient Bal Count} + 0.3 \times \text{ATO Error Count}$$
