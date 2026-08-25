"""
Module BacktestEngine cho eKYC & Anti-Fraud Machine Learning Benchmarking.
Hỗ trợ so sánh thực nghiệm 3 thuật toán: LightGBM, XGBoost, Isolation Forest
trên 3 Khung logic và chia tập Data Split Out-of-Time theo chu kỳ 180 ngày.
"""

import os
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, precision_recall_curve, auc, fbeta_score
from sklearn.ensemble import IsolationForest
import lightgbm as lgb
import xgboost as xgb
from imblearn.over_sampling import SMOTE


class BacktestEngine:
    def __init__(self, base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
        self.base_dir = base_dir
        self.data_dir = os.path.join(base_dir, "dataset", "Bài 7_ Banking & Finance")
        self.df_users = None
        self.df_cards = None
        self.df_tx = None
        self.df_users_valid = None
        self.df_tx_clean = None
        self.user_features_df = None
        self.tx_features_df = None
        self.results_history = []

    def load_and_clean_data(self):
        """Nạp dữ liệu và làm sạch rác thực chứng (Inactivity-based Churn 180d & Ghost Users)."""
        users_file = os.path.join(self.data_dir, "users_data.csv")
        cards_file = os.path.join(self.data_dir, "cards_data.csv")
        tx_file = os.path.join(self.data_dir, "transactions_data.csv")

        self.df_users = pd.read_csv(users_file)
        self.df_cards = pd.read_csv(cards_file)
        self.df_tx = pd.read_csv(tx_file)

        # Parse numeric columns
        self.df_users['yearly_income_num'] = self.df_users['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_users['total_debt_num'] = self.df_users['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_users['credit_score'] = pd.to_numeric(self.df_users['credit_score'], errors='coerce').fillna(650)
        
        cards_per_user = self.df_cards.groupby('client_id')['id'].count().rename('actual_cards_count')
        self.df_users = self.df_users.merge(cards_per_user, left_on='id', right_on='client_id', how='left')
        self.df_users['actual_cards_count'] = self.df_users['actual_cards_count'].fillna(0).astype(int)

        # Clean junk users based on Inactivity Churn (180 days) & 0-transaction Ghost Users
        self.df_tx['date_dt'] = pd.to_datetime(self.df_tx['date'])
        max_tx_date = self.df_tx['date_dt'].max()
        user_last_tx = self.df_tx.groupby('client_id')['date_dt'].max().rename('last_tx_date')

        self.df_users = self.df_users.merge(user_last_tx, left_on='id', right_on='client_id', how='left')
        self.df_users['inactive_days'] = (max_tx_date - self.df_users['last_tx_date']).dt.days.fillna(999)

        junk_user_ids = set(self.df_users[self.df_users['inactive_days'] >= 180]['id'])
        self.df_users_valid = self.df_users[~self.df_users['id'].isin(junk_user_ids)].copy()
        self.df_users_valid['dit'] = self.df_users_valid['total_debt_num'] / np.maximum(self.df_users_valid['yearly_income_num'], 1.0)

        self.df_tx_clean = self.df_tx[~self.df_tx['client_id'].isin(junk_user_ids)].copy()

        # Parse 180-day periods
        def get_half_year(dt):
            year = dt.year
            h = 'H1' if dt.month <= 6 else 'H2'
            return f"{h}/{year}"

        self.df_tx_clean['period_180d'] = self.df_tx_clean['date_dt'].apply(get_half_year)

        # Parse cards limits
        self.df_cards['credit_limit_num'] = self.df_cards['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        card_limits = self.df_cards.set_index('id')['credit_limit_num'].to_dict()
        self.df_tx_clean['card_limit'] = self.df_tx_clean['card_id'].map(card_limits).fillna(5000)

        # Cumulative balance & Utilization per transaction
        self.df_tx_clean = self.df_tx_clean.sort_values(by=['card_id', 'date_dt'])
        self.df_tx_clean['amount_num'] = self.df_tx_clean['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_tx_clean['cumulative_balance'] = self.df_tx_clean.groupby('card_id')['amount_num'].cumsum()
        self.df_tx_clean['credit_utilization'] = np.where(self.df_tx_clean['card_limit'] > 0, self.df_tx_clean['cumulative_balance'] / self.df_tx_clean['card_limit'], 0)

        # Flag risk MCCs
        red_mccs = [4829, 7995, 5094]
        orange_mccs = [5813, 5921, 5816]
        self.df_tx_clean['is_red_mcc'] = self.df_tx_clean['mcc'].isin(red_mccs).astype(int)
        self.df_tx_clean['is_orange_mcc'] = self.df_tx_clean['mcc'].isin(orange_mccs).astype(int)
        self.df_tx_clean['is_insufficient_balance'] = self.df_tx_clean['errors'].astype(str).str.contains('Insufficient Balance', na=False).astype(int)
        self.df_tx_clean['is_ato_error'] = self.df_tx_clean['errors'].astype(str).apply(lambda x: any(err in x for err in ['Bad PIN', 'Bad CVV', 'Bad Expiration'])).astype(int)

        print(f"Data Loaded: {len(self.df_users_valid)} valid active users, {len(self.df_tx_clean)} clean transactions across 6 periods (H1/2022-H2/2024).")

    def build_feature_matrices(self):
        """Xây dựng tập đặc trưng cấp User và cấp Transaction với các cửa sổ con 7d, 30d, 60d, 90d."""
        max_date = self.df_tx_clean['date_dt'].max()
        
        tx_7d = self.df_tx_clean[self.df_tx_clean['date_dt'] >= (max_date - pd.Timedelta(days=7))]
        tx_30d = self.df_tx_clean[self.df_tx_clean['date_dt'] >= (max_date - pd.Timedelta(days=30))]
        tx_60d = self.df_tx_clean[self.df_tx_clean['date_dt'] >= (max_date - pd.Timedelta(days=60))]
        tx_90d = self.df_tx_clean[self.df_tx_clean['date_dt'] >= (max_date - pd.Timedelta(days=90))]

        cnt_7d = tx_7d.groupby('client_id')['id'].count().rename('tx_cnt_7d')
        cnt_30d = tx_30d.groupby('client_id')['id'].count().rename('tx_cnt_30d')
        cnt_60d = tx_60d.groupby('client_id')['id'].count().rename('tx_cnt_60d')
        cnt_90d = tx_90d.groupby('client_id')['id'].count().rename('tx_cnt_90d')

        spend_30d = tx_30d.groupby('client_id')['amount_num'].sum().rename('spend_sum_30d')
        err_30d = tx_30d.groupby('client_id')['is_ato_error'].sum().rename('ato_err_cnt_30d')
        red_30d = tx_30d.groupby('client_id')['is_red_mcc'].sum().rename('red_mcc_cnt_30d')

        # Overall User-level features
        tx_agg = self.df_tx_clean.groupby('client_id').agg(
            total_tx_count=('id', 'count'),
            total_spend=('amount_num', 'sum'),
            avg_tx_amount=('amount_num', 'mean'),
            max_tx_amount=('amount_num', 'max'),
            insufficient_balance_count=('is_insufficient_balance', 'sum'),
            ato_error_count=('is_ato_error', 'sum'),
            red_mcc_count=('is_red_mcc', 'sum'),
            red_mcc_spend=('amount_num', lambda x: x[self.df_tx_clean.loc[x.index, 'is_red_mcc'] == 1].sum()),
            max_utilization=('credit_utilization', 'max')
        ).reset_index()

        self.user_features_df = self.df_users_valid.merge(tx_agg, left_on='id', right_on='client_id', how='left')
        self.user_features_df = self.user_features_df.merge(cnt_7d, left_on='id', right_index=True, how='left').fillna({'tx_cnt_7d': 0})
        self.user_features_df = self.user_features_df.merge(cnt_30d, left_on='id', right_index=True, how='left').fillna({'tx_cnt_30d': 0})
        self.user_features_df = self.user_features_df.merge(cnt_60d, left_on='id', right_index=True, how='left').fillna({'tx_cnt_60d': 0})
        self.user_features_df = self.user_features_df.merge(cnt_90d, left_on='id', right_index=True, how='left').fillna({'tx_cnt_90d': 0})
        self.user_features_df = self.user_features_df.merge(spend_30d, left_on='id', right_index=True, how='left').fillna({'spend_sum_30d': 0})
        self.user_features_df = self.user_features_df.merge(err_30d, left_on='id', right_index=True, how='left').fillna({'ato_err_cnt_30d': 0})
        self.user_features_df = self.user_features_df.merge(red_30d, left_on='id', right_index=True, how='left').fillna({'red_mcc_cnt_30d': 0})

        self.user_features_df['total_tx_count'] = self.user_features_df['total_tx_count'].fillna(0)
        self.user_features_df['total_spend'] = self.user_features_df['total_spend'].fillna(0)
        self.user_features_df['avg_tx_amount'] = self.user_features_df['avg_tx_amount'].fillna(0)
        self.user_features_df['max_tx_amount'] = self.user_features_df['max_tx_amount'].fillna(0)
        self.user_features_df['insufficient_balance_count'] = self.user_features_df['insufficient_balance_count'].fillna(0)
        self.user_features_df['ato_error_count'] = self.user_features_df['ato_error_count'].fillna(0)
        self.user_features_df['red_mcc_count'] = self.user_features_df['red_mcc_count'].fillna(0)
        self.user_features_df['red_mcc_spend'] = self.user_features_df['red_mcc_spend'].fillna(0)
        self.user_features_df['max_utilization'] = self.user_features_df['max_utilization'].fillna(0)
        self.user_features_df['red_mcc_spend_ratio'] = np.where(self.user_features_df['total_spend'] > 0, self.user_features_df['red_mcc_spend'] / self.user_features_df['total_spend'], 0)

        # Build Target Labels for User Level
        cond_high_ews = (self.user_features_df['dit'] > 3.0) | \
                        (self.user_features_df['max_utilization'] > 0.85) | \
                        (self.user_features_df['insufficient_balance_count'] >= 3) | \
                        (self.user_features_df['red_mcc_spend_ratio'] >= 0.40)
        self.user_features_df['target_fw1'] = cond_high_ews.astype(int)

        score = 30 * (self.user_features_df['dit'].clip(0, 5) / 5.0) + \
                25 * (self.user_features_df['insufficient_balance_count'].clip(0, 10) / 10.0) + \
                25 * self.user_features_df['red_mcc_spend_ratio'] + \
                20 * (self.user_features_df['max_utilization'].clip(0, 1.5) / 1.5)
        self.user_features_df['risk_score'] = score
        thresh_15 = np.percentile(score, 85)
        self.user_features_df['target_fw2'] = (score >= thresh_15).astype(int)

        cond_anomaly = (self.user_features_df['ato_error_count'] >= 2) | \
                       (self.user_features_df['insufficient_balance_count'] >= 4) | \
                       (self.user_features_df['red_mcc_spend_ratio'] > 0.35)
        self.user_features_df['target_fw3'] = cond_anomaly.astype(int)

        # 2. Transaction-level features
        self.tx_features_df = self.df_tx_clean.merge(
            self.df_users_valid[['id', 'current_age', 'credit_score', 'yearly_income_num', 'total_debt_num', 'dit']],
            left_on='client_id', right_on='id', how='left', suffixes=('', '_user')
        )
        self.tx_features_df['target_fw1'] = ((self.tx_features_df['credit_utilization'] > 0.9) & (self.tx_features_df['is_red_mcc'] == 1)) | \
                                            (self.tx_features_df['is_insufficient_balance'] == 1)
        self.tx_features_df['target_fw1'] = self.tx_features_df['target_fw1'].astype(int)

        print("Multi-window feature matrices built successfully.")

    def run_experiment(self, framework_id=1, split_strategy='user_time', imbalance_strategy='class_weight'):
        """
        Thực thi 1 lượt backtest cho tất cả 3 mô hình (LightGBM, XGBoost, Isolation Forest)
        hỗ trợ chia tập Time-series Out-of-Time (H1/2022-H2/2023 Train, H1/2024 Val, H2/2024 Test).
        """
        print(f"\n--- Running Experiment: FW={framework_id}, Split={split_strategy}, Imbalance={imbalance_strategy} ---")

        if split_strategy == 'user_time':
            df_data = self.user_features_df.copy()
            feature_cols = [
                'current_age', 'credit_score', 'actual_cards_count', 'yearly_income_num', 'total_debt_num',
                'dit', 'total_tx_count', 'total_spend', 'avg_tx_amount', 'max_tx_amount',
                'tx_cnt_7d', 'tx_cnt_30d', 'tx_cnt_60d', 'tx_cnt_90d', 'spend_sum_30d', 'ato_err_cnt_30d', 'red_mcc_cnt_30d',
                'insufficient_balance_count', 'ato_error_count', 'red_mcc_count', 'red_mcc_spend_ratio', 'max_utilization'
            ]
            target_col = f'target_fw{framework_id}'
            df_data = df_data.sort_values(by='id').reset_index(drop=True)

            X = df_data[feature_cols].fillna(0)
            y = df_data[target_col].values

            n = len(X)
            n_train = int(0.80 * n)
            n_val = int(0.10 * n)

            X_train, y_train = X.iloc[:n_train], y[:n_train]
            X_val, y_val = X.iloc[n_train:n_train+n_val], y[n_train:n_train+n_val]
            X_test, y_test = X.iloc[n_train+n_val:], y[n_train+n_val:]

        else: # Time-series Out-of-Time split (tx_time)
            df_data = self.tx_features_df.copy()
            feature_cols = [
                'amount_num', 'cumulative_balance', 'credit_utilization', 'is_red_mcc', 'is_orange_mcc',
                'is_insufficient_balance', 'is_ato_error', 'current_age', 'credit_score', 'yearly_income_num', 'total_debt_num', 'dit'
            ]
            target_col = 'target_fw1'
            df_data = df_data.sort_values(by='date_dt').reset_index(drop=True)

            train_mask = df_data['date_dt'] < '2024-01-01'           # H1/2022 - H2/2023 (111,077 txs)
            val_mask = (df_data['date_dt'] >= '2024-01-01') & (df_data['date_dt'] < '2024-07-01') # H1/2024 (27,386 txs)
            test_mask = df_data['date_dt'] >= '2024-07-01'          # H2/2024 (18,761 txs)

            X_train, y_train = df_data.loc[train_mask, feature_cols].fillna(0), df_data.loc[train_mask, target_col].values
            X_val, y_val = df_data.loc[val_mask, feature_cols].fillna(0), df_data.loc[val_mask, target_col].values
            X_test, y_test = df_data.loc[test_mask, feature_cols].fillna(0), df_data.loc[test_mask, target_col].values

        pos_ratio = np.mean(y_train)
        scale_pos_weight = (len(y_train) - np.sum(y_train)) / max(np.sum(y_train), 1)

        # 1. LightGBM Classifier
        if imbalance_strategy == 'smote' and np.sum(y_train) > 5:
            smote = SMOTE(random_state=42)
            X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
            lgb_model = lgb.LGBMClassifier(n_estimators=100, max_depth=5, learning_rate=0.05, random_state=42, verbose=-1)
            lgb_model.fit(X_train_res, y_train_res)
        else:
            lgb_model = lgb.LGBMClassifier(n_estimators=100, max_depth=5, learning_rate=0.05, scale_pos_weight=scale_pos_weight, random_state=42, verbose=-1)
            lgb_model.fit(X_train, y_train)

        lgb_val_probs = lgb_model.predict_proba(X_val)[:, 1]
        best_thresh_lgb = 0.5
        best_f1_lgb = -1
        for th in np.arange(0.1, 0.9, 0.05):
            score = f1_score(y_val, (lgb_val_probs >= th).astype(int), zero_division=0)
            if score > best_f1_lgb:
                best_f1_lgb = score
                best_thresh_lgb = th

        lgb_test_probs = lgb_model.predict_proba(X_test)[:, 1]
        lgb_preds = (lgb_test_probs >= best_thresh_lgb).astype(int)

        self._record_metric("LightGBM", framework_id, split_strategy, imbalance_strategy, y_test, lgb_preds, lgb_test_probs)

        # 2. XGBoost Classifier
        if imbalance_strategy == 'smote' and np.sum(y_train) > 5:
            xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.05, random_state=42, eval_metric='logloss')
            xgb_model.fit(X_train_res, y_train_res)
        else:
            xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=5, learning_rate=0.05, scale_pos_weight=scale_pos_weight, random_state=42, eval_metric='logloss')
            xgb_model.fit(X_train, y_train)

        xgb_val_probs = xgb_model.predict_proba(X_val)[:, 1]
        best_thresh_xgb = 0.5
        best_f1_xgb = -1
        for th in np.arange(0.1, 0.9, 0.05):
            score = f1_score(y_val, (xgb_val_probs >= th).astype(int), zero_division=0)
            if score > best_f1_xgb:
                best_f1_xgb = score
                best_thresh_xgb = th

        xgb_test_probs = xgb_model.predict_proba(X_test)[:, 1]
        xgb_preds = (xgb_test_probs >= best_thresh_xgb).astype(int)

        self._record_metric("XGBoost", framework_id, split_strategy, imbalance_strategy, y_test, xgb_preds, xgb_test_probs)

        # 3. Isolation Forest (Unsupervised Anomaly Detection)
        contamination = max(min(pos_ratio, 0.20), 0.01)
        iso_model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        iso_model.fit(X_train)

        iso_scores = -iso_model.decision_function(X_test)
        iso_preds = (iso_model.predict(X_test) == -1).astype(int)

        self._record_metric("Isolation Forest", framework_id, split_strategy, "unsupervised", y_test, iso_preds, iso_scores)

    def _record_metric(self, model_name, framework_id, split_strategy, imbalance_strategy, y_true, y_pred, y_prob):
        acc = accuracy_score(y_true, y_pred)
        prec = precision_score(y_true, y_pred, zero_division=0)
        rec = recall_score(y_true, y_pred, zero_division=0)
        f1 = f1_score(y_true, y_pred, zero_division=0)
        f2 = fbeta_score(y_true, y_pred, beta=2, zero_division=0)
        
        try:
            roc_auc_val = roc_auc_score(y_true, y_prob)
        except Exception:
            roc_auc_val = 0.5
            
        try:
            p_vec, r_vec, _ = precision_recall_curve(y_true, y_prob)
            pr_auc_val = auc(r_vec, p_vec)
        except Exception:
            pr_auc_val = 0.0

        res = {
            'Model': model_name,
            'Framework': f'Framework {framework_id}',
            'Split Strategy': split_strategy,
            'Imbalance Handling': imbalance_strategy,
            'Accuracy': acc,
            'Precision': prec,
            'Recall': rec,
            'F1-Score': f1,
            'F2-Score': f2,
            'PR-AUC': pr_auc_val,
            'ROC-AUC': roc_auc_val
        }
        self.results_history.append(res)
        print(f"[{model_name}] PR-AUC: {pr_auc_val:.4f} | F2-Score: {f2:.4f} | F1: {f1:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | ROC-AUC: {roc_auc_val:.4f}")

    def get_leaderboard(self):
        """Trả về DataFrame kết quả tổng hợp được sắp xếp theo PR-AUC, F2-Score và F1-Score."""
        df_res = pd.DataFrame(self.results_history)
        if not df_res.empty:
            df_res = df_res.sort_values(by=['PR-AUC', 'F2-Score', 'F1-Score'], ascending=False).reset_index(drop=True)
        return df_res
