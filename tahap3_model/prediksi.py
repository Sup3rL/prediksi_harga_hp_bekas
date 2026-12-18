"""Prediksi harga smartphone bekas dengan model hasil Tahap 3.

Cukup isi nama model + storage; spesifikasi lain (layar, kamera, baterai, prosesor, tanggal rilis)
diambil otomatis dari specs_lookup.csv. Kondisi yang tidak diisi = "Tidak Disebutkan".

Pilihan model (6 model tersimpan di output/model/):
  --algoritma xgb | gb | rf       XGBoost (default, terbaik) | Gradient Boosting | Random Forest
  --fitur lengkap | spek          Spesifikasi + Kondisi (default) | Spesifikasi saja (opsi kondisi diabaikan)
  --bandingkan                    tampilkan prediksi keenam model sekaligus

Contoh (jalankan dari folder tahap3_model/):
  python prediksi.py "iPhone 13" --storage 128
  python prediksi.py "iPhone 13" --storage 128 --algoritma rf
  python prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --bandingkan
  python prediksi.py --cari redmi        # cari nama model yang tersedia
"""
import argparse, difflib, sys, warnings
from datetime import date
from pathlib import Path
import joblib, pandas as pd

warnings.filterwarnings("ignore")
BASE = Path(__file__).resolve().parent
SPEC = pd.read_csv(BASE.parent / "tahap2_data" / "data" / "3_final" / "specs_lookup.csv")
MODEL_DIR = BASE / "output" / "model"
METRIK = pd.read_csv(BASE / "output" / "hasil_metrik.csv")

ALGO = {"xgb": "XGBoost", "gb": "Gradient Boosting", "rf": "Random Forest"}
FITUR = {"lengkap": "Spesifikasi + Kondisi", "spek": "Spesifikasi saja"}
PILIHAN = {
    "keseluruhan": ["Like New", "Baik", "Cukup", "Buruk", "Tidak Disebutkan"],
    "layar": ["Mulus", "Lecet", "Cacat Tampilan", "Retak", "Tidak Disebutkan"],
    "bodi": ["Mulus", "Lecet", "Cacat (Dent/Retak)", "Tidak Disebutkan"],
    "kelengkapan": ["Fullset", "Unit + Aksesoris", "Batangan", "Tidak Disebutkan"],
    "garansi": ["Resmi Aktif", "Resmi Habis", "Resmi (masa tidak disebut)", "Inter/Distributor",
                "Garansi Toko", "Tidak Disebutkan"],
}
RUSAK = ["layar", "kamera", "sinyal", "biometrik", "air", "lain"]
_cache = {}


def muat_model(algoritma="xgb", fitur="lengkap"):
    key = f"{algoritma}_{fitur}"
    if key not in _cache:
        _cache[key] = joblib.load(MODEL_DIR / f"{key}.joblib")
    return _cache[key]


def metrik(algoritma, fitur):
    r = METRIK[(METRIK.model == ALGO[algoritma]) & (METRIK.fitur == FITUR[fitur])].iloc[0]
    return r.MAE, r.MAPE_pct, r.R2


def buat_fitur(model, storage_gb, ram_gb=None, provinsi="Jakarta D.K.I.", keseluruhan="Tidak Disebutkan",
               layar="Tidak Disebutkan", bodi="Tidak Disebutkan", kelengkapan="Tidak Disebutkan",
               garansi="Tidak Disebutkan", bh=None, rusak=(), servis=False, mati_total=False, tanggal=None):
    """Susun satu baris fitur (spesifikasi diambil dari specs_lookup.csv)."""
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
    return X, row


def prediksi(model, storage_gb, algoritma="xgb", fitur="lengkap", **kondisi):
    """Kembalikan (harga Rp, baris fitur). algoritma: xgb/gb/rf; fitur: lengkap/spek."""
    X, row = buat_fitur(model, storage_gb, **kondisi)
    return int(round(muat_model(algoritma, fitur).predict(X)[0], -3)), row


def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description="Prediksi harga smartphone bekas (model Tahap 3)")
    p.add_argument("model", nargs="?", help='nama model persis seperti di specs_lookup.csv, mis. "iPhone 13"')
    p.add_argument("--cari", help="cari nama model yang tersedia (mis. --cari 'galaxy s2')")
    p.add_argument("--storage", type=float, help="storage dalam GB (wajib)")
    p.add_argument("--algoritma", default="xgb", choices=list(ALGO), help="xgb (default) | gb | rf")
    p.add_argument("--fitur", default="lengkap", choices=list(FITUR), help="lengkap (default) | spek")
    p.add_argument("--bandingkan", action="store_true", help="tampilkan prediksi keenam model")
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
    kondisi = dict(ram_gb=a.ram, provinsi=a.provinsi, keseluruhan=a.keseluruhan, layar=a.layar, bodi=a.bodi,
                   kelengkapan=a.kelengkapan, garansi=a.garansi, bh=a.bh, rusak=a.rusak, servis=a.servis,
                   mati_total=a.mati_total)
    try:
        X, row = buat_fitur(a.model, a.storage, **kondisi)
    except ValueError as e:
        sys.exit(str(e))
    print(f"\n{a.model} {row['ram_gb']:.0f}/{a.storage:.0f} GB | usia {row['usia_bulan']} bulan | "
          f"{row['prosesor_tier']} | {a.provinsi}")
    ada_kondisi = any(v not in (None, "Tidak Disebutkan", [], False) for k, v in kondisi.items()
                      if k not in ("ram_gb", "provinsi"))

    if a.bandingkan:
        print(f"\n{'Algoritma':18s} {'Spesifikasi saja':>17s} {'Spek + Kondisi':>17s}   (MAE uji, set lengkap)")
        for k, nama in ALGO.items():
            hs = muat_model(k, "spek").predict(X)[0]
            hl = muat_model(k, "lengkap").predict(X)[0]
            tanda = "  <- terbaik" if k == "xgb" else ""
            print(f"{nama:18s} {rp(round(hs, -3)):>17s} {rp(round(hl, -3)):>17s}   ({rp(metrik(k, 'lengkap')[0])}){tanda}")
        if not ada_kondisi:
            print("\nCatatan: tidak ada kondisi yang diisi, jadi kolom 'Spek + Kondisi' memakai 'Tidak Disebutkan'.")
        sys.exit()

    if a.fitur == "spek" and ada_kondisi:
        print("Catatan: --fitur spek tidak memakai informasi kondisi; opsi kondisi yang diisi diabaikan.")
    harga = int(round(muat_model(a.algoritma, a.fitur).predict(X)[0], -3))
    mae, mape, r2 = metrik(a.algoritma, a.fitur)
    print(f"Model: {ALGO[a.algoritma]} – {FITUR[a.fitur]}" + ("  (model terbaik)" if (a.algoritma, a.fitur) == ("xgb", "lengkap") else ""))
    print(f"Prediksi harga: {rp(harga)}")
    print(f"(pada data uji model ini meleset rata-rata ±{mape:.0f}% / ±{rp(round(mae, -3))}, R² {r2:.3f}; "
          f"rentang kasar {rp(round(harga*(1-mape/100), -3))} – {rp(round(harga*(1+mape/100), -3))})")
