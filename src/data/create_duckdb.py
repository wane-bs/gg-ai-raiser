import os
import glob
import duckdb

def build_duckdb_database(
    dataset_dir: str = r"dataset/Bài 7_ Banking & Finance",
    db_path: str = r"dataset/banking_finance.duckdb"
):
    """
    Nạp tất cả các file CSV trong dataset vào cơ sở dữ liệu DuckDB 
    và khởi tạo VIEW / TABLE nối (JOIN) dữ liệu toàn diện.
    """
    abs_dataset_dir = os.path.abspath(dataset_dir)
    abs_db_path = os.path.abspath(db_path)

    print(f"=== BẮT ĐẦU NẠP DỮ LIỆU VÀO DUCKDB ===")
    print(f"Thư mục dữ liệu: {abs_dataset_dir}")
    print(f"Đường dẫn file DuckDB: {abs_db_path}")

    con = duckdb.connect(abs_db_path)

    csv_files = glob.glob(os.path.join(abs_dataset_dir, "*.csv"))
    for file_path in csv_files:
        table_name = os.path.splitext(os.path.basename(file_path))[0]
        clean_path = file_path.replace("\\", "/")
        print(f"Đang nạp bảng [{table_name}]...")
        con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM read_csv_auto('{clean_path}')")
        count = con.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        print(f"  -> Đã nạp thành công {table_name}: {count:,} dòng")

    join_sql = """
    CREATE OR REPLACE VIEW full_transactions AS
    SELECT 
        t.id AS transaction_id,
        t.date AS transaction_date,
        t.client_id,
        t.card_id,
        t.amount AS transaction_amount,
        t.use_chip AS transaction_use_chip,
        t.merchant_id,
        t.merchant_city,
        t.merchant_state,
        t.zip AS merchant_zip,
        t.mcc,
        t.errors AS transaction_errors,
        
        u.current_age AS user_current_age,
        u.retirement_age AS user_retirement_age,
        u.birth_year AS user_birth_year,
        u.birth_month AS user_birth_month,
        u.gender AS user_gender,
        u.address AS user_address,
        u.latitude AS user_latitude,
        u.longitude AS user_longitude,
        u.per_capita_income AS user_per_capita_income,
        u.yearly_income AS user_yearly_income,
        u.total_debt AS user_total_debt,
        u.credit_score AS user_credit_score,
        u.num_credit_cards AS user_num_credit_cards,
        
        c.card_brand,
        c.card_type,
        c.card_number,
        c.expires AS card_expires,
        c.cvv AS card_cvv,
        c.has_chip AS card_has_chip,
        c.num_cards_issued AS card_num_cards_issued,
        c.credit_limit AS card_credit_limit,
        c.acct_open_date AS card_acct_open_date,
        c.year_pin_last_changed AS card_year_pin_last_changed,
        
        m.Description AS mcc_description

    FROM transactions_data t
    LEFT JOIN users_data u ON t.client_id = u.id
    LEFT JOIN cards_data c ON t.card_id = c.id
    LEFT JOIN mcc_codes m ON t.mcc = m.mcc_id;
    """

    print("\n=== TẠO VIEW VÀ BẢNG VẬT LÝ DỮ LIỆU ĐÃ JOIN ===")
    con.execute(join_sql)
    con.execute("CREATE OR REPLACE TABLE joined_banking_data AS SELECT * FROM full_transactions")
    
    joined_count = con.execute("SELECT COUNT(*) FROM joined_banking_data").fetchone()[0]
    print(f"-> Đã lưu bảng 'joined_banking_data' với tổng số {joined_count:,} bản ghi.")

    con.close()
    print(f"\n[HOÀN THÀNH] Đã tạo thành công {abs_db_path}\n")

if __name__ == "__main__":
    build_duckdb_database()
