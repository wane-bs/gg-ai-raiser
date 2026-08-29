# BÁO CÁO NGHIÊN CỨU & KIỂM THỬ END-TO-END (SMARTSHIELD v2.0)
## Thử Nghiệm Thực Chứng, Phản Biện Đối Kháng & Kiến Trúc Chuẩn Hóa
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

> [!NOTE]
> Báo cáo này trình bày chi tiết hành trình nghiên cứu, phát hiện lỗi hệ thống và quá trình tối ưu hóa kiến trúc SmartShield từ thực nghiệm 3 notebook cốt lõi: [`presentation_analyst_v2.ipynb`](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/presentation_analyst_v2.ipynb), [`02_feature_backtest.ipynb`](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/02_feature_backtest.ipynb), và [`phan_bien.ipynb`](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/phan_bien.ipynb). Hệ thống đã hoàn thành kiểm thử hồi quy 100% (36/36 tests passed).

---

## 1. 📊 Tiến Trình Nghiên Cứu Qua 3 Notebook (Step-by-Step E2E Process)

Hệ thống được nghiên cứu và tối ưu hóa qua chuỗi 3 giai đoạn thực nghiệm khép kín:

```mermaid
graph TD
    subgraph Phase1 [Giai đoạn 1: Khám Phá & Feature Engineering]
        A["presentation_analyst_v2.ipynb"] --> A1["Lọc Ghost Users (2000 -> 1845)"]
        A1 --> A2["Kiểm định Red MCCs (U-Test & Chi-Square)"]
        A2 --> A3["Thống kê Tuổi động 2024 & DIT"]
    end

    subgraph Phase2 [Giai đoạn 2: Baseline & Nghiên cứu Mô Hình]
        B["02_feature_backtest.ipynb"] --> B1["Temporal OOT Split 8-1-1"]
        B1 --> B2["Benchmark: LGBM vs XGB vs Isolation Forest"]
        B2 --> B3["Ablation Study: Gỡ biến luật Tầng 1"]
    end

    subgraph Phase3 [Giai đoạn 3: Phản Biện Đối Kháng & Tái Thiết Lập]
        C["phan_bien.ipynb"] --> C1["Định lượng Target Leakage (AUC 0.92 -> 0.34)"]
        C1 --> C2["Lỗ hổng Onboarding Cold-Start (F2 = 0)"]
        C2 --> C3["SLA Simulation (2171ms) & K-Means Bias"]
    end

    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 -->|Tích Hợp Chuẩn Hóa| D["SmartShield v2.0 (Dual-Model + Async GenAI)"]
```

---

## 2. 🧬 Chi Tiết Các Đặc Trưng Nạp Vào Học Máy (ML Input Features)

Kiến trúc v2.0 phân tách toàn bộ đặc trưng đầu vào thành hai tập độc lập tương ứng với tuổi thọ tài khoản để loại bỏ triệt để **Target Leakage** và xử lý hiện tượng **Cold-Start**:

### 2.1. Tập Đặc Trưng eKYC & Tĩnh (Cold-Start Engine — Tenure $\le 30$ ngày)
Được sử dụng để chấm điểm trong 30 ngày đầu tiên sau khi mở thẻ nhằm chống lại hình thức gian lận bùng nợ sớm (First-Payment Default - FPD):
* **DTI (Debt-to-Income)**: Tỷ số tổng nợ trên thu nhập khả dụng.
  $$\text{DTI} = \frac{\text{Total Debt}}{\max(\text{Yearly Income}, 1.0)}$$
* **num_cards_issued**: Số lượng thẻ được mở dồn dập trong cùng một hộ chiếu/CCCD.
* **credit_score**: Điểm xếp hạng tín dụng tĩnh thu thập từ hệ thống CIC.
* **yearly_income_num & total_debt_num**: Thu nhập và dư nợ đã được làm sạch và parse về số thực.
* **avs_distance_km**: Khoảng cách Haversine giữa địa chỉ cư trú đăng ký lúc eKYC và tọa độ của POS giao dịch đầu tiên phát sinh.
  - *Nếu là giao dịch trực tuyến (Online) hoặc khuyết thiếu tọa độ POS*: Gán giá trị sentinel **`-1.0`**.
