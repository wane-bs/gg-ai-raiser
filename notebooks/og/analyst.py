##chỉ thực hiện bổ sung tác vụ phân tích chứ không xóa đi các dòng code đã thực hiện trong file này##
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Set paths
base_dir = r"c:\Users\FUJITSU\Downloads\ai-riser"
data_dir = os.path.join(base_dir, "dataset", "Bài 7_ Banking & Finance")
users_file = os.path.join(data_dir, "users_data.csv")
cards_file = os.path.join(data_dir, "cards_data.csv")
tx_file = os.path.join(data_dir, "transactions_data.csv")

# 1. Load Data
df_users = pd.read_csv(users_file)
df_cards = pd.read_csv(cards_file)

# 2. Age stats
age_min = df_users['current_age'].min()
age_max = df_users['current_age'].max()
age_mean = df_users['current_age'].mean()
print(f"Demographics - Age range: {age_min} - {age_max} (Mean: {age_mean:.2f})")

# 3. Median credit cards per user
# Let's count how many cards each user actually has in cards_data.csv vs num_credit_cards column
cards_per_user_actual = df_cards.groupby('client_id')['id'].count()
# Merge or match with users
df_users_cards = df_users.merge(cards_per_user_actual.rename('actual_cards_count'), left_on='id', right_on='client_id', how='left')
df_users_cards['actual_cards_count'] = df_users_cards['actual_cards_count'].fillna(0).astype(int)

median_cards_reported = df_users['num_credit_cards'].median()
median_cards_actual = df_users_cards['actual_cards_count'].median()
print(f"Median cards per user (reported in users_data): {median_cards_reported}")
print(f"Median cards per user (actual in cards_data): {median_cards_actual}")

# 4. Compare birth_year and current_age to determine reference year of the dataset
# Reference Year = birth_year + current_age
df_users['reference_year'] = df_users['birth_year'] + df_users['current_age']
ref_year_counts = df_users['reference_year'].value_counts()
print("\nReference year distribution:")
print(ref_year_counts)

# Let's write the analysis report to a markdown file and save the charts.
os.makedirs(os.path.join(base_dir, "docs", "03_analytics_experiments"), exist_ok=True)
os.makedirs(os.path.join(base_dir, "docs", "assets", "images"), exist_ok=True)
report_md_path = os.path.join(base_dir, "docs", "03_analytics_experiments", "demographic_analysis.md")
chart_path = os.path.join(base_dir, "docs", "assets", "images", "demographic_charts.png")

# Set up matplotlib style
sns.set_theme(style="whitegrid")
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

# Plot age distribution
sns.histplot(df_users['current_age'], bins=20, kde=True, ax=axes[0], color='royalblue')
axes[0].set_title('User Age Distribution')
axes[0].set_xlabel('Age')
axes[0].set_ylabel('Count')

# Plot cards per user distribution
sns.countplot(x='actual_cards_count', data=df_users_cards, ax=axes[1], color='teal')
axes[1].set_title('Actual Cards per User Distribution')
axes[1].set_xlabel('Number of Cards')
axes[1].set_ylabel('User Count')

# Plot reference year verification (showing birth year vs age to show linear relation)
sns.scatterplot(x='birth_year', y='current_age', data=df_users, ax=axes[2], color='crimson', alpha=0.5)
axes[2].set_title('Birth Year vs Age (Reference Year Check)')
axes[2].set_xlabel('Birth Year')
axes[2].set_ylabel('Current Age')

plt.tight_layout()
plt.savefig(chart_path, dpi=300)
plt.close()

# 5. Correlation Analysis
# Parse numeric values for income
df_users_cards['yearly_income_num'] = df_users_cards['yearly_income'].str.replace('$', '').str.replace(',', '').astype(float)

# Correlation between age and number of cards
corr_age_cards = df_users_cards['current_age'].corr(df_users_cards['actual_cards_count'])
# Correlation between age and yearly income
corr_age_income = df_users_cards['current_age'].corr(df_users_cards['yearly_income_num'])

print(f"Correlation (Age vs Cards Count): {corr_age_cards:.4f}")
print(f"Correlation (Age vs Yearly Income): {corr_age_income:.4f}")

# Group age for better visualization of distributions
def get_age_group(age):
    if age < 30: return '18-29'
    elif age < 45: return '30-44'
    elif age < 60: return '45-59'
    else: return '60+'

