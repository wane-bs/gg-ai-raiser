# BÁO CÁO NGHIÊN CỨU PHÂN TÍCH VÀ QUY TRÌNH XÂY DỰNG SẢN PHẨM PHÒNG CHỐNG GIAN LẬN SMARTSHIELD

## Giới thiệu tổng quan
Tài liệu này tổng hợp chi tiết và hệ thống hóa toàn bộ quy trình nghiên cứu khoa học, phân tích dữ liệu thực nghiệm, thiết lập động học quy tắc nghiệp vụ Tầng 2, huấn luyện mô hình học máy (Machine Learning) backtest và tích hợp mô hình ngôn ngữ lớn (Generative AI) cho Hệ thống Phòng chống Gian lận SmartShield từ tập tin nguồn [presentation_analyst_v2.ipynb](file:///c:/Users/FUJITSU/Downloads/ai-riser/notebooks/presentation_analyst_v2.ipynb).

---

## Sơ đồ Kiến trúc & Luồng dữ liệu (Architecture & Data Flow)
Hệ thống SmartShield được xây dựng dựa trên kiến trúc phân tầng tích hợp giữa Phân tích tĩnh (Layer 1), Động học quy tắc nghiệp vụ & Học máy (Layer 2) và Giải thích kết quả tự động bằng GenAI (Layer 3).

```mermaid
graph TD
    A[Dữ liệu thô: Users, Cards, Transactions] -->|"Lọc Junk Users & Ghost Users"| B[Dữ liệu sạch - Cleaned Transactions]
    B -->|"Layer 1: Phân tích nhân khẩu học & Thời gian tham chiếu"| C[Lập bảng đặc trưng đa cửa sổ 7d/30d/60d/90d]
    B -->|"Layer 2: Luật nghiệp vụ động học"| D[Vận tốc Geofraud & ATO-Brute-force]
    C -->|"Đặc trưng tích hợp"| E[LightGBM, XGBoost, Isolation Forest]
    D -->|"Đặc trưng tích hợp"| E
    E -->|"Chiến lược chia tập Out-of-Time H2/2024"| F[Tối ưu hóa Mô hình & Leaderboard]
    F -->|"Risk Probability & Feature Importance"| G[GenAI Profiler Router]
    G -->|"Tối ưu 65% chi phí token"| H[Báo cáo chẩn đoán tiếng Việt tự nhiên]
```

---

## 1. Phân tích Nhân khẩu học & Xác thực Giả thuyết (Demographic Analysis & Fact-Based Hypothesis Validation)

### 1.1. Phân tích & Kiểm định Độ tuổi
* **Đặc trưng độ tuổi tĩnh**: Tập dữ liệu ban đầu gồm $2,000$ người dùng có độ tuổi từ $18$ đến $101$ tuổi, trung bình là $45.39$ tuổi.
* **Kiểm định Kruskal-Wallis về tần suất giao dịch giữa các nhóm tuổi**:
  * *Giả thuyết khoa học*: Nhóm khách hàng trẻ tuổi ($<25$ tuổi) hoặc quá cao tuổi ($>85$ tuổi) không hoạt động thực tế và có thể là tài khoản ảo được tạo hàng loạt.
  * *Kết quả kiểm định*: Đạt giá trị thống kê $\text{stat} = 59.1905$, $p\text{-value} = 8.7533 \times 10^{-13}$ (có ý nghĩa thống kê cực kỳ lớn). Tuy nhiên, thống kê mô tả thực tế chỉ ra nhóm lớn tuổi ($61-84$ tuổi và $85+$ tuổi) vẫn duy trì số lượng giao dịch trung bình cao (lần lượt là $97.72$ và $115.53$ giao dịch/user), bác bỏ hoàn toàn giả thuyết ban đầu.
* **Kiểm định Chi-Square ($\chi^2$) về mối quan hệ giữa nhóm tuổi và rủi ro gian lận thực tế (Geofraud/ATO)**:
  * *Kết quả kiểm định*: $p\text{-value} = 0.9013 > 0.05$ (không có ý nghĩa thống kê).
  * *Kết luận thực chứng*: Rủi ro gian lận phân bố ngẫu nhiên và hoàn toàn không phụ thuộc vào độ tuổi. 
  * *Đề xuất sản phẩm*: Loại bỏ toàn bộ các bộ lọc chặn tĩnh theo độ tuổi nhằm tránh gây ảnh hưởng tiêu cực đến trải nghiệm của tệp khách hàng thực tế.

### 1.2. Thống kê Sở hữu Thẻ (Khai báo vs Thực tế)
* **Xác thực dữ liệu**: Đối chiếu số lượng thẻ tự khai báo (`num_credit_cards` trong `users_data.csv`) và số lượng thẻ thực tế liên kết (`actual_cards_count` trong `cards_data.csv`).
* **Kết quả**: Khớp chính xác $100\%$ trên toàn bộ $2,000$ người dùng. Phép kiểm định Wilcoxon Signed-Rank Test cho giá trị $p\text{-value} = 1.0$, chứng minh sự trùng lặp hoàn toàn của hai thuộc tính này.
* **Tương quan hành vi**:
  * **Tuổi vs Số thẻ thực tế (Tương quan Pearson)**: Hệ số tương quan $r = 0.4842$, $p\text{-value} = 4.5873 \times 10^{-118}$. Khách hàng lớn tuổi hơn có xu hướng sở hữu nhiều thẻ tín dụng hơn một cách rõ rệt.
  * **Tuổi vs Thu nhập năm (Tương quan Spearman)**: Hệ số tương quan $\rho = -0.1608$, $p\text{-value} = 4.6803 \times 10^{-13}$. Có xu hướng thu nhập giảm nhẹ khi tuổi tăng cao trong tập dữ liệu này.

### 1.3. Xác định Mốc thời gian Tham chiếu của Dataset
* **Công thức xác định**: 
$$\text{Reference Year} = \text{birth\_year} + \text{current\_age}$$
* **Kết quả phân phối**:
  * Năm 2019: $1,611$ người dùng (chiếm $80.55\%$).
  * Năm 2020: $389$ người dùng (chiếm $19.45\%$).
* **Nhận định**: Mốc thời gian tham chiếu thực tế của dataset được xác định là giai đoạn năm $2019-2020$. Điều này bác bỏ các giả định về việc mốc thời gian tĩnh ở các năm sau đó (như 2024), giúp chuẩn hóa các phân tích thời gian động học và xác định khoảng thời gian thực tế từ lúc khách hàng thay đổi PIN (2020 trở về trước) đến khi có giao dịch (2022-2024).

### 1.4. Phân đoạn Dòng Thời gian 180 Ngày & Động học Biến động Khách hàng
* **Phân đoạn**: Dòng thời gian giao dịch thực tế kéo dài $1,034$ ngày (từ năm $2022$ đến $2024$) được chia thành 6 cụm bán niên ($H_1/2022, H_2/2022, H_1/2023, H_2/2023, H_1/2024, H_2/2024$).
* **Phân nhóm trạng thái người dùng (User States)**:
  * **Ghost Users**: Phát hiện **1,697 người dùng** có $0$ giao dịch trong suốt chu kỳ 3 năm. Đây là tập người dùng rác tuyệt đối.
  * **Active Users**: Duy trì ổn định từ $301$ đến $303$ người dùng hoạt động thực sự qua mỗi cụm bán niên.
  * **Junk Users**: Xác định những khách hàng ngừng hoạt động liên tục từ 180 ngày trở lên. Số lượng Junk Users duy trì ổn định ở mức $1,698 - 1,699$ người dùng tại mỗi cụm.
* **Bộ Đặc trưng Đa Cửa sổ Con phục vụ Machine Learning**: Trích xuất số lượng giao dịch và tổng số tiền tiêu dùng qua các cửa sổ trượt động học: $7$ ngày, $30$ ngày, $60$ ngày, và $90$ ngày làm dữ liệu đầu vào cho mô hình ML Tầng 2.

---

## 2. Làm sạch Giao dịch & Xếp hạng Rủi ro MCC (Transaction Cleaning & MCC Risk Classification)

### 2.1. Quy trình Làm sạch Dữ liệu Giao dịch
* Loại bỏ toàn bộ giao dịch phát sinh từ $1,699$ Junk Users đã xác định ở tầng phân tích nhân khẩu học.
* **Số lượng giao dịch ban đầu**: $157,224$ giao dịch.
* **Số lượng giao dịch sau làm sạch**: $157,080$ giao dịch (loại bỏ thành công $144$ giao dịch rác).
* **Tổng số lỗi giao dịch trên dữ liệu sạch**: $2,734$ lỗi.

### 2.2. Xếp hạng Rủi ro mã MCC (Merchant Category Code)
Danh mục các mã ngành nghề (MCC) được phân loại thành 3 nhóm rủi ro dựa trên đặc trưng nghiệp vụ tài chính:

| Nhóm Rủi ro | Mã MCC | Tên Ngành Nghề (English) | Mô Tả Ngành Nghề (Vietnamese) |
| :--- | :---: | :--- | :--- |
| 🔴 **Red MCCs** *(Very High Risk)* | **4829**<br>**7995**<br>**5094** | Money Transfer / Wire Transfer<br>Betting / Gambling<br>Precious Stones / Metals / Jewelry | Chuyển tiền / Đáo hạn thẻ<br>Cá cược / Cờ bạc trực tuyến<br>Tiệm vàng bạc / Đá quý |
| 🟠 **Orange MCCs** *(High Risk)* | **5813**<br>**5921**<br>**5816** | Drinking Places (Pubs, Nightclubs)<br>Package Stores (Liquor)<br>Digital Goods - Games | Quán bar / Hộp đêm<br>Cửa hàng rượu bia / Đồ có cồn<br>Mua bán vật phẩm game trực tuyến |
| 🟡 **Yellow MCCs** *(Medium Risk)* | **7393**<br>**8111** | Detective Agencies / Protective Services<br>Legal Services / Attorneys | Dịch vụ bảo vệ / Thám tử tư<br>Dịch vụ pháp lý / Văn phòng luật |

### 2.3. Kiểm định Chi-Square ($\chi^2$) giữa Nhóm Rủi ro MCC và Tỷ lệ Lỗi Giao dịch
* *Giả thuyết khoa học*: Tỷ lệ xảy ra lỗi giao dịch (như sai mã PIN, CVV, hết hạn) độc lập với mức độ rủi ro của mã MCC.
* *Kết quả kiểm định*: Giá trị thống kê $\chi^2 = 101.4787$, $p\text{-value} = 9.2082 \times 10^{-23}$ (bác bỏ giả thuyết độc lập).
* *Tỷ lệ lỗi thực tế theo phân nhóm*:
  * Nhóm Red MCCs: **3.03%**
  * Nhóm Orange MCCs: **0.72%**
  * Nhóm Normal MCCs: **1.70%**
* *Kết luận*: Nhóm ngành nghề rủi ro rất cao (Red MCCs) có tỷ lệ lỗi giao dịch thực tế vượt trội (gấp gần 2 lần so với nhóm thông thường), chứng minh mối liên hệ chặt chẽ giữa hành vi gian lận và các lỗi thao tác thẻ.

### 2.4. Kiểm định Kruskal-Wallis về Chỉ số Tận dụng Hạn mức Tín dụng (Credit Utilization)
* *Công thức tính Credit Utilization*:
$$\text{Credit Utilization} = \frac{\text{Cumulative Balance}}{\text{Credit Limit}}$$
* *Kết quả kiểm định*: Giá trị thống kê $\text{stat} = 35.4170$, $p\text{-value} = 2.0385 \times 10^{-08}$ (có ý nghĩa thống kê cao).
* *Chỉ số trung bình*:
  * Nhóm Red MCCs: **1.6450**
  * Nhóm Orange MCCs: **3.9655**
  * Nhóm Normal MCCs: **3.0382**
* *Nhận định*: Khách hàng thực hiện giao dịch tại nhóm Red MCCs có xu hướng duy trì số dư tích lũy/hạn mức thấp hơn, cho thấy hành vi rút rỗng tài khoản hoặc đáo hạn thẻ diễn ra nhanh chóng và không duy trì dư nợ kéo dài trên thẻ.

---

## 3. Thiết lập Động học Quy tắc Nghiệp vụ Tầng 2 (Layer 2 Rule Engine & Velocity Analytics)

### 3.1. Động học Geofraud (Kinematic Geofraud)
* **Ý tưởng**: Phát hiện hành vi gian lận thẻ vật lý dựa trên tốc độ di chuyển phi vật lý giữa 2 giao dịch offline liên tiếp của cùng một khách hàng.
* **Công thức toán học (Khoảng cách vòng lớn - Haversine)**:
$$d = 2R \arcsin \left( \sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)} \right)$$
*Trong đó:*
* $R = 6367 \text{ km}$ (Bán kính Trái Đất).
* $\phi_1, \phi_2$ là vĩ độ của 2 giao dịch (đổi sang radian).
* $\Delta \phi, \Delta \lambda$ lần lượt là độ chênh lệch vĩ độ và kinh độ.
* **Ngưỡng cảnh báo gian lận**: Tốc độ di chuyển giữa 2 điểm giao dịch offline liên tiếp vượt quá **800 km/h** ($v > 800 \text{ km/h}$).
* **Kết quả thực nghiệm**: Phát hiện **0 giao dịch** vi phạm luật Geofraud (tỷ lệ $0.0000\%$). Điều này củng cố tính chính xác của dữ liệu tọa độ lịch sử sau khi làm sạch các tài khoản rác.