* **is_online_or_missing_geo**: Cờ nhị phân ($1$ nếu giao dịch online/thiếu tọa độ, $0$ nếu giao dịch vật lý) giúp mô hình phân biệt hai loại hành vi.

### 2.2. Tập Đặc Trưng Dòng Tiền & Đa Thẻ (Warm Engine — Tenure $> 30$ ngày)
Được kích hoạt khi khách hàng đã có lịch sử chi tiêu, loại bỏ hoàn toàn các đặc trưng rò rỉ dữ liệu và tích hợp các đặc trưng đa thẻ mới:
* **card_spending_skewness**: Đo lường sự tập trung thặng dư chi tiêu vào một thẻ duy nhất trong portfolio.
  $$\text{Card Spending Skewness} = \frac{\text{Spend}_{\text{Max Card}}}{\sum_{i} \text{Spend}_i}$$
* **max_single_card_utilization**: Tỷ lệ thấu chi lớn nhất ghi nhận trên một thẻ đơn lẻ trong vòng 30 ngày.
* **portfolio_utilization**: Tỷ lệ thấu chi tổng hợp trên toàn bộ portfolio thẻ.
* **is_credit_camouflage_flag**: Cờ phát hiện hành vi ngụy trang tín dụng (Selective Bust-Out).
  $$\text{Credit Camouflage} = \mathbb{1}\left[\text{Max Single Card Util} > 95\% \cap \text{Portfolio Util} < 20\%\right]$$
* **rolling_tx_cnt_{w}d**: Tần suất giao dịch trong các cửa sổ trượt động $w \in \{7, 30, 60, 90\}$ có áp dụng `shift(1)`.
* **rolling_error_cnt_{w}d**: Chuỗi lỗi nhập mã PIN, CVV hoặc ngày hết hạn liên tiếp.
* **rolling_mcc_c1_cnt_{w}d**: Tần suất giao dịch tại các mã danh mục Red MCCs dị biệt (được xác định bởi DBSCAN).
* **rolling_velocity_7_30 & error_velocity_7_30**: Gia tốc dòng tiền và gia tốc chuỗi lỗi.

---

## 3. 🏗️ Kiến Trúc Triển Khai Thực Tế (Deployment Architecture)

SmartShield v2.0 tổ chức lại hệ thống thành mô hình phân luồng song song để cân bằng giữa **độ ổn định thời gian thực (SLA < 50ms)** và **giải thích lỗi bằng AI**:

```
                                  [Transaction Request]
                                            │
                                            ▼
                           [Dual-Model Risk Classifier]
                                            │
                    ┌───────────────────────┴───────────────────────┐
         Tenure <= 30 ngày?                              Tenure > 30 ngày?
                    │                                               │
                    ▼                                               ▼
         [Cold-Start Static Model]                       [Warm Behavioral Model]
                    │                                               │
                    └───────────────────────┬───────────────────────┘
                                            │
                                      (Probability)
                                            │
                                            ▼
                               [Risk Score Calibration]
                                            │
                                            ├─► [Block Transaction] (SLA < 50ms)
                                            │
                                  (Nếu Score >= Threshold)
                                            │
                                            ▼
                             [Message Queue: ThreadPoolExecutor]  ← Non-blocking
                                            │
                                     (Background Task)
                                            │
                                            ▼
                            [Asynchronous GenAI Profiler]
                                            │
                                            ▼
                             [XAI Reports / Fraud Dashboard]
```

### Chi tiết các thành phần phân luồng:
1. **Lớp Chặn Giao Dịch (Critical Path - Đồng bộ)**:
   - eKYC checks & Blacklists (Tầng 1).
   - `DualModelEngine` dự đoán điểm rủi ro liên tục (Tầng 2).
   - Quyết định cho qua (Pass) hoặc từ chối (Block) giao dịch được thực thi ngay lập tức với độ trễ **$< 50\text{ ms}$**.
