# Báo cáo độc lập: Phân tích Định lượng Kết quả Backtest Tầng 2

Tài liệu này trình bày các số liệu định lượng chi tiết, kết quả đối chiếu các phương pháp và phân tích hiệu năng thực tế thu được từ quá trình kiểm định Backtest của **Tầng 2 (Continuous Behavioral Risk Engine)**.

---

## 1. Kết Quả Xác Định Ngưỡng Tĩnh (Static Baselines)

Chúng tôi đã chạy so sánh 4 phương pháp toán học để tìm ngưỡng cắt tối ưu cho 2 biến tĩnh `dit` (Debt-to-Income) và `credit_score` đối chiếu với nhãn mục tiêu hỗn hợp H2/2024:

| Phương Pháp | Ngưỡng Tối Ưu DIT | Ngưỡng Tối Ưu Credit Score | Đánh giá & Rủi ro Nghiệp Vụ |
| :--- | :---: | :---: | :--- |
| **CART Decision Tree** | **0.7774** | **687.5** | **(Khuyến nghị)** Ngưỡng tối ưu, cân bằng hoàn hảo dựa trên phân tách entropy thông tin. |
| **Youden ROC Index** | **1.3740** | **701.0** | Rất tốt, tối đa hóa khoảng cách tới đường chéo ngẫu nhiên của ROC. |
| **WoE Binning** | 0.0293 | 643.2 | Quá nhạy, dễ gây nhiễu và tăng tỷ lệ chặn nhầm (False Positive). |
| **Asymmetric Cost ($10:1$)** | 0.0000 | 850.0 | Phân loại cực đoan, chặn hầu hết người dùng gây đóng băng hoạt động. |

---

## 2. Kết Quả Đối Chiếu Hiệu Năng Giữa Các Kiến Trúc Tầng 2

Đo lường trên tập kiểm thử OOT độc lập (91 mẫu đại diện cho chuỗi H2/2024):

| Kiến Trúc Mô Hình | Precision | Recall | F2-Score (Beta=2) | PR-AUC | Khuyến khuyến nghị |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Pure Rule-Based** | 0.6923 | 0.1636 | 0.1931 | N/A | Không khuyến khích (Bỏ sót quá nhiều rủi ro biên) |
| **Pure ML Engine** | **0.7500** | 0.7636 | 0.7609 | **0.9117** | Rất mạnh, bao quát tốt các mẫu phi tuyến |
| **Hybrid 2-Tier Engine** | 0.7333 | **0.8000** | **0.7857** | N/A | **(Chọn)** Tối ưu nhất cho mục tiêu ưu tiên Recall |

### Phân tích nghiệp vụ sâu:
1. **Lý do Pure Rule-Based thất bại**: Các ngưỡng luật chuyên gia quá khắt khe khiến mô hình chỉ bắt được các ca vi phạm cực đoan, dẫn đến Recall cực kỳ thấp ($16.36\%$).
2. **Lý do Hybrid 2-Tier chiến thắng**: 
   - Rule-based lọc nhanh các ca khẩn cấp bảo vệ hệ thống tức thời.
   - Nhóm giao dịch nghi ngờ còn lại được ML quét sâu và phân loại mềm.
   - Kết quả tăng Recall lên **$80.00\%$** (chặn được 80% rủi ro thực tế) trong khi giữ tỷ lệ báo động chính xác ở mức cao **$73.33\%$**.

## 3. Bảng Xếp Hạng Đối Chiếu Các Mô Hình Học Máy (LightGBM, XGBoost, Isolation Forest)

Chúng tôi đã thực hiện huấn luyện và kiểm thử chéo toàn bộ các giải thuật học máy (Supervised & Unsupervised) trên các cửa sổ trượt động ($7\text{d}, 30\text{d}, 60\text{d}, 90\text{d}$) và các chiến lược xử lý mất cân bằng dữ liệu (SMOTE vs Class Weight). Dưới đây là bảng xếp hạng (Leaderboard) các cấu hình mô hình tốt nhất đạt chỉ số tối ưu:

