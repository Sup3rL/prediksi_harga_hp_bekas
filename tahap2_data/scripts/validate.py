"""Tahap 2 - langkah 4: validasi manual ekstraksi otomatis.

  python validate.py sample   -> buat validation_sample.xlsx (150 baris, stratified per merek)
  python validate.py score    -> hitung akurasi per kolom setelah kolom *_manual diisi

Cara mengisi: buka link iklan / baca kolom judul+deskripsi, lalu isi kolom *_manual
dengan nilai yang BENAR menurut Anda (pakai kategori yang sama). Biarkan kosong = setuju
dengan nilai otomatis.
"""
import sys
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
FIELDS = ["model", "ram_gb", "storage_gb", "kondisi_keseluruhan", "kondisi_layar", "kondisi_bodi",
          "battery_health_pct", "kerusakan_hardware", "kelengkapan", "status_garansi"]
OUT = BASE / "validasi" / "validation_sample.xlsx"


def sample(n=150, seed=42):
    df = pd.read_csv(BASE / "data" / "3_final" / "dataset_raw.csv")
    df = df[df["tahun_rilis"].notna()]
    per = max(1, n // df["merek"].nunique())
    s = (df.groupby("merek", group_keys=False)
           .apply(lambda g: g.sample(min(len(g), per), random_state=seed)))
    cols = ["id", "url", "judul", "deskripsi", "harga"]
    out = s[cols].copy()
    for f in FIELDS:
        out[f + "_auto"] = s[f]
        out[f + "_manual"] = ""
    with pd.ExcelWriter(OUT) as w:
        out.to_excel(w, index=False, sheet_name="validasi")
        pd.DataFrame({"kolom": ["kondisi_keseluruhan", "kondisi_layar", "kondisi_bodi", "kerusakan_hardware",
                                "kelengkapan", "status_garansi"],
                      "kategori": ["Like New | Baik | Cukup | Buruk | Tidak Disebutkan",
                                   "Mulus | Lecet | Cacat Tampilan | Retak | Tidak Disebutkan",
                                   "Mulus | Lecet | Cacat (Dent/Retak) | Tidak Disebutkan",
                                   "Ada | Tidak Ada | Tidak Disebutkan",
                                   "Fullset | Unit + Aksesoris | Batangan | Tidak Disebutkan",
                                   "Resmi Aktif | Resmi Habis | Resmi (masa tidak disebut) | Inter/Distributor | Garansi Toko | Tidak Disebutkan"]}
                     ).to_excel(w, index=False, sheet_name="kategori")
    print(f"{len(out)} baris -> {OUT}")


def score():
    df = pd.read_excel(OUT, sheet_name="validasi", dtype=str).fillna("")
    rows = []
    for f in FIELDS:
        auto = df[f + "_auto"].str.replace(r"\.0$", "", regex=True).str.strip()
        man = df[f + "_manual"].str.replace(r"\.0$", "", regex=True).str.strip()
        man = man.where(man != "", auto)  # kosong = setuju
        acc = (auto.str.lower() == man.str.lower()).mean() * 100
        rows.append((f, len(df), round(acc, 1), int((auto.str.lower() != man.str.lower()).sum())))
    res = pd.DataFrame(rows, columns=["kolom", "n", "akurasi_%", "jumlah_salah"])
    print(res.to_string(index=False))
    (BASE / "validasi" / "laporan_validasi.md").write_text(
        "# Validasi Ekstraksi Otomatis vs Pemeriksaan Manual\n\n" + res.to_markdown(index=False) +
        f"\n\nRata-rata akurasi: **{res['akurasi_%'].mean():.1f}%**\n", encoding="utf-8")


if __name__ == "__main__":
    {"sample": sample, "score": score}[sys.argv[1] if len(sys.argv) > 1 else "sample"]()