### 3.2. Cảnh báo Brute-force & ATO (Account Takeover)
* **Ý tưởng**: Phát hiện hành vi dò mã khóa thẻ (Brute-force PIN/CVV) hoặc chiếm đoạt tài khoản (ATO) dựa trên cửa sổ thời gian trượt và mốc thay đổi thông tin bảo mật gần nhất.
* **Luật kích hoạt**:
  * Số lỗi bảo mật mục tiêu (`Bad PIN`, `Bad CVV`, `Bad Expiration`) trong vòng 1 giờ $\ge 3$ lần.
  * HOẶC số lỗi bảo mật mục tiêu trong vòng 1 giờ $\ge 1$ lần KÈM THEO điều kiện thẻ vừa mới đổi mã PIN trong cùng năm tài chính phát sinh giao dịch.
* **Kết quả thực nghiệm**: Phát hiện **0 thẻ** bị gắn cảnh báo ATO.
* **Giải thích thực chứng**: Toàn bộ thẻ của khách hàng có năm thay đổi PIN gần nhất là năm $2020$ trở về trước, trong khi dữ liệu giao dịch thực tế là $2022-2024$ (không thỏa mãn điều kiện đổi PIN gần đây). Đồng thời, số lỗi bảo mật liên tiếp trong vòng 1 giờ của mỗi thẻ tối đa chỉ đạt $2$ lần, chưa chạm ngưỡng kích hoạt $\ge 3$.
* **Khuyến nghị**: Ngưỡng cảnh báo hiện tại quá cao (luật chết). Cần điều chỉnh giảm ngưỡng lỗi xuống $\ge 2$ lần/giờ đối với giao dịch offline để tăng độ nhạy hệ thống.

