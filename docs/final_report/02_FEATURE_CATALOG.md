<div align="center">

🌐 **[Bản Tiếng Việt](02_FEATURE_CATALOG_VI.md)** | **English Version**

</div>

# APPENDIX 2: MACHINE LEARNING FEATURE CATALOG
## System Feature Specifications Map to the Filtering Funnel Stages
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Feature Abstract
This appendix details the machine learning feature catalog ($X$) for SmartShield v2.0. To optimize computing resources and blocking speeds, all independent variables are structured strictly by **Filtering Funnel** tiers. This hierarchy minimizes computational overhead for low-risk transactions and focuses resources on highly suspicious transactions.

---

## 1. 📂 Funnel-Stage Feature Hierarchy

The features are partitioned into 3 main groups corresponding to the 3 funnel layers:

```
[Raw User/Txn Data]
        │
        ▼ (Stage 1: Top of Funnel)
┌────────────────────────────────────────────────────────┐
│ Onboarding eKYC Features (Static & GPS Distance)       │ ──► Profile & eKYC Verification
└────────────────────────────────────────────────────────┘
        │
        ▼ (Stage 2: Middle of Funnel)
┌────────────────────────────────────────────────────────┐
│ Behavioral Dynamics & Portfolio Features               │ ──► Account Takeover (ATO) & Bust-Out Detection
└────────────────────────────────────────────────────────┘
        │
        ▼ (Stage 3: Bottom of Funnel)
┌────────────────────────────────────────────────────────┐
│ Target Framework Labels & Continuous Scores            │ ──► GenAI Routing & Decisioning
└────────────────────────────────────────────────────────┘
```

---

## 2. 🛡️ Tier 1: Onboarding eKYC Features (Top of Funnel)

Static characteristics captured during registration and the very first transaction. They focus on filtering out spam sign-ups and verifying spatial consistency.

### 2.1. Debt-to-Income Ratio (DTI)
* **Business Definition**: Evaluates basic borrowing capacity before credit lines are granted.
* **Mathematical Formula**:
  $$\text{DTI} = \frac{\text{Total Debt}}{\max(\text{Yearly Income}, 1.0)}$$

### 2.2. Online or Missing GPS Indicator (Onboarding Geo Indicator)
* **Business Definition**: E-commerce transactions that do not contain coordinates are flagged using a binary indicator to allow the model to learn online transaction risks.
* **Logic**:
  $$\text{is\_online\_or\_missing\_geo} = 1$$
* **Empirical Validation Note (Data Audit)**: 
  > [!NOTE]
  > The physical distance metric `avs_distance_km` was originally proposed, but cross-validation audits revealed that 99.99% of transactions contained missing merchant coordinates (only 11 transactions had valid ZIP entries). Imputing these missing coordinates using the client's home location forced the distance to always compute as `0.0` or `-1.0`. Thus, this feature was completely removed from the training matrix to prevent model noise.

---

## 3. 🛡️ Tier 2: Dynamic Behavioral & Portfolio Features (Middle of Funnel)

Dynamic variables monitoring risk velocities, overdraft patterns, and credit camouflage to detect ATO and Bust-Out fraud.

### 3.1. Card Spending Skewness
* **Business Definition**: Detects cardholders concentrating overdrafts on a single card to bypass total portfolio limit checks.
* **Mathematical Formula**:
  $$\text{Card Spending Skewness} = \frac{\text{Spend}_{\text{Max Card}}}{\sum_{i} \text{Spend}_i}$$

### 3.2. Comprehensive Portfolio Utilization
* **Business Definition**: The total aggregated utilization ratio across all active credit cards.
* **Mathematical Formula**:
  $$\text{Portfolio Utilization} = \frac{\sum_{i} \text{Spend}_{30\text{d}, i}}{\sum_{i} \text{Credit Limit}_i}$$

### 3.3. Credit Camouflage Flag
* **Business Definition**: Identifies silent overdraft patterns where a user has high FICO scores but exhibits $>95\%$ utilization on a single card while maintaining a low aggregate portfolio utilization ($<20\%$).
* **Logic**:
  $$\text{Credit Camouflage} = \mathbb{1}\left[\max(\text{Card Util}_i) > 95\% \cap \text{Portfolio Util} < 20\%\right]$$

### 3.4. Dynamic Risk Velocity Features
* **Business Definition**: Measures short-term spikes (7 days) in transaction volumes or failure frequencies compared to longer-term baselines (30 days), lagged by `shift(1)` to prevent target leakage.
* **Formulas**:
  $$\text{rolling\_velocity\_7\_30} = \frac{\text{rolling\_tx\_cnt\_7d} \times 4.0}{\max(\text{rolling\_tx\_cnt\_30d}, 1.0)}$$
  $$\text{error\_velocity\_7\_30} = \frac{\text{rolling\_error\_cnt\_7d} \times 4.0}{\max(\text{rolling\_error\_cnt\_30d}, 1.0)}$$

---

## 4. 🛡️ Tier 3: Target Framework Decision Labels (Bottom of Funnel)

Labels determining backend routing decisions, GenAI triggers, and card status:
* **target_fw1**: Future fraud / account takeover (ATO) events occurring in H2/2024.
* **target_fw2**: Future credit default / overdraft breach events occurring in H2/2024.
* **target_fw3 (Hybrid Score)**: A simultaneous union of future ATO or credit default events.
* **target_fw4 (Continuous Expected Loss Score)**: A continuous expected risk loss metric bounded between 0 and 100 used to route background tasks inside the GenAI Router:
  $$\text{Target FW4} = 0.4 \times \text{Max Util Future} + 0.3 \times \text{Insufficient Bal Count} + 0.3 \times \text{ATO Error Count}$$
