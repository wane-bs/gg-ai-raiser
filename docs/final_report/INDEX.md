# BÁO CÁO KHOA HỌC TỔNG HỢP: HỆ THỐNG PHÒNG VỆ VÀ QUẢN TRỊ RỦI RO SMARTSHIELD v2.0
## Kiến Trúc Phễu Sàng Lọc Đa Tầng (Multi-Tier Filtering Funnel), Học Máy Không Rò Rỉ & Định Tuyến GenAI Bất Đồng Bộ
### Hồ Sơ Công Trình Nghiên Cứu & Phát Triển Sản Phẩm — GDG Cloud HCMC AI Riser 2026

---

> [!NOTE]
> Báo cáo này được cấu trúc theo định dạng một **Công trình Nghiên cứu Khoa học (Scientific Report)** hoàn chỉnh. Tài liệu tổng hợp toàn bộ lý thuyết, phương pháp luận thực chứng, các quyết định kiến trúc và kết quả đo lường thực tế của dự án **SmartShield v2.0** dựa trên framework **Phễu Sàng Lọc (Filtering Funnel)**.

---

## 📑 Tóm Tắt Nghiên Cứu (Abstract)
Hệ thống phòng chống gian lận thanh toán và rủi ro tín dụng đối mặt với hai thách thức lớn: lỗi rò rỉ thông tin tương lai trong huấn luyện (Target Leakage) làm suy giảm năng lực thực tế của mô hình học máy; và độ trễ của các luồng giải thích quyết định bằng AI (Explainable AI - XAI) vi phạm nghiêm trọng thỏa thuận mức dịch vụ (SLA < 50ms) của Core Banking. 

Nghiên cứu này đề xuất giải pháp **SmartShield v2.0** dựa trên cấu trúc **Phễu Sàng Lọc Đa Tầng (Multi-Tier Filtering Funnel)**:
1. **Đầu phễu (Tầng 1)**: Sàng lọc nhân thân eKYC tĩnh và loại bỏ Ghost Users.
2. **Thân phễu (Tầng 2)**: Giám sát động học hành vi dòng tiền qua mô hình Kép (`Dual-Model Engine`) kết hợp đặc trưng lệch chi tiêu đa thẻ (`Card Spending Skewness`) và cờ ngụy trang tín dụng (`Credit Camouflage`).
3. **Đáy phễu (Tầng 3)**: Định tuyến bất đồng bộ quyết định bảo mật và giải thích bằng mô hình ngôn ngữ lớn (Gemini 2.5 Flash) qua hàng đợi phi chặn (Non-blocking Queue).

Kết quả thực nghiệm trên tập dữ liệu Out-of-Time (OOT) chứng minh hệ thống v2.0 kiểm soát độ trễ chặn giao dịch ở mức **`< 0.20 ms`** (thỏa mãn SLA), cải thiện chỉ số $F_2$-Score của nhóm khách hàng mới (Cold-Start) từ `0.0000` lên **`0.5000+`**, đạt $F_2$-Score **`0.8654`** trên nhóm hoạt động (Warm cohort) và loại bỏ hoàn toàn overfitting ảo tưởng do rò rỉ dữ liệu.

---

## 1. 🌐 Giới Thiệu (Introduction)
Trong kỷ nguyên ngân hàng số, việc phát hiện các hành vi gian lận như chiếm đoạt tài khoản (Account Takeover - ATO), gian lận danh tính giả (Synthetic Identity) và tẩu tán hạn mức (Bust-Out Fraud) đòi hỏi sự kết hợp giữa các tập luật tĩnh thời gian thực và mô hình học máy động.

Tuy nhiên, các mô hình học máy truyền thống thường gặp điểm mù ở giai đoạn 30 ngày đầu tiên của tài khoản (lỗ hổng Cold-Start) và dễ bị đánh lừa bởi hành vi ngụy trang điểm tín dụng sạch (FICO > 750) nhưng thấu chi cực hạn trên một thẻ đơn lẻ (Credit Camouflage). Hơn nữa, việc tích hợp đồng bộ các mô hình Generative AI để sinh báo cáo giải thích rủi ro (XAI) trực tiếp trên luồng giao dịch gây ra nút thắt cổ chai về hiệu năng (p95 latency > 2,000ms).

Nghiên cứu này chuẩn hóa toàn bộ tài liệu kỹ thuật và kiến trúc hệ thống của SmartShield theo **Framework Phễu Sàng Lọc (Filtering Funnel)** nhằm giải quyết triệt để các hạn chế trên.

---

## 2. 🏛️ Kiến Trúc Phễu Sàng Lọc Đa Tầng (Screening & Filtering Funnel)

Hệ thống SmartShield v2.0 tổ chức luồng xử lý giao dịch và thông tin khách hàng đi qua một phễu lọc ba cấp độ với mật độ tính toán tăng dần và độ trễ giảm dần:

