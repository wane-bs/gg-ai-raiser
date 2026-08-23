"""
Optimize Notebook Template Script
---------------------------------
Dùng để tự động đọc cấu trúc JSON của tệp .ipynb, chèn mã nguồn kiểm định
thực chứng và cập nhật lại nội dung các cell Markdown "Đánh giá".
"""

import os
import json

def optimize_notebook(notebook_path, updates_dict):
    """
    updates_dict có cấu trúc:
    {
        cell_index: {
            'action': 'replace_markdown' | 'append_code',
            'content': [danh sách các dòng chuỗi kết thúc bằng \n]
        }
    }
    """
    if not os.path.exists(notebook_path):
        print(f"Không tìm thấy tệp notebook: {notebook_path}")
        return

    with open(notebook_path, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    cells = nb['cells']

    for cell_idx, update in updates_dict.items():
        if cell_idx >= len(cells):
            continue

        target_cell = cells[cell_idx]
        action = update.get('action')
        content = update.get('content', [])

        if action == 'replace_markdown' and target_cell['cell_type'] == 'markdown':
            target_cell['source'] = content
            print(f"Đã cập nhật Markdown tại Cell {cell_idx}")

        elif action == 'append_code' and target_cell['cell_type'] == 'code':
            existing_code = "".join(target_cell['source'])
            # Tránh chèn trùng lặp nếu code đã tồn tại
            if content[0].strip() not in existing_code:
                target_cell['source'] = target_cell['source'] + content
                print(f"Đã chèn thêm mã kiểm định vào Code Cell {cell_idx}")

    # Ghi lại tệp Notebook dưới dạng UTF-8
    with open(notebook_path, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)
    print(f"Đã tối ưu hóa và lưu thành công: {notebook_path}")

if __name__ == '__main__':
    # Ví dụ minh họa sử dụng
    sample_notebook = r"c:\Users\FUJITSU\Downloads\ai-riser\notebooks\presentation_analyst.ipynb"
    sample_updates = {
        4: {
            'action': 'replace_markdown',
            'content': [
                "### Đánh giá (Fact-based Validation)\n",
                "* **Kết quả thực tế**: Giả thuyết đã được kiểm định với p-value < 0.05.\n"
            ]
        }
    }
    # optimize_notebook(sample_notebook, sample_updates)
