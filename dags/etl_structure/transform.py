from datetime import datetime
import json
import pandas as pd

def transform_kurs_v2(input_path="raw_kurs_v2.json", output_path="clean_kurs_v2.csv"):
    print(f"Membaca data mentah dari '{input_path}'...")
    with open(input_path, "r", encoding="utf-8") as file:
        raw_data = json.load(file)

    # Pada Frankfurter v2, raw_data sudah berupa list of dictionaries:
    # [{"date": "2026-11-24", "base": "USD", "quote": "IDR", "rate": 15900.0}, ...]
    df = pd.DataFrame(raw_data)

    # Pastikan tidak ada nilai kosong dan duplikat kombinasi tanggal + mata uang tujuan
    df.dropna(inplace=True)
    df.drop_duplicates(subset=["date", "quote"], inplace=True)

    # Ambil patokan kurs USD ke IDR pada setiap tanggal untuk konversi silang ke Rupiah
    idr_per_tanggal = df[df["quote"] == "IDR"].set_index("date")["rate"].to_dict()

    def hitung_ke_idr(row):
        usd_to_idr = float(idr_per_tanggal.get(row["date"], 1.0))
        rate = float(row["rate"])
        if row["quote"] == "IDR":
            return round(rate, 2)
        return round(usd_to_idr / rate, 2)

    df["nilai_dalam_idr"] = df.apply(hitung_ke_idr, axis=1)

    # Urutkan berdasarkan mata uang dan tanggal untuk menghitung selisih kenaikan/penurunan harian
    df.sort_values(by=["quote", "date"], ascending=[True, True], inplace=True)
    df["selisih_harian_idr"] = df.groupby("quote")["nilai_dalam_idr"].diff().fillna(0.0).round(2)

    # Ubah nama kolom ke Bahasa Indonesia agar sesuai skema tabel database
    df.rename(columns={
        "date": "tanggal_kurs",
        "base": "mata_uang_asal",
        "quote": "mata_uang_tujuan",
        "rate": "nilai_kurs"
    }, inplace=True)

    df["nilai_kurs"] = df["nilai_kurs"].round(4)
    df["extracted_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Susun urutan kolom akhir
    kolom_akhir = [
        "tanggal_kurs",
        "mata_uang_asal",
        "mata_uang_tujuan",
        "nilai_kurs",
        "nilai_dalam_idr",
        "selisih_harian_idr",
        "extracted_at"
    ]
    df = df[kolom_akhir]

    # Simpan hasil bersih ke file CSV
    df.to_csv(output_path, index=False)
    print(f"[TRANSFORM SUKSES] {len(df)} baris data bersih disimpan ke '{output_path}'.")
    print(df.head(10).to_string(index=False))
    return output_path

# Pengujian mandiri: python transform.py
if __name__ == "__main__":
    transform_kurs_v2()
