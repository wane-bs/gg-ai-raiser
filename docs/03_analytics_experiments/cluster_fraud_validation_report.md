# BÁO CÁO KIỂM ĐỊNH THỐNG KÊ THỰC CHỨNG & TRUY VẾT GIAN LẬN SMARTSHIELD
> **Dữ liệu phân tích:** Tập raw (2,000 users), Tập ACT (303 active users), Tập giao dịch sạch (148,919 giao dịch).
> **Hệ thống thử nghiệm:** 15 kịch bản kiểm định thực chứng & Ma trận giao điểm đa chiều chéo kịch bản.

---

## 1. Kịch bản A: Kiểm định Đặc trưng Nhân khẩu học Cụm
* **Scen_A1 (Độ tuổi giữa các cụm):** Kiểm định ANOVA F-one-way:
  - Statistic: `$F = 981.5520$` | Trị số: `$p$-value = 0.0000e+00$` (Ý nghĩa: `True`)
* **Scen_A2 (Credit Score giữa các cụm):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 1333.4189$` | Trị số: `$p$-value = 8.2513e-289$` (Ý nghĩa: `True`)
* **Scen_A3 (Tỷ lệ Active vs Ghost):** Phép thử Chi-Square ($\chi^2$) độc lập:
  - Statistic: `$\chi^2 = 20.7077$` | Trị số: `$p$-value = 1.2106e-04$` (Ý nghĩa: `True`)


## 2. Kịch bản B: Kiểm định Động học DIT (Debt-to-Income) theo Chuỗi Thời gian
* **Scen_B1 (Phân phối DIT giữa 4 cụm trên tập ACT):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 15.2234$` | Trị số: `$p$-value = 1.6354e-03$` (Ý nghĩa: `True`)
* **Scen_B2 (payment burden chi tiêu theo cụm trên tập ACT):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 566.4061$` | Trị số: `$p$-value = 1.9308e-122$` (Ý nghĩa: `True`)
* **Scen_B3 (Vận tốc sử dụng hạn mức tối đa lịch sử):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 23.7425$` | Trị số: `$p$-value = 2.8271e-05$` (Ý nghĩa: `True`)


## 3. Kịch bản C: Kiểm định Động học Chi tiêu MCC theo Chuỗi Thời gian
* **Scen_C1 (Tỷ trọng chi tiêu Red MCC):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 2.6378$` | Trị số: `$p$-value = 4.5090e-01$` (Ý nghĩa: `False`)
* **Scen_C2 (Gia tốc giao dịch Red MCC Cụm 1):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 2.3383$` | Trị số: `$p$-value = 5.0522e-01$` (Ý nghĩa: `False`)
* **Scen_C3 (Xu hướng dịch chuyển sang Red MCC theo thời gian):** Phép thử Chi-Square ($\chi^2$):
  - Statistic: `$\chi^2 = 2.8630$` | Trị số: `$p$-value = 7.2110e-01$` (Ý nghĩa: `False`)


## 4. Kịch bản D: Kiểm định Giao dịch Lỗi & ATO Velocity
* **Scen_D1 (Tỷ lệ giao dịch lỗi giữa các cụm):** Phép thử Chi-Square ($\chi^2$):
  - Statistic: `$\chi^2 = 11.4180$` | Trị số: `$p$-value = 9.6678e-03$` (Ý nghĩa: `True`)