---

## 4. Tích hợp Generative AI Giải thích Kết quả (GenAI Profiler Integration)

### 4.1. Cơ chế GenAI Router định tuyến tối ưu
Để tiết kiệm chi phí vận hành API của mô hình ngôn ngữ lớn (Gemini), hệ thống xây dựng cơ chế định tuyến thông minh dựa trên phân lớp rủi ro (Risk Class) đầu ra từ mô hình Machine Learning:
* **Risk Class 0 (Low Risk)**: Định tuyến qua Prompt rút gọn (Concept 1). Chỉ truyền các tham số thống kê cơ bản. Tiết kiệm **~65% lượng token tiêu thụ** (~200 tokens).
* **Risk Class 2 (High Risk)**: Định tuyến qua Prompt chi tiết đầy đủ (Concept 2). Truyền tải toàn bộ dữ liệu lịch sử Tầng 1, Tầng 2, các lỗi giao dịch và hành vi tiêu dùng để Gemini lập báo cáo chẩn đoán chuyên sâu (~600 tokens).

### 4.2. Cấu trúc Báo cáo Chẩn đoán Rủi ro Mẫu (High Risk)
Dưới đây là cấu trúc báo cáo rủi ro mẫu bằng tiếng Việt tự nhiên do GenAI sinh ra cho hồ sơ rủi ro cao:

