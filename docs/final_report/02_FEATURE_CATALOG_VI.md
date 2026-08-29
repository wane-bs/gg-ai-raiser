<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](02_FEATURE_CATALOG.md)**

</div>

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

### 2.2. Chỉ báo Giao dịch trực tuyến hoặc thiếu GPS (Onboarding Geo Indicator)
* **Ý nghĩa nghiệp vụ**: Các giao dịch thương mại điện tử không có định vị GPS hoặc các giao dịch thiếu tọa độ chính xác được gắn nhãn nhị phân để mô hình tự học hành vi trực tuyến và phát hiện bất thường lúc onboarding.
* **Công thức logic**:
  $$\text{is\_online\_or\_missing\_geo} = 1$$
* **Lưu ý kiểm định thực chứng (Data Audit)**: 
  > [!NOTE]
  > Đặc trưng khoảng cách thực tế `avs_distance_km` ban đầu được đề xuất nhưng qua kiểm định chéo thực chứng cho thấy tỷ lệ khuyết tọa độ thực tế của merchant lên đến 99.99% (chỉ có 11 giao dịch khớp ZIP thực tế). Hệ thống điền khuyết tự động bằng cách gán tọa độ nhà của khách hàng khiến khoảng cách luôn luôn bằng `0.0` hoặc `-1.0`. Do đó, đặc trưng này đã bị loại bỏ hoàn toàn khỏi bộ đặc trưng huấn luyện thực tế của LightGBM để tránh nhiễu mô hình.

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
