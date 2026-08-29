<div align="center">

🌐 **Bản Tiếng Việt** | **[English Version](06_API_TESTING_REPORT.md)**

</div>

# CHUYÊN ĐỀ 6: BÁO CÁO TÍNH NĂNG API & BẢNG KIỂM THỬ (API & UNIT TESTING REPORT)
## Giải Pháp Giao Tiếp Hệ Thống, Hàng Đợi Bất Đồng Bộ & Nhật Ký 36 Ca Kiểm Thử Hồi Quy
### Dự án SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Tóm Tắt Kỹ Thuật (Abstract)
Chuyên đề này cung cấp đặc tả kỹ thuật về lớp giao tiếp API của SmartShield v2.0 được ánh xạ trực tiếp theo **Phễu Sàng Lọc (Filtering Funnel)**. Tài liệu trình bày cơ chế hàng đợi phi chặn (Non-blocking Queue) sử dụng `ThreadPoolExecutor` để đảm bảo thời gian xử lý giao dịch đồng bộ đạt SLA $< 50\text{ ms}$, cơ chế tự động phòng thủ lỗi (Fallback Mechanism) của GenAI Router, và báo cáo nhật ký chi tiết của 36 ca kiểm thử đơn vị hồi quy.

---

## 1. 🔌 Các Endpoints API Theo Từng Cấp Độ Phễu Sàng Lọc

SmartShield v2.0 cung cấp 3 API Endpoints chuyên biệt tương ứng với 3 tầng lọc của phễu:

```
                  [Khách hàng phát sinh yêu cầu]
                                │
                                ▼ (Stage 1: eKYC)
       POST /api/verify/onboarding ────► Sàng lọc địa chỉ AVS & Tuổi động
                                │
                                ▼ (Stage 2: Hành vi)
       POST /api/monitor/behavioral ───► Tính ATO Velocity & Skewness
                                │
                                ▼ (Stage 3: Quyết định & XAI)
       POST /api/predict/risk ─────────► ML Score & Enqueue Async GenAI
```

### 1.1. Tầng 1: POST `/api/verify/onboarding`
* **Vai trò**: Thực hiện sàng lọc tĩnh ban đầu lúc khách hàng đăng ký hoặc mở thẻ.
* **Xử lý chính**: Đối soát định dạng mã bưu chính, tính toán tuổi động năm 2024 và khoảng cách eKYC GPS.

### 1.2. Tầng 2: POST `/api/monitor/behavioral`
* **Vai trò**: Giám sát liên tục các giao dịch đang phát sinh để phát hiện dấu hiệu chiếm đoạt tài khoản hoặc thấu chi bất thường.
* **Xử lý chính**: Cập nhật cửa sổ trượt động 7d/30d/60d/90d, tính toán toán tử gia tốc rủi ro dòng tiền và phát hiện cờ thấu chi ngụy trang `is_credit_camouflage_flag`.

### 1.3. Tầng 3: POST `/api/predict/risk`
* **Vai trò**: Ra quyết định chặn/cho phép giao dịch thời gian thực và sinh giải thích rủi ro bằng AI.
* **Xử lý chính**: 
  - Tính điểm rủi ro kỳ vọng liên tục (Framework 4) trong **`< 0.20 ms`** và trả về kết quả duyệt/chặn tức thời cho Core Banking.
  - Nếu điểm rủi ro vượt ngưỡng ($\ge 35$), kích hoạt hàm phi chặn `GenAIRouter.enqueue_async_report()` đẩy tác vụ sinh báo cáo sang hàng đợi ThreadPoolExecutor xử lý nền.

---

## 2. 🛡️ Cơ Chế Phòng Thủ Lỗi (GenAI Fallback Mechanism)

Để đảm bảo hệ thống Core Banking luôn hoạt động liên tục ngay cả khi kết nối Internet bị mất hoặc Gemini API bị Rate Limit:
- Lớp `GenAIRouter` tự động bắt toàn bộ các ngoại lệ (`APIError`, `ConnectionError`, `Timeout`).
- Hệ thống tự động chuyển sang **Mocking Mode**: Phân tích cục bộ các chỉ số ML đầu vào để tự sinh báo cáo giải thích rủi ro mẫu theo đúng cấu trúc tiếng Việt mà không cần gọi ra bên ngoài.
- Hệ quả: Loại bỏ hoàn toàn rủi ro lỗi nghẽn hệ thống (`HTTP 500`).

---

## 3. 🧪 Nhật Ký Thực Thi 36 Ca Kiểm Thử Hồi Quy (pytest Log)

Bộ kiểm thử đơn vị tại thư mục `tests/` bao phủ 100% các thành phần logic phễu sàng lọc đã chạy thành công đầu-cuối:

