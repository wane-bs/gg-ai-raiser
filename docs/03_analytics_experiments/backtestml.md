# Đặc Tả 3 Khung Phân Loại Rủi Ro & Chiến Lược Thực Nghiệm Backtest ML
## SmartShield Predictive Risk Frameworks

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Chủ đề**: Machine Learning Benchmarking & Data Splitting Strategies (User Time vs Txn Time)

---

Dựa trên đặc tính dữ liệu sau khi làm sạch (1,845 khách hàng, 142,782 giao dịch sạch, các tín hiệu đòn bẩy DTI, chuỗi lỗi giao dịch, mã ngành rủi ro cao và vận tốc không gian), dưới đây là **3 khung logic phân loại (Classification Frameworks)** được thiết kế theo 3 góc nhìn bài toán khác nhau.

Mỗi khung đều có cấu trúc nhãn mục tiêu cụ thể để bạn dễ dàng đưa vào so sánh thực nghiệm giữa **Phân loại (Classification)**, **Hồi quy (Regression)** và **Phân cụm (Clustering)**.

---

## Gợi Ý 1: Khung Phân Tầng Rủi Ro & Dấu Hiệu Trốn Nợ (Early-Warning & Evader Framework)

Khung này tiếp cận theo chuẩn **Hệ thống Cảnh báo Sớm (EWS)** trong ngân hàng bán lẻ, phân loại khách hàng thành 3 nhóm rõ rệt dựa trên việc kết hợp giữa sức khỏe tài chính tĩnh và hành vi động.

### 1. Danh Mục Nhãn Phân Loại (3 Classes)

* 🟢 **Low Risk (Bình thường / Ổn định):** * $\text{DTI} \le 1.5$, $\text{Credit Utilization} \le 50\%$.


* Không có lỗi `Insufficient Balance`, không có giao dịch lệch vùng/bất thường.




* 🟡 **Medium Risk (Cảnh báo sớm / Bẫy nợ - Distress):** * $1.5 < \text{DTI} \le 3.0$ hoặc $\text{Credit Utilization} \in (50\%, 85\%]$.


* Xuất hiện 1–2 lần lỗi `Insufficient Balance` hoặc có tỷ trọng chi tiêu nhẹ vào MCC giải trí/nhạy cảm (5813, 5921).




* 🔴 **High Risk / Debt Evader (Nguy cơ vỡ nợ / Trốn nợ):**
* 
$\text{Credit Utilization} > 85\%$ hoặc $\text{DTI} > 3.0$.


* Xuất hiện chuỗi lỗi `Insufficient Balance` $\ge 3$ lần , hoặc tập trung $\ge 40\%$ dòng tiền vào nhóm MCC đỏ (4829 - Rút tiền, 5094 - Vàng bạc, 7995 - Cờ bạc) , hoặc có tỷ lệ giao dịch ngoài tỉnh (`is_out_of_state`) $> 80\%$.





### 2. Thiết Kế Thử Nghiệm Backtest

| Phương pháp | Thiết lập bài toán | Mô hình đề xuất | Metric đánh giá |
| --- | --- | --- | --- |
| **Supervised Classification** | Phân loại 3 lớp (Multiclass) hoặc nhị phân (High vs Others) 

 | LightGBM, XGBoost, CatBoost 

 | PR-AUC, $F_2\text{-Score}$ (ưu tiên bắt đúng High Risk), Macro F1 

 |
| **Unsupervised Clustering** | Gom cụm 3 nhóm tự nhiên xem có phân tách đúng 3 tầng rủi ro không | K-Means, Agglomerative, GMM | Silhouette Score, Davies-Bouldin Index, Purity Score |
| **Regression (Proxy)** | Dự báo xác suất vỡ nợ $\text{PD} \in [0, 1]$ 

 | Logistic Regression, Ridge, TabNet 

 | Brier Score, Log-loss, RMSE trên điểm xác suất |

---

## Gợi Ý 2: Khung Chỉ Số Tổn Thất Kỳ Vọng & Sức Khỏe Tài Chính (Continuous Expected Loss Framework)

Thay vì gán nhãn cứng (hard label), khung này xây dựng một **Chỉ số Rủi ro Tổng hợp liên tục (Continuous Risk Index)** mô phỏng Tổn thất kỳ vọng ($\text{Expected Loss} = \text{PD} \times \text{LGD} \times \text{EAD}$).

### 1. Công Thức Xác Định Biến Mục Tiêu Liên Tục ($Y \in [0, 100]$)

Chỉ số rủi ro $Score_i$ của mỗi khách hàng được tổng hợp từ trọng số các rủi ro thành phần:


$$Score_i = w_1 \cdot \text{Distress\_Norm}_i + w_2 \cdot \text{Error\_Density}_i + w_3 \cdot \text{HighRisk\_MCC\_Ratio}_i + w_4 \cdot \text{Geo\_Anomaly}_i$$

* 
$\text{Distress\_Norm}$: Chuẩn hóa $(\text{DTI} \times \text{Utilization})$.


* 
$\text{Error\_Density}$: Mật độ lỗi dòng tiền (`Insufficient Balance` / tổng giao dịch).


