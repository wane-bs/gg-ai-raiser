<div align="center">

🌐 **[Bản Tiếng Việt](01_METHODOLOGY_VI.md)** | **English Version**

</div>

# APPENDIX 1: RESEARCH METHODOLOGY & STATISTICAL TESTING
## Onboarding Screening, Ghost User Isolation & Empirical Hypothesis Testing
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Methodology Abstract
This appendix outlines the theoretical foundations and statistical tests applied at the **Top of Funnel (Tier 1)** in SmartShield v2.0. The goal is to verify input data integrity, resolve survivorship bias by isolating "Ghost Users" (inactive accounts), and perform non-parametric tests to establish the statistical significance of the 21 merchant category codes (Red MCCs) marked as high-risk.

---

## 1. 🔍 Onboarding eKYC & Ghost User Filtering

The initial stage of the screening funnel filters out fake or junk accounts before data flows to downstream machine learning engines.

```
       [Raw Database: 2,000 Users]
                    │
                    ▼
          [Ghost User Filter]  ◄─── Exclude 155 accounts with zero transactions over 3 years
                    │
                    ▼
       [Active Users: 1,845 Users]
                    │
                    ├─► eKYC Onboarding Validation: Dynamic Age 2024 Reference
                    ├─► Location Check: AVS GPS Distance Verification
                    └─► Cohort Routing: Tenure <= 30d (Cold) vs Tenure > 30d (Warm)
```

### 1.1. Ghost Users & Survivorship Bias
Analysis inside [`presentation_analyst_v2.ipynb`](../../notebooks/presentation_analyst_v2.ipynb) reveals that **155 records (7.75%)** represent inactive accounts. In credit risk management:
- These accounts represent a potential **Sleeper Fraud** risk (where bad actors nurture accounts over years to build credit history, then suddenly exploit the limit).
- However, for behavioral modeling (Behavioral ML), keeping accounts with zero financial activity introduces severe survivorship bias, reducing the model's ability to extract variance from rolling features. Hence, the top of funnel restricts the dataset to **1,845 active users** before routing them further.

---

## 2. 🔬 Statistical Hypothesis Testing for High-Risk Red MCCs

To validate the high-risk nature of the **21 Red MCCs** (exhibiting transaction failure rates $>3\%$ or mean credit scores $<710$), we deploy two classical statistical tests.

### 2.1. Mann-Whitney U Non-Parametric Test (Credit Score Comparison)
Used when the normality assumption of credit score distributions is violated. The test evaluates whether credit scores of cardholders transacting at Red MCCs ($X_1$) are systematically lower than those transacting at normal MCCs ($X_2$).

* **Null Hypothesis ($H_0$)**: The credit score distributions of both groups are equivalent.
  $$P(X_1 > X_2) = P(X_2 > X_1) = 0.5$$
* **Alternative Hypothesis ($H_1$)**: Credit scores of the Red MCC cohort are significantly lower.
  $$P(X_1 < X_2) > 0.5$$
* **Result**: 
  $$p\text{-value} = 1.6167 \times 10^{-9} < 0.05$$
* **Conclusion**: Reject $H_0$. There is a statistically significant decrease in credit scores for users transacting at Red MCCs. This provides an empirical foundation for the ML model to use Red MCC indicators as features for predicting defaults and defaults.

### 2.2. Chi-Square ($\chi^2$) Test of Independence (Transaction Error Correlation)
Evaluates whether transaction failures (`is_error` $\in \{0, 1\}$) are dependent on transacting at a Red MCC (`is_red_mcc` $\in \{0, 1\}$).

* **Formula**:
  $$\chi^2 = \sum \frac{(O - E)^2}{E}$$
  Where $O$ represents observed counts, and $E$ represents expected counts under the independence assumption.
* **Result**:
  $$\chi^2 = 21.2996, \quad p\text{-value} = 3.9282 \times 10^{-6} < 0.05 \quad (\text{Reject } H_0)$$
* **Conclusion**: Reject independence. The occurrence of transaction security failures (such as PIN/CVV guessing) is heavily dependent on whether the transaction occurs at a merchant classified under Red MCCs.

---

## 3. 🎯 Top of Funnel Conclusion
The Tier 1 screening pipeline successfully sanitizes raw inputs, eliminates Ghost Users to prevent survivorship bias, and mathematically proves that Red MCCs are robust risk signals. These clean inputs provide high-quality features for Tier 2 behavioral engines.
