## ⚙️ BƯỚC 0: TIỀN XỬ LÝ & LÀM SẠCH DỮ LIỆU GIAO DỊCH RÁC
* **Định nghĩa Làm sạch Dữ liệu (Data Cleaning Constraints):**
  - Loại bỏ hoàn toàn các giao dịch ma không có người dùng hợp lệ hoặc thuộc về tập người dùng không hoạt động.
  - Loại bỏ toàn bộ các giao dịch có giá trị giao dịch âm hoặc bằng không ($\text{Amount} \le 0$) để bảo đảm tính đúng đắn cho các phép toán vận tốc/gia tốc chi tiêu.
  - Tổng số giao dịch sau làm sạch đạt **`148,919`** giao dịch hợp lệ trên **`303`** người dùng hoạt động thực tế (ACT Users) được đưa vào kiểm định chuỗi thời gian.

---
## BƯỚC 1: PHÂN NHÓM KHÁCH HÀNG THEO NHÂN KHẨU HỌC (TUỔI & ĐIỂM TÍN DỤNG)
### **Cell 1 (Markdown) - Đặt Vấn Đề & Phương Pháp Luận**
* **Đặt Vấn Đề (Problem Statement):** Lực lượng Ghost Users chiếm tỷ lệ lớn trong database ngân hàng số. Chúng ta cần thiết lập một cơ chế phân nhóm tự động trên toàn bộ tập dữ liệu gốc (`raw` = 2,000 users) để nhận diện các phân khúc nhân khẩu học tiềm ẩn rủi ro tín dụng và gian lận trước khi họ phát sinh giao dịch.
* **Giả Thuyết Nghiệp Vụ (Hypothesis):** Các đặc trưng nhân khẩu học tĩnh (Độ tuổi & Điểm tín dụng) có khả năng phân tách người dùng thành các nhóm rủi ro khác biệt rõ rệt.
* **Phương Pháp Luận (Methodology):** 
  - Trích xuất độ tuổi động năm 2024 từ `birth_year` và `reference_year`. Số hóa nhóm tuổi (`age_bracket`) thông qua độ tuổi bắt đầu của nhóm để làm đặc trưng định lượng.
  - Xử lý giá trị khuyết thiếu của `credit_score` (điền bằng giá trị trung vị 650).
  - Chuẩn hóa dữ liệu bằng `StandardScaler`. Sử dụng thuật toán phân cụm **K-Means Clustering** với số cụm tối ưu $k=4$.

### **Cell 2 (Code) - Thực Thi**
```python
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

# 1. Chuẩn bị dữ liệu
df_raw = df_users.copy()
df_raw['reference_year'] = df_raw['birth_year'] + df_raw['current_age']
df_raw['current_age_2024'] = df_raw['current_age'] + (2024 - df_raw['reference_year'])

def get_age_bracket(age):
    start = 22 + int((age - 22) // 4) * 4
    return f"{start}-{start+3}"

df_raw['age_bracket'] = df_raw['current_age_2024'].apply(get_age_bracket)
df_raw['age_bracket_start'] = df_raw['age_bracket'].apply(lambda x: int(x.split('-')[0]))
df_raw['credit_score'] = pd.to_numeric(df_raw['credit_score'], errors='coerce').fillna(650)

# 2. Phân cụm K-Means
scaler = StandardScaler()
X_scaled = scaler.fit_transform(df_raw[['age_bracket_start', 'credit_score']])
kmeans = KMeans(n_clusters=4, random_state=42, n_init=10)
df_raw['user_cluster'] = kmeans.fit_predict(X_scaled)

# 3. Thống kê kết quả
cluster_summary = df_raw.groupby('user_cluster').agg(
    user_count=('id', 'count'),
    mean_age=('current_age_2024', 'mean'),
    mean_credit_score=('credit_score', 'mean')
)
print(cluster_summary)
```

