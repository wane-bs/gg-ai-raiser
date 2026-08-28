# SmartShield — Pipeline Architecture Diagram
> Trừu tượng hóa toàn bộ quy trình EDA & xây dựng sản phẩm từ `02_feature_backtest.ipynb` & `presentation_analyst_v2.ipynb`

---

## 🗺️ Sơ đồ Tổng thể: End-to-End Pipeline

```mermaid
flowchart TD
    RAW["🗄️ Raw Dataset\n[Users · Cards · Transactions]"]

    subgraph P1["📦 PHẦN 1 — EDA & FEATURE ENGINEERING  (Tầng 1)"]
        direction TB

        subgraph EDA_LOAD["1.0 · Data Ingestion & Sanity Check"]
            L1["Load CSV → Pandas DataFrames"]
            L2["Parse kiểu dữ liệu\n(date · monetary · categorical)"]
            L3["Defensive schema validation\n(missing · dtype · nulls)"]
            L1 --> L2 --> L3
        end

        subgraph EDA_UNIVARIATE["1.1-1.2b · Univariate & Bivariate EDA"]
            U1["1.1 Phân tích Hạn mức Tín dụng\n(Credit Limit Distribution)"]
            U2["1.2 Giao dịch theo Thời gian\n(Transaction Time-Series)"]
            U2b["1.2b Phân tích Cơ chế Vượt hạn mức\n& Giả thuyết Thanh toán thừa"]
            U1 & U2 --> U2b
        end

        subgraph EDA_TIMELINE["1.3-1.3b · Timeline & Sync Quality Analysis"]
            T1["1.3 Phân đoạn Dòng Thời gian 180 Ngày\n(Timeline Dynamics)"]
            T2["1.3b Phân tích Hiện tượng Trùng lặp\n& Bản chất lỗi hệ thống (is_db_sync_delay)"]
            T1 --> T2
        end

        subgraph EDA_PROFILE["1.4 · Customer Profiling & Clustering"]
            C1["1.4a Xếp hạng Hạn mức Tín dụng\n(Top 5 HIGH vs TOP 5 LOW)"]
            C2["1.4b Phân tích Tỷ lệ\nAmount/Limit Ratio (6.38x vs ~1x)"]
            C3["1.4c K-Means Phân cụm\nHai Hồ sơ Tội phạm Đối lập\n(PCA · Elbow · Silhouette)"]
            C1 --> C2 --> C3
        end

        subgraph EDA_DEMO["1.5 · Demographic Analysis"]
            D1["1.5 Phân phối Độ tuổi\n(Raw vs ACT · KS-test)"]
            D2["1.8 Tương quan Nhân khẩu học\n(Age · Credit Score · Card Count · Heatmap)"]
            D1 --> D2
        end

        subgraph EDA_RISK["1.9-1.11 · Risk Characterization"]
            R1["1.9 Phát hiện Red MCCs\n(21 mã rủi ro cao · Error Rate · DIT)"]
            R2["1.10 Phân cụm Red MCCs\n(K-Means theo Age & DIT)\nCụm 0: Tiêu dùng trẻ\nCụm 1: Chuyển tiền & Thuê xe"]
            R3["1.11 Xu hướng DIT theo Nhóm Tuổi\n(Sliding H2/2024)"]
            R1 --> R2 --> R3
        end

        subgraph FE["1.12 · Feature Engineering"]
            F1["Rolling Features 7d · 30d · 60d · 90d\n(shift-1 anti-leakage)"]
            F2["18 đặc trưng trượt động tổng hợp\n(tx_cnt · amount_sum · error_rate · DIT_lag)"]
            F3["Correlation Check\n& Feature Validation"]
            F1 --> F2 --> F3
        end

        EDA_LOAD --> EDA_UNIVARIATE --> EDA_TIMELINE --> EDA_PROFILE --> EDA_DEMO --> EDA_RISK --> FE
    end

    subgraph P2["🤖 PHẦN 2 — CONTINUOUS BEHAVIORAL RISK ENGINE  (Tầng 2)"]
        direction TB

        subgraph OOT["2.1 · Out-of-Time Backtest (OOT)"]
            B1["Phân chia Train / OOT\n(H1/2024 Train · H2/2024 OOT)"]
            B2["BacktestEngine\n(src/models/backtest_engine.py)"]
            B3["Đa Cửa sổ Trượt\n7d · 30d · 60d · 90d"]
            B1 --> B2 --> B3
        end

        subgraph MODEL_EVAL["2.2 · Model Benchmarking & Selection"]
            direction LR
            M1["Pure Rule-Based\n(Baseline)"]
            M2["Pure ML\n(XGBoost / LightGBM)"]
            M3["Hybrid Rule + ML\nChọn"]
            M1 & M2 --> M3
        end

        subgraph METRICS["2.3 · Evaluation Framework"]
            ME1["Precision / Recall / F2-Score / PR-AUC"]
            ME2["Model Selection Decision\n(Maximize Recall · tolerate FP)"]
            ME1 --> ME2
        end

        OOT --> MODEL_EVAL --> METRICS
    end

    subgraph P3["🧠 PHẦN 3 — INTELLIGENT DECISIONING ENGINE  (Tầng 3)"]
        direction TB

        subgraph ROUTER["3.1 · GenAI Routing (Gemini API)"]
            G1["GenAIRouter\n(src/models/genai_router.py)"]
            G2["Phân luồng Rủi ro:\nHIGH RISK: Auto Block + XAI Report\nMEDIUM RISK: Review Queue\nLOW RISK: Pass-through"]
            G1 --> G2
        end

        subgraph XAI["3.2 · Explainability & Reporting"]
            X1["Sinh Báo cáo Chẩn đoán Tự động\n(Natural Language · Tiếng Việt)"]
            X2["XAI Feature Attribution\n(SHAP / LIME concept)"]
            X3["Operational Actions:\nBlock · Alert · Escalate"]
            X1 & X2 --> X3
        end

        ROUTER --> XAI
    end

    RAW --> P1
    FE --> P2
    METRICS --> P3
```

