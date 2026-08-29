"""
Module BacktestEngine cho eKYC, Anti-Fraud & Credit Risk Machine Learning Benchmarking.
Cấu trúc dự báo tương lai thực chứng (Temporal Out-of-Time Forecasting):
- Tập đặc trưng (X): Tính toán hoàn toàn trên lịch sử (H1/2022 - H1/2024, trước 01/07/2024).
- Nhãn mục tiêu (Y): Xác định dựa trên hành vi thực tế xảy ra ở tương lai (H2/2024, từ 01/07/2024).
- Backtest trên cả 4 cửa sổ trượt (7d, 30d, 60d, 90d) để so sánh hiệu quả.
"""

import os
import sys
import numpy as np
import pandas as pd

from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, precision_recall_curve, auc, fbeta_score
from sklearn.ensemble import IsolationForest
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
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
        self.results_history = []
        self.high_priority_anomaly_list = []


    def load_and_clean_data(self):
        """Nạp dữ liệu và làm sạch tập ACT (Lọc Ghost Users)."""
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

        # Lọc Ghost Users
        active_client_ids = set(self.df_tx['client_id'].unique())
        self.df_users_active = self.df_users[self.df_users['id'].isin(active_client_ids)].copy()

        self.df_tx['date_dt'] = pd.to_datetime(self.df_tx['date'])
        self.df_tx_clean = self.df_tx[self.df_tx['client_id'].isin(active_client_ids)].copy()

        # Parse số tiền
        self.df_tx_clean['amount_num'] = self.df_tx_clean['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        self.df_tx_clean = self.df_tx_clean[self.df_tx_clean['amount_num'] > 0]
        self.df_tx_clean['is_error'] = self.df_tx_clean['errors'].notna().astype(int)

        # Phân lập các MCC rủi ro từ lịch sử (H1/2022 - H1/2024)
        tx_hist = self.df_tx_clean[self.df_tx_clean['date_dt'] < '2024-07-01'].copy()
        tx_h2_age = tx_hist.merge(self.df_users_active[['id', 'dit', 'credit_score', 'current_age_2024']], left_on='client_id', right_on='id', how='inner')
        mcc_stats = tx_h2_age.groupby('mcc').agg(
            tx_count=('id_x', 'count'),
            error_rate=('is_error', 'mean'),
            mean_credit_score=('credit_score', 'mean'),
            mean_dit=('dit', 'mean'),
            mean_age=('current_age_2024', 'mean')
        )
        mcc_stats_valid = mcc_stats[mcc_stats['tx_count'] >= 10]
        self.dynamic_red_mccs = mcc_stats_valid[(mcc_stats_valid['error_rate'] > 0.03) | (mcc_stats_valid['mean_credit_score'] < 710)].index.tolist()

        # Phân cụm Red MCCs từ lịch sử bằng DBSCAN thay thế KMeans
        self.df_mcc_cluster = mcc_stats_valid.loc[self.dynamic_red_mccs].copy()
        X_mcc = StandardScaler().fit_transform(self.df_mcc_cluster[['mean_dit', 'mean_age']])
        dbscan_mcc = DBSCAN(eps=0.5, min_samples=5)
        self.df_mcc_cluster['cluster'] = dbscan_mcc.fit_predict(X_mcc)

        # Gán cụm
        self.df_tx_clean['mcc_cluster'] = self.df_tx_clean['mcc'].map(self.df_mcc_cluster['cluster']).fillna(-1)
        self.df_tx_clean['is_mcc_c0'] = (self.df_tx_clean['mcc_cluster'] == 0).astype(int)
        self.df_tx_clean['is_mcc_c1'] = (self.df_tx_clean['mcc_cluster'] == 1).astype(int)
        self.df_tx_clean['is_mcc_c2'] = (self.df_tx_clean['mcc_cluster'] == 2).astype(int)
        self.df_tx_clean['is_mcc_anomaly_outlier'] = (self.df_tx_clean['mcc_cluster'] == -1).astype(int)
        self.df_tx_clean['is_red_mcc'] = self.df_tx_clean['mcc'].isin(self.dynamic_red_mccs).astype(int)

        # Lưu danh sách Client IDs rủi ro bất thường cao (High-Priority Anomaly List)
        self.high_priority_anomaly_list = self.df_tx_clean[self.df_tx_clean['is_mcc_anomaly_outlier'] > 0]['client_id'].unique().tolist()


        self.df_tx_clean['is_insufficient_balance'] = self.df_tx_clean['errors'].astype(str).str.contains('Insufficient Balance', na=False).astype(int)
        self.df_tx_clean['is_ato_error'] = self.df_tx_clean['errors'].astype(str).apply(lambda x: any(err in x for err in ['Bad PIN', 'Bad CVV', 'Bad Expiration'])).astype(int)

        # Cấu hình Hạn mức thẻ
        self.df_cards['credit_limit_num'] = self.df_cards['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
        card_limits = self.df_cards.set_index('id')['credit_limit_num'].to_dict()
        self.df_tx_clean['card_limit'] = self.df_tx_clean['card_id'].map(card_limits).fillna(5000)

        # Tính toán rolling monthly utilization thực tế (statement balance)
        self.df_tx_clean = self.df_tx_clean.sort_values(by=['client_id', 'date_dt']).reset_index(drop=True)
        tx_idx = self.df_tx_clean.set_index('date_dt')
        g = tx_idx.groupby('client_id')
        self.df_tx_clean['rolling_30d_spend'] = g['amount_num'].rolling('30d').sum().fillna(0).values
        self.df_tx_clean['rolling_utilization'] = self.df_tx_clean['rolling_30d_spend'] / np.maximum(self.df_tx_clean['card_limit'], 1.0)

        print(f"Data Loaded: {len(self.df_users_active)} active users, {len(self.df_tx_clean)} transactions clean.")

    def build_feature_matrices(self):
        """Xây dựng ma trận đặc trưng lịch sử (trước 01/07/2024) và nhãn tương lai (H2/2024)."""
        tx_hist = self.df_tx_clean[self.df_tx_clean['date_dt'] < '2024-07-01'].copy()
        tx_fut = self.df_tx_clean[self.df_tx_clean['date_dt'] >= '2024-07-01'].copy()

        # 1. Tính toán Đặc trưng lịch sử X (tính đến ngày 30/06/2024)
        hist_agg = tx_hist.groupby('client_id').agg(
            total_tx_count_hist=('id', 'count'),
            total_spend_hist=('amount_num', 'sum'),
            avg_tx_amount_hist=('amount_num', 'mean'),
            max_tx_amount_hist=('amount_num', 'max'),
            max_utilization_hist=('rolling_utilization', 'max')
        ).reset_index()

        self.user_features_df = self.df_users_active.merge(hist_agg, left_on='id', right_on='client_id', how='left').fillna(0)

        # Tính toán 4 cửa sổ trượt động lịch sử ngay trước ngày 30/06/2024 (chống leakage hoàn toàn)
        tx_hist_idx = tx_hist.set_index('date_dt')
        g_hist = tx_hist_idx.groupby('client_id')

        for w in [7, 30, 60, 90]:
            w_str = f"{w}d"
            tx_hist[f'rolling_tx_cnt_{w_str}'] = g_hist['id'].rolling(w_str).count().fillna(0).values
            tx_hist[f'rolling_error_cnt_{w_str}'] = g_hist['is_error'].rolling(w_str).sum().fillna(0).values
            tx_hist[f'rolling_mean_amount_{w_str}'] = g_hist['amount_num'].rolling(w_str).mean().fillna(0).values
            tx_hist[f'rolling_mcc_c0_cnt_{w_str}'] = g_hist['is_mcc_c0'].rolling(w_str).sum().fillna(0).values
            tx_hist[f'rolling_mcc_c1_cnt_{w_str}'] = g_hist['is_mcc_c1'].rolling(w_str).sum().fillna(0).values
            tx_hist[f'rolling_mcc_c2_cnt_{w_str}'] = g_hist['is_mcc_c2'].rolling(w_str).sum().fillna(0).values

        # Lấy trạng thái trượt cuối cùng của lịch sử (tại ngày 30/06/2024)
        latest_hist_features = tx_hist.groupby('client_id').last().reset_index()
        rolling_cols = ['client_id']
        for w in [7, 30, 60, 90]:
            w_str = f"{w}d"
            rolling_cols += [
                f'rolling_tx_cnt_{w_str}', f'rolling_error_cnt_{w_str}', f'rolling_mean_amount_{w_str}',
                f'rolling_mcc_c0_cnt_{w_str}', f'rolling_mcc_c1_cnt_{w_str}', f'rolling_mcc_c2_cnt_{w_str}'
            ]

        self.user_features_df = self.user_features_df.merge(latest_hist_features[rolling_cols], on='client_id', how='left').fillna(0)

        # Tích hợp Card Spending Skewness và Credit Camouflage (Hạng mục 1)
        from src.features.card_portfolio_features import build_card_portfolio_features
        portfolio_feats = build_card_portfolio_features(self.df_tx_clean, self.df_cards, pd.to_datetime('2024-06-30'))
        self.user_features_df = self.user_features_df.merge(portfolio_feats, on='client_id', how='left').fillna(0)


        # 2. Xây dựng nhãn mục tiêu tương lai Y dựa trên chuỗi H2/2024
        fut_agg = tx_fut.groupby('client_id').agg(
            insufficient_balance_count=('is_insufficient_balance', 'sum'),
            ato_error_count=('is_ato_error', 'sum'),
            max_utilization_future=('rolling_utilization', 'max'),
            mcc_c1_count_future=('is_mcc_c1', 'sum')
        ).reset_index()

        self.user_features_df = self.user_features_df.merge(fut_agg, on='client_id', how='left').fillna(0)

        # Multi-window velocity features
        self.user_features_df['rolling_velocity_7_30'] = (self.user_features_df['rolling_tx_cnt_7d'] * 4.0) / np.maximum(self.user_features_df['rolling_tx_cnt_30d'], 1.0)
        self.user_features_df['error_velocity_7_30'] = (self.user_features_df['rolling_error_cnt_7d'] * 4.0) / np.maximum(self.user_features_df['rolling_error_cnt_30d'], 1.0)
        self.user_features_df['mcc_c1_velocity_7_90'] = (self.user_features_df['rolling_mcc_c1_cnt_7d'] * 12.0) / np.maximum(self.user_features_df['rolling_mcc_c1_cnt_90d'], 1.0)

        # Framework 1: Transaction Fraud/ATO event occurring in H2/2024
        self.user_features_df['target_fw1'] = ((self.user_features_df['insufficient_balance_count'] >= 1) | \
                                               (self.user_features_df['ato_error_count'] >= 1)).astype(int)

        # Framework 2: Credit Default Risk (High statement utilization in H2/2024)
        self.user_features_df['target_fw2'] = (self.user_features_df['max_utilization_future'] > 0.85).astype(int)

        # Framework 3: Hybrid Early Warning Scorecard target in H2/2024 (ATO or high utilization)
        self.user_features_df['target_fw3'] = ((self.user_features_df['target_fw1'] == 1) | \
                                               (self.user_features_df['target_fw2'] == 1)).astype(int)

        # Framework 4: Continuous Expected Loss Score Index (from backtestml.md Suggestion 2)
        self.user_features_df['target_fw4'] = (
            0.4 * np.clip(self.user_features_df['max_utilization_future'] * 100.0, 0, 100) +
            0.3 * np.clip(self.user_features_df['insufficient_balance_count'] * 25.0, 0, 100) +
            0.3 * np.clip(self.user_features_df['ato_error_count'] * 25.0, 0, 100)
        )

        print("Temporal Out-of-Time Forecasting feature matrix built successfully.")

    def run_experiment(self, framework_id=1, window_size=90, imbalance_strategy='class_weight', leak_free=True):
        """Thực thi backtest trên một cửa sổ cụ thể (7d, 30d, 60d, 90d, 'multi') không rò rỉ."""
        df_data = self.user_features_df.copy()
        
        if window_size == 'multi':
            w_str = 'multi'
            feature_cols = [
                'current_age_2024', 'yearly_income_num', 'total_debt_num', 'actual_cards_count',
                'total_tx_count_hist', 'total_spend_hist', 'avg_tx_amount_hist', 'max_tx_amount_hist', 'max_utilization_hist',
                'rolling_velocity_7_30', 'error_velocity_7_30', 'mcc_c1_velocity_7_90'
            ]
            for w in [7, 30, 60, 90]:
                feature_cols += [
                    f'rolling_tx_cnt_{w}d', f'rolling_error_cnt_{w}d', f'rolling_mean_amount_{w}d',
                    f'rolling_mcc_c0_cnt_{w}d', f'rolling_mcc_c1_cnt_{w}d', f'rolling_mcc_c2_cnt_{w}d'
                ]
        else:
            w_str = f"{window_size}d"
            feature_cols = [
                'current_age_2024', 'yearly_income_num', 'total_debt_num', 'actual_cards_count',
                'total_tx_count_hist', 'total_spend_hist', 'avg_tx_amount_hist', 'max_tx_amount_hist', 'max_utilization_hist',
                f'rolling_tx_cnt_{w_str}', f'rolling_error_cnt_{w_str}', f'rolling_mean_amount_{w_str}',
                f'rolling_mcc_c0_cnt_{w_str}', f'rolling_mcc_c1_cnt_{w_str}', f'rolling_mcc_c2_cnt_{w_str}'
            ]

        # Tích hợp Card Spending Skewness và Credit Camouflage nếu có
        for f in ['card_spending_skewness', 'max_single_card_utilization', 'portfolio_utilization', 'is_credit_camouflage_flag']:
            if f in df_data.columns and f not in feature_cols:
                feature_cols.append(f)

        if leak_free:
            # Xóa các biến rò rỉ hoặc thiếu độ trễ time-lag
            leaky_to_remove = ['max_utilization_hist', 'total_spend_hist', 'avg_tx_amount_hist']
            feature_cols = [f for f in feature_cols if f not in leaky_to_remove]

        target_col = f'target_fw{framework_id}'

        
        X = df_data[feature_cols].fillna(0)
        y = df_data[target_col].values

        is_regression = (framework_id == 4)
        if is_regression:
            y_binary = (y >= 35.0).astype(int)
        else:
            y_binary = y

        # Split Train/Val/Test (80% / 10% / 10%)
        X_train_val, X_test, y_train_val, y_test = train_test_split(X, y_binary, test_size=0.10, random_state=42, stratify=y_binary)
        X_train, X_val, y_train, y_val = train_test_split(X_train_val, y_train_val, test_size=0.11, random_state=42, stratify=y_train_val)

        if is_regression:
            y_train_continuous = df_data.loc[X_train.index, target_col].values
            y_val_continuous = df_data.loc[X_val.index, target_col].values
            y_test_continuous = df_data.loc[X_test.index, target_col].values

        pos_ratio = np.mean(y_train)
        scale_pos_weight = (len(y_train) - np.sum(y_train)) / max(np.sum(y_train), 1)

        # 1. LightGBM
        if is_regression:
            lgb_model = lgb.LGBMRegressor(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, verbose=-1)
            lgb_model.fit(X_train, y_train_continuous)
            lgb_val_preds = lgb_model.predict(X_val)
            best_thresh_lgb = 35.0
            best_f1_lgb = -1
            for th in np.arange(10, 80, 5):
                score = f1_score(y_val, (lgb_val_preds >= th).astype(int), zero_division=0)
                if score > best_f1_lgb:
                    best_f1_lgb = score
                    best_thresh_lgb = th
            lgb_test_raw = lgb_model.predict(X_test)
            lgb_preds = (lgb_test_raw >= best_thresh_lgb).astype(int)
            lgb_test_probs = np.clip(lgb_test_raw / 100.0, 0.0, 1.0)
        else:
            if imbalance_strategy == 'smote' and np.sum(y_train) > 5:
                smote = SMOTE(random_state=42)
                X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
                lgb_model = lgb.LGBMClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, verbose=-1)
                lgb_model.fit(X_train_res, y_train_res)
            else:
                lgb_model = lgb.LGBMClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, scale_pos_weight=scale_pos_weight, random_state=42, verbose=-1)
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

        self._record_metric("LightGBM", framework_id, window_size, imbalance_strategy, y_test, lgb_preds, lgb_test_probs)

        # 2. XGBoost
        if is_regression:
            xgb_model = xgb.XGBRegressor(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, eval_metric='rmse')
            xgb_model.fit(X_train, y_train_continuous)
            xgb_val_preds = xgb_model.predict(X_val)
            best_thresh_xgb = 35.0
            best_f1_xgb = -1
            for th in np.arange(10, 80, 5):
                score = f1_score(y_val, (xgb_val_preds >= th).astype(int), zero_division=0)
                if score > best_f1_xgb:
                    best_f1_xgb = score
                    best_thresh_xgb = th
            xgb_test_raw = xgb_model.predict(X_test)
            xgb_preds = (xgb_test_raw >= best_thresh_xgb).astype(int)
            xgb_test_probs = np.clip(xgb_test_raw / 100.0, 0.0, 1.0)
        else:
            if imbalance_strategy == 'smote' and np.sum(y_train) > 5:
                xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, random_state=42, eval_metric='logloss')
                xgb_model.fit(X_train_res, y_train_res)
            else:
                xgb_model = xgb.XGBClassifier(n_estimators=100, max_depth=4, learning_rate=0.05, scale_pos_weight=scale_pos_weight, random_state=42, eval_metric='logloss')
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

        self._record_metric("XGBoost", framework_id, window_size, imbalance_strategy, y_test, xgb_preds, xgb_test_probs)

        # 3. Isolation Forest (Unsupervised Anomaly Filter)
        contamination = max(min(pos_ratio, 0.20), 0.01)
        iso_model = IsolationForest(n_estimators=100, contamination=contamination, random_state=42)
        iso_model.fit(X_train)

        iso_scores = -iso_model.decision_function(X_test)
        iso_preds = (iso_model.predict(X_test) == -1).astype(int)
        self._record_metric("Isolation Forest", framework_id, window_size, "unsupervised", y_test, iso_preds, iso_scores)

    def _record_metric(self, model_name, framework_id, window_size, imbalance_strategy, y_true, y_pred, y_prob):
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
            'Window': f'{window_size}' if window_size == 'multi' else f'{window_size}d',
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
        print(f"[{model_name}] Win: {window_size} | PR-AUC: {pr_auc_val:.4f} | F1: {f1:.4f} | Prec: {prec:.4f} | Rec: {rec:.4f} | ROC-AUC: {roc_auc_val:.4f}")

    def get_leaderboard(self):
        df_res = pd.DataFrame(self.results_history)
        if not df_res.empty:
            df_res = df_res.sort_values(by=['PR-AUC', 'F2-Score', 'F1-Score'], ascending=False).reset_index(drop=True)
        return df_res


