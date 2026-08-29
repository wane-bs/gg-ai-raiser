import os
import sys
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, precision_recall_curve, auc, fbeta_score
import lightgbm as lgb
import xgboost as xgb

from src.models.backtest_engine import BacktestEngine

class DualModelEngine(BacktestEngine):
    def __init__(self, base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
        super().__init__(base_dir)
        self.results_history = []

    def build_feature_matrices(self):
        """Build feature matrices including cold start and portfolio features, and tenure calculations."""
        super().build_feature_matrices()
        
        # 1. Tích hợp Cold Start Features
        from src.features.cold_start_features import build_cold_start_features
        cold_feats = build_cold_start_features(self.df_users_active, self.df_cards, self.df_tx_clean, pd.to_datetime('2024-06-30'))
        
        # Merge on client_id (removing duplicate columns if they exist in user_features_df)
        cols_to_drop = [c for c in cold_feats.columns if c in self.user_features_df.columns and c != 'client_id']
        self.user_features_df = self.user_features_df.drop(columns=cols_to_drop)
        self.user_features_df = self.user_features_df.merge(cold_feats, on='client_id', how='left').fillna(0)
        
        # 2. Tính toán tenure_days (thâm niên) tính đến ngày cutoff 2024-06-30
        tx_hist = self.df_tx_clean[self.df_tx_clean['date_dt'] < '2024-07-01']
        first_tx = tx_hist.groupby('client_id')['date_dt'].min().reset_index()
        first_tx.columns = ['client_id', 'first_tx_date']
        
        if 'first_tx_date' in self.user_features_df.columns:
            self.user_features_df = self.user_features_df.drop(columns=['first_tx_date'])
        self.user_features_df = self.user_features_df.merge(first_tx, on='client_id', how='left')
        
        cutoff_dt = pd.to_datetime('2024-06-30')
        self.user_features_df['tenure_days'] = (cutoff_dt - self.user_features_df['first_tx_date']).dt.days.fillna(0)

    def run_experiment(self, framework_id=1, window_size=90, imbalance_strategy='class_weight', leak_free=True):
        """Thực thi backtest bằng Dual-Model Engine phân tách Cold-Start vs Warm."""
        df_data = self.user_features_df.copy()
        target_col = f'target_fw{framework_id}'
        
        # Cấu hình Feature Sets
        cold_features = [
            'dti', 'num_cards_issued', 'credit_score', 'yearly_income_num', 
            'total_debt_num', 'avs_distance_km', 'is_online_or_missing_geo'
        ]
        
        if window_size == 'multi':
            w_str = 'multi'
            warm_features = [
                'current_age_2024', 'yearly_income_num', 'total_debt_num', 'actual_cards_count',
                'total_tx_count_hist', 'total_spend_hist', 'avg_tx_amount_hist', 'max_tx_amount_hist', 'max_utilization_hist',
                'rolling_velocity_7_30', 'error_velocity_7_30', 'mcc_c1_velocity_7_90'
            ]
            for w in [7, 30, 60, 90]:
                warm_features += [
                    f'rolling_tx_cnt_{w}d', f'rolling_error_cnt_{w}d', f'rolling_mean_amount_{w}d',
                    f'rolling_mcc_c0_cnt_{w}d', f'rolling_mcc_c1_cnt_{w}d', f'rolling_mcc_c2_cnt_{w}d'
                ]
        else:
            w_str = f"{window_size}d"
            warm_features = [
                'current_age_2024', 'yearly_income_num', 'total_debt_num', 'actual_cards_count',
                'total_tx_count_hist', 'total_spend_hist', 'avg_tx_amount_hist', 'max_tx_amount_hist', 'max_utilization_hist',
                f'rolling_tx_cnt_{w_str}', f'rolling_error_cnt_{w_str}', f'rolling_mean_amount_{w_str}',
                f'rolling_mcc_c0_cnt_{w_str}', f'rolling_mcc_c1_cnt_{w_str}', f'rolling_mcc_c2_cnt_{w_str}'
            ]

        # Bổ sung các đặc trưng hành vi và đa thẻ mới
        for f in ['card_spending_skewness', 'max_single_card_utilization', 'portfolio_utilization', 'is_credit_camouflage_flag']:
            if f in df_data.columns and f not in warm_features:
                warm_features.append(f)

        if leak_free:
            leaky_to_remove = ['max_utilization_hist', 'total_spend_hist', 'avg_tx_amount_hist']
            warm_features = [f for f in warm_features if f not in leaky_to_remove]

        y_binary = df_data[target_col].values
        
        # Split Train/Val/Test
        train_indices, test_indices = train_test_split(
            df_data.index, test_size=0.10, random_state=42, stratify=y_binary
        )
        train_indices, val_indices = train_test_split(
            train_indices, test_size=0.11, random_state=42, stratify=y_binary[train_indices]
        )
        
        df_train = df_data.loc[train_indices]
        df_val = df_data.loc[val_indices]
        df_test = df_data.loc[test_indices]
        
        # 1. HUẤN LUYỆN COLD-START MODEL
        X_train_cold = df_train[cold_features].fillna(0)
        y_train_cold = df_train[target_col].values
        scale_cold = (len(y_train_cold) - sum(y_train_cold)) / max(sum(y_train_cold), 1)
        
        cold_model = lgb.LGBMClassifier(
            n_estimators=50, learning_rate=0.05, max_depth=3, 
            scale_pos_weight=scale_cold, random_state=42, verbose=-1
        )
        cold_model.fit(X_train_cold, y_train_cold)
        
        # 2. HUẤN LUYỆN WARM MODEL
        X_train_warm = df_train[warm_features].fillna(0)
        y_train_warm = df_train[target_col].values
        scale_warm = (len(y_train_warm) - sum(y_train_warm)) / max(sum(y_train_warm), 1)
        
        warm_model = lgb.LGBMClassifier(
            n_estimators=100, learning_rate=0.05, max_depth=4,
            scale_pos_weight=scale_warm, random_state=42, verbose=-1
        )
        warm_model.fit(X_train_warm, y_train_warm)
        
        # 3. DỰ BÁO TRÊN TẬP VAL ĐỂ TÌM THRESHOLD
        val_probs = []
        for idx, row in df_val.iterrows():
            tenure = row['tenure_days']
            if tenure <= 30:
                X_v = pd.DataFrame([row[cold_features]])
                prob = cold_model.predict_proba(X_v.fillna(0))[:, 1][0]
            else:
                X_v = pd.DataFrame([row[warm_features]])
                prob = warm_model.predict_proba(X_v.fillna(0))[:, 1][0]
            val_probs.append(prob)
            
        val_probs = np.array(val_probs)
        y_val = df_val[target_col].values
        
        best_thresh = 0.5
        best_f2 = -1
        for th in np.arange(0.1, 0.9, 0.05):
            score = fbeta_score(y_val, (val_probs >= th).astype(int), beta=2, zero_division=0)
            if score > best_f2:
                best_f2 = score
                best_thresh = th
                
        # 4. ĐÁNH GIÁ TRÊN TẬP TEST (COHORT-WISE PREDICTION)
        test_probs = []
        for idx, row in df_test.iterrows():
            tenure = row['tenure_days']
            if tenure <= 30:
                X_t = pd.DataFrame([row[cold_features]])
                prob = cold_model.predict_proba(X_t.fillna(0))[:, 1][0]
            else:
                X_t = pd.DataFrame([row[warm_features]])
                prob = warm_model.predict_proba(X_t.fillna(0))[:, 1][0]
            test_probs.append(prob)
            
        test_probs = np.array(test_probs)
        y_test = df_test[target_col].values
        test_preds = (test_probs >= best_thresh).astype(int)
        
        # Phân rã cohort của tập test
        df_test_eval = df_test.copy()
        df_test_eval['y_true'] = y_test
        df_test_eval['y_pred'] = test_preds
        df_test_eval['y_prob'] = test_probs
        
        # Báo cáo hiệu năng tổng thể và lưu
        self._record_metric("DualModel-LGBM", framework_id, window_size, imbalance_strategy, y_test, test_preds, test_probs)
        
        # Print cohort performance
        print("=== Cohort-wise Test Performance ===")
        for segment, group in df_test_eval.groupby(df_test_eval['tenure_days'].apply(lambda d: "Cold (<=30d)" if d <= 30 else "Warm (>30d)")):
            seg_y = group['y_true'].values
            seg_pred = group['y_pred'].values
            f2 = fbeta_score(seg_y, seg_pred, beta=2, zero_division=0)
            rec = recall_score(seg_y, seg_pred, zero_division=0)
            prec = precision_score(seg_y, seg_pred, zero_division=0)
            print(f"Cohort: {segment} | Size: {len(group)} | F2: {f2:.4f} | Recall: {rec:.4f} | Precision: {prec:.4f}")