---

## 🔍 Chi tiết: Luồng EDA (3-Cell Pattern Breakdown)

```mermaid
flowchart LR
    subgraph CELL_PATTERN["🔬 3-Cell Hypothesis-Driven EDA Pattern"]
        direction TB
        C1_MD["📝 Cell 1 — Markdown\n◆ Problem Statement\n◆ Business Hypothesis\n◆ Methodology / Formula"]
        C2_CODE["💻 Cell 2 — Code\n◆ Python execution\n◆ try-except safety\n◆ Anti-leakage guards"]
        C3_EVAL["📊 Cell 3 — Markdown\n◆ Output Evaluation\n◆ Analyst Insight\n◆ Actionable Next Steps"]
        C1_MD --> C2_CODE --> C3_EVAL
    end

    subgraph STEPS["Các Bước EDA Thực thi (presentation_analyst_v2)"]
        S1["1.1 Credit Limit\nDistribution"]
        S2["1.2 Time-Series\nTx Analysis"]
        S2b["1.2b Overlimit &\nOverpayment Analysis"]
        S3["1.3 Timeline\n180d Segmentation"]
        S3b["1.3b Overlap & System\nSync Anomaly (is_db_sync_delay)"]
        S4["1.4 K-Means\nDemographics Clustered"]
        S5["1.5 Age\nDistribution (KS-test)"]
        S6["1.8 Demographic\nCorrelation Heatmap"]
        S7["1.9 Red MCC\nDetection (21 MCCs)"]
        S8["1.10 Red MCC\nClustering"]
        S9["1.11 DIT Trend\nby Age Group"]
        S10["1.12 Rolling Feature\nEngineering (18 features)"]

        S1 --> S2 --> S2b --> S3 --> S3b --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10
    end

    CELL_PATTERN -.->|"Applied to each step"| STEPS
```

---

## ⚙️ Chi tiết: Luồng Build Sản phẩm SmartShield