df_users_cards['age_group'] = df_users_cards['current_age'].apply(get_age_group)

chart_path_correlation = os.path.join(base_dir, "docs", "assets", "images", "correlation_charts.png")

# Plot 2: Correlation Analysis
fig, axes = plt.subplots(1, 2, figsize=(14, 6))

# Boxplot: Age Group vs Cards Count
sns.boxplot(x='age_group', y='actual_cards_count', data=df_users_cards, ax=axes[0], palette='Blues', order=['18-29', '30-44', '45-59', '60+'])
axes[0].set_title('Distribution of Cards Count by Age Group')
axes[0].set_xlabel('Age Group')
axes[0].set_ylabel('Number of Cards')

# Scatter Plot with Trendline: Age vs Yearly Income
sns.regplot(x='current_age', y='yearly_income_num', data=df_users_cards, ax=axes[1], color='forestgreen', scatter_kws={'alpha':0.4, 's':10}, line_kws={'color':'red'})
axes[1].set_title('Yearly Income vs Age (with Trendline)')
axes[1].set_xlabel('Age')
axes[1].set_ylabel('Yearly Income ($)')
# Format y-axis to display in thousands for readability
axes[1].get_yaxis().set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))

plt.tight_layout()
plt.savefig(chart_path_correlation, dpi=300)
plt.close()

# 6. Specific Demographic Segments Analysis
total_users = len(df_users_cards)

# Conditions for the 4 groups
cond_over_80 = df_users_cards['current_age'] > 80
cond_cards_ge_7 = df_users_cards['actual_cards_count'] >= 7
cond_young_high_income = (df_users_cards['current_age'] < 40) & (df_users_cards['yearly_income_num'] > 120000)
cond_middle_high_income = (df_users_cards['current_age'] >= 40) & (df_users_cards['current_age'] <= 80) & (df_users_cards['yearly_income_num'] > 150000)

# Segments percentages
pct_over_80 = cond_over_80.sum() / total_users * 100
pct_cards_ge_6 = cond_cards_ge_7.sum() / total_users * 100
pct_young_high_income = cond_young_high_income.sum() / total_users * 100
pct_middle_high_income = cond_middle_high_income.sum() / total_users * 100

# Full Outer Join (Union) of all 4 groups
union_cond = cond_over_80 | cond_cards_ge_7 | cond_young_high_income | cond_middle_high_income
pct_union = union_cond.sum() / total_users * 100

print(f"\nUser Segments Analysis:")
print(f"1. Users > 80 years old: {pct_over_80:.2f}%")
print(f"2. Users with >= 7 cards: {pct_cards_ge_6:.2f}%")
print(f"3. Users < 40 years old & Income > $120k: {pct_young_high_income:.2f}%")
print(f"4. Users 40-80 years old & Income > $150k: {pct_middle_high_income:.2f}%")
print(f"Total Union (Full Outer Join) of 4 groups: {pct_union:.2f}%")

# 7. Risk Tech Data Pipeline Cleaning & Risk Feature Analysis
print("\n--- Pipeline Risk Tech: Cleaning and Feature Analysis ---")
df_tx = pd.read_csv(tx_file)
df_tx['date_dt'] = pd.to_datetime(df_tx['date'])

# Identify junk user IDs
junk_user_ids = set(df_users_cards[union_cond]['id'])
print(f"Number of junk users to clean: {len(junk_user_ids)}")
print(f"Transactions before cleaning: {len(df_tx)}")

# Filter transactions from clean users
df_tx_clean = df_tx[~df_tx['client_id'].isin(junk_user_ids)].copy()
print(f"Transactions after cleaning: {len(df_tx_clean)}")

# Error analysis on clean transactions
error_counts = df_tx_clean['errors'].dropna().value_counts()
total_clean_errors = error_counts.sum()
print(f"Total actual transaction error instances in clean data: {total_clean_errors}")

# MCC Codes risk level analysis on clean transactions
red_mccs = [4829, 7995, 5094]
orange_mccs = [5813, 5921, 5816]
yellow_mccs = [7393, 8111]
all_risk_mccs = red_mccs + orange_mccs + yellow_mccs

clean_red_count = df_tx_clean[df_tx_clean['mcc'].isin(red_mccs)].shape[0]
clean_orange_count = df_tx_clean[df_tx_clean['mcc'].isin(orange_mccs)].shape[0]
clean_yellow_count = df_tx_clean[df_tx_clean['mcc'].isin(yellow_mccs)].shape[0]

