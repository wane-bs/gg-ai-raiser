# Báo Cáo Phân Tích Thị Trường & Unique Selling Proposition (USP)
## SmartShield: Continuous Identity Assurance & Behavioral Risk Engine

> [⬅️ Quay lại Documentation Index](file:///c:/Users/FUJITSU/Downloads/ai-riser/docs/index.md) | [📖 README](file:///c:/Users/FUJITSU/Downloads/ai-riser/README.md)  
> **Cuộc thi**: GDG Cloud HCMC AI Riser 2026 | **Chủ đề**: `#BuildwithGoogleAI`

---

## 1. 🌐 Bối Cảnh Thị Trường & Điểm Nghẽn (Market Pain Points)

Tại thị trường tài chính tiêu dùng và ngân hàng số Việt Nam:
1. **Gian lận danh tính giả mạo (Synthetic Identity Fraud)**: Kẻ gian cắt ghép thông tin thật/giả (AVS, CCCD, tuổi/thu nhập) qua mắt các luồng eKYC tĩnh truyền thống.
2. **Chiếm đoạt tài khoản (Account Takeover - ATO) & Bùng nợ có tổ chức (Bust-Out Fraud)**: Kẻ gian sau khi chiếm quyền sẽ thực hiện rút tiền mặt hoặc thanh toán dịch vụ tài chính qua các MCC rủi ro cao (4829, 5094, 7995) rồi tẩu tán tài sản trước khi ngân hàng phát hiện.
3. **Mô hình Black-box khó giải trình (Lack of Explainability)**: Các mô hình ML phức tạp chỉ đưa ra điểm số xác suất mà không giải thích nguyên nhân rõ ràng bằng tiếng Việt cho cán bộ thẩm định / thu hồi nợ.

---

## 2. 💡 Unique Selling Proposition (USP) - Điểm Độc Đáo Của SmartShield

| Tiêu Chí So Sánh | Giải Pháp Truyền Thống | SmartShield Engine (AI Riser 2026) |
|---|---|---|
| **Cơ chế eKYC** | eKYC tĩnh tại thời điểm mở thẻ/vay | **Continuous Identity Assurance**: Giám sát hành vi liên tục qua thời gian thực |
| **Phát hiện Geofraud** | Kiểm tra IP/Vị trí tĩnh | **Kinematic Geofraud Engine**: Đo vận tốc vật lý $v = \frac{\Delta d}{\Delta t} > 800\text{ km/h}$ |
| **Phát hiện Bust-Out** | Sau khi nợ xấu quá hạn (DPD 30+) | **Early Bust-Out Velocity**: Cảnh báo tức thì khi $\text{Credit Utilization} > 90\%$ + High-risk MCC |
| **Giải trình quyết định** | Điểm số xác suất thô (Black-box) | **GenAI Profiler (#BuildwithGoogleAI)**: Báo cáo XAI tiếng Việt tự nhiên chuẩn hành động |
| **Bài toán kinh tế** | Cắt ngưỡng cố định (Fixed Cut-off) | **Dynamic Cut-off**: Tối ưu hóa $F_2$-score & thỏa mãn điều kiện kinh doanh $\text{CLV} > \text{CAC}$ |

---

## 3. 📐 Mô Hình Toán Học & Chỉ Số Tối Ưu

### Chỉ số $F_\beta$ Score ($\beta=2$):
Trong bài toán kiểm soát rủi ro và phát hiện bùng nợ, tổn thất do bỏ sót khách trốn nợ (False Negative) lớn hơn rất nhiều so với từ chối nhầm (False Positive). Vì vậy, hệ thống tối ưu hóa hàm $F_2$:
$$F_2 = 5 \times \frac{\text{Precision} \times \text{Recall}}{4 \times \text{Precision} + \text{Recall}}$$

### Chỉ số PR-AUC:
Do tỷ lệ gian lận và nợ xấu thuộc nhóm thiểu số mất cân bằng nghiêm trọng ($< 5\%$), hệ thống sử dụng đường cong PR-AUC thay cho ROC-AUC:
$$\text{PR-AUC} = \int_{0}^{1} p(r) \, dr$$

### Khoảng cách Địa lý Haversine:
$$d = 2 R \arcsin\left(\sqrt{\sin^2\left(\frac{\Delta \text{lat}}{2}\right) + \cos(\text{lat}_1)\cos(\text{lat}_2)\sin^2\left(\frac{\Delta \text{lon}}{2}\right)}\right)$$

---

## 4. 🤖 Ứng Dụng Google Gemini API (#BuildwithGoogleAI)

SmartShield khai thác mô hình **Gemini 2.5 Flash** để:
- Chuyển đổi dữ liệu top SHAP features và lịch sử giao dịch trễ hạn thành báo cáo chẩn đoán XAI chuẩn ngôn ngữ tự nhiên tiếng Việt.
- Tự động phân luồng hành động vận hành (Smart Action Trigger): Khóa thẻ tức thì, yêu cầu sinh trắc học bổ sung hoặc chuyển hồ sơ Fraud Ops.

---

## 5. ⚖️ Tuân Thủ Tín Dụng Bình Đẳng & Trí Tuệ Nhân Tạo Có Trách Nhiệm (Fair Lending & Responsible AI)

SmartShield thiết lập chuẩn mực **Responsible AI** đáp ứng các đạo luật tín dụng quốc tế:
- **ECOA (Regulation B) & UK Equality Act 2010**: Loại bỏ hoàn toàn các đặc trưng nhạy cảm được bảo vệ (`gender`, `marital_status`) khỏi ma trận biến mô hình ML ($X$). Tuổi người nộp đơn $\ge 62$ không bị chấm điểm thấp hơn so với người trẻ cùng điều kiện tài chính.
- **EU AI Act & EU CCD II (High-Risk AI Framework)**: Mô hình phê duyệt rủi ro được kiểm định chống thiên vị ngầm (Proxy Bias / Disparate Impact) và đảm bảo tính giải trình minh bạch (Explainable AI - XAI).