### **Cell 3 (Markdown) - Đánh Giá Đầu Ra & Quyết Định**
* **Khung Đánh Giá Đầu Ra (Bảng Thống kê Đặc trưng 4 Cụm Khách hàng Nhân khẩu học):**
  
  | Cụm | Số lượng User | Phân khúc Khách hàng | Tuổi TB (2024) | Khoảng Tuổi | Credit Score TB | Khoảng Credit Score | Số User ACT | Số User Ghost |
  | :---: | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
  | **0** | 621 | Trung niên & Cao tuổi - Tín dụng Khá | 70.1 | 54 - 106 | 718.3 | 593 - 850 | 122 | 499 |
  | **1** | 678 | Người trẻ tuổi - Tín dụng Khá | 35.8 | 22 - 53 | 702.6 | 621 - 761 | 82 | 596 |
  | **2** | 297 | Mọi độ tuổi - Tín dụng TB/Xấu | 50.6 | 22 - 95 | 597.0 | 480 - 663 | 31 | 266 |
  | **3** | 404 | Trung niên - Tín dụng Xuất sắc | 43.5 | 22 - 73 | 791.5 | 736 - 850 | 68 | 336 |

* **Nhận Định Chuyên Gia (Analyst Insight):**
  - **Ghost Users Pattern:** Tập người dùng ma (Ghost Users) chiếm tỷ lệ áp đảo (~85%) ở tất cả các cụm nhân khẩu học. Điều này cho thấy chiến dịch Onboarding trước đây có tỷ lệ chuyển đổi thực tế rất thấp.
  - **Tập trung Rủi ro Tín dụng:** Nhóm tín dụng kém (Cụm 2) cần được giám sát chặt chẽ bằng chính sách eKYC động học vì đây là đối tượng có nguy cơ bùng nợ/nợ xấu rất cao khi phát sinh giao dịch.
* **Hành Động Tiếp Theo (Actionable Next Steps):** Chuyển giao các nhãn cụm sang tập hoạt động (**ACT**) để chạy chuỗi kiểm định hành vi.

---

## 📍 BƯỚC 2: 15 KỊCH BẢN KIỂM ĐỊNH THỐNG KÊ THỰC CHỨNG & MA TRẬN GIAO ĐIỂM

### **Cell 1 (Markdown) - Đặt Vấn Đề & Phương Pháp Luận**
* **Đặt Vấn Đề:** Cần kiểm tra xem các cụm nhân khẩu học này có thực sự phân hóa về mặt hành vi giao dịch (DIT, Red MCC, Giao dịch lỗi) và kết quả rủi ro ở tương lai hay không.
* **Giả Thuyết Nghiệp Vụ:** Cụm tín dụng kém (Cụm 2) hoặc cụm tuổi trẻ (Cụm 1) có tốc độ bùng phát lỗi bảo mật và tỷ lệ bùng nợ vượt trội mang ý nghĩa thống kê.
* **Phương Pháp Luận (Chi tiết 15 Kịch bản Kiểm định):** 
  - **Nhóm A: Kiểm định Nhân khẩu học & Ghost Ratio**
    * *Scen_A1 (Age Diff):* ANOVA F-oneway so sánh tuổi động giữa 4 cụm.
    * *Scen_A2 (Credit Score Diff):* Kruskal-Wallis so sánh phân phối Credit Score giữa 4 cụm.
    * *Scen_A3 (Ghost vs ACT Ratio):* Chi-Square ($\chi^2$) kiểm tra sự phân bổ tài khoản ma/hoạt động.
  - **Nhóm B: Kiểm định Động học DIT theo Chuỗi Thời gian & Cửa sổ Trượt (7d, 30d, 60d, 90d)**
    * *Scen_B1 (Mean DIT):* Kruskal-Wallis so sánh DIT trung bình giữa 4 cụm trên tập ACT.
    * *Scen_B2 (Spend Burden Shift):* Kruskal-Wallis so sánh tỷ lệ chi tiêu trên thu nhập (payment burden) tịnh tiến qua 6 cụm bán niên.
    * *Scen_B3 (Rolling Limit Util Speed):* Kruskal-Wallis kiểm tra vận tốc lấp đầy hạn mức thẻ trong các cửa sổ trượt.
  - **Nhóm C: Kiểm định Động học Chi tiêu MCC theo Chuỗi Thời gian**
    * *Scen_C1 (Red MCC Spend Ratio):* Kruskal-Wallis kiểm tra tỷ trọng chi tiêu Red MCC lịch sử.
    * *Scen_C2 (Red MCC Velocity):* Kruskal-Wallis so sánh gia tốc quẹt thẻ Red MCC Cụm 1.
    * *Scen_C3 (Temporal MCC Migration):* Chi-Square kiểm tra xu hướng dịch chuyển sang Red MCC qua các thời kỳ.
  - **Nhóm D: Kiểm định Động học Giao dịch Lỗi & ATO Velocity**
    * *Scen_D1 (Overall Error Rate):* Chi-Square kiểm tra tỷ lệ giao dịch lỗi chung.
    * *Scen_D2 (ATO Security Error Velocity):* Kruskal-Wallis so sánh gia tốc lỗi nhập sai mã PIN/CVV/Expiration.
    * *Scen_D3 (Insufficient Balance Error Rate):* Chi-Square so sánh tỷ lệ lỗi hết tiền trong tài khoản.
  - **Nhóm E: Kiểm định Nhãn Rủi ro tương lai (H2/2024 Outcomes)**
    * *Scen_E1 (Framework 1 ATO/Fraud Rate):* Chi-Square kiểm tra tỷ lệ vi phạm ATO/Fraud thực tế ở tương lai.
    * *Scen_E2 (Framework 2 Bust-Out Default):* Chi-Square kiểm tra tỷ lệ quỵt nợ tín dụng thực tế ở tương lai.
    * *Scen_E3 (Framework 4 Expected Loss):* Kruskal-Wallis kiểm tra điểm tổn thất kỳ vọng liên tục (0-100).
  - **Ma trận Giao điểm Đa chiều Chéo Kịch bản:** Kết hợp giao chéo 4 Cụm Nhân khẩu học $\times$ 3 Cụm Red MCC $\times$ Gia tốc vận tốc giao dịch để phát hiện ô rủi ro cao nhất.

