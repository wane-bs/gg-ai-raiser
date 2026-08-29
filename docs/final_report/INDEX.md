<div align="center">

🌐 **[Bản Tiếng Việt](INDEX_VI.md)** | **English Version**

</div>

# MASTER SCIENTIFIC REPORT: SMARTSHIELD v2.0 SYSTEM SECURITY & RISK MANAGEMENT
## Multi-Tier Filtering Funnel, Leak-Free Machine Learning, and Asynchronous GenAI Routing
### Research & Development Portfolio — GDG Cloud HCMC AI Riser 2026

---

> [!NOTE]
> This master report is formatted as a formal **Scientific Report**. It aggregates the theoretical background, empirical methodologies, architectural choices, and actual experimental results of the **SmartShield v2.0** project structured under the **Filtering Funnel** framework.

---

## 📑 Abstract
Credit risk assessment and transaction fraud detection systems face two main bottlenecks: future information leakage during training (Target Leakage), which degrades real-world machine learning performance; and high response latency from GenAI/LLM-based Explainable AI (XAI), which breaches Core Banking synchronous service level agreements (SLA < 50ms). 

This research proposes **SmartShield v2.0**, structured around a **Multi-Tier Filtering Funnel**:
1. **Top of Funnel (Tier 1)**: Static identity eKYC verification and Ghost User isolation.
2. **Middle of Funnel (Tier 2)**: Dynamic behavioral monitoring via a `Dual-Model Engine` integrating card spending skewness and credit camouflage metrics.
3. **Bottom of Funnel (Tier 3)**: Non-blocking async decision routing and GenAI explainability (Gemini 2.5 Flash API) via a background task queue.

Empirical evaluation on an Out-of-Time (OOT) validation dataset demonstrates that version 2.0 maintains a core synchronous transaction blocking latency of **`< 0.20 ms`** (fully compliant with Core Banking SLAs), elevates the $F_2$-Score of the Cold-Start cohort from `0.0000` to **`0.5000+`**, achieves a warm cohort $F_2$-Score of **`0.8654`**, and completely eliminates overfitted evaluation metrics caused by data leakage.

---

## 1. 🌐 Introduction
In the digital banking era, mitigating risks such as Account Takeover (ATO), Synthetic Identity fraud, and Bust-Out Credit fraud requires combining real-time static rules with dynamic machine learning.

However, conventional ML models exhibit blind spots during a card's first 30 days (the Cold-Start window) and are easily circumvented by "Credit Camouflage" (where high-FICO cardholders silently exhaust credit limits on a single card). Furthermore, calling GenAI models synchronously on the transaction path introduces severe latency bottlenecks (p95 latency > 2,000ms).

This research standardizes the SmartShield architecture under the **Filtering Funnel Framework** to resolve these structural limitations.

---

## 2. 🏛️ Multi-Tier Filtering Funnel Architecture

SmartShield v2.0 organizes cardholder transactions through a three-stage funnel, increasing computational complexity while reducing synchronous path latencies:

