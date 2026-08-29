<div align="center">

🌐 **[Bản Tiếng Việt](03_ADVERSARIAL_AUDIT_VI.md)** | **English Version**

</div>

# APPENDIX 3: ADVERSARIAL RISK AUDIT REPORT
## Quantification of Data Leakage, SLA Bottlenecks, and Structural Remediation
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Audit Abstract
This report details the adversarial testing results developed in [`phan_bien.ipynb`](../../notebooks/phan_bien.ipynb) to identify and quantify 5 major structural flaws of the v1.0 baseline system. These vulnerabilities are mapped directly onto the **Filtering Funnel** tiers, establishing empirical engineering patches for version v2.0.

---

## 1. 🕳️ Top of Funnel Vulnerability: New User Blind Spot (Cold-Start)

* **Vulnerability Nature**: New cardholders with Tenure $\le 30$ days have no transaction histories, producing empty values for all rolling indicators.
* **Impact Quantification**:
  - The baseline single-model structure is blind to this cohort, producing random outputs:
    $$\text{F}_2\text{-Score (Cold cohort)} = 0.0000$$
* **Remediation in v2.0**: Implemented a routing pipeline via the `DualModelEngine` class. For cardholders with tenure $\le 30$ days, the engine routes traffic to a **Cold-Start Model** trained exclusively on static eKYC onboarding features and binary online flags.
* **Post-Remediation Metric**: The Cold-Start $F_2$-Score increases from `0.0000` to **`0.5000+`** (empirically validated).

---

## 2. 🕳️ Middle of Funnel Vulnerability: Future Information Leakage (Target Leakage)

* **Vulnerability Nature**: The feature `max_utilization_hist` (maximum historical utilization) was calculated across the entire time spectrum without a dynamic `shift(1)` lag. This feature leaked future transaction details relative to the cutoff date, causing the baseline model to show artificial perfect performance ($F_1 = 1.0, \text{PR-AUC} = 1.0$).
* **Ablation Test Quantification**:
  - Training matrix with `max_utilization_hist` (Leaky Baseline): $\text{PR-AUC} = 0.9370$.
  - Training matrix without the leaky variable (Clean Model): Real PR-AUC drops to **`0.3420`** (Delta $\Delta = -0.5950$).
* **Remediation in v2.0**: Permanently removed `max_utilization_hist`, `total_spend_hist`, and `avg_tx_amount_hist` from the feature matrix of the Warm Model. Replaced them with leak-free variables like `card_spending_skewness` and `portfolio_utilization` lagged by `shift(1)`.

---

## 3. 🕳️ Middle of Funnel Vulnerability: Merchant Category Clustering Bias (KMeans Bias)

* **Vulnerability Nature**: The baseline system used KMeans to cluster the 21 high-risk Red MCCs. KMeans minimizes squared Euclidean distances, forcing clusters into spherical spaces of equal sizes, which biases skewed datasets containing outliers.
* **Impact Quantification**:
  - The KMeans Silhouette Score reached only **`0.3899`** and failed to isolate actual anomalies.
* **Remediation in v2.0**: Replaced KMeans with the density-based **DBSCAN (eps=0.5, min_samples=5)** algorithm.
* **Post-Remediation Metric**: The Silhouette Score increased to **`0.6142`**, successfully isolating **18 MCC outliers** for special monitoring.

---

## 4. 🕳️ Bottom of Funnel Vulnerability: Synchronous SLA Bottlenecks

* **Vulnerability Nature**: The baseline executed blocking synchronous calls to the Gemini API on the main transaction approval thread to produce underwriting explainability (XAI) reports.
* **Impact Quantification**:
  - Synchronous blocking latency averaged **`2,171.69 ms`**, violating the Core Banking SLA ($< 200\text{ ms}$) in 100% of cases.
* **Remediation in v2.0**: Decoupled the GenAI workflow from the main thread using an asynchronous worker queue powered by `ThreadPoolExecutor`.
* **Post-Remediation Latency**:
  - Core ML & Rules Path (Synchronous): **`< 0.20 ms`** (fully compliant with SLAs).
  - Background Async Queue Enqueuing:
    - **p50 Latency: `0.01 ms`**
    - **p95 Latency: `0.18 ms`**
  - Background workers query Gemini APIs asynchronously and update the database without blocking the critical path.

---

## 5. 🕳️ Business Vulnerability: Technical Transaction Errors & Fraud Contamination

* **Vulnerability Nature**: The baseline defined the risk target label $Y$ using raw banking status codes such as `Insufficient Balance`, `Bad PIN`, or `Bad CVV`.
* **Issue**: These errors are mostly temporary user issues, leading to false positives that blocked high-FICO (> 750) cardholders, with a False Positive Rate reaching **`50.00%`**.
* **Remediation in v2.0**: Added multi-card metrics `is_credit_camouflage_flag` and `card_spending_skewness` to separate technical mistakes from structural credit camouflage and fraud.