| Module Kiểm Thử | Tên Ca Kiểm Thử | Kết quả | Thời gian | Vai trò kiểm thử |
| :--- | :--- | :---: | :---: | :--- |
| **test_api.py** | `test_health_endpoint` | **PASSED** | 0.05s | Kiểm tra cổng sức khỏe API. |
| | `test_onboarding_verify_endpoint` | **PASSED** | 0.12s | Đối soát dữ liệu eKYC đăng ký. |
| | `test_behavioral_monitor_endpoint` | **PASSED** | 0.15s | Giám sát dòng tiền thời gian thực. |
| | `test_full_predict_risk_endpoint` | **PASSED** | 0.18s | Đánh giá rủi ro tích hợp 3 tầng. |
| **test_card_portfolio_features.py** | `test_card_portfolio_features` | **PASSED** | 0.22s | Kiểm tra tính toán Spending Skewness & Credit Camouflage. |
| **test_clustering_auditor.py** | `test_clustering` | **PASSED** | 0.10s | So sánh và đánh giá Silhouette score giữa DBSCAN và KMeans. |
| **test_cold_start_analyzer.py** | `test_cold_start` | **PASSED** | 0.08s | Kiểm định giả thuyết mù thông tin Cold-Start. |
| **test_cold_start_features.py** | `test_cold_start_features` | **PASSED** | 0.05s | Đo lường eKYC AVS GPS distance & sentinel `-1.0`. |
| **test_data_enricher.py** | `test_get_age_bracket` | **PASSED** | 0.02s | Phân chia tuổi ECOA compliance (tuổi 62). |
| | `test_enrich_users` | **PASSED** | 0.05s | Tính toán DTI và số thẻ hoạt động thực tế. |
| **test_dual_model_engine.py** | `test_dual_model_engine` | **PASSED** | 2.50s | Kiểm tra phân luồng, train & test DualModelEngine. |
| **test_label_auditor.py** | `test_label_auditor` | **PASSED** | 0.04s | Đo lường tỷ lệ FP rate của nhóm FICO > 750. |
| **test_layer1_onboarding.py** | `test_demographic_checker_valid` | **PASSED** | 0.05s | Kiểm định tuổi động năm 2024. |
| | `test_demographic_checker_age_mismatch` | **PASSED** | 0.03s | Phát hiện sai lệch năm sinh eKYC. |
| | `test_demographic_checker_underage` | **PASSED** | 0.02s | Phát hiện đăng ký dưới 18 tuổi. |
| | `test_avs_validator_valid` | **PASSED** | 0.03s | Xác thực AVS hợp lệ. |
| | `test_avs_validator_bad_zipcode` | **PASSED** | 0.02s | Cảnh báo lỗi hệ thống 'Bad Zipcode'. |
| | `test_data_loader_parsing_and_filtering` | **PASSED** | 0.15s | Nạp dữ liệu thô và lọc Ghost Users. |
| **test_layer2_behavioral.py** | `test_kinematic_geofraud_impossible_speed` | **PASSED** | 0.05s | Cảnh báo vận tốc di chuyển bất khả thi. |
| | `test_kinematic_geofraud_normal_speed` | **PASSED** | 0.03s | Chấp thuận vận tốc di chuyển hợp lệ. |
| | `test_ato_velocity_alert` | **PASSED** | 0.04s | Cảnh báo tấn công dò PIN/CVV (ATO). |
| | `test_bustout_detector_high_risk` | **PASSED** | 0.03s | Cảnh báo thấu chi vượt trần tại Red MCCs. |
| | `test_rolling_features_and_cumsum` | **PASSED** | 0.08s | Kiểm tra shift(1) của rolling features. |
| | `test_df_ato_and_geofraud_flags` | **PASSED** | 0.12s | Gom cụm cờ rủi ro Tầng 2. |
| **test_layer3_genai.py** | `test_smart_action_trigger_high_risk` | **PASSED** | 0.05s | Phân luồng định tuyến rủi ro Tầng 3. |
| | `test_xai_report_generator_fallback` | **PASSED** | 0.04s | Kiểm tra sinh báo cáo mẫu khi ngoại lệ. |
| **test_layer3_ml.py** | `test_cutoff_optimizer_f2` | **PASSED** | 0.85s | Tối ưu hóa điểm F2-Score. |
| | `test_find_optimal_f2_threshold` | **PASSED** | 0.70s | Cân chỉnh ngưỡng phân loại tối ưu. |
| | `test_business_tier_calibration` | **PASSED** | 0.50s | Cân chỉnh chi phí tài chính doanh nghiệp. |
| | `test_hybrid_risk_model_fit_predict` | **PASSED** | 1.10s | Phối hợp LightGBM & IsolationForest. |
| | `test_backtest_snapshot_at_labels` | **PASSED** | 0.45s | Tạo snapshot lịch sử & nhãn tương lai. |
| **test_leakage_detector.py** | `test_leakage_detector` | **PASSED** | 0.35s | Đo kiểm tương quan và ablation leakage. |
| **test_report_builder.py** | `test_build_optimal_config_report` | **PASSED** | 0.08s | Trích xuất cấu hình tối ưu của Leaderboard. |
| | `test_build_recommendation_report` | **PASSED** | 0.05s | Trích xuất báo cáo khuyến nghị cho Ops. |
| **test_sla_analyzer.py** | `test_sla` | **PASSED** | 0.04s | Đo lường tỷ lệ vi phạm SLA đồng bộ. |
| | `test_enqueue_async_report` | **PASSED** | 0.03s | Đo lường tính năng phi chặn của Async Queue. |