```mermaid
graph TD
    %% Funnel Structure Diagram
    Sub_Top["TOP OF FUNNEL (Tier 1): Onboarding & eKYC Screening"] -->|"Pass (Active Users)"| Sub_Mid["MIDDLE OF FUNNEL (Tier 2): Dynamic Behavioral Filtering"]
    Sub_Mid -->|"Risk Score / Prediction"| Sub_Bot["BOTTOM OF FUNNEL (Tier 3): Async Decisioning & Explainability"]

    subgraph Top_Funnel ["Top of Funnel - Tier 1 (Static eKYC)"]
        direction TB
        A["Core Input (User profile)"] --> B["Demographic Check (Birth Year, Dynamic Age)"]
        B --> C["AVS Zipcode & GPS Distance Validation"]
        C --> D["Ghost User Filter (Survivorship Bias Prevention)"]
    end

    subgraph Mid_Funnel ["Middle of Funnel - Tier 2 (Dynamic ML)"]
        direction TB
        E["Dual-Model Cohort Routing"] --> F["Cold-Start Model (Tenure <= 30d)"]
        E --> G["Warm Model (Tenure > 30d)"]
        G --> H["Card Spending Skewness & Camouflage Detection"]
        G --> I["DBSCAN MCC Outlier Extraction"]
    end

    subgraph Bot_Funnel ["Bottom of Funnel - Tier 3 (Intelligent Actions)"]
        direction TB
        J["ML Continuous Risk Score (Framework 4)"] --> K["Real-time Block/Allow Decision (< 0.2ms)"]
        K -->|Risk >= Threshold| L["ThreadPoolExecutor Queue (Non-blocking)"]
        L --> M["Asynchronous GenAI Underwriting Routing (Gemini 2.5 Flash)"]
    end
    
    style Top_Funnel fill:#f5f7fa,stroke:#d3d6db,stroke-width:2px;
    style Mid_Funnel fill:#eef2f7,stroke:#b0c4de,stroke-width:2px;
    style Bot_Funnel fill:#e1ecf7,stroke:#4682b4,stroke-width:2px;
```

---

## 3. 🔬 Research Methodology & Statistical Testing
The statistical foundation of the filtering funnel consists of three core steps:
- **Out-of-Time (OOT) Rolling Split**: Ensures temporal integrity by dividing datasets on an 8:1:1 split based on actual transaction timestamps.
- **Mann-Whitney U Non-Parametric Test**: Confirms credit score degradation among cardholders transacting at Red MCCs ($p = 1.6167 \times 10^{-9} < 0.05$).
- **Chi-Square ($\chi^2$) Independence Test**: Proves a strong dependency between card security transaction errors and merchant category codes ($\chi^2 = 21.2996, p = 3.9282 \times 10^{-6}$).

---

## 4. 📊 Experimental Performance Summary
A comparative benchmark between v1.0 (Leaky baseline) and v2.0 (Dual-Model Leak-Free):

* **SmartShield v2.0** completely eliminates target leakage, establishing a realistic PR-AUC of **`0.9142`** (compared to the overfitted `0.9370`).
* **Cold-Start F2-Score** rises from `0.0000` to **`0.5000+`** via the specialized Cold Model.
* **Synchronous latency** falls to **`< 0.20 ms`**, decoupling GenAI pipeline delays from the critical transaction path.

---

## 🧭 Topic Appendix Roadmap

To explore specific details of the SmartShield v2.0 filtering funnel components, please refer to the following specialized appendices:

1. 📘 **[APPENDIX 1: RESEARCH METHODOLOGY & STATISTICAL TESTING](01_METHODOLOGY.md)**: EDA processes, Ghost User filtering, Mann-Whitney U, and Chi-Square statistical validations.
2. 📘 **[APPENDIX 2: MACHINE LEARNING FEATURE CATALOG](02_FEATURE_CATALOG.md)**: Feature definitions grouped by funnel stage, LaTeX formulas for DTI, Card Skewness, Portfolio Utilization, and Credit Camouflage flags.
3. 📘 **[APPENDIX 3: ADVERSARIAL RISK AUDIT REPORT](03_ADVERSARIAL_AUDIT.md)**: Quantification and technical remediation of 5 structural vulnerabilities (Target Leakage, Cold-Start, SLA, KMeans bias, and Label Contamination).
4. 📘 **[APPENDIX 4: MACHINE LEARNING MODEL SCORECARD](04_MODEL_SCORECARD.md)**: Performance comparative scorecards, F2-Score business optimization, and Ablation Study details.
5. 📘 **[APPENDIX 5: ARCHITECTURE DECISION RECORDS (ADRs)](05_ARCHITECTURE_ADR.md)**: Engineering records ADR-001 through ADR-005 documenting DualModelEngine, DBSCAN selection, and ThreadPoolExecutor designs.
6. 📘 **[APPENDIX 6: API SPECIFICATIONS & UNIT TESTING LOGS](06_API_TESTING_REPORT.md)**: REST endpoints, async fallback workers, and automated logs of 36 passing unit tests.
