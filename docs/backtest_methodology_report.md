# Báo cáo độc lập: Quy trình và Phương pháp luận Backtest OOT Tầng 2

Tài liệu này trình bày chi tiết quy trình, thiết kế thử nghiệm và phương pháp luận toán học được áp dụng để thực hiện kiểm định Backtest Out-Of-Time (OOT) cuộn sóng cho **Tầng 2 (Continuous Behavioral Risk Engine)** của hệ thống SmartShield.

---

## 1. Thiết Kế Phân Chia Dữ Liệu Theo Dòng Thời Gian (Temporal Split)

Để mô phỏng chính xác môi trường vận hành thực tế tại ngân hàng và loại bỏ hoàn toàn thiên kiến nhìn trước tương lai (Look-ahead Bias), chúng tôi áp dụng phương pháp phân chia **Temporal Out-of-Time Validation** trên chuỗi 6 cụm bán niên kéo dài từ H1/2022 đến H2/2024 (tương đương 3 năm dữ liệu):

```mermaid
gantt
    title Phân chia Dòng thời gian Thực nghiệm (OOT Expanding Window)
    dateFormat  YYYY-MM-DD
    section Huấn luyện / Hiệu chỉnh (Cụm 1-4)
    H1/2022 - H2/2023 :active, 2022-01-01, 2023-12-31
    section Kiểm thử OOT Đợt 1 (Cụm 5)
    H1/2024           :crit, 2024-01-01, 2024-06-30
    section Kiểm thử OOT Đợt 2 (Cụm 6)
    H2/2024           :crit, 2024-07-01, 2024-12-31
```

* **Tập Huấn luyện & Hiệu chuẩn (Train/Calibration)**: Sử dụng các giao dịch thuộc Cụm 1 đến Cụm 4 (từ H1/2022 đến H2/2023, trước ngày 01/01/2024).
* **Tập Kiểm thử độc lập (Out-of-Time Test)**: Kiểm thử cuộn sóng trên Cụm 5 (H1/2024) và Cụm 6 (H2/2024). Dữ liệu kiểm thử hoàn toàn độc lập và nằm ngoài thời gian huấn luyện.

---

## 2. Phương Pháp Lập Trình Đặc Trưng Chống Rò Rỉ Dữ Liệu (Non-leakage Feature Engineering)

Tất cả các đặc trưng động trượt (Rolling Windows: 7 ngày, 30 ngày, 60 ngày, 90 ngày, multi) được xây dựng dựa trên nguyên tắc **chống rò rỉ nhãn mục tiêu (Target Leakage)** nghiêm ngặt:

1. **Dịch chuyển thời gian (Temporal Shift)**:
   Các đặc trưng trượt động được tính toán dựa trên toán tử trễ `shift(1)` trên chuỗi thời gian giao dịch của từng khách hàng:
   $$X_t = \text{RollingWindow}(Tx_{t-1}, Tx_{t-2}, \dots)$$
   Điều này đảm bảo tại thời điểm giao dịch $t$ phát sinh, mô hình chỉ sử dụng lịch sử hành vi trong quá khứ để đưa ra quyết định mà không hề biết trước kết quả hay trạng thái của giao dịch hiện tại.

2. **Cách tính toán cụ thể cho từng cửa sổ**:
   * **Rolling Count (`rolling_tx_cnt`)**: Tổng số giao dịch trong cửa sổ thời gian.
   * **Rolling Error (`rolling_error_cnt`)**: Tổng số lỗi giao dịch (Bad PIN, Bad CVV, v.v.).
   * **Rolling Mean Amount (`rolling_mean_amount`)**: Giá trị quẹt thẻ trung bình.
   * **Rolling MCC C1 Count (`rolling_mcc_c1_cnt`)**: Số giao dịch tại cụm ngành nghề rủi ro cao (Chuyển tiền / Thuê xe).

