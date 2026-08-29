import pandas as pd
import numpy as np
import lightgbm as lgb
from sklearn.model_selection import train_test_split
from sklearn.metrics import fbeta_score

def segment_by_tenure(df_tx: pd.DataFrame, df_users: pd.DataFrame, cutoff: str) -> pd.DataFrame:
    """Segments users by active duration/tenure in the transaction database before cutoff."""
    cutoff_dt = pd.to_datetime(cutoff)
    hist_tx = df_tx[df_tx['date_dt'] <= cutoff_dt]
    
    first_tx = hist_tx.groupby('client_id')['date_dt'].min().reset_index()
    first_tx.columns = ['client_id', 'first_tx_date']
    
    user_tenure = df_users.merge(first_tx, left_on='id', right_on='client_id', how='left')
    user_tenure['tenure_days'] = (cutoff_dt - user_tenure['first_tx_date']).dt.days.fillna(0)
    
    def categorize_tenure(days):
        if days == 0:
            return "Cold Start (No history)"
        elif days <= 30:
            return "New (<=30 days)"
        elif days <= 90:
            return "Mid (31-90 days)"
        else:
            return "Warm (>90 days)"
            
    user_tenure['tenure_segment'] = user_tenure['tenure_days'].apply(categorize_tenure)
    return user_tenure[['id', 'tenure_days', 'tenure_segment']]

def evaluate_by_cohort(df_features: pd.DataFrame, feature_cols: list, target_col: str, tenure_df: pd.DataFrame) -> pd.DataFrame:
    """Evaluates F2-Score of a LightGBM model across different tenure cohorts."""
    df_merged = df_features.merge(tenure_df, left_on='client_id', right_on='id', how='left')
    X = df_merged[feature_cols].fillna(0)
    y = df_merged[target_col].values
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y if len(np.unique(y)) > 1 else None
    )
    
    scale = (len(y_train) - sum(y_train)) / max(sum(y_train), 1)
    model = lgb.LGBMClassifier(
        n_estimators=50, learning_rate=0.05, max_depth=4, 
        scale_pos_weight=scale, random_state=42, verbose=-1
    )
    model.fit(X_train, y_train)
    
    preds = model.predict(X_test)
    
    test_indices = X_test.index
    df_test_merged = df_merged.loc[test_indices].copy()
    df_test_merged['pred'] = preds
    df_test_merged['y_true'] = y_test
    
    results = []
    for segment, group in df_test_merged.groupby('tenure_segment'):
        pos_cnt = sum(group['y_true'] == 1)
        f2 = fbeta_score(group['y_true'], group['pred'], beta=2, zero_division=0)
        results.append({
            "Cohort": segment,
            "Sample Size": len(group),
            "Risky Clients": pos_cnt,
            "F2-Score": f2
        })
        
    return pd.DataFrame(results)