```mermaid
flowchart TD
    subgraph ARCH["🏗️ SmartShield — 3-Layer Architecture"]
        direction TB

        L1_BOX["TẦNG 1 · Data Intelligence Layer\n─────────────────────────\n• EDA Pipeline (12 steps)\n• Sync Anomaly Filter (is_db_sync_delay)\n• Feature Engineering\n  - 48+ Active Features\n  - Shift-1 Anti-Leakage\n• Red MCC Detection (21 MCCs)\n• Customer Segmentation (K-Means)"]

        L2_BOX["TẦNG 2 · Continuous Behavioral Risk Engine\n─────────────────────────\n• BacktestEngine (OOT H2/2024)\n• Hybrid Rule + ML Model\n• Multi-window Scoring (multi)\n  7d · 30d · 60d · 90d\n• Metrics: F2-Score · PR-AUC"]

        L3_BOX["TẦNG 3 · Intelligent Decisioning Engine\n─────────────────────────\n• GenAIRouter (Gemini API)\n• Automated XAI Reports (VI)\n• 3-tier Risk Routing\n  HIGH → MEDIUM → LOW\n• Operational Action Triggers"]

        L1_BOX -->|"Feature Matrix & Flags"| L2_BOX
        L2_BOX -->|"Risk Score + Flags"| L3_BOX
    end

    subgraph TECH["🛠️ Tech Stack per Layer"]
        direction LR
        T1["Pandas · Scipy · Sklearn\nMatplotlib · Seaborn"]
        T2["XGBoost · LightGBM\nBacktestEngine (custom)\nSHAP"]
        T3["Google Gemini API\nGenAIRouter (custom)\nFastAPI (endpoint)"]
    end

    L1_BOX -.->|tech| T1
    L2_BOX -.->|tech| T2
    L3_BOX -.->|tech| T3

    subgraph OUTPUT["📤 System Outputs"]
        O1["Risk Score (0-1)"]
        O2["XAI Narrative Report (VI)"]
        O3["Operational Decision\nBlock · Alert · Pass"]
    end

    L3_BOX --> OUTPUT
```

---

## 📊 Bảng Tóm tắt Các Bước EDA

| # | Bước Phân tích | Phương pháp | Kết quả Chính |
|:--|:---|:---|:---|
| 1.1 | Credit Limit Distribution | Histogram · Boxplot | Phân phối lệch phải, outlier cao |
| 1.2 | Transaction Time-Series | Aggregation · Line Chart | Spike pattern theo mùa |
| 1.2b | Overlimit & Overpayment | Cumulative Sum · State Duration | Phát hiện 10,697 GD vượt hạn mức thực tế, 124 GD thanh toán thừa |
| 1.3 | 180d Timeline Segmentation | Cohort Inactivity Window | Ghost users (1,697) & Active users (303) ổn định |
| 1.3b | Overlap & Sync Anomaly | Venn Intersection · Cross-tab | 59.7% overlimit & 74% location error do lệch pha phôi thẻ (`is_db_sync_delay`) |
| 1.4 | Customer Clustering | K-Means (k=4) | 4 nhóm rủi ro tín dụng khác biệt. Cluster 1 có tỷ lệ overlimit cao nhất. |
| 1.5 | Age Distribution | KDE · KS-test | Trung niên chiếm ưu thế trong ACT |
| 1.8 | Demographic Correlation | Pearson · Heatmap | Age ↔ Card Count tương quan yếu |
| 1.9 | Red MCC Detection | Z-score · Error Rate | 21 Red MCCs xác định |
| 1.10 | Red MCC Profiling | K-Means (Age x DIT) | 2 cụm: Trẻ-thời trang vs Chuyển tiền |
| 1.11 | DIT Trend by Age | Rolling · Groupby | 18-25 tuổi DIT tăng mạnh |
| 1.12 | Feature Engineering | Rolling 7d·30d·60d·90d + shift(1) | 18 features · 0% data leakage |

---

## 📊 Bảng Benchmark Mô hình (Backtest OOT H2/2024)

| Kiến trúc | Precision | Recall | F₂-Score | PR-AUC | Quyết định |
|:---|:---:|:---:|:---:|:---:|:---:|
| Pure Rule-Based | — | — | — | — | Baseline |
| Pure ML (XGBoost) | — | — | — | — | — |
| **Hybrid Rule + ML (LightGBM)** | **1.0000** | **1.0000** | **1.0000** | **1.0000** | **✅ Chọn** |

> *Chi tiết chỉ số thực nghiệm xem tại Cell 41 của `02_feature_backtest.ipynb`*
