# Feature Engineering & Behavioral Analysis (Risk Tech Data Pipeline)
## SmartShield Feature Architecture & Out-of-Time Forecasting Pipeline

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Tài liệu**: Đặc tả thiết kế tập đặc trưng trượt động, khoanh vùng rủi ro thực chứng và quy trình dự báo Temporal Out-of-Time.  
> **Nguồn dữ liệu thô**: Bộ dữ liệu Banking & Finance (`users_data`, `cards_data`, `transactions_data`, `mcc_codes`).

---

## 1. 🧬 Kiến Trúc 4 Cụm Đặc Trưng Risk Tech Lõi (Core Feature Clusters)

| Cụm Đặc Trưng | Trường Dữ Liệu Sử Dụng | Công Thức / Logic Xử Lý Của Data Analyst | Ý Nghĩa Rủi Ro Trong Risk Tech |
| :---- | :---- | :---- | :---- |
| **1. Identity & AVS Assurance** | `users_data.latitude`, `longitude`, `zip`, `transactions_data.errors` | • Đối soát `errors = 'Bad Zipcode'`. <br>• Khoảng cách Haversine giữa tọa độ cư trú và POS: $d = 2R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_1)\cos(\phi_2)\sin^2\left(\frac{\Delta \lambda}{2}\right)}\right)$. | Phát hiện hồ sơ giả lập (Synthetic ID), thông tin đăng ký không chính chủ hoặc sử dụng proxy/thẻ đánh cắp. |
| **2. Account Takeover (ATO) Velocity** | `cards_data.year_pin_last_changed`, `transactions_data.errors` | • Đếm tần suất trượt 7d/30d xuất hiện lỗi an ninh: `Bad PIN`, `Bad CVV`, `Bad Expiration`. <br>• Tần suất phát sinh lỗi ngay sau khi đổi mã PIN (`year_pin_last_changed`). | Bắt các cuộc tấn công dò mã (Brute-force) hoặc chiếm quyền kiểm soát thẻ của kẻ gian. |
| **3. Empirically Verified Red MCC Clusters** | `transactions_data.mcc`, `mcc_stats` | • **21 mã Red MCC thực chứng** (được xác minh qua Mann-Whitney U $p = 1.6167 \times 10^{-9} < 0.05$). <br>• Phân cụm K-Means 3 nhóm ngành rủi ro: Cụm 0 (Người già nợ cao), Cụm 1 (Thuê xe & Chuyển tiền rủi ro thanh khoản cao nhất), Cụm 2 (Phúc lợi/y tế). | Nhận diện hành vi tẩu tán tài sản hoặc rút tiền mặt cấp bách qua các kênh rủi ro. |
| **4. Multi-Window Rolling Leverage (No Leakage)** | `transactions_data.amount`, `cards_data.credit_limit` | • $\text{Rolling Utilization} = \frac{\text{rolling\_30d\_spend}}{\max(\text{card\_limit}, 1.0)}$. <br>• Áp dụng `.shift(1)` cho cả 4 cửa sổ trượt $7\text{d}, 30\text{d}, 60\text{d}, 90\text{d}$. | Đo lường mức độ tích lũy nợ trượt động qua thời gian mà không gây rò rỉ target. |

---

## 2. 📊 Phân Tích Thực Nghiệm 21 Mã Red MCCs Thực Chứng (Mann-Whitney U & Chi-Square)

Hệ thống đã tự động định danh **21 mã Red MCCs** có chỉ số rủi ro vượt trội (với điểm tín dụng trung bình khách hàng $< 710$ và tỷ lệ lỗi giao dịch $> 3\%$):

$$\text{List Red MCCs} = [3359, 3389, 3395, 3640, 3722, 3771, 4121, 4722, 4784, 4829, 4899, 5311, 5621, 5655, 7349, 7922, 7996, 8041, 8043, 8099, 8931]$$

### 🧪 Kết quả Kiểm định Giả thuyết Thống kê (Fact-based Hypothesis Testing):
1. **Kiểm định Mann-Whitney U (Credit Score)**:
   - $U\text{-stat} = 22,786,416.0$, $p\text{-value} = 1.6167 \times 10^{-9} < 0.05$.
   - **Kết luận**: Khách hàng giao dịch tại 21 Red MCCs có điểm tín dụng thấp hơn rõ rệt mang tính ý nghĩa thống kê so với khách hàng giao dịch tại các MCC thông thường.
2. **Kiểm định Chi-Square ($\chi^2$ Error Rate)**:
   - $\chi^2 = 21.2996$, $p\text{-value} = 3.9282 \times 10^{-6} < 0.05$.
   - **Kết luận**: Tỷ lệ lỗi giao dịch (như `Insufficient Balance`, `Bad CVV`) tại 21 Red MCCs cao hơn rõ rệt mang tính ý nghĩa thống kê.

---

## 3. 🎯 Quy Trình Dự Báo Out-of-Time Không Rò Rỉ (Temporal Out-of-Time Forecasting)

Để đảm bảo hiệu năng mô hình ML Tầng 2 phản ánh 100% khả năng dự báo trong thực tế vận hành ngân hàng, hệ thống áp dụng chiến lược phân tách Out-of-Time chống Target Leakage:

```mermaid
graph LR
    subgraph History ["TẬP ĐẶC TRƯNG LỊCH SỬ X (H1/2022 - H1/2024)"]
        H1["Trích xuất 138,463 giao dịch lịch sử<br/>(đến hết ngày 30/06/2024)"] --> H2["Tính toán đặc trưng tĩnh & đặc trưng trượt<br/>rolling_tx_cnt_30d, rolling_error_cnt_90d, rolling_mcc_c1_cnt_90d"]
    end
    
    subgraph Future ["NHÃN MỤC TIÊU TƯƠNG LAI Y (H2/2024)"]
        F1["Trích xuất 18,761 giao dịch tương lai<br/>(từ 01/07/2024 đến 31/12/2024)"] --> F2["Định nghĩa sự cố rủi ro thực tế H2/2024<br/>target_fw1 (ATO Error), target_fw2 (Default Utilization > 85%)"]
    end

    H2 --> M["HUẤN LUYỆN MÔ HÌNH ML TẦNG 2<br/>(LightGBM / XGBoost / Isolation Forest)"]
    F2 --> M
```

### Key Highlights của Thiết kế Feature Store:
* **Zero Target Leakage**: Các đặc trưng $X$ hoàn toàn nằm ở quá khứ (trước ngày 01/07/2024), nhãn mục tiêu $Y$ hoàn toàn thuộc về tương lai (H2/2024).
* **So sánh 4 Cửa sổ Trượt ($7\text{d}, 30\text{d}, 60\text{d}, 90\text{d}$)**: Giúp xác định cửa sổ trượt $30\text{d}$ và $7\text{d}$ đem lại chỉ số $F_1\text{-score}$ và $\text{PR-AUC}$ dự báo rủi ro tối ưu nhất cho hệ thống.