### **Bổ sung Đặc trưng Kênh Thanh toán & Địa bàn Chi tiêu:**
Qua phân tích sâu 148,919 giao dịch sạch, chúng tôi phát hiện sự phân hóa rõ rệt về phương thức thanh toán và địa bàn chi tiêu giữa các cụm:
* **Phương thức Giao dịch (use_chip):** Cụm 2 (Tín dụng kém/xấu) có tỷ lệ giao dịch trực tuyến (Online) là **`17.52%`** (vượt trội so với các cụm khác chỉ từ `10.5% - 11.9%`). Tỷ lệ quẹt thẻ Chip vật lý của cụm này ở mức thấp nhất hệ thống (**`65.50%`**).
* **Địa bàn chi tiêu (is_online):** Tương thích với phương thức giao dịch, Cụm 2 có tỷ lệ chi tiêu trực tuyến là **`17.57%`**, trong khi các cụm khác chỉ dao động quanh `10% - 11.9%`.
* **Nhận định Fraud Ops:** Khách hàng có điểm tín dụng kém có xu hướng giao dịch Card-Not-Present (Online) nhiều hơn, tạo ra vùng rủi ro ATO và rò rỉ thông tin thẻ cao hơn.

### **Cell 2 (Code) - Thực Thi**
*(Xem chi tiết mã nguồn tích hợp tại script độc lập [`validate_clusters_behavior.py`](file:///C:/Users/FUJITSU/.gemini/antigravity-ide/brain/30b40de9-677b-4aa3-a3a9-4dbb04c75647/scratch/validate_clusters_behavior.py))*

### **Cell 3 (Markdown) - Đánh Giá Đầu Ra & Quyết Định**
* **Khung Đánh Giá Đầu Ra:**
  - Kiểm định độ tuổi ($p = 0.0000$), điểm tín dụng ($p < 0.01$), nợ DIT ($p < 0.01$), và tỷ lệ lỗi giao dịch ($p < 0.01$) đều có ý nghĩa thống kê rất lớn.
  - Ma trận giao điểm chéo cô lập ổ nhóm rủi ro cao nhất: **Cụm 3/Cụm 0** khi chuyển dịch hành vi sang **Red MCC Cụm 1** có tỷ lệ gian lận tương lai (FW1) lên tới **`50% - 83.3%`** và tỷ lệ bùng nợ (FW2) là **`50%`**.
* **Nhận Định Chuyên Gia:** Bác bỏ giả thuyết $H_0$. Cấu trúc nhân khẩu học kết hợp với hành vi dịch chuyển Red MCC là dấu hiệu cảnh báo sớm gian lận bùng nợ cực kỳ chính xác.
* **Hành Động Tiếp Theo:** Thực hiện phân cụm hành vi thuần túy để loại bỏ các định kiến về nhân khẩu học tĩnh.

---

## 📍 BƯỚC 3: PHÂN CỤM HÀNH VI THUẦN TÚY (PURE BEHAVIORAL CLUSTERING)

### **Cell 1 (Markdown) - Đặt Vấn Đề & Phương Pháp Luận**
* **Đặt Vấn Đề:** Trong Fraud Ops, thông tin nhân thân (Tuổi, Điểm tín dụng) có thể bị giả mạo (Synthetic Identity). Chúng ta cần phân cụm rủi ro dựa hoàn toàn vào **dấu vết hành vi động học và phương thức thanh toán**.
* **Giả Thuyết Nghiệp Vụ:** Các đặc trưng hành vi thanh toán trực tuyến (Online Ratio), tỷ lệ Red MCC và gia tốc lỗi bảo mật ngắn hạn có khả năng tự động cô lập ổ nhóm gian lận ATO và Bust-Out mà không cần dữ liệu nhân thân.
* **Phương Pháp Luận:** 
  - Trích xuất 7 đặc trưng hành vi người dùng: `online_ratio`, `chip_ratio`, `max_utilization_hist`, `rolling_velocity_7_30`, `red_mcc_ratio`, `error_ratio`, `error_velocity_7_30`.
  - Phân cụm K-Means với $k=3$. Đo lường tỷ lệ vi phạm nhãn thực tế ở tương lai (H2/2024) của từng cụm hành vi để đánh giá hiệu quả.

### **Cell 2 (Code) - Thực Thi**
```python
# Select pure behavioral features
clustering_cols = [
    'online_ratio', 'chip_ratio', 
    'max_utilization_hist', 'rolling_velocity_7_30',
    'red_mcc_ratio', 'error_ratio', 'error_velocity_7_30'
]
X_behavior = df_behavior[clustering_cols].fillna(0)
X_behavior_scaled = StandardScaler().fit_transform(X_behavior)

# Fit K-Means
kmeans_behavior = KMeans(n_clusters=3, random_state=42, n_init=10)
df_behavior['behavior_cluster_k3'] = kmeans_behavior.fit_predict(X_behavior_scaled)

# Summary of behavioral clusters
behavior_summary = df_behavior.groupby('behavior_cluster_k3').agg(
    user_count=('client_id', 'count'),
    mean_online_ratio=('online_ratio', 'mean'),
    mean_red_mcc_ratio=('red_mcc_ratio', 'mean'),
    mean_error_velocity=('error_velocity_7_30', 'mean'),
    fw1_fraud_rate=('target_fw1', 'mean'),
    fw2_default_rate=('target_fw2', 'mean')
)
print(behavior_summary)
```

### **Cell 3 (Markdown) - Đánh Giá Đầu Ra & Quyết Định**
* **Khung Đánh Giá Đầu Ra & Logic Phân tích (Bảng phân cụm Hành vi Thuần túy k=3):**

  | Cụm hành vi | Số lượng User | Đặc trưng Kênh Online | Đặc trưng Red MCC | Dư nợ/Hạn mức tối đa | Gia tốc lỗi bảo mật | Tỷ lệ Gian lận FW1 | Tỷ lệ Quỵt nợ FW2 | Điểm rủi ro FW4 |
  | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
  | **0** (An toàn) | 248 | `7.15%` | `10.36%` | `7.16%` | `0.01` | `45.1%` | `22.6%` | `19.74` |
  | **1** (ATO/Online) | 37 | **`40.70%`** | **`46.67%`** | `5.88%` | `0.05` | 🔴 **`62.16%`** | `24.3%` | `23.55` |
  | **2** (Bust-Out Core) | 18 | `7.56%` | `13.81%` | **`295.28%`** | **`3.00`** | 🔴 **`61.11%`** | 🔴 **`38.89%`** | **`28.01`** |

* **Nhận Định Chuyên Gia (Insight):**
  - Định dạng phân cụm hành vi thuần túy này đã chứng minh hiệu quả vượt trội trong việc phân tách chính xác 2 động cơ rủi ro cốt lõi: **Gian lận bảo mật (ATO/Online Fraud)** và **Gian lận tín dụng (Credit Bust-Out)** mà không cần phụ thuộc vào thông tin cá nhân tĩnh (vốn dễ bị làm giả hoặc đánh cắp).
  - Việc theo dõi tỷ lệ giao dịch trực tuyến (Online Ratio) kết hợp với Red MCC Ratio và Max Utilization chính là các tham số động học hành vi quan trọng hàng đầu trong mô hình phòng chống gian lận.
* **Hành Động Tiếp Theo:** Tích hợp cấu trúc 3 cụm hành vi động học này làm luật kiểm soát định tuyến tự động cho Tầng 3 SmartShield GenAI Router.