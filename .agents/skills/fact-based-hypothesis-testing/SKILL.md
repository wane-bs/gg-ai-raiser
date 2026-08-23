---
name: fact-based-hypothesis-testing
description: Quy trình kiểm định giả thuyết thống kê thực chứng (Fact-based Hypothesis Testing) cho phân tích dữ liệu, tự động khởi tạo thư mục thực nghiệm, sinh mã kiểm định .py, tối ưu notebook và lập báo cáo LaTeX.
---

# Fact-based Hypothesis Testing Skill Guide

Skill này hướng dẫn chi tiết quy trình bóc tách các nhận định mang tính cảm tính hoặc thiếu cơ sở dữ liệu trong các phân tích dữ liệu (Exploratory Data Analysis - EDA), thiết lập và thực thi các phép kiểm định thống kê toán học chuẩn hóa theo nguyên lý **Fact-based**, tự động cập nhật mã nguồn/notebook và lập báo cáo khoa học phục vụ thuyết trình hoặc hồ sơ dự thi.

---

## 1. Quy trình Thực thi Chuẩn hóa 6 Bước

```mermaid
graph TD
    A["Bước 1: Quét mã & Bóc tách Giả thuyết cảm tính"] --> B["Bước 2: Tự động khởi tạo Thư mục Kiểm định"]
    B --> C["Bước 3: Lựa chọn Phép thử Thống kê Phù hợp"]
    C --> D["Bước 4: Viết & Thực thi Script Kiểm định .py Độc lập"]
    D --> E["Bước 5: Tự động Tối ưu hóa Notebook/Codebase"]
    E --> F["Bước 6: Tổng hợp Báo cáo Thực chứng (LaTeX/Mermaid)"]
```

### Bước 1: Quét mã nguồn & Bóc tách Giả thuyết cảm tính
1. Đọc lướt hoặc sử dụng công cụ liệt kê cấu trúc cell (`scripts/list_cells.py`) để phát hiện các cell Markdown (nhất là cell có tiêu đề "Đánh giá", "Nhận xét", "Insight") hoặc các điều kiện lọc tĩnh (`if condition`, hardcoded thresholds).
2. Phát hiện các nghi vấn như:
   - Nghi ngờ nhóm tuổi nhất định không hoạt động hoặc là tài khoản rác/ảo.
   - Nhận định một biến số không mang lại insight mà chưa kiểm tra tương quan thực tế.
   - Các bộ lọc rác (Junk filtering) loại bỏ hàng loạt người dùng dựa trên ngưỡng nhân khẩu học tĩnh mà không chứng minh được tính bất thường hay tính liên đới với gian lận/rời bỏ.
   - Đặt ngưỡng quy tắc (ví dụ: vận tốc, số lỗi liên tiếp) mà chưa đo lường sự khác biệt phân phối.

### Bước 2: Tự động Khởi tạo Thư mục Kiểm định Thực nghiệm
Trước khi thực thi tính toán, luôn kiểm tra và tự động khởi tạo thư mục lưu trữ kết quả để tránh phân mảnh:
- Thư mục báo cáo & dữ liệu nghiệm thu: `docs/03_analytics_experiments/`
- Thư mục hình ảnh & đồ thị chứng minh: `docs/assets/images/`

### Bước 3: Lựa chọn Phép thử Thống kê Toán học
Sử dụng cẩm nang tra cứu tại `references/statistical_test_cheat_sheet.md`:
* **Kruskal-Wallis Test**: Khi so sánh biến định lượng phân phối lệch giữa $>2$ nhóm phân loại (ví dụ: số giao dịch giữa các phân khúc tuổi).
* **Mann-Whitney U Test**: Khi so sánh biến định lượng giữa 2 nhóm độc lập không phân phối chuẩn (ví dụ: giá trị giao dịch Geofraud vs Thường).
* **Chi-Square Test ($\chi^2$)**: Khi kiểm tra tính độc lập/tương quan giữa 2 biến phân loại (ví dụ: nhóm MCC vs có lỗi giao dịch, nhóm Junk cũ vs nhãn gian lận).
* **Wilcoxon Signed-Rank Test**: Khi so sánh cặp biến định lượng liên quan (ví dụ: số thẻ tự khai báo vs số thẻ thực tế).
* **Spearman / Pearson Correlation**: Đánh giá độ mạnh và chiều hướng tương quan giữa 2 biến định lượng (ví dụ: Tuổi vs Thu nhập, DIT vs Tuổi).
* **Objective Churn Cohort Windowing**: Định nghĩa trạng thái rời bỏ khách quan bằng cửa sổ thời gian không hoạt động (ví dụ: $180$ ngày không giao dịch trước mốc cuối dataset).

### Bước 4: Viết và Thực thi Script Kiểm định `.py` Độc lập
1. Tạo script độc lập (ví dụ: `src/analytics/hypothesis_testing.py` hoặc tham khảo `templates/hypothesis_testing_template.py`).
2. Chạy script qua dòng lệnh để tính toán các chỉ số: Test Statistic ($H, U, \chi^2, r, \rho$), $p$-value, Tỷ lệ rời bỏ (Churn rate), Bảng phân phối chéo.
3. Xuất kết quả chi tiết thành tệp `hypothesis_testing_results.json`.

### Bước 5: Tự động Tối ưu hóa Codebase / Notebook `.ipynb`
1. **Tuyệt đối không sửa tay metadata** của tệp Jupyter Notebook.
2. Sử dụng mã nguồn tự động hóa (tham khảo `templates/optimize_notebook_template.py`) để:
   - Cập nhật nội dung Markdown: Ghi nhận kết quả thực chứng, chỉ rõ giả thuyết nào bị **Bác bỏ** hoặc **Xác nhận**.
   - Chèn đoạn mã thực thi kiểm định `scipy.stats` trực tiếp vào các Code cell tương ứng để người dùng có thể chạy lại độc lập.

### Bước 6: Tổng hợp Báo cáo Thực chứng (LaTeX / Mermaid)
Tạo tệp báo cáo Markdown toàn diện tại `docs/03_analytics_experiments/hypothesis_validation_report.md` tuân thủ các chuẩn:
- Mọi chỉ số thống kê, công thức toán học và $p$-value phải viết dưới dạng LaTeX inline `$p < 0.05$` hoặc block `$$\chi^2$$`.
- Có sơ đồ Mermaid trực quan hóa luồng kiểm định.
- Bảng tổng kết đối chứng rõ ràng các cột: STT, Giả thuyết, Phép kiểm định, Chỉ số thống kê, Trị số $p$-value, Kết luận thực chứng.

---

## 2. Các Tài nguyên Đi kèm
- **Cheat Sheet**: [`references/statistical_test_cheat_sheet.md`](file:///c:/Users/FUJITSU/Downloads/ai-riser/.agents/skills/fact-based-hypothesis-testing/references/statistical_test_cheat_sheet.md)
- **Template Script Kiểm định**: [`templates/hypothesis_testing_template.py`](file:///c:/Users/FUJITSU/Downloads/ai-riser/.agents/skills/fact-based-hypothesis-testing/templates/hypothesis_testing_template.py)
- **Template Tối ưu Notebook**: [`templates/optimize_notebook_template.py`](file:///c:/Users/FUJITSU/Downloads/ai-riser/.agents/skills/fact-based-hypothesis-testing/templates/optimize_notebook_template.py)