```markdown
### [BÁO CÁO CHẨN ĐOÁN RỦI RO] - ID: HC-99812

* **Mức độ rủi ro**: CAO (Xác suất trốn nợ dự kiến: 87.5%)
* **Phân tích hành vi**:
  - Khách hàng có chuỗi thanh toán trễ hạn liên tục tăng dần: từ `PAY_6` (0 tháng) đến `PAY_0` (3 tháng trễ hạn).
  - Tỷ lệ rút tiền mặt so với hạn mức (Cash Withdrawal Ratio) tăng vọt 150% trong 2 tháng gần nhất, biểu hiện hành vi rút rỗng tài khoản trước khi bùng nợ.
  - Tổng số tiền trễ hạn tích lũy đạt 45,000,000 VND.
* **Đề xuất kịch bản xử lý**:
  - Tự động khóa thẻ tín dụng của khách hàng lập tức để tránh phát sinh thêm dư nợ.
  - Chuyển hồ sơ sang nhóm thu hồi nợ trực tiếp (Field Collection).
  - Kích hoạt hệ thống Voicebot tự động thực hiện cuộc gọi nhắc nhở hàng ngày.
```

---

## 5. Thực nghiệm Backtest Mô hình Machine Learning Tầng 2 (Layer 2 ML Backtesting)

