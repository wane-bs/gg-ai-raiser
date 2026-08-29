## 1. 📂 QUY TẮC QUẢN LÝ THƯ MỤC & ĐỊNH HƯỚNG CHỨC NĂNG

Hệ thống thư mục dự án được tổ chức và phân định trách nhiệm rõ ràng như sau:

| Thư mục | Định nghĩa & Hướng chức năng | Quy tắc ràng buộc an toàn |
| :--- | :--- | :--- |
| **`dataset/`** | Nơi lưu trữ toàn bộ dữ liệu thô đầu vào của ngân hàng (Users, Cards, Transactions). | **Tuyệt đối không sửa đổi.** Chỉ được phép đọc (`Read-only`). |
| **`src/`** | Mã nguồn lõi của hệ thống SmartShield (Logic eKYC, Geofraud, ML Hybrid, Gemini Router, API Endpoints). | Phải viết mã nguồn chạy độc lập, an toàn (`try-except`), tuân thủ Clean Architecture. |
| **`notebooks/`** | Chứa các tài liệu nghiên cứu tương tác (Jupyter Notebooks) thực hiện EDA và kiểm định giả thuyết. | Bắt buộc tuân thủ quy tắc cập nhật và thiết kế **3-Cell Pattern** dưới đây. |
| **`scripts/`** | Chứa các kịch bản thực thi CLI tự động (huấn luyện, chạy demo GenAI, hỗ trợ cấu hình). | Không chứa logic nghiệp vụ lõi, chỉ gọi API/hàm từ thư mục `src/`. |
| **`tests/`** | Hệ thống kiểm thử tự động (pytest) phân tầng cho logic và các API của SmartShield. | Mọi tính năng mới trong `src/` phải có kiểm thử tương ứng tại đây trước khi tích hợp. |
| **`docs/`** | Cổng tài liệu lưu trữ báo cáo kỹ thuật, chiến lược, kết quả backtest và tài liệu dự thi. | Cập nhật định kỳ để đồng bộ với kết quả thực nghiệm ML và GenAI. |
| **`scratch/`** | Thư mục chứa mã nháp, tệp thử nghiệm tạm thời được cấu hình bỏ qua bởi Git (`.gitignore`). | Lưu trữ các script nháp phục vụ kiểm tra nhanh tiến trình thực thi. |

---

## 2. 📓 QUY TẮC CẬP NHẬT CÁC FILE `.ipynb`

Để bảo đảm cấu trúc file Jupyter Notebook không bị hỏng khi cập nhật trực tiếp:
1. **Bước 1**: Sử dụng công cụ dòng lệnh `scratch/toolbox.py` với lệnh `notebook list <notebook_path>` hoặc `notebook view <notebook_path> --cells <indices>` để xác định chính xác số thứ tự (Index) và nội dung cell cần cập nhật.
2. **Bước 2**: Sử dụng công cụ dòng lệnh `scratch/toolbox.py` với lệnh `notebook run <notebook_path>` để chạy kiểm thử thực thi tất cả các code cells trước.
3. **Bước 3**: Gọi script hỗ trợ cập nhật tự động `scratch/update_notebook.py` để ghi đè hoặc chỉnh sửa cell thay vì sửa đổi thủ công trên định dạng JSON thô.

***Lưu ý***: khi tôi gọi vị trí 1 cell thì di chuyển theo cả cụm 3 cell và thay đổi hay điều chỉnh thì điều chỉnh cả 3 cell theo QUY TẮC THIẾT KẾ KHUNG 3-CELL PATTERN
---

## 3. 🎯 QUY TẮC THIẾT KẾ KHUNG 3-CELL PATTERN

Mỗi bước phân tích, kiểm định hoặc huấn luyện trong Notebook bắt buộc phải tuân thủ cấu trúc 3 Cell liên tiếp:

### **Cell 1 (Markdown) - Đặt Vấn Đề & Phương Pháp**
* 🎯 **Đặt Vấn Đề (Problem Statement)**: Xác định rõ mục tiêu kỹ thuật hoặc nghiệp vụ cần giải quyết.
* 💡 **Giả Thuyết Nghiệp Vụ (Hypothesis)**: Đưa ra dự đoán về kết quả kiểm định hoặc đặc tính dữ liệu.
* 🔬 **Phương Pháp Luận (Methodology)**: Công thức toán học (ví dụ: $v = \frac{\Delta d}{\Delta t}$), mô hình thống kê hoặc kiểm định thực tế được lựa chọn sử dụng.

