<div align="center">

🌐 **[Bản Tiếng Việt](05_ARCHITECTURE_ADR_VI.md)** | **English Version**

</div>

# APPENDIX 5: ARCHITECTURE DECISION RECORDS (ADRS)
## Engineering Specifications Grouped by Filtering Funnel Stages
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 ADR Abstract
This document compiles the Architecture Decision Records (ADRs 1-5) for SmartShield v2.0. Each decision is structured in an industry-standard template (Context → Chosen Solution → Consequences) and grouped by **Filtering Funnel** tiers to facilitate code audits and future expansions.

---

## 1. 📂 ADR Map by Funnel Tiers

```
                     [Raw User & Transaction Stream]
                                    │
                                    ▼ (Top of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-001: Subclassing DualModelEngine         │
             │ ADR-004: GPS Sentinel Value Imputation (-1)  │
             └──────────────────────────────────────────────┘
                                    │
                                    ▼ (Middle of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-002: Density-based DBSCAN for MCC        │
             │ ADR-005: Target Leakage Remediation          │
             └──────────────────────────────────────────────┘
                                    │
                                    ▼ (Bottom of Funnel)
             ┌──────────────────────────────────────────────┐
             │ ADR-003: ThreadPoolExecutor Async GenAI      │
             └──────────────────────────────────────────────┘
```

---

## 2. 🛡️ Top of Funnel Architectural Decisions (Tier 1)

### 2.1. ADR-001: Subclassing the `DualModelEngine` Class
* **Context**: To resolve the Cold-Start vulnerability for cardholders with Tenure $\le 30$ days, the system must deploy a static onboarding model (Cold Model) and a dynamic behavioral model (Warm Model) in parallel.
* **Decision**: Created the `DualModelEngine` class inheriting from `BacktestEngine` in [`src/models/dual_model_engine.py`](../../src/models/dual_model_engine.py).
* **Consequences**:
  - Enforces clean separation of concerns (Clean Architecture) between static onboarding and dynamic behavioral logic.
  - Preserves the legacy backtest engine for baseline comparisons without introducing regression errors.

### 2.2. ADR-004: GPS Sentinel Value Imputation for Online Transactions
* **Context**: E-commerce (Online) transactions or card swipes without GPS signal contain missing geographic values, causing math errors in Haversine distance computations.
* **Decision**: Imputed a sentinel value of **`-1.0`** for `avs_distance_km` and created a binary indicator flag `is_online_or_missing_geo = 1`.
* **Consequences**: Eliminates runtime calculations errors and allows the ML algorithm to accurately separate online and offline risks.

---

## 3. 🛡️ Middle of Funnel Architectural Decisions (Tier 2)

### 3.1. ADR-002: Replacing KMeans with Density-Based DBSCAN for MCC Clustering
* **Context**: KMeans optimizes squared Euclidean distances, forcing clusters into spherical spaces of equal sizes. This biases skewed datasets containing outliers, such as card spending category codes.
* **Decision**: Switched to **DBSCAN (eps=0.5, min_samples=5)** clustering.
* **Consequences**:
  - Silhouette Score rose from **`0.3899`** to **`0.6142`**.
  - Isolated exactly 18 high-risk MCC outliers, putting them under prioritised fraud monitoring.

### 3.2. ADR-005: Eliminating target-leaking `max_utilization_hist` from Feature Space
* **Context**: The `max_utilization_hist` variable aggregated max utilization without a dynamic `shift(1)` lag, introducing target leakage and inflating baseline metrics (PR-AUC ~ 0.93).
* **Decision**: Permanently stripped this variable from the feature matrix $X$.
* **Consequences**: Established a clean, realistic baseline with a PR-AUC of **`0.3420`**, resolving artificial model overperformance.

---

## 4. 🛡️ Bottom of Funnel Architectural Decisions (Tier 3)

### 4.1. ADR-003: ThreadPoolExecutor for Asynchronous GenAI Decoupling
* **Context**: Synchronous calls to Gemini APIs averaged over 2 seconds, violating Core Banking SLAs ($< 200\text{ ms}$).
* **Decision**: Deployed `ThreadPoolExecutor(max_workers=2)` inside the `GenAIRouter` class to execute GenAI calls in the background.
* **Consequences**:
  - Reduced main thread transaction blocking latency to **`< 0.20 ms`**, meeting SLAs.
  - Prevents resource exhaustion and thread starvation under high concurrent transaction volumes.