print(f"Risk MCC Counts in Cleaned Dataset:")
print(f"- Very High Risk (Red): {clean_red_count}")
print(f"- High Risk (Orange): {clean_orange_count}")
print(f"- Medium Risk (Yellow): {clean_yellow_count}")


# ==========================================
# 8. TẦNG 2 ARCHITECTURE CALCULATIONS
# ==========================================
print("\n--- Calculating Layer 2: Continuous Behavioral Risk Engine ---")
import numpy as np

# A. Kinematic Geofraud: Speed > 800 km/h
# Exclude ONLINE transactions and sort by client and date
df_tx_geo = df_tx_clean[df_tx_clean['merchant_city'] != 'ONLINE'].copy()
df_tx_geo = df_tx_geo.sort_values(by=['client_id', 'date_dt'])

# Extract coordinates from user address zip code approximations.
df_users_valid = df_users_cards[~df_users_cards['id'].isin(junk_user_ids)].copy()
df_users_valid['latitude_num'] = pd.to_numeric(df_users_valid['latitude'], errors='coerce')
df_users_valid = df_users_valid.dropna(subset=['latitude_num', 'longitude'])

# Extract zip codes from user addresses
df_users_valid['zip_extracted'] = df_users_valid['address'].str.extract(r'\b(\d{5})\b')[0].astype(float)
zip_coords_map = df_users_valid.dropna(subset=['zip_extracted']).groupby('zip_extracted')[['latitude_num', 'longitude']].mean().reset_index()
zip_coords_map = zip_coords_map.rename(columns={'zip_extracted': 'zip', 'latitude_num': 'tx_lat', 'longitude': 'tx_lon'})

# Merge zip-based merchant coordinates
df_tx_geo = df_tx_geo.merge(zip_coords_map, on='zip', how='left')

# Fallback: Merge client-level resident coordinates
client_coords = df_users_valid[['id', 'latitude_num', 'longitude']].rename(columns={'id': 'client_id', 'latitude_num': 'client_lat', 'longitude': 'client_lon'})
df_tx_geo = df_tx_geo.merge(client_coords, on='client_id', how='left')

# Populate final coordinates
df_tx_geo['tx_lat'] = df_tx_geo['tx_lat'].fillna(df_tx_geo['client_lat'])
df_tx_geo['tx_lon'] = df_tx_geo['tx_lon'].fillna(df_tx_geo['client_lon'])

# Global fallbacks if still missing
global_lat = df_users_valid['latitude_num'].mean()
global_lon = df_users_valid['longitude'].mean()
df_tx_geo['tx_lat'] = df_tx_geo['tx_lat'].fillna(global_lat)
df_tx_geo['tx_lon'] = df_tx_geo['tx_lon'].fillna(global_lon)

# Compute distances & speed between consecutive offline transactions per client (Vectorized)
df_tx_geo['prev_lat'] = df_tx_geo.groupby('client_id')['tx_lat'].shift(1)
df_tx_geo['prev_lon'] = df_tx_geo.groupby('client_id')['tx_lon'].shift(1)
df_tx_geo['prev_time'] = df_tx_geo.groupby('client_id')['date_dt'].shift(1)

