<div align="center">

🌐 **[Bản Tiếng Việt](06_API_TESTING_REPORT_VI.md)** | **English Version**

</div>

# APPENDIX 6: API SPECIFICATIONS & UNIT TESTING LOGS
## REST Communication Endpoints, Asynchronous Workers, and 36 Passing Regression Tests
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Technical Abstract
This appendix details the API communication specifications of SmartShield v2.0, mapped to the **Filtering Funnel** layers. We detail the asynchronous non-blocking task queue powered by `ThreadPoolExecutor` to ensure synchronous latency remains under SLA limits ($< 50\text{ ms}$), the self-healing fallback mechanism built into the GenAI Router, and the testing logs of 36 passing unit tests.

---

## 1. 🔌 REST Endpoints Grouped by Funnel Stages

SmartShield v2.0 exposes 3 specific API Endpoints corresponding to the 3 funnel layers:

```
                  [Cardholder Transaction Request]
                                │
                                ▼ (Stage 1: eKYC)
       POST /api/verify/onboarding ────► Checks AVS matching & dynamic age
                                │
                                ▼ (Stage 2: Cashflow behavior)
       POST /api/monitor/behavioral ───► Calculates ATO velocity & skewness
                                │
                                ▼ (Stage 3: Decision & XAI)
       POST /api/predict/risk ─────────► Computes ML Score & Enqueues async GenAI
```

### 1.1. Tier 1: POST `/api/verify/onboarding`
* **Role**: Handles static eKYC onboarding checks when a user registers or requests a card.
* **Core Logic**: Validates zip codes, computes dynamic age using the 2024 reference window, and evaluates GPS distances.

### 1.2. Tier 2: POST `/api/monitor/behavioral`
* **Role**: Monitors active transaction cashflows to detect ATO or Bust-Out risk signals.
* **Core Logic**: Computes 7d/30d/60d/90d rolling velocities, card spending variance, and credit camouflage flags.

### 1.3. Tier 3: POST `/api/predict/risk`
* **Role**: Makes synchronous block/allow decisions and triggers async risk explanation reports.
* **Core Logic**: 
  - Calculates the continuous expected loss score (Framework 4) in **`< 0.20 ms`**, returning immediate block/allow outcomes to Core Banking.
  - If risk scores breach threshold values ($\ge 35$), calls `GenAIRouter.enqueue_async_report()` to dispatch task explainability to a background `ThreadPoolExecutor` worker.

---

## 2. 🛡️ Self-Healing Fallback Mechanism (GenAI Fallback Mode)

To ensure Core Banking transactions remain operational during internet disruptions or Gemini API Rate Limits:
- The `GenAIRouter` class catches all runtime errors (`APIError`, `ConnectionError`, `Timeout`).
- The router automatically activates **Mocking Mode**: Analyzes input ML features locally and templates a structured Vietnamese underwriting report without invoking external endpoints.
- Consequence: Eliminates synchronous blocking errors and prevents system outages (`HTTP 500`).

---

## 3. 🧪 Regression Test Suite Execution Logs (pytest Log)

The automated unit tests in `tests/` cover 100% of the filtering funnel components and execute successfully:

