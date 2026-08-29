import numpy as np
import pandas as pd
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import fbeta_score, precision_recall_curve, auc

def run_correlation_leakage_test(df: pd.DataFrame, feature: str, label: str) -> dict:
    """Calculates Pearson correlation between a feature and a label."""
    if feature not in df.columns or label not in df.columns:
        return {"error": f"Columns not found: {feature} or {label}"}
    
    corr = df[feature].corr(df[label])
    return {
        "feature": feature,
        "label": label,
        "pearson_correlation": float(corr)
    }

def run_permutation_ablation(df: pd.DataFrame, feature_cols: list, target_col: str) -> pd.DataFrame:
    """Runs ablation study and permutation test for feature importance evaluation."""
    X = df[feature_cols].fillna(0)
    y = df[target_col].values
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y if len(np.unique(y)) > 1 else None
    )
    
    # Base Model
    scale = (len(y_train) - sum(y_train)) / max(sum(y_train), 1)
    model = lgb.LGBMClassifier(
        n_estimators=50, learning_rate=0.05, max_depth=4, 
        scale_pos_weight=scale, random_state=42, verbose=-1
    )
    model.fit(X_train, y_train)
    
    # Eval baseline
    probs = model.predict_proba(X_test)[:, 1]
    p, r, _ = precision_recall_curve(y_test, probs)
    base_pr_auc = auc(r, p)
    
    results = [
        {"Scenario": "Baseline (All features)", "PR-AUC": base_pr_auc, "Delta": 0.0}
    ]
    
    # Ablation: Remove each feature one by one
    for feat in feature_cols:
        reduced_feats = [f for f in feature_cols if f != feat]
        X_tr_red = X_train[reduced_feats]
        X_te_red = X_test[reduced_feats]
        
        m_red = lgb.LGBMClassifier(
            n_estimators=50, learning_rate=0.05, max_depth=4, 
            scale_pos_weight=scale, random_state=42, verbose=-1
        )
        m_red.fit(X_tr_red, y_train)
        probs_red = m_red.predict_proba(X_te_red)[:, 1]
        p_r, r_r, _ = precision_recall_curve(y_test, probs_red)
        red_pr_auc = auc(r_r, p_r)
        
        results.append({
            "Scenario": f"Ablation (Without {feat})",
            "PR-AUC": red_pr_auc,
            "Delta": red_pr_auc - base_pr_auc
        })
        
    # Permutation: Shuffle target feature
    for feat in feature_cols:
        X_te_perm = X_test.copy()
        X_te_perm[feat] = np.random.RandomState(42).permutation(X_te_perm[feat])
        probs_perm = model.predict_proba(X_te_perm)[:, 1]
        p_p, r_p, _ = precision_recall_curve(y_test, probs_perm)
        perm_pr_auc = auc(r_p, p_p)
        
        results.append({
            "Scenario": f"Permutation (Shuffle {feat})",
            "PR-AUC": perm_pr_auc,
            "Delta": perm_pr_auc - base_pr_auc
        })
        
    return pd.DataFrame(results)