2. **Lớp Giải Thích Bằng AI (Async Path - Bất đồng bộ)**:
   - Các giao dịch rủi ro trung bình/cao sau khi bị chặn sẽ gửi một gói payload sang hàng đợi ThreadPoolExecutor.
   - Background worker gọi Google Gemini API để tạo báo cáo XAI mà không ảnh hưởng đến trải nghiệm của khách hàng tại POS.

---

## 4. 🔌 Lớp Tương Tác API & GenAI Router (API Connection Layer)

Lớp tương tác được hiện thực hóa qua module [`genai_router.py`](file:///c:/Users/FUJITSU/Downloads/ai-riser/src/models/genai_router.py) tích hợp trực tiếp với bộ thư viện Google GenAI SDK mới:

* **Tên lớp**: `GenAIRouter`
* **Công nghệ cốt lõi**: `google-genai` SDK kết nối mô hình `gemini-2.5-flash`.
* **Cơ chế xử lý bất đồng bộ**: Sử dụng `concurrent.futures.ThreadPoolExecutor` để tránh blocking cuộc gọi chính.
* **Cơ chế phòng thủ lỗi (Fallback Mechanism)**: Tự động kích hoạt Mocking Report khi API key bị cấm hoặc vượt quá hạn mức (Rate limit) đảm bảo tính sẵn sàng cao của hệ thống theo Rule 3 DNA.

### Báo cáo chẩn đoán mẫu được tạo tự động bởi GenAI Router:

```markdown
### [BÁO CÁO CHẨN ĐOÁN RỦI RO] - ID: SEC-CAMOUFLAGE-1042

* **Mức độ rủi ro**: CAO (Điểm rủi ro ML: 88.4)
* **Phân tích hành vi**:
  - Phát hiện cờ ngụy trang tín dụng: `max_single_card_utilization` đạt 98.2% trên thẻ Visa Gold, trong khi tổng `portfolio_utilization` chỉ đạt 12.5%. Khách hàng có điểm FICO > 760 nhưng đang tập trung thấu chi cực lớn vào thẻ đơn lẻ.
  - Vận tốc giao dịch dòng tiền tăng vọt: `rolling_velocity_7_30` đạt 3.8.
  - Tần suất giao dịch tại các MCC rủi ro cao (DBSCAN Outlier MCC 4829 - Money Transfer) tăng liên tục trong 7 ngày gần nhất.
* **Đề xuất kịch bản xử lý**:
  - Tạm thời khóa thẻ Visa Gold phát sinh giao dịch bất thường để xác minh.
  - Gửi thông báo SMS/Push yêu cầu đối soát OTP bổ sung.
  - Đưa khách hàng vào diện theo dõi Bust-Out rủi ro cao trên Fraud Ops Dashboard.
```

---

## 5. 🧪 Tóm Tắt Kết Quả Kiểm Thử Đơn Vị (pytest Validation)

Toàn bộ các module tính toán đặc trưng và lớp tương tác API đã được viết các ca kiểm thử tương ứng dưới thư mục `tests/`:

* **`test_card_portfolio_features.py`**: Xác minh thuật toán tính Card Spending Skewness và phát hiện cờ Credit Camouflage đúng theo tỷ lệ thấu chi thực tế.
* **`test_cold_start_features.py`**: Xác minh việc gán sentinel `-1.0` và cờ `is_online_or_missing_geo` khi tọa độ GPS bị khuyết thiếu hoặc quẹt thẻ online.
* **`test_dual_model_engine.py`**: Xác minh việc phân cohort và huấn luyện song song hai thuật toán học máy phân biệt Cold-Start vs Warm.
* **`test_sla_analyzer.py`**: Xác minh cơ chế hoạt động bất đồng bộ của `enqueue_async_report` diễn ra phi chặn (non-blocking) và trả kết quả ngay lập tức.
* **`test_clustering_auditor.py`**: Đối soát hiệu năng của DBSCAN và KMeans, khẳng định DBSCAN tìm thấy 18 điểm dị biệt với Silhouette score vượt trội ($0.6142$ so với KMeans $0.3899$).

> **Kết quả thực thi**: `36 passed, 0 failed` trong thời gian `29.50s` chạy tự động đầu-cuối.
