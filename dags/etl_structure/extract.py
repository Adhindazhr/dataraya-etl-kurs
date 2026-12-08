from datetime import datetime, timedelta
import json
import requests

def extract_kurs_v2(output_path="raw_kurs_v2.json"):
    # Hitung rentang 14 hari terakhir secara dinamis
    tanggal_akhir = datetime.now().date()
    tanggal_awal = tanggal_akhir - timedelta(days=14)
    
    # Endpoint Frankfurter API v2 menggunakan parameter base, quotes, from, dan to
    base_url = "https://api.frankfurter.dev/v2/rates"
    params = {
        "base": "USD",
        "quotes": "IDR,EUR,SGD,JPY,MYR",
        "from": tanggal_awal.strftime("%Y-%m-%d"),
        "to": tanggal_akhir.strftime("%Y-%m-%d")
    }
    
    print(f"Mengambil data kurs Frankfurter v2 dari {params['from']} s.d. {params['to']}...")
    response = requests.get(base_url, params=params, timeout=20)
    response.raise_for_status()
    
    data_mentah = response.json()
    
    # Simpan hasil JSON mentah ke file lokal
    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(data_mentah, file, indent=4)
        
    print(f"[EXTRACT SUKSES] Berhasil menarik {len(data_mentah)} record kurs ke '{output_path}'.")
    return data_mentah

# Pengujian mandiri di Windows: python extract.py
if __name__ == "__main__":
    extract_kurs_v2()