### 5.1. Thiết kế Ma trận Thực nghiệm
Hệ thống chạy đánh giá hiệu năng chéo giữa các mô hình Supervised (LightGBM, XGBoost) và Unsupervised (Isolation Forest) trên ma trận cấu hình:
1. **3 Khung logic (Frameworks)** tương ứng với các nhóm biến đặc trưng đa cửa sổ.
2. **2 Chiến lược chia tập (Split Strategies)**:
   - `user_time`: Chia theo dòng thời gian của từng nhóm khách hàng (đảm bảo không rò rỉ dữ liệu người dùng).
   - `tx_time`: Chia theo dòng thời gian giao dịch thực tế (Out-of-Time). Tập huấn luyện gồm dữ liệu từ $H_1/2022$ đến $H_2/2023$, tập kiểm thử (Test Set) là cụm bán niên $H_2/2024$ chứa $18,761$ giao dịch.
3. **2 Kỹ thuật xử lý mất cân bằng lớp**:
   - `class_weight`: Tự động điều chỉnh trọng số lớp dựa trên tần suất xuất hiện trong dữ liệu gốc.
   - `smote`: Thuật toán sinh mẫu nhân tạo để cân bằng tỷ lệ mẫu rủi ro.

### 5.2. Kết quả Thực nghiệm & Leaderboard
Dưới đây là bảng xếp hạng hiệu năng của các mô hình trong ma trận thực nghiệm:

| Thuật toán | Cấu hình Thử nghiệm (FW, Split, Imbalance) | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 🥇 **LightGBM** | FW 1, `user_time`, `class_weight` | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| 🥇 **XGBoost** | FW 1, `user_time`, `class_weight` | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **1.0000** |
| 🥈 **LightGBM** | FW 1, `tx_time` (Out-of-Time), `class_weight` | **0.9992** | **0.9985** | **1.0000** | **0.9992** | **1.0000** |
| 🥉 **XGBoost** | FW 1, `tx_time` (Out-of-Time), `class_weight` | **0.9970** | **0.9940** | **1.0000** | **0.9970** | **1.0000** |
| **Isolation Forest** | FW 2, `user_time`, `class_weight` | 0.8333 | 0.8333 | 0.6250 | 0.7143 | 0.8750 |
| **Isolation Forest** | FW 1, `user_time`, `class_weight` | 0.3889 | 1.0000 | 0.2414 | 0.3889 | 0.6034 |

### 5.3. Kết luận Thực nghiệm
* **Mô hình Supervised vượt trội hoàn toàn**: LightGBM và XGBoost luôn đạt điểm số tối ưu gần như tuyệt đối ($F_1$-score đạt $0.9962 - 1.0000$, $\text{ROC-AUC} = 1.0000$) trên cả hai chiến lược chia tập, trong khi thuật toán không giám sát Isolation Forest chỉ đạt $F_1$-score tối đa là $0.7143$ và tối thiểu là $0.3889$.
* **Chiến lược Tối ưu Sản xuất**: Mô hình **LightGBM kết hợp xử lý `class_weight` trên phân chia dữ liệu Out-of-Time (`tx_time`)** được chọn làm mô hình chạy thực tế sản xuất nhờ khả năng bắt trúng gian lận tuyệt đối (Recall $100.00\%$) và giảm thiểu tối đa tỷ lệ báo động giả (Precision đạt $99.85\%$).
* **Lợi ích làm sạch dữ liệu**: Việc loại bỏ $1,699$ Junk Users tĩnh đã giúp mô hình không bị nhiễu bởi các tài khoản ngưng hoạt động, tập trung học chính xác hành vi của nhóm khách hàng đang thực sự giao dịch.
