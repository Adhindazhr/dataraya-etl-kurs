import pandas as pd
from sqlalchemy import create_engine

def load_kurs_v2(input_path="clean_kurs_v2.csv"):
    print(f"Membaca data bersih dari '{input_path}'...")
    df = pd.read_csv(input_path)
    
    DB_USER = "root"
    DB_PASS = ""
    DB_HOST = "127.0.0.1"  # Nanti diganti IP Host Windows saat dipindah ke WSL2
    DB_PORT = "3306"
    DB_NAME = "db_etl_kurs"
    
    connection_url = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    engine = create_engine(connection_url)
    
    df.to_sql(
        name="riwayat_kurs_14hari",
        con=engine,
        if_exists="append",
        index=False
    )
    print(f"[LOAD SUKSES] {len(df)} baris berhasil disimpan ke tabel 'riwayat_kurs_14hari'.")

if __name__ == "__main__":
    load_kurs_v2()