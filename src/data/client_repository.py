import os
import pandas as pd
import numpy as np
from datetime import datetime, timezone
from typing import Dict, Any, List

from src.data.loader import load_raw_data, parse_numeric_columns
from src.data.demographic_checker import DemographicChecker
from src.data.avs_validator import AVSValidator
from src.features.ato_velocity import ATOVelocityDetector
from src.features.bustout_detector import BustOutDetector
from src.models.cutoff_optimizer import CutoffOptimizer
from src.tracking.xai_report_generator import XAIReportGenerator
from src.tracking.smart_action_trigger import SmartActionTrigger

class ClientRepository:
    _instance = None

    def __init__(self, base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
        self.base_dir = base_dir
        self.df_users, self.df_cards, self.df_txns = load_raw_data(base_dir)
        self.df_users, self.df_txns = parse_numeric_columns(self.df_users, self.df_txns)
        self.report_generator = XAIReportGenerator()
        
        # Pre-index active clients
        self.active_client_ids = set(self.df_txns['client_id'].unique())
        self._train_hybrid_model()

    def _train_hybrid_model(self):
        from src.models.backtest_engine import BacktestEngine
        from src.models.hybrid_model import HybridRiskModel
        
        engine = BacktestEngine(base_dir=self.base_dir)
        engine.load_and_clean_data()
        engine.build_feature_matrices()
        
        # Extract cluster information (DBSCAN clusters)
        if engine.df_mcc_cluster is not None:
            self.cluster_1_mccs = engine.df_mcc_cluster[engine.df_mcc_cluster['cluster'] == 1].index.tolist()
            self.mcc_outliers = engine.df_mcc_cluster[engine.df_mcc_cluster['cluster'] == -1].index.tolist()
        else:
            self.cluster_1_mccs = [4829, 3359, 3640]
            self.mcc_outliers = []
            
        df_data = engine.user_features_df.copy()
        
        feature_cols = [
            'current_age_2024', 'yearly_income_num', 'total_debt_num', 'actual_cards_count',
            'rolling_velocity_7_30', 'error_velocity_7_30', 'mcc_c1_velocity_7_90',
            'card_spending_skewness', 'max_single_card_utilization', 'portfolio_utilization', 'is_credit_camouflage_flag'
        ]
        for w in [7, 30, 60, 90]:
            w_str = f"{w}d"
            feature_cols += [
                f'rolling_tx_cnt_{w_str}', f'rolling_error_cnt_{w_str}', f'rolling_mean_amount_{w_str}',
                f'rolling_mcc_c0_cnt_{w_str}', f'rolling_mcc_c1_cnt_{w_str}', f'rolling_mcc_c2_cnt_{w_str}'
            ]
            
        self.feature_cols = feature_cols
        X = df_data[feature_cols].fillna(0)
        y = (df_data['target_fw4'] >= 35.0).astype(int)
        
        self.hybrid_model = HybridRiskModel(supervised_weight=0.75, anomaly_weight=0.25)
        self.hybrid_model.fit(X, y)
        self.df_user_features = df_data.set_index('client_id')

    @classmethod
    def get_instance(cls, base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
        if cls._instance is None:
            cls._instance = cls(base_dir)
        return cls._instance

    def search_clients(self, query: str = "", limit: int = 15) -> List[Dict[str, Any]]:
        """
        Searches clients by client_id, card_id, or card_number.
        """
        query_str = str(query).strip().lower().replace("hc-", "").replace("client-", "").replace("user-", "").replace("card-", "")
        
        results = []
        
        if not query_str:
            # Return top active clients
            sample_ids = list(self.active_client_ids)[:limit]
            sub_users = self.df_users[self.df_users['id'].isin(sample_ids)]
        else:
            # Filter users matching ID or cards matching card ID/number
            matched_user_ids = set()
            try:
                numeric_q = int(query_str)
                matched_user_ids.add(numeric_q)
            except ValueError:
                pass

            # Search in cards
            card_matches = self.df_cards[
                self.df_cards['id'].astype(str).str.contains(query_str) |
                self.df_cards['card_number'].astype(str).str.contains(query_str)
            ]
            matched_user_ids.update(card_matches['client_id'].tolist())

            # Search in users
            user_matches = self.df_users[
                self.df_users['id'].astype(str).str.contains(query_str)
            ]
            matched_user_ids.update(user_matches['id'].tolist())

            sub_users = self.df_users[self.df_users['id'].isin(matched_user_ids)].head(limit)

        for _, row in sub_users.iterrows():
            cid = int(row['id'])
            user_cards = self.df_cards[self.df_cards['client_id'] == cid]
            card_ids = user_cards['id'].tolist() if not user_cards.empty else []
            card_num_str = str(user_cards['card_number'].iloc[0]) if not user_cards.empty else "N/A"
            
            # Use 3-Tier Risk Engine assessment for 100% consistency across Tab 1 & Tab 3
            full_eval = self.get_full_client_assessment(cid)
            risk_level = full_eval["risk_level"]

            results.append({
                "client_id": f"HC-{cid:05d}",
                "raw_id": cid,
                "age": full_eval["demographic_summary"]["age"],
                "income": float(str(full_eval["demographic_summary"]["yearly_income"]).replace('$', '').replace(',', '')),
                "credit_score": full_eval["demographic_summary"]["credit_score"],
                "num_cards": len(user_cards),
                "primary_card_id": card_ids[0] if card_ids else None,
                "card_number_masked": f"**** **** **** {card_num_str[-4:]}" if len(card_num_str) >= 4 else "N/A",
                "tx_count": full_eval["recent_txns_count"],
                "risk_level": risk_level
            })

        return results

    def get_full_client_assessment(self, raw_client_id: int, lang: str = "vi") -> Dict[str, Any]:
        """
        Extracts real client profile, evaluates 3-tier risk engine, and returns complete assessment.
        """
        user_rows = self.df_users[self.df_users['id'] == raw_client_id]
        if user_rows.empty:
            # Fallback mock for non-existent client
            return self._build_default_assessment(raw_client_id)

        user_row = user_rows.iloc[0]
        user_cards = self.df_cards[self.df_cards['client_id'] == raw_client_id]
        user_txns = self.df_txns[self.df_txns['client_id'] == raw_client_id].sort_values('date_dt')

        # 1. Tier 1: Static Onboarding Verification
        try:
            current_age = int(user_row['current_age'])
        except (ValueError, TypeError):
            current_age = 35

        try:
            birth_year = int(user_row['birth_year'])
        except (ValueError, TypeError):
            birth_year = 1989

        try:
            retirement_age = int(user_row['retirement_age'])
        except (ValueError, TypeError):
            retirement_age = 65

        try:
            yearly_income = float(user_row.get('yearly_income_num', 50000.0))
        except (ValueError, TypeError):
            yearly_income = 50000.0

        user_zipcode = str(user_row.get('address', '')).split()[-1] if user_row.get('address') else "70000"

        try:
            user_lat = float(user_row.get('latitude', 10.7769))
        except (ValueError, TypeError):
            user_lat = 10.7769

        try:
            user_lon = float(user_row.get('longitude', 106.7009))
        except (ValueError, TypeError):
            user_lon = 106.7009

        demographics = DemographicChecker.validate_demographics(
            current_age=current_age,
            birth_year=birth_year,
            retirement_age=retirement_age,
            yearly_income=yearly_income
        )

        avs = AVSValidator.validate_avs(
            user_zipcode=user_zipcode,
            user_lat=user_lat,
            user_lon=user_lon,
            errors=[]
        )

        is_synthetic = demographics["is_synthetic_id"] or avs["is_suspicious"]
        tier1_flags = demographics["flags"] + avs["avs_flags"]

        # 2. Tier 2: Continuous Behavioral Engine
        # Geofraud was removed per user request (no longer active)
        geofraud_res = {
            "is_kinematic_fraud": False,
            "velocity_kmh": 0.0
        }
        is_geofraud = False
        max_speed = 0.0

        # ATO Velocity
        err_txns = user_txns[user_txns['errors'].notna()]
        err_count = len(err_txns)
        is_ato = err_count >= 3
        ato_res = {
            "is_ato_alert": is_ato,
            "error_count_in_window": err_count,
            "ato_flags": [f"ATO_SECURITY_ERRORS_{err_count}_EVENTS"] if is_ato else []
        }

        # Bust-Out Index
        total_limit = 0.0
        for _, c in user_cards.iterrows():
            lim_str = str(c.get('credit_limit', '$5000')).replace('$', '').replace(',', '')
            try:
                total_limit += float(lim_str)
            except ValueError:
                total_limit += 5000.0

        if total_limit == 0:
            total_limit = 10000.0

        # Get actual feature vector from df_user_features & run Hybrid Model
        if raw_client_id in self.df_user_features.index:
            client_feats = self.df_user_features.loc[[raw_client_id]]
            X_inst = client_feats[self.feature_cols]
            
            # Predict risk using HybridRiskModel
            hybrid_score, sup_prob, anom_score = self.hybrid_model.predict_risk(X_inst)
            calc_prob = float(hybrid_score[0])
            
            # Extract actual SHAP explainers
            from src.models.shap_explainer import RiskSHAPExplainer
            explainer = RiskSHAPExplainer(self.hybrid_model.lgb_model)
            top_shap = explainer.explain_instance(X_inst, top_k=5)
            
            # Pull actual credit_utilization from features
            credit_util = float(X_inst['portfolio_utilization'].iloc[0])
        else:
            calc_prob = 0.12
            credit_util = 0.20
            top_shap = []

        is_bustout = credit_util > 0.85 or (calc_prob > 0.35 and any(m in self.mcc_outliers for m in user_txns['mcc'].tail(5).tolist()))
        bustout_res = {
            "is_bustout_alert": is_bustout,
            "credit_utilization": credit_util,
            "matched_high_risk_mccs": [int(m) for m in user_txns['mcc'].tail(10).unique() if m in self.mcc_outliers],
            "bustout_flags": ["BUSTOUT_HIGH_UTILIZATION_ALERT"] if is_bustout else []
        }

        # 3. Tier 3: Hybrid Predictive ML & Risk Score Calibration
        tier_cal = CutoffOptimizer.calibrate_business_tiers(
            probability=calc_prob,
            high_risk_threshold=0.70,
            medium_risk_threshold=0.35
        )
        risk_tier = tier_cal["risk_tier"]

        combined_flags = tier1_flags + ato_res["ato_flags"] + bustout_res["bustout_flags"]
        # Geofraud flag removed

        # Smart Operational Actions
        actions = SmartActionTrigger.determine_actions(
            risk_tier=risk_tier,
            behavioral_flags=combined_flags
        )

        # 4. Google Gemini 2.5 Flash XAI Report (#BuildwithGoogleAI)
        formatted_client_id = f"HC-{raw_client_id:05d}"
        xai_report = self.report_generator.generate_report(
            client_id=formatted_client_id,
            risk_tier=risk_tier,
            risk_probability=calc_prob,
            top_shap_features=top_shap,
            behavioral_flags=combined_flags,
            recommended_actions=actions,
            lang=lang
        )

        cards_list = []
        for _, c in user_cards.iterrows():
            cards_list.append({
                "card_id": int(c['id']),
                "card_brand": str(c.get('card_brand', 'Visa')),
                "card_type": str(c.get('card_type', 'Credit')),
                "card_number_masked": f"**** **** **** {str(c.get('card_number', ''))[-4:]}",
                "credit_limit": str(c.get('credit_limit', '$5000')),
                "expires": str(c.get('expires', '12/2028'))
            })

        return {
            "client_id": formatted_client_id,
            "raw_id": raw_client_id,
            "risk_level": risk_tier,
            "risk_probability": calc_prob,
            "is_approved": (risk_tier == "LOW"),
            "demographic_summary": {
                "age": current_age,
                "birth_year": birth_year,
                "yearly_income": f"${yearly_income:,.0f}",
                "credit_score": int(user_row.get('credit_score', 650)),
                "address": str(user_row.get('address', 'N/A')),
                "gender": str(user_row.get('gender', 'N/A'))
            },
            "cards": cards_list,
            "recent_txns_count": len(user_txns),
            "tier1_result": {
                "demographics": demographics,
                "avs": avs
            },
            "tier2_result": {
                "geofraud": geofraud_res,
                "ato": ato_res,
                "bustout": bustout_res
            },
            "top_shap_features": top_shap,
            "recommended_actions": actions,
            "xai_diagnostic_report": xai_report,
            "flags": combined_flags
        }

    def _build_default_assessment(self, raw_id: int) -> Dict[str, Any]:
        client_id = f"HC-{raw_id:05d}"
        actions = ["PASS_STAGE_1_IFRS9"]
        xai_report = self.report_generator.generate_report(
            client_id=client_id,
            risk_tier="LOW",
            risk_probability=0.12,
            top_shap_features=[],
            behavioral_flags=[],
            recommended_actions=actions
        )
        return {
            "client_id": client_id,
            "raw_id": raw_id,
            "risk_level": "LOW",
            "risk_probability": 0.12,
            "is_approved": True,
            "demographic_summary": {
                "age": 35,
                "birth_year": 1989,
                "yearly_income": "$65,000",
                "credit_score": 720,
                "address": "123 Main St",
                "gender": "Female"
            },
            "cards": [],
            "recent_txns_count": 0,
            "flags": [],
            "top_shap_features": [],
            "recommended_actions": actions,
            "xai_diagnostic_report": xai_report
        }
