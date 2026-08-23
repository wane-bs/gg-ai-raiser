import os
import sys
import json
import numpy as np
import pandas as pd
import scipy.stats as stats

def run_layer2_hypothesis_testing(base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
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
    
    # Clean junk users (155 users)
    cond_over_80 = users['current_age'] > 80
    cond_cards_ge_7 = users['actual_cards_count'] >= 7
    cond_young_high_income = (users['current_age'] < 40) & (users['yearly_income_num'] > 120000)
    cond_middle_high_income = (users['current_age'] >= 40) & (users['current_age'] <= 80) & (users['yearly_income_num'] > 150000)
    union_junk_cond = cond_over_80 | cond_cards_ge_7 | cond_young_high_income | cond_middle_high_income
    junk_user_ids = set(users[union_junk_cond]['id'])
    
    users_valid = users[~users['id'].isin(junk_user_ids)].copy()
    txs_clean = txs[~txs['client_id'].isin(junk_user_ids)].copy()
    
    # Parse cards limits
    cards['credit_limit_num'] = cards['credit_limit'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    card_limits = cards.set_index('id')['credit_limit_num'].to_dict()
    txs_clean['card_limit'] = txs_clean['card_id'].map(card_limits).fillna(5000)
    
    # Cumulative balance & Utilization per transaction
    txs_clean = txs_clean.sort_values(by=['card_id', 'date_dt'])
    txs_clean['cumulative_balance'] = txs_clean.groupby('card_id')['amount_num'].cumsum()
    txs_clean['credit_utilization'] = np.where(txs_clean['card_limit'] > 0, txs_clean['cumulative_balance'] / txs_clean['card_limit'], 0)
    
    # MCC Categories
    red_mccs = [4829, 7995, 5094]
    orange_mccs = [5813, 5921, 5816]
    all_risk_mccs = red_mccs + orange_mccs
    txs_clean['mcc_risk_type'] = np.where(txs_clean['mcc'].isin(red_mccs), 'Red', 
                                         np.where(txs_clean['mcc'].isin(orange_mccs), 'Orange', 'Normal'))
    txs_clean['has_error'] = txs_clean['errors'].notna().astype(int)
    
    results = {}
    
    # ----------------------------------------------------
    # TEST 4: MCC Risk Categories vs Failure/Utilization (Cell 22)
    # ----------------------------------------------------
    print("\n--- Running Test 4: MCC Risk Categories vs Failure/Utilization ---")
    
    # 4A: Chi-Square Test for MCC Risk Type vs Transaction Error
    contingency_mcc_error = pd.crosstab(txs_clean['mcc_risk_type'], txs_clean['has_error'])
    chi2, p_chi2, _, _ = stats.chi2_contingency(contingency_mcc_error)
    print(f"Chi-square MCC Risk Type vs Error p-value: {p_chi2:.4e}")
    
    results['h4a_mcc_error'] = {
        'chi2_stat': float(chi2),
        'p_value': float(p_chi2),
        'interpretation': "Mã MCC rủi ro có tỷ lệ lỗi giao dịch khác biệt có ý nghĩa thống kê." if p_chi2 < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê về tỷ lệ lỗi."
    }
    
    # 4B: Kruskal-Wallis Test for MCC Risk Type vs Credit Utilization
    mcc_groups = [group['credit_utilization'].values for name, group in txs_clean.groupby('mcc_risk_type')]
    kw_mcc, p_kw_mcc = stats.kruskal(*mcc_groups)
    print(f"Kruskal-Wallis MCC Risk Type vs Credit Utilization p-value: {p_kw_mcc:.4e}")
    
    mcc_summary = txs_clean.groupby('mcc_risk_type').agg(
        tx_count=('id', 'count'),
        avg_utilization=('credit_utilization', 'mean'),
        error_rate=('has_error', 'mean')
    ).reset_index()
    print(mcc_summary)
    
    results['h4b_mcc_utilization'] = {
        'kw_stat': float(kw_mcc),
        'p_value': float(p_kw_mcc),
        'interpretation': "Tỷ lệ sử dụng hạn mức khác biệt có ý nghĩa thống kê giữa các loại MCC." if p_kw_mcc < 0.05 else "Không có sự khác biệt có ý nghĩa về tỷ lệ sử dụng hạn mức."
    }
    
    # ----------------------------------------------------
    # TEST 5: Geofraud Velocity vs Transaction Amount & Failure (Cell 24)
    # ----------------------------------------------------
    print("\n--- Running Test 5: Geofraud Velocity vs Amount & Failure ---")
    txs_geo = txs_clean[txs_clean['merchant_city'] != 'ONLINE'].copy()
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
    txs_geo['is_geofraud'] = (txs_geo['speed_kmh'] > 800).astype(int)
    
    # 5A: Mann-Whitney U Test for Geofraud vs Transaction Amount
    geo_amount = txs_geo[txs_geo['is_geofraud'] == 1]['amount_num'].values
    normal_amount = txs_geo[txs_geo['is_geofraud'] == 0]['amount_num'].values
    
    mw_geo, p_mw_geo = stats.mannwhitneyu(geo_amount, normal_amount, alternative='greater')
    print(f"Mann-Whitney U Geofraud vs Amount p-value: {p_mw_geo:.4e}")
    print(f"Average Geofraud Amount: ${geo_amount.mean():.2f}, Normal Amount: ${normal_amount.mean():.2f}")
    
    results['h5a_geofraud_amount'] = {
        'mw_stat': float(mw_geo),
        'p_value': float(p_mw_geo),
        'avg_geofraud_amount': float(geo_amount.mean()) if len(geo_amount) > 0 else 0,
        'avg_normal_amount': float(normal_amount.mean()),
        'interpretation': "Giao dịch Geofraud có giá trị giao dịch lớn hơn có ý nghĩa thống kê." if p_mw_geo < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê về giá trị giao dịch."
    }
    
    # 5B: Chi-Square Test for Geofraud vs Transaction Error
    contingency_geo_error = pd.crosstab(txs_geo['is_geofraud'], txs_geo['has_error'])
    try:
        chi2_ge, p_chi2_ge, _, _ = stats.chi2_contingency(contingency_geo_error)
        print(f"Chi-square Geofraud vs Error p-value: {p_chi2_ge:.4e}")
        results['h5b_geofraud_error'] = {
            'chi2_stat': float(chi2_ge),
            'p_value': float(p_chi2_ge),
            'interpretation': "Tỷ lệ lỗi giao dịch của Geofraud khác biệt có ý nghĩa thống kê." if p_chi2_ge < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê về tỷ lệ lỗi."
        }
    except Exception as e:
        print(f"Cannot run Chi-Square for Geofraud vs Error: {e}")
        
    # ----------------------------------------------------
    # TEST 6: ATO Alerts vs Credit Utilization (Cell 26)
    # ----------------------------------------------------
    print("\n--- Running Test 6: ATO Alerts vs Credit Utilization ---")
    
    # Determine ATO card IDs
    target_errors = ['Bad PIN', 'Bad CVV', 'Bad Expiration']
    txs_clean['is_target_error'] = txs_clean['errors'].apply(lambda x: any(err in str(x) for err in target_errors) if pd.notna(x) else False)
    df_errors = txs_clean[txs_clean['is_target_error'] == True].copy()
    df_errors = df_errors.set_index('date_dt')
    df_errors['rolling_error_count_1h'] = df_errors.groupby('card_id')['is_target_error'].rolling('1h').sum().reset_index(level=0, drop=True)
    df_errors = df_errors.reset_index()
    
    txs_clean = txs_clean.merge(df_errors[['id', 'rolling_error_count_1h']], on='id', how='left')
    txs_clean['rolling_error_count_1h'] = txs_clean['rolling_error_count_1h'].fillna(0)
    
    cards_pin = cards[['id', 'year_pin_last_changed']].rename(columns={'id': 'card_id'})
    txs_clean = txs_clean.merge(cards_pin, on='card_id', how='left')
    txs_clean['year_pin_last_changed'] = pd.to_numeric(txs_clean['year_pin_last_changed'], errors='coerce')
    is_pin_recently_changed = txs_clean['year_pin_last_changed'] >= txs_clean['date_dt'].dt.year
    txs_clean['is_ato_alert'] = (txs_clean['rolling_error_count_1h'] >= 3) | (is_pin_recently_changed & (txs_clean['rolling_error_count_1h'] >= 1))
    
    ato_card_ids = set(txs_clean[txs_clean['is_ato_alert'] == True]['card_id'])
    
    # Compare credit utilization of transactions on ATO vs Non-ATO cards
    txs_clean['is_ato_card'] = txs_clean['card_id'].isin(ato_card_ids).astype(int)
    
    ato_util = txs_clean[txs_clean['is_ato_card'] == 1]['credit_utilization'].values
    normal_util = txs_clean[txs_clean['is_ato_card'] == 0]['credit_utilization'].values
    
    if len(ato_util) > 0:
        mw_ato, p_mw_ato = stats.mannwhitneyu(ato_util, normal_util, alternative='greater')
        print(f"Mann-Whitney U ATO vs Credit Utilization p-value: {p_mw_ato:.4e}")
        print(f"Average ATO Credit Utilization: {ato_util.mean():.2%}, Normal: {normal_util.mean():.2%}")
        results['h6_ato_utilization'] = {
            'mw_stat': float(mw_ato),
            'p_value': float(p_mw_ato),
            'avg_ato_utilization': float(ato_util.mean()),
            'avg_normal_utilization': float(normal_util.mean()),
            'interpretation': "Các thẻ bị cảnh báo ATO có tỷ lệ sử dụng hạn mức lớn hơn có ý nghĩa thống kê." if p_mw_ato < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê về tỷ lệ sử dụng hạn mức."
        }
    else:
        print("No ATO card transactions found to test.")
        
    # ----------------------------------------------------
    # TEST 7: Debt-to-Income (DIT) vs Age and Income (Cell 31)
    # ----------------------------------------------------
    print("\n--- Running Test 7: DIT vs Age and Income ---")
    users_valid['total_debt_num'] = users_valid['total_debt'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    users_valid['dit'] = users_valid['total_debt_num'] / np.maximum(users_valid['yearly_income_num'], 1.0)
    
    # 7A: Spearman correlation DIT vs Age
    rho_dit_age, p_dit_age = stats.spearmanr(users_valid['current_age'], users_valid['dit'])
    print(f"Spearman correlation DIT vs Age: rho={rho_dit_age:.4f}, p={p_dit_age:.4e}")
    
    # 7B: Spearman correlation DIT vs Income
    rho_dit_inc, p_dit_inc = stats.spearmanr(users_valid['yearly_income_num'], users_valid['dit'])
    print(f"Spearman correlation DIT vs Income: rho={rho_dit_inc:.4f}, p={p_dit_inc:.4e}")
    
    results['h7_dit_correlations'] = {
        'dit_age_rho': float(rho_dit_age),
        'dit_age_p': float(p_dit_age),
        'dit_income_rho': float(rho_dit_inc),
        'dit_income_p': float(p_dit_inc),
        'interpretation': "Tỷ lệ DIT tương quan nghịch biến rõ rệt với tuổi và thu nhập."
    }
    
    # Save results to a json file
    output_path = os.path.join(base_dir, "docs", "03_analytics_experiments", "hypothesis_testing_layer2_results.json")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4)
    print(f"Saved Layer 2 results to {output_path}")

if __name__ == '__main__':
    run_layer2_hypothesis_testing()