def get_half_year(dt):
    """
    Determines the H1/H2 period of a given date.
    
    Args:
        dt (datetime): Input date.
        
    Returns:
        str: Period label (e.g. 'H1/2023').
    """
    year = dt.year
    h = 'H1' if dt.month <= 6 else 'H2'
    return f"{h}/{year}"


def snapshot_at(df, cutoff, feature_sets):
    """
    Retrieves the last transaction state per user before cutoff, forming the feature matrix.
    
    Args:
        df (pd.DataFrame): Input transactions + user joined DataFrame.
        cutoff (datetime/str): Cutoff date.
        feature_sets (dict): Dict of feature sets containing list of feature columns.
        
    Returns:
        pd.DataFrame: Grouped DataFrame per client.
    """
    hist = df[df['date_dt'] <= cutoff]
    all_feat_cols = list(set(sum(feature_sets.values(), [])))
    all_feat_cols = [c for c in all_feat_cols if c in hist.columns]
    
    # Sort and group to get latest record per user
    snp = hist.sort_values('date_dt').groupby('client_id')[all_feat_cols].last().reset_index()
    return snp


def build_labels(df, y_start, y_end):
    """
    Builds per-user labels based on behavior in the target window [y_start, y_end].
    
    Args:
        df (pd.DataFrame): Transactions DataFrame.
        y_start (datetime): Start of target period.
        y_end (datetime): End of target period.
        
    Returns:
        pd.DataFrame: DataFrame with client_id and targets.
    """
    fut = df[(df['date_dt'] > y_start) & (df['date_dt'] <= y_end)].copy()
    if fut.empty:
        return pd.DataFrame(columns=['client_id', 'target_fw1', 'target_fw2', 'target_fw3'])
        
    fut['is_insufficient'] = fut['errors'].astype(str).str.contains('Insufficient Balance', na=False).astype(int)
    fut['is_ato'] = fut['errors'].astype(str).apply(
        lambda x: int(any(e in x for e in ['Bad PIN', 'Bad CVV', 'Bad Expiration']))
    ).astype(int)
    
    agg = fut.groupby('client_id').agg(
        insuff=('is_insufficient', 'sum'),
        ato=('is_ato', 'sum'),
        max_util=('over_ratio', 'max') if 'over_ratio' in fut.columns else ('amount_num', 'max'),
        mcc_c1_cnt=('is_mcc_c1', 'sum') if 'is_mcc_c1' in fut.columns else ('id', 'count')
    ).reset_index().fillna(0)
    
    agg['target_fw1'] = ((agg['insuff'] >= 1) | (agg['ato'] >= 1)).astype(int)
    agg['target_fw2'] = (agg['max_util'] > 0.85).astype(int) if 'over_ratio' in fut.columns else 0
    agg['target_fw3'] = ((agg['target_fw1'] == 1) | (agg['target_fw2'] == 1)).astype(int)
    
    return agg[['client_id', 'target_fw1', 'target_fw2', 'target_fw3']]