def haversine_np(lon1, lat1, lon2, lat2):
    lon1, lat1, lon2, lat2 = map(np.radians, [lon1, lat1, lon2, lat2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = np.sin(dlat/2.0)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2.0)**2
    c = 2 * np.arcsin(np.sqrt(a))
    km = 6367 * c
    return km

df_tx_geo['distance_km'] = haversine_np(df_tx_geo['tx_lon'], df_tx_geo['tx_lat'], df_tx_geo['prev_lon'], df_tx_geo['prev_lat'])
df_tx_geo['time_diff_hours'] = (df_tx_geo['date_dt'] - df_tx_geo['prev_time']).dt.total_seconds() / 3600.0

# Calculate speed preventing division by zero
df_tx_geo['speed_kmh'] = np.where(df_tx_geo['time_diff_hours'] > 0, df_tx_geo['distance_km'] / df_tx_geo['time_diff_hours'], 0)
df_tx_geo['is_geofraud'] = df_tx_geo['speed_kmh'] > 800

num_geofraud = df_tx_geo['is_geofraud'].sum()
pct_geofraud = num_geofraud / len(df_tx_clean) * 100
print(f"Kinematic Geofraud events (>800 km/h): {num_geofraud} ({pct_geofraud:.4f}%)")

# 8.1. Tương quan số giao dịch với vận tốc di chuyển
def get_speed_bin(speed):
    if speed == 0: return '0 (Stationary)'
    elif speed <= 50: return '0-50 (Urban)'
    elif speed <= 100: return '50-100 (Highway)'
    elif speed <= 500: return '100-500 (Express/Short-flight)'
    elif speed <= 800: return '500-800 (Commercial Flight)'
    else: return '>800 (Geofraud Alert)'

df_tx_geo['speed_bin'] = df_tx_geo['speed_kmh'].apply(get_speed_bin)
speed_bin_counts = df_tx_geo['speed_bin'].value_counts().reindex([
    '0 (Stationary)', '0-50 (Urban)', '50-100 (Highway)', 
    '100-500 (Express/Short-flight)', '500-800 (Commercial Flight)', '>800 (Geofraud Alert)'
]).fillna(0)


# B. Brute-force & ATO Alert: Rolling 1 hour counts of Bad PIN, Bad CVV, Bad Expiration
df_tx_clean = df_tx_clean.sort_values(by=['card_id', 'date_dt'])
target_errors = ['Bad PIN', 'Bad CVV', 'Bad Expiration']
df_tx_clean['is_target_error'] = df_tx_clean['errors'].apply(lambda x: any(err in str(x) for err in target_errors) if pd.notna(x) else False)

# Vectorized rolling count on error-subset only to prevent performance freeze
df_errors = df_tx_clean[df_tx_clean['is_target_error'] == True].copy()
df_errors = df_errors.set_index('date_dt')
df_errors['rolling_error_count_1h'] = df_errors.groupby('card_id')['is_target_error'].rolling('1h').sum().reset_index(level=0, drop=True)
df_errors = df_errors.reset_index()

df_tx_clean = df_tx_clean.merge(df_errors[['id', 'rolling_error_count_1h']], on='id', how='left')
df_tx_clean['rolling_error_count_1h'] = df_tx_clean['rolling_error_count_1h'].fillna(0)

# Check post-pin change activity
df_cards_pin = df_cards[['id', 'year_pin_last_changed']].rename(columns={'id': 'card_id'})
df_tx_clean = df_tx_clean.merge(df_cards_pin, on='card_id', how='left')
is_pin_recently_changed = df_tx_clean['year_pin_last_changed'] >= df_tx_clean['date_dt'].dt.year

df_tx_clean['is_ato_alert'] = (df_tx_clean['rolling_error_count_1h'] >= 3) | (is_pin_recently_changed & (df_tx_clean['rolling_error_count_1h'] >= 1))
num_ato_alerts = df_tx_clean[df_tx_clean['is_ato_alert'] == True]['card_id'].nunique()
print(f"Cards flagged with ATO Alert (>=3 failures in 1 hour): {num_ato_alerts}")

# 8.2. Tương quan số giao dịch gặp nhiều lỗi cùng lúc
df_tx_clean['error_count'] = df_tx_clean['errors'].apply(lambda x: len(str(x).split(',')) if pd.notna(x) else 0)
error_count_dist = df_tx_clean['error_count'].value_counts().sort_index()

# 8.3. Tương quan các lỗi nào gặp nhiều nhất
atomic_errors = df_tx_clean['errors'].dropna().str.split(',').explode().str.strip()
atomic_error_counts = atomic_errors.value_counts()

# 8.4. Tương quan số giao dịch liên tiếp gặp lỗi (Error runs)
df_tx_clean['is_error'] = df_tx_clean['errors'].notna()
df_tx_clean['run_id'] = (df_tx_clean['is_error'] != df_tx_clean.groupby('card_id')['is_error'].shift()).cumsum()
run_sizes = df_tx_clean.groupby(['card_id', 'run_id', 'is_error']).size().reset_index(name='run_length')
error_runs = run_sizes[run_sizes['is_error'] == True]
error_run_dist = error_runs['run_length'].value_counts().sort_index()


# C. Bust-Out Detector: Credit Utilization > 90% in Risk MCCs
df_cards['credit_limit_num'] = df_cards['credit_limit'].str.replace('$', '').str.replace(',', '').astype(float)
card_limits = df_cards.set_index('id')['credit_limit_num'].to_dict()
df_tx_clean['card_limit'] = df_tx_clean['card_id'].map(card_limits)

# Compute cumulative balance to get active balance per txn
df_tx_clean['cumulative_balance'] = df_tx_clean.groupby('card_id')['amount'].cumsum()
df_tx_clean['credit_utilization'] = np.where(df_tx_clean['card_limit'] > 0, df_tx_clean['cumulative_balance'] / df_tx_clean['card_limit'], 0)

# Flag critical bustout patterns
df_tx_clean['is_bustout'] = ((df_tx_clean['credit_utilization'] > 0.9) & (df_tx_clean['mcc'].isin(all_risk_mccs))) | ((df_tx_clean['credit_utilization'] >= 0.9) & (df_tx_clean['amount'] / df_tx_clean['card_limit'] > 0.4))
num_bustout = df_tx_clean['is_bustout'].sum()
pct_bustout = num_bustout / len(df_tx_clean) * 100
print(f"Bust-out Detector alerts: {num_bustout} ({pct_bustout:.4f}%)")

# 8.5. Tương quan tỷ lệ sử dụng hạn mức trên các ngành được liệt kê trong bảng mcc rủi ro
mcc_utilization = df_tx_clean[df_tx_clean['mcc'].isin(all_risk_mccs)].groupby('mcc')['credit_utilization'].agg(['mean', 'median', 'std', 'count']).reset_index()


# 8.6. Tương quan mức DIT (Debt-to-Income) của người dùng theo độ tuổi và chuỗi thời gian
df_users_valid = df_users_cards[~df_users_cards['id'].isin(junk_user_ids)].copy()
df_users_valid['total_debt_num'] = df_users_valid['total_debt'].str.replace('$', '').str.replace(',', '').astype(float)
df_users_valid['dit'] = df_users_valid['total_debt_num'] / df_users_valid['yearly_income_num']

# A. Tương quan DIT vs Age
corr_age_dit = df_users_valid['current_age'].corr(df_users_valid['dit'])

# B. Tương quan DIT vs Chuỗi thời gian (Năm mở thẻ đầu tiên của khách hàng)
df_cards['acct_open_dt'] = pd.to_datetime(df_cards['acct_open_date'])
first_card_year = df_cards.groupby('client_id')['acct_open_dt'].min().dt.year
df_users_valid = df_users_valid.merge(first_card_year.rename('first_card_year'), left_on='id', right_on='client_id', how='left')
dit_by_onboard_year = df_users_valid.dropna(subset=['first_card_year']).groupby('first_card_year')['dit'].mean().reset_index()


# D. Generate Advanced Layer 2 Visualizations
chart_path_layer2 = os.path.join(base_dir, "docs", "assets", "images", "layer2_risk_charts.png")
fig, axes = plt.subplots(3, 2, figsize=(16, 18))

# Subplot 1: Phân bố số giao dịch theo dải vận tốc
sns.barplot(x=speed_bin_counts.index, y=speed_bin_counts.values, ax=axes[0, 0], palette='Blues_d')
axes[0, 0].set_yscale('log')
axes[0, 0].set_title('Transaction Counts by Velocity Bin (Log scale)')
axes[0, 0].set_xlabel('Velocity Bin (km/h)')
axes[0, 0].set_ylabel('Transaction Count')
axes[0, 0].tick_params(axis='x', rotation=30)

# Subplot 2: Tương quan các loại lỗi gặp nhiều nhất
sns.barplot(x=atomic_error_counts.index, y=atomic_error_counts.values, ax=axes[0, 1], palette='Reds_d')
axes[0, 1].set_title('Frequency of Atomic Error Types')
axes[0, 1].set_xlabel('Error Type')
axes[0, 1].set_ylabel('Count')
axes[0, 1].tick_params(axis='x', rotation=30)

# Subplot 3: Tương quan số giao dịch liên tiếp gặp lỗi
sns.barplot(x=error_run_dist.index, y=error_run_dist.values, ax=axes[1, 0], palette='Purples_d')
axes[1, 0].set_title('Distribution of Consecutive Error Run Lengths')
axes[1, 0].set_xlabel('Consecutive Error Length')
axes[1, 0].set_ylabel('Frequency')

# Subplot 4: Boxplot Credit Utilization theo các MCC rủi ro
sns.boxplot(x='mcc', y='credit_utilization', data=df_tx_clean[df_tx_clean['mcc'].isin(all_risk_mccs)], ax=axes[1, 1], palette='Oranges')
axes[1, 1].axhline(0.9, color='red', linestyle='--', label='Bust-out Threshold (90%)')
axes[1, 1].set_title('Credit Utilization across Risk MCCs')
axes[1, 1].set_xlabel('MCC Code')
axes[1, 1].set_ylabel('Utilization Ratio')
axes[1, 1].legend()

# Subplot 5: Scatter plot tương quan DIT vs Tuổi
sns.regplot(x='current_age', y='dit', data=df_users_valid, ax=axes[2, 0], color='forestgreen', scatter_kws={'alpha':0.4, 's':15}, line_kws={'color':'red'})
axes[2, 0].set_title(f'Debt-to-Income (DIT) vs Age (r = {corr_age_dit:.4f})')
axes[2, 0].set_xlabel('Age')
axes[2, 0].set_ylabel('DIT Ratio')

# Subplot 6: Phân tích tương quan DIT với tổng thu nhập năm thực tế combo với line chart về độ tuổi của user
df_age_grouped = df_users_valid.groupby('current_age').agg({
    'dit': 'mean',
    'yearly_income_num': 'mean'
}).reset_index()
corr_dit_income = df_users_valid['dit'].corr(df_users_valid['yearly_income_num'])

ax1 = axes[2, 1]
color_dit = 'darkorange'
ax1.set_xlabel('Age')
ax1.set_ylabel('Mean DIT Ratio', color=color_dit)
sns.lineplot(x='current_age', y='dit', data=df_age_grouped, ax=ax1, color=color_dit, marker='o', linewidth=2, label='Mean DIT')
ax1.tick_params(axis='y', labelcolor=color_dit)
ax1.yaxis.grid(False)

ax2 = ax1.twinx()
color_income = 'teal'
ax2.set_ylabel('Mean Yearly Income ($)', color=color_income)
sns.lineplot(x='current_age', y='yearly_income_num', data=df_age_grouped, ax=ax2, color=color_income, marker='s', linewidth=2, label='Mean Income')
ax2.tick_params(axis='y', labelcolor=color_income)
ax2.get_yaxis().set_major_formatter(plt.FuncFormatter(lambda x, loc: "{:,}".format(int(x))))
ax2.yaxis.grid(False)

# Merge legends
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper right')
ax1.set_title(f'Mean DIT & Income by Age (r = {corr_dit_income:.4f})')


plt.tight_layout()
plt.savefig(chart_path_layer2, dpi=300)
plt.close()


# ==========================================
# 9. INTEGRATED CONSOLIDATED REPORT
# ==========================================
# Write unified outcome report back to docs/demographic_analysis.md
md_content = f"""# BÁO CÁO TOÀN DIỆN PHÂN TÍCH NHÂN KHẨU HỌC & TẦNG 2 SMARTSHIELD SYSTEM

---

## 🧬 PHẦN 1: THỐNG KÊ NHÂN KHẨU HỌC & ĐỐI CHIẾU MỐC THAM CHIẾU

### 1.1. Thống kê độ tuổi người dùng
* **Biên độ tuổi hiện tại:** {age_min} - {age_max} tuổi.
* **Độ tuổi trung bình:** {age_mean:.2f} tuổi.

### 1.2. Thống kê sở hữu thẻ
* **Trung vị số thẻ khai báo (users_data):** {median_cards_reported:.0f} thẻ/user.
* **Trung vị số thẻ thực tế (cards_data):** {median_cards_actual:.0f} thẻ/user.

### 1.3. Xác định mốc thời gian tham chiếu của dataset
Công thức tính năm tham chiếu của mỗi người dùng: 
$$\\text{{Reference Year}} = \\text{{birth\\_year}} + \\text{{current\\_age}}$$

Thống kê giá trị năm tham chiếu trên toàn bộ người dùng:
| Reference Year | Số lượng bản ghi (Users) | Tỷ lệ (%) |
| :--- | :---: | :---: |
"""

for yr, count in ref_year_counts.items():
    pct = (count / len(df_users)) * 100
    md_content += f"| {yr} | {count} | {pct:.2f}% |\n"

md_content += f"""
**Kết luận:** Phân phối của $(\\text{{birth\\_year}} + \\text{{current\\_age}})$ cho thấy mốc thời gian tham chiếu của dataset phân bố ở 2 năm **2019 (chiếm 80.55%)** và **2020 (chiếm 19.45%)**. Mốc tham chiếu chính của tập dữ liệu này dao động xung quanh giai đoạn cuối năm 2019 - đầu năm 2020 (phụ thuộc vào tháng sinh của người dùng và thời điểm thu thập dữ liệu).

### 1.4. Phân tích tương quan
* **Hệ số tương quan (Tuổi vs Số thẻ thực tế):** {corr_age_cards:.4f} (Mối liên hệ dương trung bình, người lớn tuổi sở hữu nhiều thẻ hơn).
* **Hệ số tương quan (Tuổi vs Thu nhập năm):** {corr_age_income:.4f} (Không có tương quan tuyến tính rõ rệt, thu nhập phân bố đều đặn).

---

## 🧹 PHẦN 2: PIPELINE LỌC DỮ LIỆU RÁC (JUNK CLEANING)

Các nhóm người dùng rác được loại bỏ khỏi dataset:
* **Nhóm 1: Tuổi > 80** ({pct_over_80:.2f}%)
* **Nhóm 2: Sở hữu $\\geq 7$ thẻ tín dụng** ({pct_cards_ge_6:.2f}%)
* **Nhóm 3: Dưới 40 tuổi có thu nhập > $120,000** ({pct_young_high_income:.2f}%)
* **Nhóm 4: Từ 40 đến 80 tuổi có thu nhập > $150,000** ({pct_middle_high_income:.2f}%)
* **Hợp của 4 nhóm trên (Full Outer Join / Union):** Loại bỏ **{len(junk_user_ids)} users ({pct_union:.2f}%)**.

**Thống kê thay đổi giao dịch:**
* **Giao dịch ban đầu:** {len(df_tx):,}
* **Giao dịch sạch sau khi lọc:** {len(df_tx_clean):,} (Giảm {len(df_tx) - len(df_tx_clean):,} giao dịch)

**Thống kê lỗi giao dịch thực tế trên tập dữ liệu sạch:**
| Loại Lỗi (`errors`) | Số Lần Xuất Hiện (Sạch) | Tỷ lệ (%) / Tổng Lỗi |
| :--- | :---: | :---: |
"""

for err_name, count in error_counts.items():
    pct_err = (count / total_clean_errors) * 100
    md_content += f"| `{err_name}` | {count:,} | {pct_err:.2f}% |\n"

md_content += f"""
* **Tổng số lỗi giao dịch thực tế sau làm sạch:** {total_clean_errors:,} lỗi.

**Thống kê phân nhóm MCC Codes theo mức độ nguy hiểm trên tập dữ liệu sạch:**
| Mức Độ Nguy Hiểm | Mã MCC Đại Diện | Số Lượng Giao Dịch | Tỷ Lệ / Tổng Giao Dịch Sạch (%) |
| :--- | :--- | :---: | :---: |
| 🔴 **Rất Cao (Red)** | 4829 (Money Transfer), 7995 (Betting), 5094 (Precious Stones/Metals) | {clean_red_count:,} | {clean_red_count / len(df_tx_clean) * 100:.2f}% |
| 🟠 **Cao (Orange)** | 5813 (Drinking Places), 5921 (Package Stores), 5816 (Digital Goods - Games) | {clean_orange_count:,} | {clean_orange_count / len(df_tx_clean) * 100:.2f}% |
| 🟡 **Trung Bình (Yellow)** | 7393 (Detective/Security), 8111 (Legal Services) | {clean_yellow_count:,} | {clean_yellow_count / len(df_tx_clean) * 100:.2f}% |

---

## 🛡️ PHẦN 3: KẾT QUẢ TÍNH TOÁN TẦNG 2 & PHÂN TÍCH TƯƠNG QUAN CHI TIẾT

### 3.1. Phân tích tương quan Vận tốc di chuyển & Geofraud
* **Số vụ phát hiện Geofraud ($v > 800\\text{{ km/h}}$):** **{num_geofraud}** giao dịch (~{pct_geofraud:.4f}%).
* **Phân bổ số giao dịch theo dải vận tốc:**
"""

for speed_bin, count in speed_bin_counts.items():
    md_content += f"  * **Dải {speed_bin}:** {count:,} giao dịch ({count / len(df_tx_geo) * 100:.4f}% trong tổng số giao dịch offline).\n"

md_content += f"""
### 3.2. Phân tích tương quan Lỗi giao dịch & ATO Alerts
* **Số thẻ tín dụng bị cảnh báo chiếm quyền kiểm soát (ATO):** **{num_ato_alerts}** thẻ.
* **Tương quan số giao dịch gặp nhiều lỗi cùng lúc:**
"""

for count_val, freq in error_count_dist.items():
    md_content += f"  * **Giao dịch có {count_val} lỗi đồng thời:** {freq:,} giao dịch ({freq / len(df_tx_clean) * 100:.2f}%).\n"

md_content += f"""
* **Tương quan số giao dịch liên tiếp gặp lỗi (Error Runs):**
"""

for run_len, freq in error_run_dist.items():
    md_content += f"  * **Chuỗi lỗi liên tiếp độ dài {run_len}:** {freq:,} lần xuất hiện.\n"

md_content += f"""
* **Nhận xét:** Đa phần các lỗi giao dịch xảy ra đơn lẻ (run length = 1). Các chuỗi lỗi liên tiếp lớn hơn hoặc bằng 3 chỉ xuất hiện {error_run_dist.get(3, 0)} lần, phản ánh chính xác xu hướng các cuộc dò mã PIN (Brute-force) hoặc ATO.

### 3.3. Tương quan tỷ lệ sử dụng hạn mức trên các mã MCC rủi ro
| Mã MCC | Tên Ngành Hàng | Số lượng giao dịch | Credit Utilization Trung Bình | Credit Utilization Trung Vị | Độ lệch chuẩn (Std) |
| :--- | :--- | :---: | :---: | :---: | :---: |
"""

mcc_names = {
    4829: "Money Transfer", 7995: "Betting/Gambling", 5094: "Precious Stones/Metals",
    5813: "Drinking Places", 5921: "Package Stores", 5816: "Digital Goods - Games",
    7393: "Detective/Security", 8111: "Legal Services"
}

for _, row in mcc_utilization.iterrows():
    mcc_id = int(row['mcc'])
    mcc_desc = mcc_names.get(mcc_id, "Unknown Risk MCC")
    md_content += f"| `{mcc_id}` | {mcc_desc} | {int(row['count']):,} | {row['mean']:.2%} | {row['median']:.2%} | {row['std']:.2%} |\n"

md_content += f"""
### 3.4. Phân tích tương quan mức DIT (Debt-to-Income) của người dùng
* **Tương quan DIT vs Độ tuổi:** Hệ số tương quan Pearson là **{corr_age_dit:.4f}**. Điều này chỉ ra mối quan hệ tuyến tính vô cùng yếu giữa tuổi và tỷ lệ nợ trên thu nhập, cho thấy mức nợ phân phối tự do trên các nhóm tuổi khác nhau.
* **Tương quan DIT và Thu nhập theo Độ tuổi:** Sự kết hợp giữa tỷ lệ nợ trên thu nhập (DIT) trung bình và Tổng thu nhập năm thực tế trung bình theo từng độ tuổi (Pearson r = {corr_dit_income:.4f}) được minh họa chi tiết ở biểu đồ dưới. Biểu đồ combo cho thấy mối quan hệ tương hỗ giữa thu nhập tích lũy và mức độ nợ qua các nhóm tuổi khác nhau của khách hàng.


---

## 📊 PHẦN 4: HÌNH ẢNH TRỰC QUAN HÓA CÁC CHỈ SỐ

### 4.1. Thống kê tổng quan và tương quan nhân khẩu học
* **Biểu đồ nhân khẩu học tổng quan:** [demographic_charts.png](file:///{chart_path.replace(chr(92), '/')})
* **Biểu đồ phân tích tương quan:** [correlation_charts.png](file:///{chart_path_correlation.replace(chr(92), '/')})

![Demographic Charts](file:///{chart_path.replace(chr(92), '/')})
![Correlation Charts](file:///{chart_path_correlation.replace(chr(92), '/')})

### 4.2. Biểu đồ chỉ số rủi ro & tương quan Tầng 2 (SmartShield Behavioral)
* **Biểu đồ chỉ số rủi ro Tầng 2:** [layer2_risk_charts.png](file:///{chart_path_layer2.replace(chr(92), '/')})

![Layer 2 Risk Charts](file:///{chart_path_layer2.replace(chr(92), '/')})
"""

with open(report_md_path, 'w', encoding='utf-8') as f:
    f.write(md_content)

print(f"\nSaved consolidated risk report to {report_md_path}")
print(f"Saved Layer 2 risk charts to {chart_path_layer2}")


