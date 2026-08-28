import os
import sys
import json
import numpy as np
import pandas as pd
import scipy.stats as stats

def run_hypothesis_testing(base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
    data_dir = os.path.join(base_dir, "dataset", "Bài 7_ Banking & Finance")
    
    # 1. Load data
    print("Loading datasets...")
    users = pd.read_csv(os.path.join(data_dir, "users_data.csv"))
    cards = pd.read_csv(os.path.join(data_dir, "cards_data.csv"))
    txs = pd.read_csv(os.path.join(data_dir, "transactions_data.csv"))
    
    # Preprocess
    users['yearly_income_num'] = users['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    users['total_debt_num'] = users['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    users['credit_score'] = pd.to_numeric(users['credit_score'], errors='coerce').fillna(650)
    
    cards_per_user = cards.groupby('client_id')['id'].count().rename('actual_cards_count')
    users = users.merge(cards_per_user, left_on='id', right_on='client_id', how='left')
    users['actual_cards_count'] = users['actual_cards_count'].fillna(0).astype(int)
    
    txs['date_dt'] = pd.to_datetime(txs['date'])
    txs['amount_num'] = txs['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    
    # Geofraud velocity calculation (similar to cell 24)
    print("Calculating Geofraud velocities...")
    txs_geo = txs[txs['merchant_city'] != 'ONLINE'].copy()
    txs_geo = txs_geo.sort_values(by=['client_id', 'date_dt'])
    
    users['latitude_num'] = pd.to_numeric(users['latitude'], errors='coerce')
    users_valid_coords = users.dropna(subset=['latitude_num', 'longitude']).copy()
    users_valid_coords.loc[:, 'zip_extracted'] = users_valid_coords['address'].str.extract(r'\b(\d{5})\b')[0].astype(float)
    
    zip_coords_map = users_valid_coords.dropna(subset=['zip_extracted']).groupby('zip_extracted')[['latitude_num', 'longitude']].mean().reset_index()
    zip_coords_map = zip_coords_map.rename(columns={'zip_extracted': 'zip', 'latitude_num': 'tx_lat', 'longitude': 'tx_lon'})
    
    txs_geo = txs_geo.merge(zip_coords_map, on='zip', how='left')
    client_coords = users[['id', 'latitude_num', 'longitude']].rename(columns={'id': 'client_id', 'latitude_num': 'client_lat', 'longitude': 'client_lon'})
    txs_geo = txs_geo.merge(client_coords, on='client_id', how='left')
    
    txs_geo['tx_lat'] = txs_geo['tx_lat'].fillna(txs_geo['client_lat'])
    txs_geo['tx_lon'] = txs_geo['tx_lon'].fillna(txs_geo['client_lon'])
    
    global_lat = users_valid_coords['latitude_num'].mean()
    global_lon = users_valid_coords['longitude'].mean()
    txs_geo['tx_lat'] = txs_geo['tx_lat'].fillna(global_lat)
    txs_geo['tx_lon'] = txs_geo['tx_lon'].fillna(global_lon)
    
    txs_geo['prev_lat'] = txs_geo.groupby('client_id')['tx_lat'].shift(1)
    txs_geo['prev_lon'] = txs_geo.groupby('client_id')['tx_lon'].shift(1)
    txs_geo['prev_time'] = txs_geo.groupby('client_id')['date_dt'].shift(1)
    
    def haversine_np(lon1, lat1, lon2, lat2):
        lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])
        dlon = lon2 - lon1
        dlat = lat2 - lat1
        a = np.sin(dlat/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2.0)**2
        c = 2 * np.arcsin(np.sqrt(a))
        km = 6367 * c
        return km

    txs_geo['distance_km'] = haversine_np(txs_geo['prev_lon'], txs_geo['prev_lat'], txs_geo['tx_lon'], txs_geo['tx_lat'])
    txs_geo['time_diff_hours'] = (txs_geo['date_dt'] - txs_geo['prev_time']).dt.total_seconds() / 3600.0
    txs_geo['speed_kmh'] = np.where(txs_geo['time_diff_hours'] > 0, txs_geo['distance_km'] / txs_geo['time_diff_hours'], 0)
    txs_geo['is_geofraud'] = txs_geo['speed_kmh'] > 800
    
    geofraud_user_ids = set(txs_geo[txs_geo['is_geofraud'] == True]['client_id'])
    
    # ATO calculation (similar to cell 26)
    print("Calculating ATO alerts...")
    txs = txs.sort_values(by=['card_id', 'date_dt'])
    target_errors = ['Bad PIN', 'Bad CVV', 'Bad Expiration']
    txs['is_target_error'] = txs['errors'].apply(lambda x: any(err in str(x) for err in target_errors) if pd.notna(x) else False)
    
    df_errors = txs[txs['is_target_error'] == True].copy()
    df_errors = df_errors.set_index('date_dt')
    df_errors['rolling_error_count_1h'] = df_errors.groupby('card_id')['is_target_error'].rolling('1h').sum().reset_index(level=0, drop=True)
    df_errors = df_errors.reset_index()
    
    txs = txs.merge(df_errors[['id', 'rolling_error_count_1h']], on='id', how='left')
    txs['rolling_error_count_1h'] = txs['rolling_error_count_1h'].fillna(0)
    
    cards_pin = cards[['id', 'year_pin_last_changed']].rename(columns={'id': 'card_id'})
    txs = txs.merge(cards_pin, on='card_id', how='left')
    txs['year_pin_last_changed'] = pd.to_numeric(txs['year_pin_last_changed'], errors='coerce')
    is_pin_recently_changed = txs['year_pin_last_changed'] >= txs['date_dt'].dt.year
    txs['is_ato_alert'] = (txs['rolling_error_count_1h'] >= 3) | (is_pin_recently_changed & (txs['rolling_error_count_1h'] >= 1))
    
    ato_user_ids = set(txs[txs['is_ato_alert'] == True]['client_id'])
    
    # Transaction counts and error counts per user
    tx_counts = txs.groupby('client_id')['id'].count().rename('tx_count')
    error_counts = txs[txs['errors'].notna()].groupby('client_id')['id'].count().rename('error_count')
    
    users = users.merge(tx_counts, left_on='id', right_on='client_id', how='left').fillna({'tx_count': 0})
    users = users.merge(error_counts, left_on='id', right_on='client_id', how='left').fillna({'error_count': 0})
    users['has_geofraud'] = users['id'].isin(geofraud_user_ids).astype(int)
    users['has_ato'] = users['id'].isin(ato_user_ids).astype(int)
    users['has_any_fraud'] = ((users['has_geofraud'] == 1) | (users['has_ato'] == 1)).astype(int)
    users['error_rate'] = np.where(users['tx_count'] > 0, users['error_count'] / users['tx_count'], 0)
    
    results = {}
    
    # ----------------------------------------------------
    # TEST 1: Age Distribution & Fraud/Error/Churn Risk
    # ----------------------------------------------------
    print("\n--- Running Hypothesis Test 1: Age Brackets vs Risk/Activity ---")
    def get_age_bracket(age):
        if age < 25: return '18-24'
        elif age <= 60: return '25-60'
        elif age <= 84: return '61-84'
        else: return '85+'
        
    users['age_bracket'] = users['current_age'].apply(get_age_bracket)
    
    # Test 1A: Kruskal-Wallis on transaction counts between age groups
    age_groups = [group['tx_count'].values for name, group in users.groupby('age_bracket')]
    kw_stat, kw_p = stats.kruskal(*age_groups)
    
    results['h1a_kruskal'] = {
        'stat': float(kw_stat),
        'p_value': float(kw_p),
        'interpretation': "Co su khac biet ro ret ve so luong giao dich giua cac nhom tuoi." if kw_p < 0.05 else "Khong co su khac biet ro ret ve so luong giao dich."
    }
    print(f"Kruskal-Wallis transaction count p-value: {kw_p:.4e}")
    
    # Calculate group averages
    age_bracket_summary = users.groupby('age_bracket').agg(
        user_count=('id', 'count'),
        avg_tx_count=('tx_count', 'mean'),
        zero_tx_users=('tx_count', lambda x: int((x == 0).sum())),
        fraud_user_count=('has_any_fraud', lambda x: int(x.sum())),
        avg_error_rate=('error_rate', 'mean')
    ).reset_index()
    
    results['h1_summary'] = age_bracket_summary.to_dict(orient='records')
    print("Age group activity summary:")
    print(age_bracket_summary)
    
    # Test 1B: Chi-Square Test of Independence for Age Group vs Fraud Status (Has Any Fraud)
    contingency_table = pd.crosstab(users['age_bracket'], users['has_any_fraud'])
    chi2, p_chi2, dof, ex = stats.chi2_contingency(contingency_table)
    results['h1b_chi2_fraud'] = {
        'chi2_stat': float(chi2),
        'p_value': float(p_chi2),
        'interpretation': "Ty le gian lan giua cac nhom tuoi co su khac biet y nghia." if p_chi2 < 0.05 else "Khong co su khac biet y nghia ve ty le gian lan giua cac nhom tuoi."
    }
    print(f"Chi-square Age Group vs Fraud p-value: {p_chi2:.4e}")
    
    # ----------------------------------------------------
    # TEST 2: Declared vs Actual Cards & Correlation Tests
    # ----------------------------------------------------
    print("\n--- Running Hypothesis Test 2: Cards & Correlations ---")
    # Paired Wilcoxon Signed-Rank Test on declared cards vs actual cards
    try:
        wilc_stat, wilc_p = stats.wilcoxon(users['num_credit_cards'], users['actual_cards_count'])
        results['h2a_wilcoxon_cards'] = {
            'stat': float(wilc_stat),
            'p_value': float(wilc_p),
            'interpretation': "Co su sai lech ro ret giua so the tu khai bao va thuc te." if wilc_p < 0.05 else "Khong co su sai lech ro ret giua so the tu khai bao va thuc te."
        }
        print(f"Wilcoxon Cards Paired Test p-value: {wilc_p:.4e}")
    except ValueError as e:
        if "zero_method" in str(e) and (users['num_credit_cards'] == users['actual_cards_count']).all():
            results['h2a_wilcoxon_cards'] = {
                'stat': 0.0,
                'p_value': 1.0,
                'interpretation': "So the tu khai bao va thuc te giong nhau hoan toan tren toan bo users."
            }
            print("Wilcoxon Cards Paired Test: So the tu khai bao va thuc te giong nhau hoan toan tren toan bo users (100% match).")
        else:
            raise e
            
    # Pearson and Spearman correlations
    pearson_r, pearson_p = stats.pearsonr(users['current_age'], users['yearly_income_num'])
    spearman_rho, spearman_p = stats.spearmanr(users['current_age'], users['yearly_income_num'])
    
    results['h2b_age_income_correlation'] = {
        'pearson_r': float(pearson_r),
        'pearson_p': float(pearson_p),
        'spearman_rho': float(spearman_rho),
        'spearman_p': float(spearman_p),
        'interpretation': "Tuong quan Tuoi vs Thu nhap co y nghia thong ke." if spearman_p < 0.05 else "Tuong quan Tuoi vs Thu nhap KHONG co y nghia thong ke."
    }
    print(f"Spearman correlation (Age vs Income) rho: {spearman_rho:.4f}, p: {spearman_p:.4e}")
    
    # Correlation for Age vs Actual Cards
    pearson_r_cards, pearson_p_cards = stats.pearsonr(users['current_age'], users['actual_cards_count'])
    results['h2c_age_cards_correlation'] = {
        'pearson_r': float(pearson_r_cards),
        'pearson_p': float(pearson_p_cards),
        'interpretation': "Tuong quan Tuoi vs So luong the thuc te co y nghia thong ke." if pearson_p_cards < 0.05 else "Tuong quan Tuoi vs So luong the thuc te KHONG co y nghia thong ke."
    }
    print(f"Pearson correlation (Age vs Cards) r: {pearson_r_cards:.4f}, p: {pearson_p_cards:.4e}")

    # ----------------------------------------------------
    # TEST 3: Junk Users vs Churn Khách quan (Objective Churn)
    # ----------------------------------------------------
    print("\n--- Running Hypothesis Test 3: Junk Users vs Objective Churn ---")
    # Original Junk conditions
    cond_over_80 = users['current_age'] > 80
    cond_cards_ge_7 = users['actual_cards_count'] >= 7
    cond_young_high_income = (users['current_age'] < 40) & (users['yearly_income_num'] > 120000)
    cond_middle_high_income = (users['current_age'] >= 40) & (users['current_age'] <= 80) & (users['yearly_income_num'] > 150000)
    union_junk_cond = cond_over_80 | cond_cards_ge_7 | cond_young_high_income | cond_middle_high_income
    users['is_junk_old'] = union_junk_cond.astype(int)
    
    # Define Churn based on transaction inactivity (e.g. no transactions in the last 180 days of the dataset)
    max_date = txs['date_dt'].max()
    user_last_tx = txs.groupby('client_id')['date_dt'].max()
    users = users.merge(user_last_tx.rename('last_tx_date'), left_on='id', right_on='client_id', how='left')
    
    # Inactivity in days before the max date of dataset
    users['inactive_days'] = (max_date - users['last_tx_date']).dt.days
    # If a user has 0 transactions, they are inactive by default (set to max_date - min_date)
    min_date = txs['date_dt'].min()
    users['inactive_days'] = users['inactive_days'].fillna((max_date - min_date).days)
    
    # 180 days of inactivity = Objective Churn
    users['objective_churn'] = (users['inactive_days'] >= 180).astype(int)
    
    # Let's test if Junk Users (old definition) have higher fraud rates than Non-Junk Users
    contingency_junk_fraud = pd.crosstab(users['is_junk_old'], users['has_any_fraud'])
    chi2_jf, p_jf, dof_jf, ex_jf = stats.chi2_contingency(contingency_junk_fraud)
    
    results['h3a_junk_vs_fraud'] = {
        'chi2_stat': float(chi2_jf),
        'p_value': float(p_jf),
        'interpretation': "Junk Users cu co ty le gian lan khac biet co y nghia thong ke." if p_jf < 0.05 else "Junk Users cu KHONG co ty le gian lan khac biet ro ret (p > 0.05). Loc Junk cu bi sai lech."
    }
    print(f"Chi-square Junk vs Fraud p-value: {p_jf:.4e}")
    
    # Let's see the overlap between Junk Users and Objective Churn
    junk_churn_cross = pd.crosstab(users['is_junk_old'], users['objective_churn'])
    print("Cross tab of Junk vs Objective Churn:")
    print(junk_churn_cross)
    
    junk_churn_rate = users[users['is_junk_old'] == 1]['objective_churn'].mean()
    non_junk_churn_rate = users[users['is_junk_old'] == 0]['objective_churn'].mean()
    
    results['h3b_junk_vs_churn'] = {
        'junk_churn_rate': float(junk_churn_rate),
        'non_junk_churn_rate': float(non_junk_churn_rate),
        'total_junk_count': int(users['is_junk_old'].sum()),
        'junk_churn_count': int((users['is_junk_old'] & users['objective_churn']).sum())
    }
    print(f"Churn rate in Junk: {junk_churn_rate:.2%}, Churn rate in Non-Junk: {non_junk_churn_rate:.2%}")
    
    # Save results to a json file
    output_path = os.path.join(base_dir, "docs", "03_analytics_experiments", "hypothesis_testing_results.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4)
    print(f"Saved results to {output_path}")


def perform_mcc_analysis(df_tx_h2, df_users_active):
    """
    Performs quantitative MCC and risk analysis on H2 2024 transactions.
    
    Args:
        df_tx_h2 (pd.DataFrame): Transactions DataFrame filtered for H2 2024.
        df_users_active (pd.DataFrame): Active users DataFrame.
        
    Returns:
        tuple: (mcc_stats_valid, dynamic_red_mccs, tx_h2_age)
    """
    import scipy.stats as stats
    
    # Join features
    tx_h2_age = df_tx_h2.merge(df_users_active[['id', 'age_bracket', 'dit', 'credit_score', 'current_age_2024']], 
                               left_on='client_id', right_on='id', how='inner')
                               
    # MCC stats
    mcc_stats = tx_h2_age.groupby('mcc').agg(
        tx_count=('id_x', 'count'),
        error_rate=('is_error', 'mean'),
        mean_amount=('amount_num_success', 'mean'),
        mean_dit=('dit', 'mean'),
        mean_credit_score=('credit_score', 'mean'),
        mean_age=('current_age_2024', 'mean')
    )
    mcc_stats_valid = mcc_stats[mcc_stats['tx_count'] >= 10].copy()
    
    # Identify dynamic red MCCs
    dynamic_red_mccs = mcc_stats_valid[
        (mcc_stats_valid['error_rate'] > 0.03) | 
        (mcc_stats_valid['mean_credit_score'] < 710)
    ].index.tolist()
    
    return mcc_stats_valid, dynamic_red_mccs, tx_h2_age


if __name__ == '__main__':
    run_hypothesis_testing()