| Giải Thuật | Cửa Sổ Trượt | Xử Lý Mất Cân Bằng | Precision | Recall | F2-Score | PR-AUC | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **LightGBM** | 30d | SMOTE | 0.6552 | 1.0000 | 0.9048 | 0.9470 | 0.9079 |
| **XGBoost** | 60d | Class Weight | 0.6552 | 1.0000 | 0.9048 | 0.9449 | 0.8860 |
| **XGBoost** | 30d | Class Weight | 0.6538 | 0.8947 | 0.8333 | 0.9363 | 0.8816 |
| **XGBoost** | 7d | Class Weight | 0.8000 | 0.8421 | 0.8333 | 0.9279 | 0.8553 |
| **LightGBM** | 60d | SMOTE | 0.6429 | 0.9474 | 0.8654 | 0.9275 | 0.8640 |
| **LightGBM** | 7d | SMOTE | 0.7619 | 0.8421 | 0.8247 | 0.9259 | 0.8640 |
| **XGBoost** | 30d | SMOTE | 0.8421 | 0.8421 | 0.8421 | 0.9257 | 0.8684 |
| **LightGBM** | 30d | Class Weight | 0.7500 | 0.9474 | 0.9000 | 0.9240 | 0.8640 |
| **XGBoost** | 90d | Class Weight | 0.6129 | 1.0000 | 0.8879 | 0.9058 | 0.8246 |
| **Isolation Forest** | 90d | Unsupervised | 0.8571 | 0.3158 | 0.3614 | 0.7319 | 0.6009 |
| **Isolation Forest** | 30d | Unsupervised | 0.8571 | 0.3158 | 0.3614 | 0.7288 | 0.6009 |

### Nhận định định lượng:
1. **Mô hình Supervised (LightGBM & XGBoost)**: Đạt hiệu năng cực kỳ ấn tượng với PR-AUC dao động từ **$0.90$ đến $0.94$**. Việc áp dụng SMOTE hoặc điều chỉnh tỷ lệ `scale_pos_weight` giúp mô hình tối đa hóa Recall lên tới **$100\%$** ở cửa sổ trượt trung hạn ($30\text{d}$ và $60\text{d}$).
2. **Mô hình Unsupervised (Isolation Forest)**: Mặc dù có độ chính xác Precision rất cao (**$85.71\%$**) hạn chế tối đa báo động giả, nhưng Recall lại rất thấp (chỉ khoảng **$31.58\%$**). Điều này chứng minh Isolation Forest chỉ hiệu quả như một lớp lọc bổ trợ (Anomaly Filter) để bắt các ca bất thường cực đoan, không thể thay thế cho các bộ phân loại có giám sát khi muốn phát hiện rủi ro sớm toàn diện.

---

## 4. Đánh Giá Bài Toán Kinh Tế (Business Value Calibration)

Hệ thống được cấu hình đảm bảo bài toán giá trị trọn đời của khách hàng vượt quá chi phí thu hút khách hàng ($CLV > CAC$):
* **Hạn mức chặn cứng (High Risk Threshold)**: Tự động khóa thẻ khi xác suất rủi ro $\ge 0.70$ để bảo vệ dòng tiền khỏi tổn thất lớn.
* **Hạn mức eKYC nâng cao (Medium Risk Threshold)**: Yêu cầu xác thực khuôn mặt liveness khi xác suất rủi ro $\ge 0.35$ để bảo vệ người dùng và duy trì trải nghiệm liền mạch mà không chặn nhầm.

---

## 5. Kết Luận
Bộ đặc trưng đa cửa sổ trượt động ($7\text{d}, 30\text{d}, 60\text{d}, 90\text{d}$) kết hợp cùng kiến trúc **Hybrid 2-Tier** đã chứng minh được độ ổn định vượt trội trên dữ liệu thực tế OOT, sẵn sàng đưa vào vận hành thực tế tại Tầng 2.