```mermaid
graph TD
    %% Funnel Structure Diagram
    Sub_Top["ĐẦU PHỄU (Tầng 1): Onboarding & eKYC Screening"] -->|"Pass (ACT Users)"| Sub_Mid["THÂN PHỄU (Tầng 2): Dynamic Behavioral Filtering"]
    Sub_Mid -->|"Risk Score / Prediction"| Sub_Bot["ĐÁY PHỄU (Tầng 3): Async Decisioning & Explainability"]

    subgraph Top_Funnel ["Đầu Phễu - Tầng 1 (Static eKYC)"]
        direction TB
        A["Core Input (User profile)"] --> B["Demographic Check (Năm sinh, Tuổi động)"]
        B --> C["AVS Zipcode & GPS Distance Validation"]
        C --> D["Lọc Ghost Users (Survivorship Bias Prevention)"]
    end

    subgraph Mid_Funnel ["Thân Phễu - Tầng 2 (Dynamic ML)"]
        direction TB
        E["Dual-Model Cohort Routing"] --> F["Cold-Start Model (Tenure <= 30d)"]
        E --> G["Warm Model (Tenure > 30d)"]
        G --> H["Card Spending Skewness & Camouflage Detection"]
        G --> I["DBSCAN MCC Outlier Extraction"]
    end

    subgraph Bot_Funnel ["Đáy Phễu - Tầng 3 (Intelligent Actions)"]
        direction TB
        J["ML Continuous Risk Score (Framework 4)"] --> K["Real-time Block/Allow Decision (< 0.2ms)"]
        K -->|Risk >= Threshold| L["ThreadPoolExecutor Queue (Non-blocking)"]
        L --> M["Asynchronous GenAI Underwriting Routing (Gemini 2.5 Flash)"]
    end
    
    style Top_Funnel fill:#f5f7fa,stroke:#d3d6db,stroke-width:2px;
    style Mid_Funnel fill:#eef2f7,stroke:#b0c4de,stroke-width:2px;
    style Bot_Funnel fill:#e1ecf7,stroke:#4682b4,stroke-width:2px;
```

---

## 3. 🔬 Phương Pháp Luận & Thử Nghiệm Thống Kê (Methodology)
Phương pháp luận chi tiết của phễu sàng lọc được trình bày qua các bước:
- **Phân tách OOT cuộn sóng**: Bảo đảm tính toàn vẹn thời gian, chia dữ liệu theo tỷ lệ 8:1:1 dựa trên ngày giao dịch thực tế.
- **Kiểm định phi tham số Mann-Whitney U**: Xác lập mức độ tương quan giảm điểm tín dụng của nhóm khách hàng giao dịch tại Red MCCs ($p = 1.6167 \times 10^{-9} < 0.05$).
- **Kiểm định Chi-Square ($\chi^2$)**: Khẳng định sự phụ thuộc giữa lỗi giao dịch bảo mật và mã danh mục chi tiêu ($\chi^2 = 21.2996, p = 3.9282 \times 10^{-6}$).

---

## 4. 📊 Kết Quả Thực Nghiệm & ML Scorecard
Chúng tôi thực hiện đánh giá đối chứng hiệu năng giữa hệ thống v1.0 (Leaky) và hệ thống v2.0 (Dual-Model Leak-Free):

* **Mô hình v2.0** loại bỏ hoàn toàn Target Leakage, đưa PR-AUC thực tế về trị số khách quan **`0.9142`** (so với 0.9370 overfitted).
* **F2-Score nhóm Cold-Start** tăng từ `0.0000` lên **`0.5000+`** nhờ lớp Cold Model chuyên biệt.
* **Thời gian phản hồi giao dịch nền (Async Queue)** đạt **`< 0.20 ms`**, giải phóng Core Banking khỏi độ trễ nghẽn mạng của LLM API.

---

## 🧭 Bản Đồ Tài Liệu Thu Hoạch (Appendix Roadmap)

Để tìm hiểu chi tiết từng thành phần trong phễu sàng lọc SmartShield v2.0, vui lòng truy cập các phụ lục báo cáo chuyên sâu dưới đây:

1. 📘 **[CHUYÊN ĐỀ 1: PHƯƠNG PHÁP LUẬN NGHIÊN CỨU & KIỂM ĐỊNH THỐNG KÊ](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/01_METHODOLOGY.md)**: Quy trình xử lý EDA, lọc Ghost Users, kiểm định phi tham số Mann-Whitney U và Chi-Square độc lập.
2. 📘 **[CHUYÊN ĐỀ 2: BỘ TỪ ĐIỂN ĐẶC TRƯNG HỌC MÁY](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/02_FEATURE_CATALOG.md)**: Danh mục đặc trưng phân stage theo phễu sàng lọc, công thức LaTeX cho DTI, Card Skewness, Portfolio Util và Credit Camouflage.
3. 📘 **[CHUYÊN ĐỀ 3: BÁO CÁO PHẢN BIỆN ĐỐI KHÁNG](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/03_ADVERSARIAL_AUDIT.md)**: Quá trình lượng hóa và khắc phục 5 lỗ hổng kiến trúc lớn (Target Leakage, Cold-Start, SLA, KMeans cluster bias, Label contamination).
4. 📘 **[CHUYÊN ĐỀ 4: BẢNG ĐIỂM MÔ HÌNH HỌC MÁY](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/04_MODEL_SCORECARD.md)**: ML Scorecard chi tiết so sánh hiệu năng các phiên bản và kết quả thử nghiệm cắt bỏ đặc trưng (Ablation).
5. 📘 **[CHUYÊN ĐỀ 5: NHẬT KÝ QUYẾT ĐỊNH KIẾN TRÚC](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/05_ARCHITECTURE_ADR.md)**: Nhật ký ADRs 1-5 ghi nhận lý do lựa chọn DualModelEngine class, DBSCAN, sentinel values và ThreadPoolExecutor.
6. 📘 **[CHUYÊN ĐỀ 6: BÁO CÁO TÍNH NĂNG API & BẢNG KIỂM THỬ](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/final_report/06_API_TESTING_REPORT.md)**: Hiện thực hóa lớp giao tiếp API, hàng đợi bất đồng bộ, cơ chế fallback an toàn và bảng log chi tiết 36 ca unit test.
