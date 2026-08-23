"""
Hypothesis Testing Template Script
----------------------------------
Dùng để chạy các phép thử thống kê toán học độc lập theo nguyên tắc Fact-based,
tự động tạo thư mục output và serialize kết quả ra định dạng JSON.
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import scipy.stats as stats

def run_hypothesis_testing(base_dir=r"c:\Users\FUJITSU\Downloads\ai-riser"):
    # 1. Tự động kiểm tra và khởi tạo thư mục lưu trữ kết quả thực nghiệm
    output_dir = os.path.join(base_dir, "docs", "03_analytics_experiments")
    os.makedirs(output_dir, exist_ok=True)
    
    results = {}
    
    # 2. Nạp và tiền xử lý dữ liệu với Error Handling
    try:
        data_dir = os.path.join(base_dir, "dataset", "Bài 7_ Banking & Finance")
        users = pd.read_csv(os.path.join(data_dir, "users_data.csv"))
        cards = pd.read_csv(os.path.join(data_dir, "cards_data.csv"))
        txs = pd.read_csv(os.path.join(data_dir, "transactions_data.csv"))
        print("Đã nạp dữ liệu thành công.")
    except Exception as e:
        print(f"Lỗi khi đọc file dữ liệu: {e}")
        return

    # Tiền xử lý dữ liệu phòng thủ
    txs['date_dt'] = pd.to_datetime(txs['date'])
    txs['amount_num'] = txs['amount'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
    users['yearly_income_num'] = users['yearly_income'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)

    # ----------------------------------------------------
    # MẪU KIỂM ĐỊNH 1: Kruskal-Wallis Test (So sánh đa nhóm)
    # ----------------------------------------------------
    print("\n--- Chạy Kiểm định 1: Kruskal-Wallis ---")
    def get_age_bracket(age):
        if age < 25: return '18-24'
        elif age <= 60: return '25-60'
        elif age <= 84: return '61-84'
        else: return '85+'
    users['age_bracket'] = users['current_age'].apply(get_age_bracket)
    
    tx_counts = txs.groupby('client_id')['id'].count().rename('tx_count')
    users_tx = users.merge(tx_counts, left_on='id', right_on='client_id', how='left').fillna({'tx_count': 0})
    
    age_groups = [group['tx_count'].values for name, group in users_tx.groupby('age_bracket')]
    kw_stat, kw_p = stats.kruskal(*age_groups)
    print(f"Kruskal-Wallis stat: {kw_stat:.4f}, p-value: {kw_p:.4e}")
    
    results['h1_kruskal'] = {
        'stat': float(kw_stat),
        'p_value': float(kw_p),
        'is_significant': bool(kw_p < 0.05),
        'interpretation': "Có sự khác biệt rõ rệt về số lượng giao dịch giữa các nhóm tuổi." if kw_p < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê."
    }

    # ----------------------------------------------------
    # MẪU KIỂM ĐỊNH 2: Chi-Square Test of Independence (Bảng chéo nhị phân / phân loại)
    # ----------------------------------------------------
    print("\n--- Chạy Kiểm định 2: Chi-Square Independence ---")
    txs['has_error'] = txs['errors'].notna().astype(int)
    txs['is_high_risk_mcc'] = txs['mcc'].isin([4829, 7995, 5094]).astype(int)
    
    ct_mcc_error = pd.crosstab(txs['is_high_risk_mcc'], txs['has_error'])
    try:
        chi2_stat, chi2_p, _, _ = stats.chi2_contingency(ct_mcc_error)
        print(f"Chi-Square stat: {chi2_stat:.4f}, p-value: {chi2_p:.4e}")
        results['h2_chi_square'] = {
            'stat': float(chi2_stat),
            'p_value': float(chi2_p),
            'is_significant': bool(chi2_p < 0.05),
            'interpretation': "Nhóm MCC rủi ro cao có tỷ lệ lỗi giao dịch khác biệt có ý nghĩa thống kê." if chi2_p < 0.05 else "Không có sự khác biệt có ý nghĩa thống kê."
        }
    except Exception as e:
        print(f"Lỗi khi chạy Chi-Square: {e}")

    # ----------------------------------------------------
    # MẪU KIỂM ĐỊNH 3: Tương quan Spearman & Pearson
    # ----------------------------------------------------
    print("\n--- Chạy Kiểm định 3: Correlation ---")
    rho, p_rho = stats.spearmanr(users['current_age'], users['yearly_income_num'])
    print(f"Spearman rho: {rho:.4f}, p-value: {p_rho:.4e}")
    results['h3_spearman'] = {
        'rho': float(rho),
        'p_value': float(p_rho),
        'is_significant': bool(p_rho < 0.05),
        'interpretation': "Tồn tại tương quan nghịch có ý nghĩa giữa tuổi và thu nhập." if p_rho < 0.05 else "Không có tương quan có ý nghĩa thống kê."
    }

    # 3. Xuất kết quả ra file JSON
    result_file = os.path.join(output_dir, "hypothesis_testing_results.json")
    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4, ensure_ascii=False)
    print(f"\nĐã lưu toàn bộ kết quả kiểm định tại: {result_file}")

if __name__ == '__main__':
    run_hypothesis_testing()
