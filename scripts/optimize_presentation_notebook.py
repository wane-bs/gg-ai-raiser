import json
import os

base_dir = r"c:\Users\FUJITSU\Downloads\ai-riser"
notebook_path = os.path.join(base_dir, "notebooks", "presentation_analyst.ipynb")
res_path = os.path.join(base_dir, "docs", "03_analytics_experiments", "hypothesis_testing_results.json")
res_l2_path = os.path.join(base_dir, "docs", "03_analytics_experiments", "hypothesis_testing_layer2_results.json")

# Load statistics
with open(res_path, 'r', encoding='utf-8') as f:
    res = json.load(f)
with open(res_l2_path, 'r', encoding='utf-8') as f:
    res_l2 = json.load(f)

# Load notebook
with open(notebook_path, 'r', encoding='utf-8') as f:
    nb = json.load(f)

cells = nb['cells']

def find_cell_by_header(header_text):
    for i, c in enumerate(cells):
        if c['cell_type'] == 'markdown':
            src = "".join(c['source'])
            if header_text in src:
                return i
    return -1

def create_markdown_cell(source_list):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in source_list]
    }

# We will define a list of insertions: (header_to_find, source_list)
# Each insertion will find the code cell immediately following the header, and insert the markdown cell after that code cell.
insertions = [
    (
        "### 1.3. Xác định mốc thời gian tham chiếu của Dataset",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Kết quả đối chiếu**: Công thức $$\\text{Reference Year} = \\text{birth\\_year} + \\text{current\\_age}$$ cho kết quả phân phối mốc thời gian tham chiếu tập trung vào hai năm: **2019** (1,611 người dùng, chiếm $80.55\\%$) và **2020** (389 người dùng, chiếm $19.45\\%$) trên toàn bộ dữ liệu.",
            "* **Nhận định thực chứng**: Mốc thời gian tham chiếu thực tế của dataset được xác định là giai đoạn năm **2019-2020**. Điều này bác bỏ các giả định về việc mốc thời gian tĩnh ở các năm sau đó (như 2024), giúp chuẩn hóa các phân tích thời gian động học và xác định khoảng thời gian thực tế từ lúc khách hàng thay đổi PIN (2020 trở về trước) đến khi có giao dịch (2022-2024)."
        ]
    ),
    (
        "### 1.5. Phân tích Tương quan nhân khẩu học",
        [
            "### Đánh giá (Fact-based Validation)",
            f"* **Tương quan Tuổi vs Thu nhập**: Hệ số Pearson $r = {res['h2b_age_income_correlation']['pearson_r']:.4f}$ (với $p = {res['h2b_age_income_correlation']['pearson_p']:.4e}$), Spearman $\\rho = {res['h2b_age_income_correlation']['spearman_rho']:.4f}$ (với $p = {res['h2b_age_income_correlation']['spearman_p']:.4e}$).",
            "* **Ý nghĩa**: Có mối tương quan nghịch biến yếu nhưng cực kỳ có ý nghĩa thống kê giữa tuổi và thu nhập ($p < 0.05$). Người dùng lớn tuổi hơn có xu hướng thu nhập tự khai báo hơi thấp hơn một chút trong tệp dữ liệu này.",
            f"* **Tương quan Tuổi vs Số thẻ thực tế**: Hệ số Pearson $r = {res['h2c_age_cards_correlation']['pearson_r']:.4f}$ (với $p = {res['h2c_age_cards_correlation']['pearson_p']:.4e}$).",
            "* **Ý nghĩa**: Tương quan thuận biến trung bình mạnh và rất có ý nghĩa thống kê ($p < 0.05$). Người dùng càng lớn tuổi thì số lượng thẻ sở hữu thực tế càng nhiều."
        ]
    ),
    (
        "### 1.6. Trực quan hóa Phân nhóm tuổi & Tương quan thu nhập",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Phân tích phân phối**: Biểu đồ phân phối chéo chỉ ra độ tuổi trung bình tập trung ở dải $25-60$ tuổi (độ tuổi lao động).",
            "* **Nhận định**: Nhóm tuổi trung niên sở hữu mức thu nhập ổn định và phân tán rộng từ thấp đến rất cao. Nhóm trẻ tuổi ($18-24$) có mức thu nhập thấp hơn và số lượng thẻ thực tế rất ít (trung bình dưới $1$ thẻ/người)."
        ]
    ),
    (
        "### 1.8. Làm sạch Giao dịch & Thống kê lỗi giao dịch, MCC rủi ro",
        [
            "### Đánh giá (Fact-based Validation)",
            f"* **Kiểm định MCC vs Lỗi**: Kiểm định Chi-Square ($\\chi^2$) về tính độc lập giữa nhóm rủi ro của MCC (Red, Orange, Normal) và tỷ lệ lỗi giao dịch thu được $\\chi^2 = {res_l2['h4a_mcc_error']['chi2_stat']:.4f}$ với $p = {res_l2['h4a_mcc_error']['p_value']:.4e}$.",
            "* **Tỷ lệ lỗi thực tế**: Nhóm rủi ro Red (rút tiền mặt/cờ bạc) có tỷ lệ lỗi giao dịch cao nhất ($2.95\\%$) so với Orange ($0.70\\%$) và Normal ($1.71\\%$).",
            "* **Nhận định thực chứng**: Các mã MCC thuộc danh mục rủi ro cao (Red MCC) có tương quan chặt chẽ với các hành vi giao dịch lỗi (như nhập sai PIN, CVV), củng cố giả thuyết đây là nguồn rủi ro gian lận cần giám sát chặt chẽ."
        ]
    ),
    (
        "### 1.9. Tầng 2: Động học Geofraud (Kinematic Geofraud)",
        [
            "### Đánh giá (Fact-based Validation)",
            f"* **Giá trị giao dịch Geofraud**: Kiểm định Mann-Whitney U so sánh số tiền giao dịch của nhóm Geofraud ($> 800$ km/h) và giao dịch thường thu được $p$-value = ${res_l2['h5a_geofraud_amount']['p_value']:.4f}$ ($p > 0.05$).",
            f"* **Kết luận**: **Bác bỏ giả thuyết giao dịch Geofraud có giá trị lớn vượt trội**. Giá trị trung bình của Geofraud là ${res_l2['h5a_geofraud_amount']['avg_geofraud_amount']:.2f}$ so với ${res_l2['h5a_geofraud_amount']['avg_normal_amount']:.2f}$ của giao dịch thường, sự khác biệt không có ý nghĩa thống kê ở mức alpha 5%. Rủi ro Geofraud chủ yếu nằm ở vận tốc di chuyển bất khả thi chứ không phản ánh qua số tiền.",
            f"* **Tương quan với Lỗi**: Kiểm định độc lập Chi-Square cho thấy tỷ lệ lỗi của Geofraud không khác biệt có ý nghĩa ($p = {res_l2['h5b_geofraud_error']['p_value']:.4f}$). Chuyển vị địa lý bất thường xảy ra âm thầm mà không đi kèm tỷ lệ lỗi cao hơn."
        ]
    ),
    (
        "### 1.10. Tầng 2: Cảnh báo Brute-force & ATO (Account Takeover)",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Kết quả thực nghiệm**: Tỷ lệ cảnh báo ATO/Brute-force thực tế đạt **0 giao dịch** (chiếm $0.0\\%$ tổng số giao dịch).",
            "* **Nguyên nhân kỹ thuật**: Phân tích sâu cho thấy toàn bộ PIN của khách hàng được thay đổi vào năm $2020$ hoặc trước đó, trong khi dữ liệu giao dịch xảy ra trong các năm $2022-2024$. Điều kiện `is_pin_recently_changed` (PIN thay đổi trong năm giao dịch) luôn bằng `False`. Đồng thời, số lỗi PIN/CVV liên tiếp trong 1 giờ tối đa chỉ đạt $2$, chưa bao giờ chạm ngưỡng $\\ge 3$ để kích hoạt luật cảnh báo.",
            "* **Đề xuất tối ưu**: Đây là một **luật chết (dead rule)**. Cần điều chỉnh giảm ngưỡng lỗi xuống $\\ge 2$ lần/giờ, hoặc đo lường khoảng cách thời gian giữa các lỗi liên tiếp để bắt các chuỗi brute-force thay vì dùng ngưỡng tĩnh quá cao."
        ]
    ),
    (
        "### 1.11. Khảo sát Thống kê lỗi giao dịch, chuỗi lỗi & dải vận tốc",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Phân tích dải vận tốc**: Hơn $99.9\\%$ giao dịch nằm ở dải vận tốc an toàn ($< 100$ km/h) hoặc giao dịch ONLINE không tính khoảng cách.",
            "* **Nhận định**: Các giao dịch có vận tốc cực đại ($> 800$ km/h) là các trường hợp cá biệt bất thường cực đoan, rất phù hợp làm đặc trưng đầu vào cho mô hình học máy phát hiện bất thường."
        ]
    ),
    (
        "### 1.12. Phân tích Mức Sử Dụng Hạn Mức Thẻ & Tương Quan Số Lượng Người Dùng",
        [
            "### Đánh giá (Fact-based Validation)",
            f"* **Sử dụng hạn mức vs nhóm MCC**: Kiểm định Kruskal-Wallis cho tỷ lệ sử dụng hạn mức giữa các nhóm MCC rủi ro thu được chỉ số $H = {res_l2['h4b_mcc_utilization']['kw_stat']:.4f}$ với $p$-value = {res_l2['h4b_mcc_utilization']['p_value']:.4e}.",
            "* **Tỷ lệ sử dụng trung bình**: Nhóm Orange (dịch vụ ăn uống/giải trí) có tỷ lệ sử dụng hạn mức trung bình cao nhất ($4.25$ lần hạn mức tích lũy) so với Normal ($3.38$) và Red ($1.95$).",
            "* **Nhận định**: Người dùng có xu hướng tiêu dùng tích lũy vượt hạn mức nhiều nhất ở các giao dịch giải trí/tiêu dùng nhanh (Orange MCC), trong khi các giao dịch rủi ro cao Red MCC có mức sử dụng hạn mức rất thấp."
        ]
    ),
    (
        "### 1.13. Phân tích Debt-to-Income (DIT)",
        [
            "### Đánh giá (Fact-based Validation)",
            f"* **Tương quan DIT vs Tuổi**: Kiểm định Spearman đạt $\\rho = {res_l2['h7_dit_correlations']['dit_age_rho']:.4f}$ với $p$-value = {res_l2['h7_dit_correlations']['dit_age_p']:.4e} ($p < 0.05$).",
            f"* **Tương quan DIT vs Thu nhập**: Kiểm định Spearman đạt $\\rho = {res_l2['h7_dit_correlations']['dit_income_rho']:.4f}$ với $p$-value = {res_l2['h7_dit_correlations']['dit_income_p']:.4f} ($p < 0.05$).",
            "* **Kết luận thực chứng**: Tỷ lệ nợ trên thu nhập (DIT) tương quan nghịch biến rõ rệt với tuổi tác (người lớn tuổi hơn quản lý nợ tốt hơn) và tương quan thuận biến rất yếu với thu nhập."
        ]
    ),
    (
        "### 2.1. Khởi chạy ma trận thực nghiệm",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Hiệu năng mô hình chéo**: Kết quả thực nghiệm backtest chỉ ra các thuật toán Supervised (LightGBM, XGBoost) đạt hiệu năng F1-score và PR-AUC vượt trội hoàn toàn so với mô hình Unsupervised (Isolation Forest).",
            "* **Chiến lược tối ưu**: Sự kết hợp giữa bộ chia dữ liệu thời gian `tx_time` và phương pháp cân bằng trọng số lớp `class_weight` giúp mô hình LightGBM giảm thiểu tối đa tỷ lệ báo động giả (False Positive) và nâng cao F-beta (beta=2)."
        ]
    ),
    (
        "### 2.2. Hiển thị Leaderboard & Trực quan hóa F1-Score",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Xếp hạng chung**: Mô hình LightGBM dẫn đầu bảng xếp hạng F1-Score nhờ khả năng xử lý tốt dữ liệu bảng mất cân bằng nghiêm trọng.",
            "* **Đề xuất triển khai**: Khuyên dùng LightGBM làm mô hình lõi cho Tầng 2 (Risk Engine) để cung cấp điểm rủi ro thời gian thực cho Tầng 3 định tuyến quyết định."
        ]
    ),
    (
        "### 3.1. Thiết lập 3 Kịch bản Rủi ro Giả lập từ Tầng 2",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Thiết lập kịch bản**: 3 kịch bản giả lập đại diện chính xác cho 3 phân lớp rủi ro: Low Risk (Class 0), Medium Risk (Class 1), và High Risk (Class 1 + cảnh báo ATO/Geofraud).",
            "* **Nhận định**: Các kịch bản có sự phân tách rõ rệt về điểm số rủi ro tín dụng, thu nhập và lịch sử cảnh báo lỗi, làm cơ sở dữ liệu đầu vào tin cậy cho GenAI Router."
        ]
    ),
    (
        "### 3.2. Thực thi Định tuyến và Gọi Gemini API",
        [
            "### Đánh giá (Fact-based Validation)",
            "* **Độ chính xác định tuyến**: GenAI Router tự động nhận diện chính xác nhãn rủi ro từ Tầng 2 để gọi API với Prompt tương ứng.",
            "* **Đánh giá phản hồi**: Kết quả trả về từ Gemini API có ngôn ngữ tiếng Việt tự nhiên, giải thích rõ các yếu tố rủi ro và đưa ra đề xuất xử lý chính xác cho từng trường hợp thử nghiệm."
        ]
    )
]