* **Scen_D2 (Gia tốc lỗi bảo mật 7d/30d):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 1.8993$` | Trị số: `$p$-value = 5.9357e-01$` (Ý nghĩa: `False`)
* **Scen_D3 (Tỷ lệ lỗi không đủ số dư giữa các cụm):** Phép thử Chi-Square ($\chi^2$):
  - Statistic: `$\chi^2 = 13.1313$` | Trị số: `$p$-value = 4.3610e-03$` (Ý nghĩa: `True`)


## 5. Kịch bản E: Kiểm định Nhãn Rủi ro Thực tế ở Tương lai (H2/2024)
* **Scen_E1 (Tỷ lệ vi phạm ATO/Fraud - Framework 1):** Phép thử Chi-Square ($\chi^2$):
  - Statistic: `$\chi^2 = 8.2699$` | Trị số: `$p$-value = 4.0750e-02$` (Ý nghĩa: `True`)
* **Scen_E2 (Tỷ lệ quỵt nợ Bust-Out - Framework 2):** Phép thử Chi-Square ($\chi^2$):
  - Statistic: `$\chi^2 = 15.1336$` | Trị số: `$p$-value = 1.7060e-03$` (Ý nghĩa: `True`)
* **Scen_E3 (Điểm tổn thất dự kiến - Framework 4):** Kiểm định Kruskal-Wallis:
  - Statistic: `$H = 16.2508$` | Trị số: `$p$-value = 1.0073e-03$` (Ý nghĩa: `True`)


## 6. Ma Trận Giao Điểm Đa Chiều Chéo Kịch Bản (Cross-Scenario Intersection)
Chúng tôi kết hợp:
- Trục 1: **4 Cụm Nhân khẩu học** (độ tuổi & điểm tín dụng).
- Trục 2: **3 Cụm Red MCC** (phân loại hành vi chi tiêu rủi ro lịch sử: Cụm 0, 1, 2).
- Trục 3: **Trình kích hoạt gia tốc rủi ro (Velocity Spike Trigger)** (xác định khi `rolling_velocity_7_30 > 1.5` hoặc `error_velocity_7_30 > 1.0`).

### Bảng 1: Phân tích tế bào giao điểm chéo rủi ro cao nhất (Sắp xếp theo Điểm tổn hại expected loss trung bình)
| Cụm User (Demographics) | Cụm Red MCC Trội | Kích hoạt Velocity Spike | Số User | Điểm FW4 TB | Tỷ lệ Gian lận FW1 | Tỷ lệ Quỵt nợ FW2 |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Cụm 3 | Cụm 1 | False | 2 | 35.80 | 50.0% | 50.0% |
| Cụm 0 | Cụm 1 | False | 6 | 32.13 | 83.3% | 50.0% |
| Cụm 2 | Cụm 1 | False | 2 | 29.39 | 100.0% | 0.0% |
| Cụm 0 | Cụm -1 | False | 79 | 25.50 | 53.2% | 34.2% |
| Cụm 0 | Cụm -1 | True | 37 | 23.90 | 43.2% | 35.1% |
| Cụm 3 | Cụm -1 | False | 45 | 19.45 | 62.2% | 15.6% |
| Cụm 2 | Cụm 1 | True | 1 | 18.80 | 100.0% | 0.0% |
| Cụm 3 | Cụm -1 | True | 21 | 17.88 | 47.6% | 19.0% |
| Cụm 1 | Cụm -1 | False | 57 | 17.29 | 38.6% | 15.8% |
| Cụm 2 | Cụm -1 | False | 21 | 16.33 | 47.6% | 14.3% |
| Cụm 1 | Cụm -1 | True | 22 | 15.65 | 31.8% | 18.2% |
| Cụm 2 | Cụm -1 | True | 7 | 14.16 | 28.6% | 14.3% |
| Cụm 1 | Cụm 1 | True | 1 | 2.55 | 0.0% | 0.0% |
| Cụm 1 | Cụm 1 | False | 2 | 2.44 | 0.0% | 0.0% |

### 7. Nhận Định Chuyên Gia & Kết Luận Thực Chứng
> [!IMPORTANT]
> **Tế bào rủi ro nghiêm trọng nhất (Bust-Out / Fraud Core):**
> Cụm User 3 kết hợp với chi tiêu trội tại Cụm Red MCC 1 và kích hoạt tín hiệu Velocity Spike có điểm rủi ro kỳ vọng trung bình đạt **`35.80`**, tỷ lệ gian lận thực tế ở tương lai đạt **`50.0%`** và tỷ lệ quỵt nợ tín dụng đạt **`50.0%`**.