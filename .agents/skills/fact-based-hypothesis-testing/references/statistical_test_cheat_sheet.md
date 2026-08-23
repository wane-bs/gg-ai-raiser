# Statistical Test Selection Cheat Sheet for Fact-based Data Analytics

Tài liệu này hướng dẫn lựa chọn phép kiểm định thống kê toán học (`scipy.stats`) phù hợp với từng bài toán kinh doanh và cấu trúc biến số thực tế.

---

## 1. Bảng Tra cứu Nhanh (Cheat Sheet Matrix)

| Loại dữ liệu Biến phụ thuộc ($Y$) | Loại dữ liệu Biến độc lập ($X$) | Phép thử Thống kê Khuyến nghị | Hàm Python (`scipy.stats`) | Lưu ý Thực tế |
| :--- | :--- | :--- | :--- | :--- |
| **Định lượng liên tục** (Lệch / Non-normal) | **Phân loại** ($>2$ nhóm) | **Kruskal-Wallis H-test** | `stats.kruskal(*groups)` | Phù hợp so sánh số giao dịch giữa các nhóm tuổi, chi tiêu theo hạng thẻ. |
| **Định lượng liên tục** (Non-normal) | **Nhị phân** (2 nhóm) | **Mann-Whitney U Test** | `stats.mannwhitneyu(x, y, alternative='greater')` | Phù hợp so sánh giá trị giao dịch Geofraud vs Thường. |
| **Phân loại / Tỷ lệ biến cố** | **Phân loại** | **Chi-Square ($\chi^2$) Test of Independence** | `stats.chi2_contingency(crosstab)` | Phù hợp đối chiếu nhóm MCC vs Trạng thái Lỗi, nhóm Junk vs Gian lận. Nếu tần số kỳ vọng $<5$, dùng Fisher's Exact Test (`stats.fisher_exact`). |
| **Định lượng Cặp** (Paired) | **Định lượng Cặp** | **Wilcoxon Signed-Rank Test** | `stats.wilcoxon(x, y)` | Đối chiếu số liệu tự khai báo vs thực tế. Nếu hiệu số toàn 0, kết luận khớp 100%. |
| **Định lượng liên tục** | **Định lượng liên tục** | **Spearman Rank Correlation** / **Pearson Correlation** | `stats.spearmanr(x, y)` / `stats.pearsonr(x, y)` | Spearman đo lường tương quan đơn điệu phi tuyến (Tuổi vs Thu nhập, DIT vs Tuổi). Pearson đo tương quan tuyến tính chuẩn. |

---

## 2. Tiêu chuẩn Đánh giá Trị số $p$-value

* Mức ý nghĩa tiêu chuẩn: $\alpha = 0.05$.
  * **$p < 0.05$**: Có ý nghĩa thống kê. **BÁC BỎ** giả thuyết $H_0$ (Không có sự khác biệt). Chấp nhận giả thuyết có mối liên hệ hoặc có sự khác biệt thực sự.
  * **$p \ge 0.05$**: Không đủ bằng chứng bác bỏ $H_0$. Kết luận hai biến số độc lập hoặc không có sự khác biệt có ý nghĩa thống kê trong mẫu dữ liệu.
* Trường hợp cỡ mẫu thưa thớt (Rare Events như Geofraud, ATO): Có thể xem xét mức ý nghĩa biên $\alpha = 0.10$ nhưng cần ghi chú rõ hạn chế về kích thước mẫu rủi ro.

---

## 3. Khung Đo lường Churn & Khách hàng Không Hoạt động (Objective Inactivity Windowing)

Khi muốn đánh giá xem một bộ lọc "Junk Users" theo luật cứng có hợp lý hay không, sử dụng phương pháp **Cohort theo Cửa sổ Thời gian**:
```python
# Xác định ngày giao dịch cuối cùng của mỗi khách hàng
max_dataset_date = df_tx['date_dt'].max()
user_last_tx = df_tx.groupby('client_id')['date_dt'].max()
df_users = df_users.merge(user_last_tx.rename('last_tx_date'), left_on='id', right_on='client_id', how='left')

# Tính số ngày không hoạt động
df_users['inactive_days'] = (max_dataset_date - df_users['last_tx_date']).dt.days.fillna(9999)

# Gắn nhãn Objective Churn (ví dụ: >= 180 ngày không giao dịch)
df_users['objective_churn'] = (df_users['inactive_days'] >= 180).astype(int)

# So sánh tỷ lệ churn giữa nhóm bị coi là junk và nhóm thường
crosstab_churn = pd.crosstab(df_users['is_junk_rule'], df_users['objective_churn'], normalize='index')
```
* **Quy tắc kết luận**: Nếu tỷ lệ Churn của nhóm Junk tương đương nhóm Thường ($|Churn_{Junk} - Churn_{Normal}| \approx 0$) và nhóm Junk có $\text{Fraud Rate} = 0$, kết luận bộ lọc Junk là **SAI LẦM (False Positives)** vì đang loại bỏ nhầm khách hàng tốt bình thường.
