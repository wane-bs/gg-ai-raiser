<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](01_METHODOLOGY.md)**

</div>

# CHUYÊN ĐỀ 1: PHƯƠNG PHÁP LUẬN NGHIÊN CỨU & KIỂM ĐỊNH THỐNG KÊ
## Quy Trình Sàng Lọc Phễu Đầu Vào (Top of Funnel), Loại Bỏ Ghost Users & Kiểm Định Nghiệp Vụ
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Phương Pháp Luận (Abstract)
Chuyên đề này trình bày nền tảng lý thuyết và thực nghiệm thống kê được áp dụng ở **Giai đoạn Đầu phễu (Top of Funnel - Tầng 1)** của SmartShield v2.0. Mục tiêu là xác minh tính toàn vẹn của dữ liệu đầu vào, xử lý hiện tượng thiên vị sống sót (Survivorship Bias) bằng cách cô lập "Ghost Users" (khách hàng không hoạt động), và thực hiện các phép kiểm định phi tham số nhằm chứng minh tính dị biệt mang ý nghĩa thống kê của danh mục 21 Red MCCs rủi ro cao.

---

## 1. 🔍 Phễu Sàng Lọc eKYC Đầu Vào & Lọc Ghost Users

Giai đoạn đầu tiên của quy trình sàng lọc nhằm loại bỏ các hồ sơ giả lập hoặc hồ sơ rác trước khi dữ liệu được chuyển đến mô hình học máy.

```
       [Raw Database: 2,000 Users]
                    │
                    ▼
          [Lọc Ghost Users]  ◄─── Bỏ 155 tài khoản không có giao dịch trong 3 năm
                    │
                    ▼
       [Active Users: 1,845 Users]
                    │
                    ├─► Thử nghiệm Onboarding eKYC: Tuổi động 2024
                    ├─► Kiểm định chéo địa lý: AVS GPS distance
                    └─► Phân loại Cohort: Tenure <= 30d (Cold) vs Tenure > 30d (Warm)
```

### 1.1. Bản chất của Ghost Users & Thiên Vị Sống Sót (Survivorship Bias)
Phân tích tại [`presentation_analyst_v2.ipynb`](../../notebooks/presentation_analyst_v2.ipynb) chỉ ra rằng **155 hồ sơ (7.75%)** là các tài khoản mở nhưng không hoạt động. Trong thực tế quản lý rủi ro tín dụng:
- Các tài khoản này đại diện cho nguy cơ **Sleeper Fraud** (kẻ gian nuôi tài khoản tạo điểm tín dụng rồi rút cạn hạn mức sau nhiều năm).
- Tuy nhiên, trong phạm vi huấn luyện mô hình hành vi dòng tiền (Behavioral ML), việc giữ lại các hồ sơ không phát sinh bất kỳ dòng tiền nào sẽ tạo ra bias nghiêm trọng, làm giảm khả năng phân biệt của mô hình đối với các đặc trưng trượt (rolling features). Do đó, bộ lọc phễu đầu vào chỉ cho phép **1,845 active users** đi tiếp vào thân phễu.

---

## 2. 🔬 Kiểm Định Thống Kê Phi Tham Số Xác Lập Red MCCs

Để chứng minh tính rủi ro vượt trội của **21 mã Red MCCs** có tỷ lệ lỗi giao dịch $> 3\%$ hoặc điểm tín dụng trung bình $< 710$, chúng tôi áp dụng 2 phép kiểm định phi tham số cổ điển.

### 2.1. Phép Thử Mann-Whitney U (So Sánh Điểm Tín Dụng)
Sử dụng khi giả định về phân phối chuẩn (Normality assumption) của điểm tín dụng bị vi phạm. Phép thử đánh giá xem phân phối điểm tín dụng của nhóm giao dịch qua mã Red MCCs ($X_1$) có thấp hơn nhóm giao dịch thông thường ($X_2$) hay không.

* **Giả thuyết Không ($H_0$)**: Phân phối điểm tín dụng của hai nhóm là tương đương.
  $$P(X_1 > X_2) = P(X_2 > X_1) = 0.5$$
* **Giả thuyết Đối ($H_1$)**: Phân phối điểm tín dụng nhóm Red MCCs thấp hơn đáng kể.
  $$P(X_1 < X_2) > 0.5$$
* **Kết quả**: 
  $$p\text{-value} = 1.6167 \times 10^{-9} < 0.05$$
* **Ý nghĩa**: Bác bỏ $H_0$. Có sự suy giảm điểm tín dụng rõ rệt mang ý nghĩa thống kê của nhóm khách hàng giao dịch tại Red MCCs. Đây là cơ sở khoa học để mô hình ML sử dụng Red MCCs làm đặc trưng dự đoán thấu chi.

### 2.2. Phép Thử Chi-Square ($\chi^2$) Độc Lập (Tương Quan Lỗi Giao Dịch)
Đánh giá mức độ tương quan giữa cờ lỗi giao dịch (`is_error` $\in \{0, 1\}$) và cờ danh mục Red MCCs (`is_red_mcc` $\in \{0, 1\}$).

* **Công thức**:
  $$\chi^2 = \sum \frac{(O - E)^2}{E}$$
  Trong đó $O$ là giá trị quan sát thực tế (Observed), $E$ là giá trị kỳ vọng lý thuyết nếu hai biến độc lập (Expected).
* **Kết quả**:
  $$\chi^2 = 21.2996, \quad p\text{-value} = 3.9282 \times 10^{-6} < 0.05 \quad (\text{Bác bỏ } H_0)$$
* **Ý nghĩa**: Bác bỏ sự độc lập. Sự xuất hiện của các lỗi giao dịch như dò PIN, CVV phụ thuộc chặt chẽ vào việc giao dịch có diễn ra tại mã danh mục Red MCCs hay không.

---

## 3. 🎯 Kết Luận Cho Bước Sàng Lọc Đầu Phễu
Quy trình sàng lọc đầu phễu đã thiết lập thành công bộ dữ liệu đầu vào sạch, loại bỏ Ghost Users để tránh survivorship bias, và chứng minh bằng thống kê toán học rằng Red MCCs là một tín hiệu rủi ro thực chứng mạnh mẽ chứ không phải là ngẫu nhiên, sẵn sàng cung cấp các đặc trưng chất lượng cao cho thân phễu sàng lọc tiếp theo.