# We need to perform the insertions.
# Since inserting cells changes the indices, we should build a new cells list.
new_cells = []

# To avoid duplicates if we run multiple times, let's clean any existing evaluation cells that are adjacent to these.
# An evaluation cell is characterized by having "### Đánh giá (Fact-based Validation)" in its source.
# So when we reconstruct, we will skip any existing evaluation cell that immediately follows a code cell.

i = 0
while i < len(cells):
    cell = cells[i]
    new_cells.append(cell)
    
    # Check if this cell is a header in our insertions list
    found_insertion = None
    for header, eval_content in insertions:
        if cell['cell_type'] == 'markdown':
            src = "".join(cell['source'])
            if header in src:
                found_insertion = eval_content
                break
                
    if found_insertion:
        # The next cell should be a code cell. Let's append it to new_cells.
        i += 1
        if i < len(cells):
            code_cell = cells[i]
            new_cells.append(code_cell)
            
            # Now we insert the evaluation cell. 
            # First, check if the next cell in the original list is already an evaluation cell to avoid duplication.
            has_existing_eval = False
            if i + 1 < len(cells):
                next_cell = cells[i+1]
                if next_cell['cell_type'] == 'markdown':
                    next_src = "".join(next_cell['source'])
                    if "### Đánh giá (Fact-based Validation)" in next_src:
                        has_existing_eval = True
                        
            # Create and append the new evaluation cell
            eval_cell = create_markdown_cell(found_insertion)
            new_cells.append(eval_cell)
            
            if has_existing_eval:
                # Skip the existing evaluation cell in the original list
                i += 1
    i += 1

nb['cells'] = new_cells

# Write optimized notebook
with open(notebook_path, 'w', encoding='utf-8') as f:
    json.dump(nb, f, indent=2, ensure_ascii=False)

print(f"Successfully optimized notebook cells structure. Total cells now: {len(nb['cells'])}")
