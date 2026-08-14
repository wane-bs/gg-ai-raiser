# AI Debt Tracking & Risk Warning System (AI Tracking User Trốn Nợ)

## 1. Giới thiệu Dự án
Hệ thống AI phân tích, dự báo rủi ro vỡ nợ (Credit Default Risk) và phát hiện / theo dõi hành vi trốn nợ của người dùng (Debt Evader Tracking & Risk Scoring System).

## 2. Cấu trúc Dự án
```
ai-riser/
├── configs/             # Các tệp cấu hình mô hình và hệ thống (.yaml, .json)
├── dataset/             # Thư mục lưu trữ bộ dữ liệu (Được ignore trong git)
│   ├── Default of Credit Card Clients/
│   └── Home Credit Default Risk Feature Tools/
├── docs/                # Tài liệu kỹ thuật, báo cáo phân tích & thiết kế hệ thống
├── notebooks/           # Jupyter Notebooks cho EDA và thử nghiệm mô hình
├── src/                 # Mã nguồn chính của dự án
│   ├── api/             # API Service (FastAPI / Flask)
│   ├── data/            # Pipelines nạp và tiền xử lý dữ liệu
│   ├── features/        # Feature Engineering & Selection
│   ├── models/          # Huấn luyện, đánh giá và suy luận mô hình ML/DL
│   └── tracking/        # Logic phát hiện và theo dõi dấu hiệu trốn nợ
├── tests/               # Unit tests và Integration tests
├── .gitignore
└── README.md
```

## 3. Cài đặt & Khởi chạy
*(Đang cập nhật trong quá trình phát triển)*
