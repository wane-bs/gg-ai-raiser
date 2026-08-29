<div align="center">

🌐 **[Bản Tiếng Việt](PROJECT_STRUCTURE_VI.md)** | **English Version**

</div>

# 📁 SmartShield Project Directory Tree

The project is structured and standardized using a clean separation of concerns among source code (`src/`), interactive research (`notebooks/`), automated command-line scripts (`scripts/`), technical documentation (`docs/`), and regression testing suites (`tests/`):

```text
ai-riser/
├── docs/                                 # Business & Technical Documentation Portal
│   ├── 01_strategy/                      # Strategic concepts & market USP reports
│   ├── 02_architecture/                  # System architecture specifications
│   ├── 03_analytics_experiments/         # Demographics analysis, backtest studies & ML experiments
│   ├── final_report/                     # Master scientific report v2.0 (Filtering Funnel)
│   │   ├── INDEX.md                      # Executive Summary & Topic Appendix Roadmap (English Master)
│   │   ├── INDEX_VI.md                   # Executive Summary & Topic Appendix Roadmap (Vietnamese)
│   │   ├── 01_METHODOLOGY.md             # Research Methodology: EDA & Ghost Users (English)
│   │   ├── 01_METHODOLOGY_VI.md          # Research Methodology: EDA & Ghost Users (Vietnamese)
│   │   ├── 02_FEATURE_CATALOG.md         # ML Feature Catalog: Stage-based Features (English)
│   │   ├── 02_FEATURE_CATALOG_VI.md      # ML Feature Catalog: Stage-based Features (Vietnamese)
│   │   ├── 03_ADVERSARIAL_AUDIT.md       # Adversarial Audit: Vulnerabilities & Remediation (English)
│   │   ├── 03_ADVERSARIAL_AUDIT_VI.md     # Adversarial Audit: Vulnerabilities & Remediation (Vietnamese)
│   │   ├── 04_MODEL_SCORECARD.md         # ML Model Scorecard: Performance & Sensitivity (English)
│   │   ├── 04_MODEL_SCORECARD_VI.md      # ML Model Scorecard: Performance & Sensitivity (Vietnamese)
│   │   ├── 05_ARCHITECTURE_ADR.md        # Architecture Decision Records: ADRs 1-5 (English)
│   │   ├── 05_ARCHITECTURE_ADR_VI.md     # Architecture Decision Records: ADRs 1-5 (Vietnamese)
│   │   ├── 06_API_TESTING_REPORT.md      # API Specifications & Unit Testing Logs (English)
│   │   └── 06_API_TESTING_REPORT_VI.md   # API Specifications & Unit Testing Logs (Vietnamese)
├── notebooks/                            # Interactive Jupyter Notebooks (R&D)
│   ├── presentation_analyst_v2.ipynb     # Official presentation notebook (New EDA & Red MCCs)
│   ├── 02_feature_backtest.ipynb         # ML modeling, benchmarking & threshold optimization
│   ├── phan_bien.ipynb                   # Adversarial audit and validation experiments
├── scripts/                              # Automated CLI scripts
│   ├── run_backtest.py                   # Launches cross-validation training & generates ML Leaderboard
│   ├── run_genai_demo.py                 # Validates GenAI Router & Gemini API integration
│   ├── apply_system_optimizations.py     # System configuration & optimization automation script
│   ├── optimize_presentation_notebook.py # Standardizes presentation notebook cell formats
│   └── list_cells.py                     # CLI tool to list and manage notebook cells
├── src/                                  # SmartShield Core Source Code
│   ├── analytics/                        # Statistical analysis and hypothesis testing helpers
│   ├── api/                              # FastAPI Web Server configuration & route endpoints
│   ├── data/                             # Tier 1 logic: Demographic & AVS Checkers
│   ├── features/                         # Tier 2 logic: Dynamic Velocity, Portfolio & Cold-Start Features
│   │   ├── ato_velocity.py
│   │   ├── bustout_detector.py
│   │   ├── card_portfolio_features.py    # Multi-card spending skewness & Credit Camouflage flag
│   │   ├── cold_start_features.py        # Static eKYC onboarding features for new users
│   │   └── rolling_features.py
│   ├── models/                           # Tier 3 logic: Hybrid ML, Dual-Model Engine & GenAI Router
│   │   ├── backtest_engine.py
│   │   ├── dual_model_engine.py          # DualModelEngine orchestration class
│   │   ├── genai_router.py               # Asynchronous non-blocking GenAI Router class
│   │   └── hybrid_model.py
│   ├── tracking/                         # Gemini Risk Profiler & IFRS 9 XAI Report Generators
│   └── utils/                            # Utility helpers & system configurations
└── tests/                                # Automated Unit & Integration Regression Suite (36 Cases)
    ├── test_api.py                       # Validates FastAPI endpoints & response codes
    ├── test_card_portfolio_features.py   # Tests spending skewness & credit camouflage calculations
    ├── test_clustering_auditor.py        # Benchmarks DBSCAN vs KMeans clustering silhouette scores
    ├── test_cold_start_analyzer.py       # Validates cold-start cohort information deficiency
    ├── test_cold_start_features.py       # Validates static eKYC onboarding and GPS sentinel rules
    ├── test_dual_model_engine.py         # Tests DualModelEngine training and prediction routing
    ├── test_layer1_onboarding.py         # Tests Tier 1 static eKYC validation logics
    ├── test_layer2_behavioral.py         # Tests Tier 2 dynamic cashflow velocity and geofraud limits
    ├── test_layer3_ml.py                 # Tests Tier 3 LightGBM training & classification threshold tuning
    ├── test_layer3_genai.py              # Tests async Gemini API routing and fallback reports
    └── test_sla_analyzer.py              # Tests synchronous endpoint response time limits
```

---

## 💡 Overview & Logic Status of Key Directories

### 1. Core Source Code (`src/`)
* **Tier 1 (`src/data/`)**: Conducts static eKYC screening during registration, normalizes dynamic age cohorts, and isolates Ghost Users.
* **Tier 2 (`src/features/`)**: Behavioral Risk Engine. Integrates **Portfolio spending skewness** and **Credit Camouflage flags** to accurately detect fraud on high-FICO (> 750) credit profiles, bypassing physical distance errors (Geofraud velocity).
* **Tier 3 (`src/models/` & `src/tracking/`)**: Routes predictions through the **`DualModelEngine`** (Static Cold Model for tenure $\le 30$d vs Dynamic Warm Model for tenure $> 30$d) and triggers the async **`GenAIRouter`** using a background `ThreadPoolExecutor` to maintain core blocking SLA under 0.2ms.

### 2. Interactive Jupyter Notebooks (`notebooks/`)
* **`presentation_analyst_v2.ipynb`**: Conducts baseline EDA, analyzes Red MCCs, and defines references.
* **`02_feature_backtest.ipynb`**: Handles backtesting, benchmarks models, and tunes classification thresholds.
* **`phan_bien.ipynb`**: Conducts adversarial audits, quantifies 5 major vulnerabilities, and tests remediation patches.

### 3. Documentation Portal (`docs/`)
* Organized hierarchically; the **`docs/final_report/`** directory acts as the master scientific report containing finalized, empirical validation documentation for v2.0.
