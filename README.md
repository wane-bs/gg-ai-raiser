# 🛡️ SmartShield: Continuous Identity Assurance & Behavioral Risk Engine
### (Hệ thống Giám sát Rủi ro Đa tầng, eKYC Động & Agentic GenAI Profiler)

> **Sản phẩm dự thi AI Riser Vietnam 2026: Vibe Coding Day**  
> **Đơn vị tổ chức**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
> **Chủ đề chính**: `#BuildwithGoogleAI` | `#VibeCoding`

---

## 1. 🏗️ Kiến Trúc Hệ Thống & Luồng Xử Lý (End-to-End Pipeline)

SmartShield là hệ thống giám sát rủi ro 3 tầng kết hợp **Machine Learning truyền thống** và **Google GenAI Profiler (Gemini API)**:

```mermaid
graph TD
    A["Core Banking Data<br/>(Users + Cards + Txns + MCC)"] --> B["TẦNG 1: Static Onboarding & eKYC Assurance<br/>(AVS Match, Logic Nhân khẩu, Dynamic Age)"]
    B --> C["TẦNG 2: Continuous Behavioral Engine<br/>(Risk Velocity 7d/30d/90d, Red MCC K-Means, Framework 4 Score)"]
    C --> D["Hybrid Predictive Engine<br/>(LightGBM / XGBoost Regressor + Isolation Forest)"]
    D --> E["Continuous Risk Score & SHAP Top Features<br/>(Risk Level: HIGH / MEDIUM / LOW)"]
    
    subgraph GenAI ["TẦNG 3: Intelligent Decisioning & GenAI Profiler (#BuildwithGoogleAI)"]
        E --> F["Google Gemini API Router Engine"]
        F --> F1["Explainable AI Diagnostic Report (Low Risk < 35: Báo cáo IFRS 9 Stage 1)"]
        F --> F2["Smart Restructuring & Early Collection (Medium Risk 35-70: Gói hỗ trợ trả góp < 35% income)"]
        F --> F3["Skip-Tracing & High Evasion Risk (High Risk >= 70: Khóa thẻ & Hồ sơ điều tra thực địa)"]
    end
```

---

## 📁 Cấu Trúc Thư Mục Dự Án (Project Directory Tree)

Chi tiết cấu trúc và chức năng các thư mục trong dự án được tách riêng tại tài liệu:
👉 **[PROJECT_STRUCTURE.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/PROJECT_STRUCTURE.md)** (Bản đồ thư mục & Hiện trạng logic phiên bản hiện tại).

---

## 💻 SmartShield Web Dashboard UI (Stitch Powered)
Hệ thống đã được tích hợp giao diện **Cyber-Glassmorphism UI** hiển thị trọn vẹn 3 tầng rủi ro:
* **Địa chỉ Dashboard**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
* **Swagger API Docs**: [http://localhost:8080/docs](http://localhost:8080/docs)

---

## 2. 💡 Chi Tiết 3 Tầng Kiến Trúc Nghiệp Vụ

### **Tầng 1: Static Onboarding Verification & eKYC Assurance (Risk Tech Engine)**
* **Mục tiêu**: Chặn đứng các hồ sơ giả lập (Synthetic ID) ngay tại bước đăng ký vay/mở thẻ tín dụng.
* **Module xử lý**:
  - `src.data.demographic_checker.DemographicChecker`: Đối soát tính hợp lý nhân khẩu (`current_age`, `birth_year`, `retirement_age`, `yearly_income`).
  - `src.data.avs_validator.AVSValidator`: Xác minh địa chỉ AVS (`errors = 'Bad Zipcode'`).
  - Lọc người dùng ma (Ghost Users) và chuẩn hóa độ tuổi động 2024.

### **Tầng 2: Continuous eKYC & Transaction Monitoring (Behavioral Engine)**
* **Mục tiêu**: Phát hiện hành vi chiếm đoạt tài khoản (ATO) và bùng nợ/tẩu tán tài sản (Bust-Out) thông qua phân tích chuỗi thời gian.
* **Logic xử lý**:
  - **Risk Velocity & Multi-Window Interactions**: Tính toán gia tốc rủi ro ngắn-dài hạn (`rolling_velocity_7_30`, `error_velocity_7_30`, `mcc_c1_velocity_7_90`).
  - **Quantitative Red MCC Discovery**: Định lượng 21 mã Red MCCs có tỷ lệ lỗi cao ($> 3\%$) hoặc Credit Score thấp ($< 710$), phân cụm K-Means ($k=3$) để theo dấu dòng tiền.
  - **Lưu ý**: Logic ML đã loại bỏ hoàn toàn Geofraud/Vận tốc di chuyển vật lý để đảm bảo độ tin cậy và không rò rỉ dữ liệu.

### **Tầng 3: Intelligent Decisioning & XAI Dashboard (Analytics & BI Layer)**
* **Mục tiêu**: Phân loại rủi ro, giải trình nguyên nhân và tự động hóa kích hoạt vận hành qua Gemini API.
* **Module xử lý**:
  - `src.models.hybrid_model.HybridRiskModel`: Hồi quy điểm rủi ro Framework 4 (LightGBM Regressor) + Dò bất thường không giám sát (Isolation Forest).
  - `src.models.shap_explainer.RiskSHAPExplainer`: Trích xuất Top SHAP Contributors.
  - `src.models.cutoff_optimizer.CutoffOptimizer`: Tối ưu hóa F1-score, PR-AUC & Dynamic Cut-offs.
  - `src.models.genai_router.GenAIRouter`: Định tuyến tự động 3 chế độ (XAI Report, Collection, Skip-Tracing) sử dụng điểm rủi ro liên tục và các System Prompt mới bằng tiếng Việt mà không chứa payload tọa độ địa lý.

---

## 3. 🚀 Hướng Dẫn Cài Đặt & Khởi Chạy

### 1. Cài đặt Môi trường
```bash
pip install -r requirements.txt
```

### 2. Thiết lập Biến Môi trường Gemini API
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Linux / MacOS
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### 3. Chạy Toàn Bộ Kiểm Thử (Automated Tests)
```bash
python -m pytest -v
```

### 4. Thực Thi Kịch Bản CLI Tự Động (Scripts Execution)
* **Huấn luyện chéo & sinh Leaderboard ML (Tầng 2)**:
  ```bash
  python scripts/run_backtest.py
  ```
* **Chạy thử nghiệm định tuyến GenAI Router & Gemini API (Tầng 3)**:
  ```bash
  python scripts/run_genai_demo.py
  ```

---

## 4. 📚 Hệ Thống Tài Liệu Kỹ Thuật (Documentation Portal)

Toàn bộ tài liệu phân tích nghiệp vụ, kiến trúc, thực nghiệm ML và GenAI được lưu trữ và lập chỉ mục chi tiết tại **[docs/index.md](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md)**:

* 🏆 **[BÁO CÁO CÔNG NGHỆ TỔNG HỢP DỰ ÁN (MASTER REPORT)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/SMARTSHIELD_CONSOLIDATED_REPORT.md)**
* 📄 [Bản Đồ Chỉ Mục Toàn Diện (Documentation Portal)](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md)