### **Cell 2 (Code) - Thực Thi**
* 💻 Mã nguồn Python chuẩn hóa, tối ưu hiệu năng.
* Xử lý ngoại lệ chặt chẽ, chú thích rõ ràng các hàm và logic xử lý nghiệp vụ chính.

### **Cell 3 (Markdown) - Đánh Giá Đầu Ra & Quyết Định**
* 📊 **Khung Đánh Giá Đầu Ra (Output Evaluation)**: Trình bày, đánh giá chỉ số thống kê, bảng biểu và biểu đồ trực quan hóa.
* 📌 **Nhận Định Chuyên Gia (Analyst Insight)**: Xác nhận hoặc bác bỏ giả thuyết đặt ra ban đầu dựa trên kết quả thống kê thực tế.
* 🚀 **Hành Động Tiếp Theo (Actionable Next Steps)**: Đưa ra quyết định nghiệp vụ rõ ràng để chuyển tiếp sang bước phân tích tiếp theo.

---

## 4. ⚖️ QUY TẮC PHÁP LÝ & TÍN DỤNG BÌNH ĐẲNG (FAIR LENDING & RESPONSIBLE AI)

Mọi hoạt động phân tích dữ liệu, thiết lập quy tắc nghiệp vụ và xây dựng mô hình Machine Learning / AI trong dự án SmartShield bắt buộc phải tuân thủ nghiêm ngặt các quy định pháp lý quốc tế:

### **1. Đạo luật Cơ hội Tín dụng Bình đẳng – ECOA (Equal Credit Opportunity Act)**
* **Quản lý & Thực thi**: Hoa Kỳ (Cục Bảo vệ Tài chính Người tiêu dùng - CFPB & FED / Regulation B).
* **Quy định cốt lõi**: Nghiêm cấm mọi tổ chức tín dụng phân biệt đối xử hoặc từ chối cấp tín dụng dựa trên các yếu tố được bảo vệ (**Protected Characteristics**): Tuổi tác, Giới tính, Tình trạng hôn nhân, Chủng tộc, Màu da, Tôn giáo, Nguồn gốc quốc gia, hoặc việc nhận trợ cấp xã hội.
* **Quy tắc về hệ thống chấm điểm (Credit Scoring System)**:
  * Nếu sử dụng biến Tuổi tác, tuổi của người nộp đơn lớn tuổi ($\ge 62$ tuổi) **không được bị chấm điểm thấp hơn** so với người nộp đơn trẻ tuổi hơn có cùng điều kiện tài chính.
  * **Nghiêm cấm** đưa trực tiếp biến Giới tính (`gender`) hoặc Tình trạng hôn nhân vào hàm chấm điểm/mô hình ra quyết định.

### **2. Khung Pháp Lý & Tiêu Chuẩn Quốc Tế Khác**
* **EU Consumer Credit Directive (CCD II) & EU AI Act**: Nghiêm cấm phân biệt đối xử dịch vụ tài chính dựa trên giới tính, tuổi tác và nguồn gốc. Các mô hình ML phê duyệt rủi ro thuộc danh mục **Rủi ro cao (High-Risk AI)**, bắt buộc phải qua kiểm định thiên vị (**Bias Audit**) và đảm bảo tính giải trình (**Explainability**).
* **UK Equality Act 2010**: Cấm ngân hàng thiết lập quy tắc tự động loại trừ hoặc áp dụng lãi suất bất lợi dựa trên các đặc tính được bảo vệ (Tuổi, Giới tính).

### **3. Ứng Dụng Trong Xây Dựng Mô Hình Rủi Ro (Responsible AI / Fair Lending)**
* **Loại bỏ đặc trưng nhạy cảm (Fairness Exclusion)**: Tuyệt đối không đưa trực tiếp cột `gender` hoặc thiết lập các ngưỡng chặn cứng (Hard Rules) theo `current_age` vào ma trận biến đầu vào của mô hình Machine Learning ($X$).
* **Kiểm định Disparate Impact**: Định kỳ kiểm tra tỷ lệ phê duyệt giữa các nhóm nhân khẩu học để đảm bảo mô hình không tạo ra sự thiên vị ngầm (Proxy Bias) thông qua các biến tương quan gián tiếp.

---

## 5. 🔄 QUY TẮC ĐỒNG BỘ & THIẾT LẬP KÍCH THƯỚC CODE CELL GIỮA NOTEBOOK VÀ SRC/