3. **Gia Tốc & Tương Tác Đa Thời Gian (Risk Velocity & Multi-Window Interactions)**:
   Để tối ưu hóa khả năng dự báo sớm, hệ thống bổ sung đặc trưng đo lường tốc độ tăng tốc rủi ro (Risk Velocity) giữa các cửa sổ trượt:
   * **rolling_velocity_7_30**: $\frac{\text{rolling\_tx\_cnt\_7d} \times 4.0}{\max(\text{rolling\_tx\_cnt\_30d}, 1.0)}$
   * **error_velocity_7_30**: $\frac{\text{rolling\_error\_cnt\_7d} \times 4.0}{\max(\text{rolling\_error\_cnt\_30d}, 1.0)}$
   * **mcc_c1_velocity_7_90**: $\frac{\text{rolling\_mcc\_c1\_cnt\_7d} \times 12.0}{\max(\text{rolling\_mcc\_c1\_cnt\_90d}, 1.0)}$

---

## 3. Kiến Trúc và Các Mô Hình Đối Chiếu

Thử nghiệm tiến hành đối chiếu song song 4 kiến trúc giám sát hành vi nhằm tìm ra giải pháp tối ưu:

### Kiến trúc 1: Pure Rule-Based Engine (Hệ thống luật chuyên gia)
Áp dụng ma trận luật cứng dựa trên ngưỡng thực chứng từ Tầng 1:
* **Luật ATO**: Báo động khi `rolling_error_cnt_7d > 1` $\land$ `rolling_tx_cnt_7d > 5`.
* **Luật Bust-Out**: Báo động khi quẹt thẻ ở cụm MCC rủi ro cao `rolling_mcc_c1_cnt_30d > 2` $\land$ `rolling_mean_amount_30d > 150`.
* **Luật Default**: Báo động khi nợ vượt ngưỡng `dit > dit_cutoff` $\land$ `credit_score < score_cutoff`.

### Kiến trúc 2: Pure ML Engine (Học máy thuần túy)
* Sử dụng thuật toán **LightGBM Classifier** và **XGBoost Classifier** được huấn luyện trên các đặc trưng cửa sổ trượt đơn lẻ hoặc kết hợp đa cửa sổ (`multi`) cùng các đặc trưng tĩnh.
* Áp dụng trọng số `scale_pos_weight` để xử lý mất cân bằng mẫu rủi ro.

### Kiến trúc 3: Hybrid 2-Tier Engine (Hệ thống lai)
* **Tier 1 (Rule-Based Filter)**: Quét nhanh và lọc ngay các giao dịch vi phạm các luật nghiêm trọng.
* **Tier 2 (ML Score Calibration)**: Đối với các giao dịch vượt qua Tier 1, mô hình ML sẽ chấm điểm xác suất rủi ro động và đưa ra quyết định dựa trên ngưỡng tối ưu hóa hàm F2-Score.

### Kiến trúc 4: Hồi Quy Điểm Rủi Ro Liên Tục (Continuous Expected Loss Score)
* Sử dụng thuật toán **LightGBM Regressor** và **XGBoost Regressor** để dự báo giá trị rủi ro liên tục $Score \in [0, 100]$.
* Điểm số dự báo được so khớp với một ngưỡng tối ưu được hiệu chỉnh động để đưa ra hành động phòng vệ phù hợp.

---

## 4. Chỉ Số Đánh Giá Hiệu Năng (Evaluation Metrics)

Hệ thống sử dụng các chỉ số đo lường rủi ro và bài toán kinh tế tiêu chuẩn của ngành tài chính:
* **Recall (Sensitivity)**: Tỷ lệ bắt trúng rủi ro (ưu tiên hàng đầu để giảm tổn thất thất thoát dòng vốn).
* **Precision**: Tỷ lệ báo động chính xác (để hạn chế ảnh hưởng tới trải nghiệm người dùng lành mạnh).
* **F2-Score**: Chỉ số tối ưu hóa chính, đặt trọng số cho Recall gấp 2 lần Precision:
  $$F_2 = 5 \times \frac{\text{Precision} \times \text{Recall}}{4 \times \text{Precision} + \text{Recall}}$$
* **PR-AUC (Precision-Recall Area Under Curve)**: Đo lường chất lượng mô hình trên dữ liệu mất cân bằng nghiêm trọng.
