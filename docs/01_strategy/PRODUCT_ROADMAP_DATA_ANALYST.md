# **KẾ HOẠCH PHÁT TRIỂN SẢN PHẨM: "SMARTSHIELD - DIGITAL ONBOARDING & CONTINUOUS IDENTITY ASSURANCE ENGINE"**

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)

**Target Team:** Anti-Fraud | Risk Technology (Home Credit Vietnam)  
**Position Track:** Data Analyst (Home Racer 2026)  
**Định vị ứng viên:** Triple-Core Data Strategist ($\text{Risk Tech} \times \text{Big Data} \times \text{Portfolio Analytics}$)  

---


## **1. Bối Cảnh & Định Hướng Bài Toán (Executive Summary)**

### **1.1. Bối Cảnh Nghiệp Vụ (Business Context)**

Hệ sinh thái tài chính số (Digital Lending, BNPL, Thẻ tín dụng, Cash Loan) của Home Credit đòi hỏi quy trình tiếp nhận khách hàng mới (Onboarding) phải diễn ra tức thì (SLA dưới 2 phút). Tuy nhiên, việc đẩy mạnh kênh số hóa làm gia tăng các hình thức gian lận tinh vi:

* **Synthetic Identity Fraud:** Chắp vá thông tin nhân thân để mở thẻ/khoản vay.  
* **First-Payment Default (FPD):** Vỡ nợ ngay kỳ đầu tiên do gian lận eKYC hoặc xù nợ có chủ đích.  
* **Account Takeover (ATO) & Bust-Out Fraud:** Đổi mã PIN, chiếm quyền kiểm soát thẻ rồi quẹt rút toàn bộ hạn mức tín dụng.

### **1.2. Mục Tiêu North Star Của Sản Phẩm**

Dưới góc độ Data Analyst thuộc khối Risk Tech, mục tiêu phát triển sản phẩm không chỉ là chặn gian lận, mà là **tối ưu hóa biên lợi nhuận thuần đã điều chỉnh rủi ro (Risk-Adjusted NIM)**:

$$\text{Risk-Adjusted NIM} = \text{Portfolio Yield} - \text{Cost of Funds (CoF)} - \text{Cost of Risk (CoR)} - \text{OpEx}$$

* **Chỉ số Rủi ro (Risk KPIs):** Giảm tỷ lệ $\text{FPD} \le 1.0\%$, hạ $\text{Cost of Risk (CoR)}$.  
* **Chỉ số Vận hành (Ops KPIs):** Rút ngắn SLA định danh & duyệt vay tự động $< 2\text{ phút}$, duy trì tỷ lệ phê duyệt sai (False Positive Rate) $< 3\%$.

## **2. Kiến Trúc Sản Phẩm & Phạm Vi Trách Nhiệm Của Data Analyst**

Sản phẩm được thiết kế theo cấu trúc 3 tầng tích hợp giữa **Tự động hóa Onboarding** và **Giám sát Hành vi Liên tục (Continuous eKYC)**:

