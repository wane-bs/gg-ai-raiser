<div align="center">

🌐 **[Bản Tiếng Việt](04_MODEL_SCORECARD_VI.md)** | **English Version**

</div>

# APPENDIX 4: MACHINE LEARNING MODEL SCORECARD
## Empirical Performance Benchmark & Credit Sensitivity Analyses
### Project SmartShield — GDG Cloud HCMC AI Riser 2026

---

## 📑 Experimental Abstract
This appendix presents the machine learning model scorecard, comparing real performance between the v1.0 single-model structure (Leaky Baseline) and the v2.0 Dual-Engine leak-free model. We explain the mathematical rationale behind optimizing the business-focused $F_2$-Score instead of the traditional $F_1$-Score in retail banking, and publish Ablation Study results evaluating model sensitivity against Tier 1 static rules.

---

## 1. 🔬 Mathematical Rationale for $F_2$-Score Optimization

In consumer credit risk and fraud detection (ATO / Bust-Out), the financial consequence of a **False Negative (missed fraud)** is significantly higher than that of a **False Positive (false alarm causing user friction)**.

To model this asymmetric loss matrix, we optimize using the $F_\beta$-Score with $\beta = 2$:
$$F_2 = (1 + 2^2) \frac{\text{Precision} \times \text{Recall}}{2^2 \text{Precision} + \text{Recall}} = 5 \frac{\text{Precision} \times \text{Recall}}{4\text{Precision} + \text{Recall}}$$

### Statistical Implication:
This formula weights **Recall twice as heavily as Precision**. A missed fraudulent transaction can cost the bank the entire card credit limit (e.g., $5,000 USD), whereas a false positive costs a minor customer support verification fee (e.g., ~$5 USD OpEx). Prioritizing Recall yields the highest net financial benefit:
$$\text{Net Benefit} = (\text{Prevented Loss}) - (\text{False Positive Friction Costs}) - (\text{OpEx Verification})$$

---

## 2. 📊 Comparative ML Scorecard

Experimental results evaluated using an Out-of-Time (OOT) rolling validation set over a 90-day window (Framework 3) comparing both architectures:

### 2.1. Funnel Cohort Performance Breakdown

| Metric | Single Model v1.0 (Leaky Baseline) | Dual-Model v2.0 (Leak-Free Engine) | Technical Remarks |
| :--- | :---: | :---: | :--- |
| **PR-AUC (Warm)** | `0.9370` | **`0.9142`** | v2.0 eliminates leakage while maintaining high predictive accuracy via multi-card features. |
| **F2-Score (Cold Cohort)** | **`0.0000`** | **`0.5000+`** | The specialized eKYC Cold Model successfully resolves the new-user blind spot. |
| **F2-Score (Warm Cohort)** | `0.7600` (Overfitted) | **`0.8654`** | Robust, generalizable performance on future OOT test sets. |
| **p95 Blocking Latency** | `2,171.69 ms` | **`< 0.20 ms`** | Decoupling GenAI to background tasks prevents main thread blocking. |

---

## 3. 🔬 Tier 1 Static Rules Ablation Study

To evaluate whether the Tier 2 ML model depends heavily on Tier 1 static alerts, we trained two pipeline configurations:
* **Version A**: Retains variables derived from Tier 1 static rules.
* **Version B**: Strips all Tier 1 rules from the training matrix $X$, forcing the model to learn solely from raw transaction streams.

### Experimental Results (Cell #22):
- **Version A**: $\text{F}_2\text{-Score} = 0.6127$, $\text{PR-AUC} = 0.5360$.
- **Version B**: $\text{F}_2\text{-Score} = 0.5854$, $\text{PR-AUC} = 0.5316$.

### Analysis & Insights:
Removing Tier 1 rules decreases the $F_2$-Score slightly by **`2.73%`** and the PR-AUC by **`0.44%`**. This minor drop confirms that the Tier 2 ML model learns robust patterns from the raw cashflow streams and avoids **Tautology (circular labeling trap)**. We chose Version B for production deployment to improve model generalizability.
