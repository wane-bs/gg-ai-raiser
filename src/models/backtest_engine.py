"""
Module BacktestEngine cho eKYC, Anti-Fraud & Credit Risk Machine Learning Benchmarking.
Tích hợp toàn bộ kết quả phân tích thực chứng từ presentation_analyst_v2.ipynb:
- Lọc sạch 1,697 Ghost Users, chỉ huấn luyện trên 303 Active Users.
- Kế thừa 21 Red MCCs thực chứng và 3 Cụm ngành Red MCC từ Cell 24.
- Bộ đặc trưng trượt động đa cửa sổ (7d, 30d, 60d, 90d) sử dụng shift(1) chống target leakage.
- So sánh thực nghiệm 3 thuật toán: LightGBM, XGBoost, Isolation Forest trên 3 Khung logic chủ đích.
"""

import os
import sys
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, precision_recall_curve, auc, fbeta_score
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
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
        self.df_users_active = None
        self.df_tx_clean = None
        self.dynamic_red_mccs = []
        self.df_mcc_cluster = None
        self.user_features_df = None
        self.tx_features_df = None
        self.results_history = []

    def load_and_clean_data(self):
        """Nạp dữ liệu và làm sạch rác thực chứng (Lọc 1,697 Ghost Users & Tính Tuổi Động 2024)."""
        users_file = os.path.join(self.data_dir, "users_data.csv")
        cards_file = os.path.join(self.data_dir, "cards_data.csv")
        tx_file = os.path.join(self.data_dir, "transactions_data.csv")

        self.df_users = pd.read_csv(users_file)
        self.df_cards = pd.read_csv(cards_file)
        self.df_tx = pd.read_csv(tx_file)

        # 1. Parse numeric columns
        self.df_users['yearly_income_num'] = self.df_users['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_users['total_debt_num'] = self.df_users['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_users['credit_score'] = pd.to_numeric(self.df_users['credit_score'], errors='coerce').fillna(650)
        self.df_users['dit'] = self.df_users['total_debt_num'] / np.maximum(self.df_users['yearly_income_num'], 1.0)

        # Tuổi động 2024
        self.df_users['reference_year'] = self.df_users['birth_year'] + self.df_users['current_age']
        self.df_users['current_age_2024'] = self.df_users['current_age'] + (2024 - self.df_users['reference_year'])

        cards_per_user = self.df_cards.groupby('client_id')['id'].count().rename('actual_cards_count')
        self.df_users = self.df_users.merge(cards_per_user, left_on='id', right_on='client_id', how='left')
        self.df_users['actual_cards_count'] = self.df_users['actual_cards_count'].fillna(0).astype(int)

        # 2. Lọc bỏ 1,697 Ghost Users (0 giao dịch)
        active_client_ids = set(self.df_tx['client_id'].unique())
        self.df_users_active = self.df_users[self.df_users['id'].isin(active_client_ids)].copy()

        self.df_tx['date_dt'] = pd.to_datetime(self.df_tx['date'])
        self.df_tx_clean = self.df_tx[self.df_tx['client_id'].isin(active_client_ids)].copy()

        # Parse số tiền
        self.df_tx_clean['amount_num'] = self.df_tx_clean['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_tx_clean = self.df_tx_clean[self.df_tx_clean['amount_num'] > 0]
        self.df_tx_clean['is_error'] = self.df_tx_clean['errors'].notna().astype(int)

        # 3. Phân tích Định lượng & Kế thừa 21 Red MCCs từ Cell 21 & Cell 24
        tx_h2_age = self.df_tx_clean.merge(self.df_users_active[['id', 'dit', 'credit_score', 'current_age_2024']], left_on='client_id', right_on='id', how='inner')
        mcc_stats = tx_h2_age.groupby('mcc').agg(
            tx_count=('id_x', 'count'),
            error_rate=('is_error', 'mean'),
            mean_credit_score=('credit_score', 'mean'),
            mean_dit=('dit', 'mean'),
            mean_age=('current_age_2024', 'mean')
        )
        mcc_stats_valid = mcc_stats[mcc_stats['tx_count'] >= 10]
        self.dynamic_red_mccs = mcc_stats_valid[(mcc_stats_valid['error_rate'] > 0.03) | (mcc_stats_valid['mean_credit_score'] < 710)].index.tolist()

        # Kế thừa Phân cụm 21 Red MCCs (Cell 24)
        self.df_mcc_cluster = mcc_stats_valid.loc[self.dynamic_red_mccs].copy()
        X_mcc = StandardScaler().fit_transform(self.df_mcc_cluster[['mean_dit', 'mean_age']])
        kmeans_mcc = KMeans(n_clusters=3, random_state=42, n_init=10)
        self.df_mcc_cluster['cluster'] = kmeans_mcc.fit_predict(X_mcc)

        # Gán nhãn Cụm MCC cho từng giao dịch
        self.df_tx_clean['mcc_cluster'] = self.df_tx_clean['mcc'].map(self.df_mcc_cluster['cluster']).fillna(-1)
        self.df_tx_clean['is_mcc_c0'] = (self.df_tx_clean['mcc_cluster'] == 0).astype(int)
        self.df_tx_clean['is_mcc_c1'] = (self.df_tx_clean['mcc_cluster'] == 1).astype(int)
        self.df_tx_clean['is_mcc_c2'] = (self.df_tx_clean['mcc_cluster'] == 2).astype(int)
        self.df_tx_clean['is_red_mcc'] = self.df_tx_clean['mcc'].isin(self.dynamic_red_mccs).astype(int)

        self.df_tx_clean['is_insufficient_balance'] = self.df_tx_clean['errors'].astype(str).str.contains('Insufficient Balance', na=False).astype(int)
        self.df_tx_clean['is_ato_error'] = self.df_tx_clean['errors'].astype(str).apply(lambda x: any(err in x for err in ['Bad PIN', 'Bad CVV', 'Bad Expiration'])).astype(int)

        # Hạn mức thẻ & Credit Utilization
        self.df_cards['credit_limit_num'] = self.df_cards['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        card_limits = self.df_cards.set_index('id')['credit_limit_num'].to_dict()
        self.df_tx_clean['card_limit'] = self.df_tx_clean['card_id'].map(card_limits).fillna(5000)

        self.df_tx_clean = self.df_tx_clean.sort_values(by=['card_id', 'date_dt'])
        self.df_tx_clean['cumulative_balance'] = self.df_tx_clean.groupby('card_id')['amount_num'].cumsum()
        self.df_tx_clean['credit_utilization'] = np.where(self.df_tx_clean['card_limit'] > 0, self.df_tx_clean['cumulative_balance'] / self.df_tx_clean['card_limit'], 0)

        print(f"Data Loaded: {len(self.df_users_active)} active users, {len(self.df_tx_clean)} clean transactions, {len(self.dynamic_red_mccs)} Red MCCs identified.")

    def build_feature_matrices(self):
        """Xây dựng tập đặc trưng trượt đa cửa sổ (7d, 30d, 60d, 90d) sử dụng shift(1) chống leakage."""
        self.df_tx_clean = self.df_tx_clean.sort_values(by=['client_id', 'date_dt']).reset_index(drop=True)

        # Shift(1) per client_id
        self.df_tx_clean['prev_is_error'] = self.df_tx_clean.groupby('client_id')['is_error'].shift(1).fillna(0)
        self.df_tx_clean['prev_amount'] = self.df_tx_clean.groupby('client_id')['amount_num'].shift(1).fillna(0)
        self.df_tx_clean['prev_tx_indicator'] = self.df_tx_clean.groupby('client_id')['client_id'].shift(1).notna().astype(int)
        self.df_tx_clean['prev_is_mcc_c0'] = self.df_tx_clean.groupby('client_id')['is_mcc_c0'].shift(1).fillna(0)
        self.df_tx_clean['prev_is_mcc_c1'] = self.df_tx_clean.groupby('client_id')['is_mcc_c1'].shift(1).fillna(0)
        self.df_tx_clean['prev_is_mcc_c2'] = self.df_tx_clean.groupby('client_id')['is_mcc_c2'].shift(1).fillna(0)

        # Rolling calculation across windows
        tx_idx = self.df_tx_clean.set_index('date_dt')
        g = tx_idx.groupby('client_id')

        for w in [7, 30, 60, 90]:
            w_str = f"{w}d"
            self.df_tx_clean[f'rolling_tx_cnt_{w_str}'] = g['prev_tx_indicator'].rolling(w_str).sum().fillna(0).values
            self.df_tx_clean[f'rolling_error_cnt_{w_str}'] = g['prev_is_error'].rolling(w_str).sum().fillna(0).values
            self.df_tx_clean[f'rolling_mean_amount_{w_str}'] = g['prev_amount'].rolling(w_str).mean().fillna(0).values
            self.df_tx_clean[f'rolling_mcc_c0_cnt_{w_str}'] = g['prev_is_mcc_c0'].rolling(w_str).sum().fillna(0).values
            self.df_tx_clean[f'rolling_mcc_c1_cnt_{w_str}'] = g['prev_is_mcc_c1'].rolling(w_str).sum().fillna(0).values
            self.df_tx_clean[f'rolling_mcc_c2_cnt_{w_str}'] = g['prev_is_mcc_c2'].rolling(w_str).sum().fillna(0).values

        # User-level feature aggregation at the end of timeline
        max_date = self.df_tx_clean['date_dt'].max()

        user_agg = self.df_tx_clean.groupby('client_id').agg(
            total_tx_count=('id', 'count'),
            total_spend=('amount_num', 'sum'),
            avg_tx_amount=('amount_num', 'mean'),
            max_tx_amount=('amount_num', 'max'),
            insufficient_balance_count=('is_insufficient_balance', 'sum'),
            ato_error_count=('is_ato_error', 'sum'),
            red_mcc_count=('is_red_mcc', 'sum'),
            mcc_c1_count=('is_mcc_c1', 'sum'),
            max_utilization=('credit_utilization', 'max')
        ).reset_index()

        self.user_features_df = self.df_users_active.merge(user_agg, left_on='id', right_on='client_id', how='left').fillna(0)

        # Merge 90d rolling features to user level
        rolling_user_90d = self.df_tx_clean.groupby('client_id').agg(
            rolling_tx_cnt_90d=('rolling_tx_cnt_90d', 'last'),
            rolling_error_cnt_90d=('rolling_error_cnt_90d', 'last'),
            rolling_mean_amount_90d=('rolling_mean_amount_90d', 'last'),
            rolling_mcc_c0_cnt_90d=('rolling_mcc_c0_cnt_90d', 'last'),
            rolling_mcc_c1_cnt_90d=('rolling_mcc_c1_cnt_90d', 'last'),
            rolling_mcc_c2_cnt_90d=('rolling_mcc_c2_cnt_90d', 'last')
        ).reset_index()
        self.user_features_df = self.user_features_df.merge(rolling_user_90d, left_on='id', right_on='client_id', how='left').fillna(0)

        # --- BUILD INTENTIONAL TARGET LABELS FOR THE 3 FRAMEWORKS ---
        
        # Framework 1: Transaction Fraud Engine (Real-Time Security & Geofraud Alerting)
        self.tx_features_df = self.df_tx_clean.merge(
            self.df_users_active[['id', 'current_age_2024', 'credit_score', 'yearly_income_num', 'total_debt_num', 'dit']],
            left_on='client_id', right_on='id', how='left'
        )
        self.tx_features_df['target_fw1'] = ((self.tx_features_df['is_ato_error'] == 1) | 
                                            ((self.tx_features_df['credit_utilization'] > 0.85) & (self.tx_features_df['is_mcc_c1'] == 1)) |
                                            (self.tx_features_df['is_insufficient_balance'] == 1)).astype(int)

        cond_user_fw1 = (self.user_features_df['ato_error_count'] >= 1) | (self.user_features_df['mcc_c1_count'] >= 3) | (self.user_features_df['insufficient_balance_count'] >= 3)
        self.user_features_df['target_fw1'] = cond_user_fw1.astype(int)

        # Framework 2: Credit Default Risk Engine (Statement-Level Default Probability)
        cond_default = (self.user_features_df['dit'] > 1.5) | \
                       ((self.user_features_df['credit_score'] < 710) & (self.user_features_df['rolling_mcc_c1_cnt_90d'] >= 5)) | \
                       (self.user_features_df['max_utilization'] > 0.85)
        self.user_features_df['target_fw2'] = cond_default.astype(int)

        # Framework 3: Hybrid EWS Composite Scorecard (Multi-layer Anomaly Scorecard)
        score = 30 * (self.user_features_df['dit'].clip(0, 5) / 5.0) + \
                25 * (self.user_features_df['rolling_error_cnt_90d'].clip(0, 10) / 10.0) + \
                25 * (self.user_features_df['rolling_mcc_c1_cnt_90d'].clip(0, 20) / 20.0) + \
                20 * (self.user_features_df['max_utilization'].clip(0, 1.5) / 1.5)
        self.user_features_df['risk_score'] = score
        thresh_high = np.percentile(score, 80)
        self.user_features_df['target_fw3'] = (score >= thresh_high).astype(int)

        print("Multi-window feature matrices built successfully with personalized features from presentation_analyst_v2.ipynb.")

    def run_experiment(self, framework_id=1, split_strategy='user_time', imbalance_strategy='class_weight'):
        """Thực thi 1 lượt backtest cho 3 mô hình (LightGBM, XGBoost, Isolation Forest)."""
        print(f"\n--- Running Experiment: FW={framework_id}, Split={split_strategy}, Imbalance={imbalance_strategy} ---")

        if split_strategy == 'user_time':
            df_data = self.user_features_df.copy()
            feature_cols = [
                'current_age_2024', 'credit_score', 'actual_cards_count', 'yearly_income_num', 'total_debt_num',
                'dit', 'total_tx_count', 'total_spend', 'avg_tx_amount', 'max_tx_amount',
                'rolling_tx_cnt_90d', 'rolling_error_cnt_90d', 'rolling_mean_amount_90d',
                'rolling_mcc_c0_cnt_90d', 'rolling_mcc_c1_cnt_90d', 'rolling_mcc_c2_cnt_90d',
                'insufficient_balance_count', 'ato_error_count', 'red_mcc_count', 'max_utilization'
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

        else:  # Time-series Out-of-Time split (tx_time)
            df_data = self.tx_features_df.copy()
            feature_cols = [
                'amount_num', 'cumulative_balance', 'credit_utilization', 'is_red_mcc', 'is_mcc_c0', 'is_mcc_c1', 'is_mcc_c2',
                'is_insufficient_balance', 'is_ato_error', 'rolling_tx_cnt_30d', 'rolling_error_cnt_30d', 'rolling_mean_amount_30d',
                'rolling_mcc_c1_cnt_30d', 'current_age_2024', 'credit_score', 'yearly_income_num', 'total_debt_num', 'dit'
            ]
            target_col = 'target_fw1'
            df_data = df_data.sort_values(by='date_dt').reset_index(drop=True)

            train_mask = df_data['date_dt'] < '2024-01-01'
            val_mask = (df_data['date_dt'] >= '2024-01-01') & (df_data['date_dt'] < '2024-07-01')
            test_mask = df_data['date_dt'] >= '2024-07-01'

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

        # 3. Isolation Forest (Unsupervised Anomaly Filter)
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
        df_res = pd.DataFrame(self.results_history)
        if not df_res.empty:
            df_res = df_res.sort_values(by=['PR-AUC', 'F2-Score', 'F1-Score'], ascending=False).reset_index(drop=True)
        return df_res