```text
                  [Dữ liệu Onboarding (eKYC, OCR, Biometrics)] + [4 Bảng Core Data: Users, Cards, Txns, MCC]  
                                                              │  
                                                              ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 1: STATIC ONBOARDING VERIFICATION & eKYC ASSURANCE (Risk Tech Engine)                     │  
│ • Đối soát logic nhân khẩu học: current_age, birth_year, retirement_age vs yearly_income       │  
│ • Xác minh AVS: errors = 'Bad Zipcode', so khớp zip code với tọa độ nhà (latitude, longitude)   │  
└───────────────────────────────────────────┬─────────────────────────────────────────────────────┘  
                                            │  
                                            ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 2: CONTINUOUS eKYC & TRANSACTION MONITORING (Behavioral Engine)                           │  
│ • Kinematic Geofraud: Vận tốc di chuyển bất khả thi giữa 2 giao dịch v = Δd / Δt > 800 km/h    │  
│ • Brute-force & ATO Alert: Chuỗi lỗi Bad PIN / Bad CVV / Bad Expiration trong cửa sổ trượt 15p │  
│ • Bust-Out Detector: Credit Utilization > 90% tại MCC Rủi ro cao (4829, 5094, 7995)            │  
└───────────────────────────────────────────┬─────────────────────────────────────────────────────┘  
                                            │  
                                            ▼  
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐  
│ TẦNG 3: INTELLIGENT DECISIONING & XAI DASHBOARD (Analytics & BI Layer)                         │  
│ • Dynamic Cut-off Scoring: Điều chỉnh ngưỡng duyệt dựa trên nhóm CLV > CAC                     │  
│ • Power BI Centralized Monitoring & XAI Report Generator cho Fraud Ops / Underwriting           │  
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

### **Phạm Vi Phụ Trách Trọng Tâm Của Data Analyst (DA Scope):**

> 1. **Feature Engineering & Behavioral Analytics:** Khai thác dữ liệu từ 4 bảng gốc để tạo các biến cảnh báo rủi ro thời gian thực.  
> 2. **Scorecard Calibration & Rule Engine:** Phân tích ma trận đánh đổi (Trade-off Analysis) giữa tỷ lệ duyệt (Approval Rate) và tỷ lệ gian lận để thiết lập các ngưỡng cắt (Dynamic Cut-offs).  
> 3. **Performance Monitoring & Dashboarding:** Xây dựng Dashboard Power BI theo dõi hiệu suất eKYC, tỷ lệ chuyển đổi phễu Onboarding và biến động chỉ số FPD/NPL.

## **3. Thiết Kế Tập Đặc Trưng Nghiệp Vụ (Data & Feature Architecture)**

Tận dụng cấu trúc 4 bảng thực thể (`users_data`, `cards_data`, `transactions_data`, `mcc_codes`), DA xây dựng 3 cụm đặc trưng lõi:

| Cụm Đặc Trưng | Trường Dữ Liệu Sử Dụng | Công Thức / Logic Xử Lý Của Data Analyst | Ý Nghĩa Rủi Ro Trong Risk Tech |
| :---- | :---- | :---- | :---- |
| **1. Identity & AVS Assurance** | `users_data.latitude`, `longitude`, `zip`, `transactions_data.errors` | • Đối soát `errors = 'Bad Zipcode'`. <br>• Khoảng cách Haversine giữa tọa độ cư trú và POS: $d = 2R \arcsin(\dots)$. | Phát hiện hồ sơ giả lập (Synthetic ID), thông tin đăng ký không chính chủ hoặc sử dụng proxy/thẻ đánh cắp. |
| **2. Account Takeover (ATO) Velocity** | `cards_data.year_pin_last_changed`, `num_cards_issued`, `transactions_data.errors` | • Rolling Count (15–60 phút): Đếm tần suất xuất hiện Bad PIN, Bad CVV, Bad Card Number. <br>• Tần suất phát sinh lỗi ngay sau khi đổi mã PIN. | Bắt các cuộc tấn công dò mã (Brute-force) hoặc chiếm quyền kiểm soát thẻ của kẻ gian. |
| **3. Bust-Out & Leakage Index** | `cards_data.credit_limit`, `transactions_data.amount`, `mcc_codes.mcc_id` | • $\text{Credit Utilization} = \frac{\sum \text{amount}}{\text{credit\_limit}}$. <br>• Tỷ trọng chi tiêu đổ vào nhóm MCC rủi ro cao: **MCC 4829** (Chuyển tiền), **MCC 5094** (Vàng bạc), **MCC 7995** (Cờ bạc). | Nhận diện hành vi nuôi hạn mức rồi quẹt rút toàn bộ tài sản trước khi cắt đứt liên lạc. |

## **4. Kế Hoạch Triển Khai Chi Tiết (Implementation Roadmap)**

Lộ trình 6 tháng được chia làm 4 giai đoạn rõ ràng, gắn liền với chu kỳ đào tạo Home Racer:

```text
Phase 1: Diagnostics         Phase 2: Modeling &          Phase 3: Pilot &              Phase 4: Scale &  
& Baseline BI                Rule Engine Design           Shadow Testing                Governance  
  ├─ EDA Data & FPD Profiling  ├─ Build Feature Store       ├─ A/B Testing Rule Engine    ├─ Centralized Power BI  
  └─ eKYC Funnel Breakdown     └─ Calibrate Dynamic Cuts    └─ Ops SLA Validation (<2m)   └─ Automated Alerting SLA