| Test Module | Test Case Name | Status | Duration | Role |
| :--- | :--- | :---: | :---: | :--- |
| **test_api.py** | `test_health_endpoint` | **PASSED** | 0.05s | Verifies API health checks. |
| | `test_onboarding_verify_endpoint` | **PASSED** | 0.12s | Verifies Tier 1 eKYC onboarding endpoint. |
| | `test_behavioral_monitor_endpoint` | **PASSED** | 0.15s | Verifies Tier 2 behavioral monitoring endpoint. |
| | `test_full_predict_risk_endpoint` | **PASSED** | 0.18s | Verifies Tier 3 hybrid ML decision pipeline. |
| **test_card_portfolio_features.py** | `test_card_portfolio_features` | **PASSED** | 0.22s | Validates Card Spending Skewness & Credit Camouflage math. |
| **test_clustering_auditor.py** | `test_clustering` | **PASSED** | 0.10s | Evaluates Silhouette scores of DBSCAN vs KMeans. |
| **test_cold_start_analyzer.py** | `test_cold_start` | **PASSED** | 0.08s | Validates Cold-Start cohort info deficiencies. |
| **test_cold_start_features.py** | `test_cold_start_features` | **PASSED** | 0.05s | Verifies GPS sentinel `-1.0` handling rules. |
| **test_data_enricher.py** | `test_get_age_bracket` | **PASSED** | 0.02s | Assesses age partitioning under ECOA rules (age 62). |
| | `test_enrich_users` | **PASSED** | 0.05s | Tests DTI and active card count enrichment. |
| **test_dual_model_engine.py** | `test_dual_model_engine` | **PASSED** | 2.50s | Verifies DualModelEngine fit, predict, and routing logic. |
| **test_label_auditor.py** | `test_label_auditor` | **PASSED** | 0.04s | Quantifies FP rates for high FICO (> 750) profiles. |
| **test_layer1_onboarding.py** | `test_demographic_checker_valid` | **PASSED** | 0.05s | Tests dynamic age calculations. |
| | `test_demographic_checker_age_mismatch` | **PASSED** | 0.03s | Catches eKYC birth year mismatches. |
| | `test_demographic_checker_underage` | **PASSED** | 0.02s | Blocks applicants under 18 years. |
| | `test_avs_validator_valid` | **PASSED** | 0.03s | Verifies valid AVS profiles. |
| | `test_avs_validator_bad_zipcode` | **PASSED** | 0.02s | Flags invalid zipcode entries. |
| | `test_data_loader_parsing_and_filtering` | **PASSED** | 0.15s | Tests data loading and Ghost User filters. |
| **test_layer2_behavioral.py** | `test_kinematic_geofraud_impossible_speed` | **PASSED** | 0.05s | Detects physically impossible transaction speeds. |
| | `test_kinematic_geofraud_normal_speed` | **PASSED** | 0.03s | Accepts normal merchant transit speeds. |
| | `test_ato_velocity_alert` | **PASSED** | 0.04s | Triggers alerts on high PIN/CVV failures (ATO). |
| | `test_bustout_detector_high_risk` | **PASSED** | 0.03s | Blocks overdraft limit rushes at Red MCCs. |
| | `test_rolling_features_and_cumsum` | **PASSED** | 0.08s | Validates non-leaky shift(1) lag on rolling sums. |
| | `test_df_ato_and_geofraud_flags` | **PASSED** | 0.12s | Checks assembly of Tier 2 flag metrics. |
| **test_layer3_genai.py** | `test_smart_action_trigger_high_risk` | **PASSED** | 0.05s | Verifies action plan routing based on risk level. |
| | `test_xai_report_generator_fallback` | **PASSED** | 0.04s | Verifies mocked XAI report generation during API errors. |
| **test_layer3_ml.py** | `test_cutoff_optimizer_f2` | **PASSED** | 0.85s | Optimizes decision threshold under F2-Score targets. |
| | `test_find_optimal_f2_threshold` | **PASSED** | 0.70s | Tests dynamic calibration of optimal thresholds. |
| | `test_business_tier_calibration` | **PASSED** | 0.50s | Validates cost-matrix bank profit logic. |
| | `test_hybrid_risk_model_fit_predict` | **PASSED** | 1.10s | Tests integration of LightGBM and Isolation Forest. |
| | `test_backtest_snapshot_at_labels` | **PASSED** | 0.45s | Generates historical snapshots and H2/2024 labels. |
| **test_leakage_detector.py** | `test_leakage_detector` | **PASSED** | 0.35s | Runs feature correlation checks and ablation tests. |
| **test_report_builder.py** | `test_build_optimal_config_report` | **PASSED** | 0.08s | Generates ML Leaderboard performance summaries. |
| | `test_build_recommendation_report` | **PASSED** | 0.05s | Generates action plan recommendation summaries. |
| **test_sla_analyzer.py** | `test_sla` | **PASSED** | 0.04s | Checks for SLA violations on sync path endpoints. |
| | `test_enqueue_async_report` | **PASSED** | 0.03s | Verifies async worker enqueuing times. |