* 
$\text{HighRisk\_MCC\_Ratio}$: Tỷ lệ chi tiêu vào MCC 4829, 5094, 7995.


* 
$\text{Geo\_Anomaly}$: Tỷ lệ khoảng cách di chuyển bất thường / quẹt thẻ lệch ZIP.



### 2. Thiết Kế Thử Nghiệm Backtest

| Phương pháp | Thiết lập bài toán | Mô hình đề xuất | Metric đánh giá |
| --- | --- | --- | --- |
| **Regression (Trọng tâm)** | Dự báo trực tiếp giá trị rủi ro liên tục $Score_i \in [0, 100]$ | Ridge/Lasso, Random Forest Regressor, LightGBM Regressor | $R^2$, MAE, RMSE, Spearman Rank Correlation |
| **Discretized Classification** | Chia $Score$ thành các bins phân vị (Ví dụ: $<30$: Thấp, $30-70$: Trung bình, $>70$: Cao) | Random Forest, XGBoost | Cohen’s Kappa, Weighted F1-Score |
| **Clustering** | Gom cụm trên toàn bộ không gian đặc trưng xem khoảng cách cụm có tương đồng với dải điểm $Score$ | HDBSCAN, Gaussian Mixture Models (GMM) | Adjusted Rand Index (ARI) so với phân vị $Score$ |

---

## Gợi Ý 3: Khung Chân Dung Hành Vi & Bất Thường Đa Chiều (Behavioral Archetypes & Anomaly Detection)

Khung logic này không định kiến trước nhãn tốt/xấu, mà phân loại khách hàng dựa trên **Chân dung hành vi thực tế (Behavioral Personas)** và **Mức độ dị biệt (Anomaly Degree)**.

### 1. Danh Mục Phân Khúc Hành Vi (4 Archetypes)

1. 
**Chi tiêu Tiêu chuẩn (Standard Consumers):** Chi tiêu rải đều ở siêu thị, ăn uống, tiện ích; không có lỗi số dư; không dịch chuyển xa.


2. 
**Tín dụng Căng thẳng (Cash-Strapped Transactors):** Thu nhập trung bình - thấp, tần suất lỗi `Insufficient Balance` cao, chạm trần hạn mức thẻ.


3. 
**Tẩu tán & Dòng tiền Nhạy cảm (Liquidity Siphoners):** Chi tiêu đột biến vào tiệm vàng bạc (MCC 5094) hoặc rút tiền/chuyển tiền gấp (MCC 4829), sử dụng thẻ sát hạn mức.


4. 
**Dị biệt Không gian & Kỹ thuật (Geospatial & Security Outliers):** Phát sinh vận tốc di chuyển bất thường ($v > 100\text{ km/h}$), lỗi AVS (`Bad Zipcode`), hoặc sai thông tin xác thực (`Bad PIN/CVV`).



### 2. Thiết Kế Thử Nghiệm Backtest

| Phương pháp | Thiết lập bài toán | Mô hình đề xuất | Metric đánh giá |
| --- | --- | --- | --- |
| **Clustering (Trọng tâm)** | Tự động khám phá 4 cụm hành vi tự nhiên trong không gian đặc trưng | K-Means++, Spectral Clustering, Autoencoder + K-Means 

 | Silhouette Score, Calinski-Harabasz, Cụm phân tích trực quan PCA/t-SNE |
| **Anomaly Detection (Unsupervised)** | Tính Anomaly Score để lọc Top 5% khách hàng bất thường nhất | Isolation Forest, Local Outlier Factor (LOF), One-Class SVM 

 | ROC-AUC (so với tập dị biệt giả lập), Precision@K |
| **Pseudo-label Classification** | Lấy nhãn cụm từ bước Clustering làm nhãn mục tiêu cho bài toán phân loại có giám sát | LightGBM, Multi-layer Perceptron (MLP) 

 | Cross-Entropy Loss, Confusion Matrix Stability |

---

## Tóm Tắt Khuyến Nghị Chiến Lược Thử Nghiệm

```
[Cleaned Dataset: 1,845 Users x Features Matrix]
                     │
     ┌───────────────┼────────────────┐
     ▼               ▼                ▼
[Khung 1: EWS Risk] [Khung 2: Score] [Khung 3: Archetypes]
 (Classification)     (Regression)     (Clustering/Anomaly)
     │               │                │
     └───────────────┼────────────────┘
                     ▼
  [Benchmark & Backtest Comparison]
   • Accuracy / PR-AUC (Classification)
   • RMSE / Rank Correlation (Regression)
   • Silhouette / Cluster Purity (Clustering)

```

* 
**Khởi đầu nhanh nhất:** Nên bắt đầu với **Gợi ý 1** vì bộ quy tắc nghiệp vụ rõ ràng, dễ tích hợp với SHAP để giải thích cho Gemini API.


* 
**So sánh đa phương pháp:** Sử dụng song song **Gợi ý 1** (cho Classification) và **Gợi ý 3** (cho Clustering/Anomaly Detection) để đối chiếu xem các cụm tự nhiên của học không giám sát có trùng khớp với nhãn nghiệp vụ bạn định nghĩa hay không.