```

### **Giai Đoạn 1: Đánh Giá Hiện Trạng & Chuẩn Hóa Baseline**

* **Nhiệm vụ DA:**  
  * Khai thác dữ liệu lịch sử giao dịch và tỷ lệ lỗi (phân tích 2,738 bản ghi lỗi trong `transactions_data`) để xác định quy luật của các ca vỡ nợ FPD.  
  * Phân rã phễu Onboarding số: Đánh giá tỷ lệ rơi rụng (Drop-off rate) ở từng bước eKYC (OCR $\to$ Liveness $\to$ Approval).  
* **Sản phẩm bàn giao (Deliverables):**  
  * Báo cáo *Onboarding & Fraud Leakage Diagnostics Report*.  
  * Dashboard giám sát lỗi giao dịch và tỷ lệ trượt bước đầu (Baseline Dashboard).

### **Giai Đoạn 2: Xây Dựng Tập Đặc Trưng & Hiệu Chỉnh Quy Tắc**

* **Nhiệm vụ DA:**  
  * Dựng Data Pipeline trích xuất các đặc trưng: Tốc độ di chuyển bất khả thi (Kinematic Geofraud), Tỷ lệ sử dụng hạn mức đột biến, Tần suất lỗi trượt cửa sổ.  
  * Phối hợp với Data Science xây dựng mô hình phân loại rủi ro (LightGBM/XGBoost) kết hợp Isolation Forest để bắt các đột biến giao dịch ngắn hạn.  
  * Thiết lập **Dynamic Credit Cut-offs** cho các phân khúc khách hàng tiềm năng có $\text{CLV} > \text{CAC}$.  
* **Sản phẩm bàn giao:**  
  * Feature Store phục vụ bài toán Risk Tech.  
  * Bộ quy tắc kiểm soát gian lận (Anti-Fraud Rulebook v1.0).

### **Giai Đoạn 3: Thử Nghiệm Đối Soát & Kiểm Thử Shadow**

* **Nhiệm vụ DA:**  
  * Chạy thử nghiệm ngầm (Shadow Testing) song song với luồng phê duyệt hiện hữu trong 30 ngày.  
  * Đánh giá ma trận nhầm lẫn: Đo lường độ chính xác (Precision), độ bao phủ (Recall / $F_2$-score) và tỷ lệ từ chối nhầm khách hàng tốt (False Positive).  
  * Kiểm soát thời gian xử lý: Đảm bảo độ trễ của Engine không làm tăng SLA phê duyệt chung (giữ vững mục tiêu $< 2\text{ phút}$).  
* **Sản phẩm bàn giao:**  
  * Báo cáo *Shadow Testing Performance & Impact Analysis*.

### **Giai Đoạn 4: Triển Khai Toàn Diện & Tự Động Hóa Giám Sát**

* **Nhiệm vụ DA:**  
  * Đưa hệ thống vào vận hành chính thức (Go-Live).  
  * Phát triển hệ thống Dashboard Power BI thời gian thực cho bộ phận Fraud Operations và Underwriting.  
  * Thiết lập cơ chế cảnh báo tự động (Alerting SLA) khi xuất hiện các chùm gian lận mới (Fraud Rings) hoặc đột biến lỗi hệ thống.  
* **Sản phẩm bàn giao:**  
  * *Centralized Risk Tech Monitoring Dashboard* trên Power BI.  
  * Bộ tài liệu vận hành và bàn giao tiêu chuẩn dữ liệu (Governance Datasets).

## **5. Ma Trận Đánh Giá Tác Động Tài Chính & Vận Hành (Impact Matrix)**

| Trụ Cột Đánh Giá | Chỉ Số Mục Tiêu (Target KPIs) | Phương Pháp Đo Lường Của Data Analyst | Tác Động Nghiệp Vụ Thực Tế |
| :---- | :---- | :---- | :---- |
| **Kiểm Soát Rủi Ro** | $\text{FPD} \le 1.0\%$ (so với mức cơ sở 1.8%) | Theo dõi tỷ lệ vỡ nợ kỳ 1 theo từng Cohort giải ngân hàng tháng (Vintage Analysis). | Giảm trực tiếp tổn thất do trốn nợ và mở hồ sơ ảo; hạ $\text{Cost of Risk}$ danh mục. |
| **Hiệu Quả Vận Hành** | SLA Onboarding $< 2$ phút; Tỷ lệ tự động duyệt $\ge 75\%$ | Đo lường thời gian xử lý từ lúc khách hàng gửi ảnh eKYC đến khi trả kết quả phê duyệt. | Tối ưu hóa chi phí vận hành ($\text{OpEx}$), giảm áp lực thẩm định thủ công. |
| **Trải Nghiệm Khách Hàng** | Tỷ lệ từ chối nhầm (False Positive) $< 3\%$ | Theo dõi tỷ lệ khiếu nại và phúc tra hồ sơ của khách hàng bị chặn bởi Rule Engine. | Tránh làm đứt gãy hành trình khách hàng tốt, bảo vệ doanh thu ($\text{Yield}$) và tăng trưởng $\text{CLV}$. |

## **6. Chiến Lược Thể Hiện Của Ứng Viên Trước Hội Đồng Đánh Giá**

Để gây ấn tượng tuyệt đối với Line Managers của phòng **Anti-Fraud | Risk Technology**, câu trả lời và đề xuất luôn được xây dựng dựa trên nguyên lý:  
> **"Không kiểm soát rủi ro bằng cách chặn đứng kinh doanh, mà kiểm soát rủi ro bằng cách dùng dữ liệu để mở rộng kinh doanh an toàn."**

* **Luôn liên kết Kỹ thuật với Tài chính:** Mọi tối ưu hóa về eKYC, Liveness Check hay quy tắc AVS đều phải quy về mục tiêu cuối cùng là bảo vệ **Risk-Adjusted NIM**.  
* **Tư duy Cấu trúc Phân tầng (MECE):** Tách bạch rõ ranh giới giữa kiểm soát danh tính tĩnh tại bước Onboarding (Identity Assurance) và kiểm soát hành vi động trong suốt vòng đời thẻ (Continuous Monitoring).