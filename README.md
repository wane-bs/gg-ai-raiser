<div align="center">

🌐 **[Bản Tiếng Việt](README_VI.md)** | **English Version**

---

# 🛡️ SmartShield
### Continuous Identity Assurance & Behavioral Risk Engine
**Multi-Tier Risk Monitoring, Dynamic eKYC & Agentic GenAI Profiler**

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-2.5%20Flash-4285F4?style=for-the-badge&logo=google&logoColor=white)
![LightGBM](https://img.shields.io/badge/LightGBM-Hybrid%20ML-FF6F00?style=for-the-badge&logo=scikit-learn&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-36%20Passing-brightgreen?style=for-the-badge&logo=pytest&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

---

🏆 **Submission for GDG Cloud HCMC AI Riser 2026 Contest**  
**Organizer**: Google Developer Groups (GDG Cloud HCMC) & Google for Developers  
**Theme**: `#BuildwithGoogleAI` | `#VibeCoding` | `#FinTechRisk`

[📜 Scientific Report](docs/final_report/INDEX.md) • [🏗️ Directory Structure](PROJECT_STRUCTURE.md) • [🌐 Web Dashboard UI](http://localhost:8080/dashboard) • [⚡ Swagger API](http://localhost:8080/docs)

---

</div>

## 🎯 1. Executive Overview

**SmartShield** is a next-generation multi-tier credit risk management and fraud detection solution designed for commercial banks and financial institutions. The system systematically resolves the **"Cold-Start Blind Spot"** (new users with no historical transaction data) and the **"Credit Camouflage" / "Selective Bust-Out"** phenomenon (silent overdraft actions via debt accumulation by users with high FICO scores).

SmartShield operates on a Dual-Engine architecture, combining **traditional Machine Learning (LightGBM + Isolation Forest)** with ultra-low response latency ($\text{SLA} < 0.2\text{ms}$) and a **Google GenAI Profiler (Gemini 2.5 Flash API)** for automated, asynchronous explainability (XAI) and intelligent action plan recommendation.

> [!IMPORTANT]
> **Key Technical Breakthroughs**:
> - **SLA Real-time Blocking**: Fraud transaction block decisioning in under $0.2\text{ms}$ using a non-blocking `GenAIRouter` queue.
> - **DBSCAN MCC Outlier Clustering**: Density-based MCC anomaly clustering, raising the Silhouette Score to **`0.6142`** and identifying exactly **18 MCC outliers**.
> - **Dual-Model Architecture**: Complete cohort isolation between Cold-Start (Static eKYC Onboarding) and Warm Cohort (Behavioral Dynamics) to ensure zero Target Leakage.

---

## 🏗️ 2. End-to-End Architecture & Processing Flow

System overview showing the 3-tier data pipeline integrated with the Dual Machine Learning Engine and Google Gemini GenAI Router:

```mermaid
graph TD
    A["🏦 Core Banking Data<br/>(Users + Cards + Txns + MCC)"] --> B

    subgraph L1 ["TIER 1: Static Onboarding & eKYC Assurance"]
        B["🛡️ Demographic & AVS Checker<br/>(Dynamic Age 2024, Ghost User Isolation)"]
    end

    L1 --> C

    subgraph L2 ["TIER 2: Continuous Behavioral Engine"]
        C["📊 Behavioral Risk Engine<br/>(Risk Velocity 7d/30d/90d, DBSCAN MCC Cluster)"]
    end

    L2 --> D

    subgraph L3 ["TIER 3: Hybrid Predictive Engine & GenAI Profiler"]
        D["⚡ DualModelEngine / Hybrid Model<br/>(LightGBM Regressor + Isolation Forest)"]
        D -->|Real-time Risk Score & SHAP| E{"🎯 Risk Threshold Classifier<br/>(SLA < 0.2ms)"}
        
        E -->|High / Medium / Low| F["🤖 Google Gemini API Router<br/>(enqueue_async_report background)"]
        
        F --> F1["🟢 Low Risk (< 35)<br/>IFRS 9 Stage 1 XAI Report"]
        F --> F2["🟡 Medium Risk (35 - 70)<br/>Early Collection Installment Plan"]
        F --> F3["🔴 High Risk (>= 70)<br/>Card Freeze & Skip-Tracing Action"]
    end

    style L1 fill:#1e293b,stroke:#38bdf8,stroke-width:2px,color:#fff
    style L2 fill:#1e293b,stroke:#818cf8,stroke-width:2px,color:#fff
    style L3 fill:#1e293b,stroke:#f43f5e,stroke-width:2px,color:#fff
```

---

## 💡 3. Business & Technical Layer Specifications

| Architecture Tier | Business Module | Technical Description & Algorithms | KPI / Breakthrough Metric |
| :--- | :--- | :--- | :--- |
| **Tier 1** | **Static Onboarding & eKYC Assurance** | Verifies demographics (`current_age`, `birth_year`, `retirement_age`) via `DemographicChecker` and address matching via `AVSValidator`. | Eliminates Ghost Users & onboarding age mismatches. |
| **Tier 2** | **Continuous Behavioral Engine** | Computes multi-window velocity metrics (`rolling_velocity_7_30`), multi-card spending variance (`card_spending_skewness`), and DBSCAN MCC outlier clustering. | **Silhouette Score: `0.6142`** (Successfully isolated 18 anomaly MCCs). |
| **Tier 3** | **Dual-Model ML & GenAI Profiler** | Implements the `DualModelEngine` class (LightGBM + Isolation Forest) with asynchronous Gemini API routing via `GenAIRouter`. | **$\text{SLA} < 0.2\text{ms}$** synchronous response; automated IFRS 9 XAI diagnostics. |

---

## 💻 4. SmartShield Cyber-Glassmorphism Dashboard UI

The system features a premium dashboard interface, allowing Risk Officers to visually monitor 3-tier risk statuses and review real-time GenAI underwriting reports:

* 🖥️ **Web Dashboard UI**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
* 📖 **OpenAPI / Swagger Documentation**: [http://localhost:8080/docs](http://localhost:8080/docs)

---

## 📊 5. Key Metrics & Experimental Performance

$$\text{Risk Score} = \alpha \cdot \mathcal{M}_{\text{LightGBM}}(X_{\text{Behavioral}}) + (1-\alpha) \cdot \mathcal{S}_{\text{IsolationForest}}(X_{\text{Anomaly}})$$

| Evaluation Metric | Experimental Result | Verification Method |
| :--- | :--- | :--- |
| **Decision Blocking Latency (Sync SLA)** | $< 0.2\text{ms}$ | Measured via [`tests/test_sla_analyzer.py`](tests/test_sla_analyzer.py) |
| **DBSCAN Silhouette Score (MCC)** | `0.6142` | Cluster Audit via [`tests/test_clustering_auditor.py`](tests/test_clustering_auditor.py) |
| **Automated Test Suite (Unit Tests)** | 36 / 36 Passing | Verified via `pytest tests/ -v` |
| **Data Integrity Assurance (Target Leakage)** | Zero Leakage | Stripped `max_utilization_hist` from the training matrix |

---

## 🚀 6. Quick Start & Installation

### 1️⃣ Set Up Python Environment
```bash
# Clone the repository and navigate to the project directory
git clone https://github.com/your-org/ai-riser.git
cd ai-riser

# Install dependencies
pip install -r requirements.txt
```

### 2️⃣ Configure Gemini API Key
```bash
# Windows PowerShell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"

# Linux / MacOS
export GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

### 3️⃣ Launch Web Dashboard & Swagger Docs
```bash
# Run the local FastAPI development server on port 8080
uvicorn src.api.main:app --host 127.0.0.1 --port 8080 --reload
```
Once the server is running, navigate to:
- 🖥️ **Web Dashboard UI**: [http://localhost:8080/dashboard](http://localhost:8080/dashboard)
- 📖 **OpenAPI / Swagger Docs**: [http://localhost:8080/docs](http://localhost:8080/docs)

### 4️⃣ CLI Execution & Testing Commands
```bash
# 🧪 1. Run all 36 regression unit tests
python -m pytest -v

# 📈 2. Run cross-validation pipeline & generate ML Scorecard Leaderboard
python scripts/run_backtest.py

# 🤖 3. Run GenAI Router & Gemini 2.5 Flash API validation demo
python scripts/run_genai_demo.py
```

---

## 📚 7. Documentation Portal

Detailed project documentation compiled according to rigorous empirical research standards:

- 🏆 **[SCIENTIFIC MASTER REPORT (docs/final_report/INDEX.md)](docs/final_report/INDEX.md)**: Master report detailing EDA methodology, Feature Catalog, Adversarial Audit of 5 structural vulnerabilities, and the ML Scorecard.
- 📁 **[PROJECT DIRECTORY TREE (PROJECT_STRUCTURE.md)](PROJECT_STRUCTURE.md)**: Full breakdown of folders and module functionality for `src/`, `notebooks/`, `scripts/`, `docs/`, and `tests/`.
- 📊 **[TOPIC SPECIFIC REPORTS (docs/index.md)](docs/index.md)**:
  - 📘 **[Adversarial Risk Audit Report](docs/phan_bien.md)**: Deep dive into the 5 architectural vulnerabilities, their quantification, and remediation.
  - 📐 **[Architecture & Data Pipeline Diagram](docs/smartshield_pipeline_diagram.md)**: Visual diagram of the 3-tier data flow and async Gemini API Router.
  - 🔬 **[SmartShield Research E2E Report](docs/SMARTSHIELD_RESEARCH_E2E_REPORT.md)**: Comprehensive empirical research paper from EDA to Dual-Model implementation.
  - 📑 **[Consolidated Project Report](docs/SMARTSHIELD_CONSOLIDATED_REPORT.md)**: High-level executive project results and roadmaps.

---

<div align="center">

**SmartShield — Continuous Identity Assurance & Behavioral Risk Engine**  
*Built with ❤️ for GDG Cloud HCMC AI Riser 2026*

</div>
