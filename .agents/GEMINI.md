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
1. **Bước 1**: Thực hiện sử dụng script `scripts/list_cells.py` để xác định chính xác số thứ tự (Index) và nội dung cell cần cập nhật.
2. **Bước 2**: Sử dụng công cụ kiểm thử thực thi `scratch/test_notebook_exec.py` để chạy thử nghiệm trước.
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