FEATURE_SETS = {
    'rolling_7d': ['rolling_tx_cnt_7d', 'rolling_error_cnt_7d', 'rolling_mean_amount_7d', 'rolling_mcc_c0_cnt_7d', 'rolling_mcc_c1_cnt_7d', 'rolling_mcc_c2_cnt_7d'],
    'rolling_30d': ['rolling_tx_cnt_30d', 'rolling_error_cnt_30d', 'rolling_mean_amount_30d', 'rolling_mcc_c0_cnt_30d', 'rolling_mcc_c1_cnt_30d', 'rolling_mcc_c2_cnt_30d'],
    'rolling_60d': ['rolling_tx_cnt_60d', 'rolling_error_cnt_60d', 'rolling_mean_amount_60d', 'rolling_mcc_c0_cnt_60d', 'rolling_mcc_c1_cnt_60d', 'rolling_mcc_c2_cnt_60d'],
    'rolling_90d': ['rolling_tx_cnt_90d', 'rolling_error_cnt_90d', 'rolling_mean_amount_90d', 'rolling_mcc_c0_cnt_90d', 'rolling_mcc_c1_cnt_90d', 'rolling_mcc_c2_cnt_90d']
}


def get_enriched_snapshot(df_tx_rolling, df_users_active, df_cards, cutoff, feature_sets):
    # 1. Snapshot rolling
    snap = snapshot_at(df_tx_rolling, cutoff, feature_sets)
    # 2. Merge users
    df_enriched = snap.merge(df_users_active, left_on='client_id', right_on='id', how='left').fillna(0)
    if 'client_id' not in df_enriched.columns and 'id' in df_enriched.columns:
        df_enriched['client_id'] = df_enriched['id']
    
    # 3. Aggregations
    tx_hist = df_tx_rolling[df_tx_rolling['date_dt'] <= cutoff].copy()
    
    df_cards_cp = df_cards.copy()
    df_cards_cp['credit_limit_num'] = df_cards_cp['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    card_limits = df_cards_cp.set_index('id')['credit_limit_num'].to_dict()
    tx_hist['card_limit'] = tx_hist['card_id'].map(card_limits).fillna(5000)
    
    tx_hist = tx_hist.sort_values(by=['client_id', 'date_dt']).reset_index(drop=True)
    g = tx_hist.set_index('date_dt').groupby('client_id')
    tx_hist['rolling_30d_spend'] = g['amount_num'].rolling('30d').sum().fillna(0).values
    tx_hist['rolling_utilization'] = tx_hist['rolling_30d_spend'] / np.maximum(tx_hist['card_limit'], 1.0)
    
    hist_agg = tx_hist.groupby('client_id').agg(
        total_tx_count_hist=('id_x', 'count') if 'id_x' in tx_hist.columns else ('id', 'count'),
        total_spend_hist=('amount_num', 'sum'),
        avg_tx_amount_hist=('amount_num', 'mean'),
        max_tx_amount_hist=('amount_num', 'max'),
        max_utilization_hist=('rolling_utilization', 'max')
    ).reset_index()
    
    df_enriched = df_enriched.merge(hist_agg, on='client_id', how='left').fillna(0)
    
    # 4. Velocities
    df_enriched['rolling_velocity_7_30'] = (df_enriched['rolling_tx_cnt_7d'] * 4.0) / np.maximum(df_enriched['rolling_tx_cnt_30d'], 1.0)
    df_enriched['error_velocity_7_30'] = (df_enriched['rolling_error_cnt_7d'] * 4.0) / np.maximum(df_enriched['rolling_error_cnt_30d'], 1.0)
    df_enriched['mcc_c1_velocity_7_90'] = (df_enriched['rolling_mcc_c1_cnt_7d'] * 12.0) / np.maximum(df_enriched['rolling_mcc_c1_cnt_90d'], 1.0)
    
    return df_enriched


