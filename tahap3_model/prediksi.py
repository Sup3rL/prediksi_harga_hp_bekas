"""Prediksi harga smartphone bekas dengan model terbaik (output/model_terbaik.joblib).

Cukup isi nama model + storage; spesifikasi lain (layar, kamera, baterai, prosesor, tanggal rilis)
diambil otomatis dari specs_lookup.csv. Kondisi yang tidak diisi = "Tidak Disebutkan".

Contoh (jalankan dari folder tahap3_model/):
  ../tahap2_data/.venv/bin/python prediksi.py "iPhone 13" --storage 128
  ../tahap2_data/.venv/bin/python prediksi.py "Galaxy A55" --storage 256 --ram 8 --layar Lecet --garansi "Resmi Habis"
  ../tahap2_data/.venv/bin/python prediksi.py "iPhone 11" --storage 64 --bh 82 --rusak kamera --kelengkapan Batangan
  ../tahap2_data/.venv/bin/python prediksi.py --cari redmi        # cari nama model yang tersedia
"""
import argparse, difflib, sys, warnings
from datetime import date
from pathlib import Path
import joblib, pandas as pd

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parent
SPEC = pd.read_csv(BASE.parent / "tahap2_data" / "data" / "3_final" / "specs_lookup.csv")
MODEL = joblib.load(BASE / "output" / "model_terbaik.joblib")

PILIHAN = {
    "keseluruhan": ["Like New", "Baik", "Cukup", "Buruk", "Tidak Disebutkan"],
    "layar": ["Mulus", "Lecet", "Cacat Tampilan", "Retak", "Tidak Disebutkan"],
    "bodi": ["Mulus", "Lecet", "Cacat (Dent/Retak)", "Tidak Disebutkan"],
    "kelengkapan": ["Fullset", "Unit + Aksesoris", "Batangan", "Tidak Disebutkan"],
    "garansi": ["Resmi Aktif", "Resmi Habis", "Resmi (masa tidak disebut)", "Inter/Distributor",
                "Garansi Toko", "Tidak Disebutkan"],
}
RUSAK = ["layar", "kamera", "sinyal", "biometrik", "air", "lain"]


def prediksi(model, storage_gb, ram_gb=None, provinsi="Jakarta D.K.I.", keseluruhan="Tidak Disebutkan",
             layar="Tidak Disebutkan", bodi="Tidak Disebutkan", kelengkapan="Tidak Disebutkan",
             garansi="Tidak Disebutkan", bh=None, rusak=(), servis=False, mati_total=False, tanggal=None):
    """Kembalikan prediksi harga (Rp, int) untuk satu unit."""
    hit = SPEC[SPEC.model.str.lower() == model.lower()]
    if hit.empty:
        saran = difflib.get_close_matches(model, SPEC.model.tolist(), n=5, cutoff=0.5)
        raise ValueError(f"Model '{model}' tidak ada di specs_lookup.csv. Mungkin maksudnya: {saran}")
    s = hit.iloc[0]
    tgl = pd.Timestamp(tanggal or date.today())
    rilis = pd.Timestamp(int(s.tahun_rilis), int(s.bulan_rilis) if pd.notna(s.bulan_rilis) else 6, 1)
    rusak = set(rusak)
    row = {
        "ram_gb": ram_gb if ram_gb is not None else s.ram_default_gb,
        "storage_gb": storage_gb, "usia_bulan": round((tgl - rilis).days / 30.44),
        "layar_inch": s.layar_inch, "kamera_mp": s.kamera_mp, "baterai_mah": s.baterai_mah,
        "merek": s.merek_spek, "prosesor_tier": s.prosesor_tier, "provinsi": provinsi,
        "battery_health_pct": bh,
        **{f"rsk_{k}": int(k in rusak) for k in RUSAK},
        "pernah_servis": int(servis), "flag_mati_total": int(mati_total),
        "kondisi_keseluruhan": keseluruhan, "kondisi_layar": layar, "kondisi_bodi": bodi,
        "kerusakan_hardware": "Ada" if rusak else ("Tidak Ada" if keseluruhan != "Tidak Disebutkan" else "Tidak Disebutkan"),
        "kelengkapan": kelengkapan, "status_garansi": garansi,
    }
    X = pd.DataFrame([row]).astype({"ram_gb": float, "storage_gb": float, "battery_health_pct": float})
    return int(round(MODEL.predict(X)[0], -3)), row


def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Prediksi harga smartphone bekas (model Tahap 3)")
    p.add_argument("model", nargs="?", help='nama model persis seperti di specs_lookup.csv, mis. "iPhone 13"')
    p.add_argument("--cari", help="cari nama model yang tersedia (mis. --cari 'galaxy s2')")
    p.add_argument("--storage", type=float, help="storage dalam GB (wajib)")
    p.add_argument("--ram", type=float, help="RAM dalam GB (default: RAM standar model)")
    p.add_argument("--provinsi", default="Jakarta D.K.I.")
    p.add_argument("--keseluruhan", default="Tidak Disebutkan", choices=PILIHAN["keseluruhan"])
    p.add_argument("--layar", default="Tidak Disebutkan", choices=PILIHAN["layar"])
    p.add_argument("--bodi", default="Tidak Disebutkan", choices=PILIHAN["bodi"])
    p.add_argument("--kelengkapan", default="Tidak Disebutkan", choices=PILIHAN["kelengkapan"])
    p.add_argument("--garansi", default="Tidak Disebutkan", choices=PILIHAN["garansi"])
    p.add_argument("--bh", type=float, help="battery health dalam %% (mis. 85)")
    p.add_argument("--rusak", nargs="*", default=[], choices=RUSAK, help="komponen yang rusak")
    p.add_argument("--servis", action="store_true", help="pernah diservis / ganti part")
    p.add_argument("--mati-total", action="store_true")
    a = p.parse_args()

    if a.cari:
        m = SPEC[SPEC.model.str.contains(a.cari, case=False, regex=False)].model.tolist()
        print("\n".join(m) if m else "tidak ditemukan"); sys.exit()
    if not a.model or a.storage is None:
        p.error('isi nama model dan --storage, mis.: prediksi.py "iPhone 13" --storage 128')
    try:
        harga, row = prediksi(a.model, a.storage, a.ram, a.provinsi, a.keseluruhan, a.layar, a.bodi,
                              a.kelengkapan, a.garansi, a.bh, a.rusak, a.servis, a.mati_total)
    except ValueError as e:
        sys.exit(str(e))
    print(f"\n{a.model} {row['ram_gb']:.0f}/{a.storage:.0f} GB | usia {row['usia_bulan']} bulan | "
          f"{row['prosesor_tier']} | {a.provinsi}")
    print(f"Prediksi harga: {rp(harga)}")
    print(f"(rata-rata meleset ±22% atau ±Rp0,93 jt pada data uji; rentang kasar {rp(round(harga*0.78, -3))} – {rp(round(harga*1.22, -3))})")