Mọi Agent phát triển và duy trì hệ thống SmartShield bắt buộc phải tuân thủ nghiêm ngặt quy trình đồng bộ hóa mã nguồn giữa file Jupyter Notebook (`.ipynb`) và mã nguồn lõi trong thư mục `src/`:

### **1. Ràng buộc kích thước Code Cell**
* **Ngưỡng giới hạn**: Tuyệt đối không cho phép bất kỳ Code Cell nào trong các file Notebook có dung lượng **vượt quá 30 dòng code hoạt động** (không tính dòng trống và comment ngắn).
* **Mục tiêu**: Giữ cho Notebook nhẹ, dễ đọc, chỉ tập trung vào việc hiển thị, minh họa và gọi lệnh (Visualization & Execution).

### **2. Quy trình Chiết xuất & Tái cấu trúc (Notebook-to-Src Extraction)**
Khi một Code Cell đạt ngưỡng $> 30$ dòng, bắt buộc phải:
1. **Trích xuất logic lõi**: Di chuyển toàn bộ code tính toán dữ liệu phức tạp, xử lý thuật toán, hoặc cấu hình vẽ biểu đồ lớn vào các file module thích hợp trong `src/` (ví dụ: `src/data/`, `src/features/`, `src/models/`, `src/analytics/`).
2. **Khai báo Interface tường minh**: Viết tài liệu (Google-style docstring) mô tả chi tiết chức năng, kiểu đầu vào, đầu ra cho hàm vừa tạo.
3. **Cập nhật Notebook**: Thay thế code cũ trong cell đó thành **1 - 5 dòng code gọi hàm** từ `src/` bằng cách import trực tiếp.

### **3. Bảo đảm tính an toàn & Kiểm thử (Unit Testing Synchronization)**
* **pytest**: Mọi hàm/lớp mới sau khi trích xuất vào `src/` phải được bổ sung/mở rộng test case tương ứng ngay lập tức trong thư mục `tests/`.
* **Xác minh**: Luôn chạy bộ suite test bằng lệnh `python -m pytest tests/ -v` trước khi đánh giá hoàn thành nhiệm vụ để đảm bảo không xảy ra rò rỉ hoặc gãy trục logic.

### **4. Định nghĩa biến & Ràng buộc tương tác với `src/`**
Để tránh NameError và lỗi runtime khi đồng bộ mã nguồn giữa Notebook và `src/`, tuân thủ các niêm luật sau:
1. **Đồng bộ biến cơ sở (Base Directory)**: 
   - Kiểm tra kỹ biến thư mục gốc được khai báo tại Cell đầu tiên của mỗi notebook (ví dụ: `base_dir` tại `presentation_analyst_v2.ipynb` hoặc `BASE` tại `02_feature_backtest.ipynb`).
   - Tuyệt đối không hardcode hoặc sử dụng lẫn lộn giữa các notebook nếu không có khai báo tương ứng trong Namespace của cell.
2. **Cấu hình Loky/WMIC bypass (Bắt buộc trên Windows)**:
   - Các thuật toán phân cụm (`KMeans`) hoặc song song hóa (`joblib`) trên Windows có nguy cơ gọi tiến trình phụ `wmic` và gây lỗi `CreateProcess` nếu môi trường thiếu quyền hoặc thiếu PATH.
   - Bắt buộc khai báo `os.environ['LOKY_MAX_CPU_COUNT'] = '4'` (hoặc số core phù hợp) ngay tại cell import đầu tiên để chỉ định cứng số luồng cho joblib và bỏ qua bước quét `wmic`.
3. **Cấu hình đồ họa Headless (Tránh treo luồng plt.show)**:
   - Khi viết các kịch bản chạy thử tự động (CI/CD hoặc các script test nền như `run_notebook_cells.py`), phải chuyển backend của Matplotlib sang chế độ không tương tác bằng cách khai báo:
     ```python
     import matplotlib
     matplotlib.use('Agg')
     import matplotlib.pyplot as plt
     plt.show = lambda *args, **kwargs: None  # Mock để tránh blocking
     ```
4. **Niêm luật tương tác 1 chiều**:
   - Notebook và Scripts **chỉ được phép import mã nguồn từ `src/`**. Tuyệt đối không định nghĩa lại các hàm tiện ích local (như `get_age_bracket`, `get_half_year`) gây loãng và xung đột logic kiểm thử.
   - Khi chỉnh sửa Notebook, sử dụng công cụ tự động hóa hoặc toolbox để tương tác trên cấu trúc JSON, không sửa plain text để tránh làm hỏng định dạng file `.ipynb`.