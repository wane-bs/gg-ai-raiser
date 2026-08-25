# Phản biện báo cáo RESEARCH_AND_PRODUCT_BUILD.md

---

**1. Nhầm Lẫn Nghiệp Vụ Giữa Gian Lận (Fraud Risk) Và Rủi Ro Tín Dụng (Credit Default)**

* **Xung đột luồng nghiệp vụ tại GenAI Profiler**:
* Mục tiêu ban đầu của hệ thống là phòng chống gian lận thẻ, eKYC và chiếm đoạt tài khoản (ATO / Geofraud).


* Tuy nhiên, báo cáo mẫu của GenAI lại chẩn đoán: *chuỗi trễ hạn `PAY_0` đến `PAY_6*`, *chuyển hồ sơ sang Field Collection (thu hồi nợ hiện trường)*, *Voicebot nhắc nợ*.


* **Vấn đề**: `PAY_0 - PAY_6` là các biến lịch sử quá hạn thuộc bài toán **Credit Risk Scoring / Collection Strategy** (thường thấy trong bộ dữ liệu *Taiwan Credit Card Default*), hoàn toàn không đồng nhất với cấu trúc bảng `transactions_data` và `cards_data` của bài toán **Transaction Fraud Detection**.


* **Cải thiện trong notebook**: Đồng bộ Prompt Template của GenAI tập trung vào các hành vi gian lận thực tế: vận tốc giao dịch bất khả thi, tần suất lỗi bảo mật liên tiếp (`Bad PIN`/`Bad CVV`), chi tiêu đột biến tại Red MCCs.




* **Sự thiếu hụt định nghĩa nhãn mục tiêu (Ground Truth Label $Y$)**:
* Các luật Tầng 2 (Kinematic Geofraud và ATO) đều ghi nhận **0 trường hợp vi phạm** ($0.00\%$).


* Báo cáo chưa làm rõ: Mô hình Supervised ML (LightGBM/XGBoost) đang huấn luyện dựa trên nhãn mục tiêu nào? Nếu nhãn được sinh từ chính một luật heuristic tĩnh trong notebook, mô hình thực chất chỉ đang học lại một phép gán logic (Tautology/Deterministic Mapping).



---

**2. Lỗ Hổng Tính Toán Chỉ Số Tài Chính & Tiền Xử Lý Dữ Liệu**

* **Sai lệch bản chất của chỉ số $\text{Credit Utilization}$**:
* Giá trị trung bình của $\text{Credit Utilization}$ trong báo cáo dao động từ $1.6450$ đến $3.9655$ ($164\% - 396\%$ hạn mức).


* **Vấn đề**: Tỷ lệ tận dụng hạn mức chuẩn trong thẻ tín dụng được tính bằng $\frac{\text{Revolving Balance}}{\text{Credit Limit}}$ (thường nằm trong khoảng $0 - 100\%$). Kết quả $> 1.0$ cho thấy notebook đang **cộng dồn toàn bộ số tiền giao dịch lịch sử (Cumulative Spend)** thay vì trừ đi các khoản thanh toán hoàn trả dư nợ kỳ sao kê.
* **Cải thiện trong notebook**: Định nghĩa lại biến thành $\text{Cumulative Spend / Limit}$ hoặc tính toán Rolling Balance theo từng chu kỳ sao kê $30$ ngày.


* **Thiên vị sống sót (Survivorship Bias) khi loại bỏ Ghost Users**:
* Việc loại bỏ $1,697$ khách hàng không có giao dịch ($84.85\%$ dataset) để lại tệp mẫu rất nhỏ ($303$ users).


* **Vấn đề**: Trong Consumer Finance, các tài khoản mở nhưng không hoạt động (Dormant/Ghost accounts) là đối tượng tiềm ẩn của hình thức **Sleeper Fraud / Bust-Out Fraud** (kẻ gian nuôi tài khoản tạo lịch sử tín dụng sạch rồi rút cạn hạn mức sau nhiều tháng). Việc lọc bỏ toàn bộ nhóm này làm mất đi khả năng phát hiện mẫu hình mở tài khoản ảo ở bước Onboarding.




* **Khoảng trống thời gian (Temporal Inconsistency)**:
* Reference Year của hồ sơ người dùng là $2019-2020$, nhưng dữ liệu giao dịch lại phát sinh trong giai đoạn $2022-2024$.


* Cần giải trình cơ sở dữ liệu: Tại sao tài khoản mở từ 2019 nhưng 2 năm sau mới phát sinh giao dịch đầu tiên? Nếu đây là dữ liệu giả lập, cần chuẩn hóa lại các biến thời gian tương đối ($\Delta t$).



---

**3. Dấu Hiệu Rò Rỉ Dữ Liệu (Data Leakage) & Đánh Giá Mô Hình**

* **Chỉ số kiểm thử đạt mức tuyệt đối ($\text{ROC-AUC} = 1.0000, \text{Recall} = 1.0000$)**:
* **Vấn đề**: Trong bài toán Fraud Detection với dữ liệu giao dịch thực tế có độ nhiễu cao và mất cân bằng nghiêm trọng, việc mô hình đạt $\text{Precision} = 1.0000$ và $\text{Recall} = 1.0000$ là dấu hiệu điển hình của **Target Leakage**:


* Đưa trực tiếp biến kết quả (ví dụ: cột `errors` chứa mã lỗi xác định gian lận) vào tập biến độc lập $X$.
* Rò rỉ dữ liệu tương lai khi tính các biến trượt thời gian (Rolling Features $7\text{d}, 30\text{d}, 60\text{d}$) mà không shift mốc thời gian trước thời điểm giao dịch $t_0$.


* **Cải thiện trong notebook**: Thực hiện kiểm tra Feature Importance; loại bỏ các biến định danh giao dịch, biến lỗi phát sinh tức thời hoặc biến sau giao dịch ra khỏi ma trận $X$.


* **Sai lệch kỹ thuật trong mô hình Isolation Forest**:
* Bảng thực nghiệm ghi nhận Isolation Forest chạy với cấu hình `class_weight`.


* **Vấn đề**: Isolation Forest là thuật toán học không giám sát (Unsupervised Anomaly Detection) dựa trên cấu trúc chia nhánh cây ngẫu nhiên, không tiếp nhận tham số `class_weight` của bài toán Supervised Learning.


* **Thiếu vắng các chỉ số tối ưu nghiệp vụ cốt lõi**:
* Bảng Leaderboard chỉ sử dụng Accuracy, Precision, Recall, F1, ROC-AUC.


* Cần bổ sung **PR-AUC (Precision-Recall AUC)** và **$F_2$-Score** theo đúng cam kết kiến trúc ban đầu, kèm theo ma trận chi phí tài chính:





$$\text{Financial Net Benefit} = (\text{Fraud Loss Prevented}) - (\text{False Positive Friction Cost}) - (\text{Manual Review OpEx})$$
