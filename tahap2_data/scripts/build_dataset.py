"""Tahap 2 - langkah 3: gabungkan spesifikasi resmi + ekstraksi kondisi -> dataset final.

Input : interim/normalized.csv, specs_lookup.csv
Output: dataset_raw.csv (semua kolom termasuk teks), dataset_clean.csv (siap Tahap 3),
        laporan_missing.md, interim/model_tanpa_spek.csv
"""
from pathlib import Path

import numpy as np
import pandas as pd

from extract_condition import TD, ekstrak

BASE = Path(__file__).resolve().parent.parent
INTERIM = BASE / "data" / "2_interim"
FINAL = BASE / "data" / "3_final"
LAPORAN = BASE / "laporan"


def main():
    df = pd.read_csv(INTERIM / "normalized.csv")
    spec = pd.read_csv(FINAL / "specs_lookup.csv")

    # --- kondisi fisik dari teks
    kond = pd.DataFrame([ekstrak(j, d) for j, d in zip(df.judul.fillna(""), df.deskripsi.fillna(""))])
    df = pd.concat([df.reset_index(drop=True), kond], axis=1)

    # --- spesifikasi resmi per model
    df = df.merge(spec, on="model", how="left", suffixes=("", "_spek"))
    tanpa = df[df["tahun_rilis"].isna()]["model"].value_counts()
    tanpa.to_csv(INTERIM / "model_tanpa_spek.csv")

    # RAM: jika iklan tidak menyebut, pakai RAM bawaan model hanya bila model punya 1 varian RAM
    df["ram_sumber"] = np.where(df["ram_gb"].notna(), "iklan", np.where(df["ram_default_gb"].notna(), "spek resmi", TD))
    df["ram_gb"] = df["ram_gb"].fillna(df["ram_default_gb"])

    # usia perangkat (bulan) = tanggal pengambilan - tanggal rilis
    rilis = pd.to_datetime(df["tahun_rilis"].astype("Int64").astype(str) + "-" +
                           df["bulan_rilis"].fillna(6).astype(int).astype(str) + "-01", errors="coerce")
    ambil = pd.to_datetime(df["tgl_ambil"], errors="coerce")
    df["usia_bulan"] = ((ambil - rilis).dt.days / 30.44).round(0)

    df.to_csv(FINAL / "dataset_raw.csv", index=False)

    keep = ["id", "platform", "tgl_ambil", "tgl_posting", "provinsi", "kota",
            "merek", "model", "ram_gb", "ram_sumber", "storage_gb",
            "tahun_rilis", "usia_bulan", "layar_inch", "kamera_mp", "baterai_mah", "prosesor", "prosesor_tier",
            "harga_rilis_idr",
            "kondisi_keseluruhan", "kondisi_layar", "kondisi_bodi", "battery_health_pct", "kerusakan_hardware",
            "rsk_layar", "rsk_kamera", "rsk_sinyal", "rsk_biometrik", "rsk_air", "rsk_lain", "pernah_servis",
            "kelengkapan", "status_garansi", "flag_mati_total", "harga"]
    clean = df[df["tahun_rilis"].notna()][[c for c in keep if c in df.columns]]
    clean.to_csv(FINAL / "dataset_clean.csv", index=False)

    # --- laporan missing values (TD dihitung sebagai 'tidak disebut' terpisah dari NaN)
    rows = []
    for c in clean.columns:
        s = clean[c]
        rows.append((c, s.isna().mean() * 100, (s.astype(str) == TD).mean() * 100))
    rep = ["# Laporan Missing Values – dataset_clean.csv", "",
           f"Jumlah baris: **{len(clean)}**  |  Dibuang karena model tanpa spek: {len(df) - len(clean)}", "",
           "| Kolom | NaN (%) | 'Tidak Disebutkan' (%) |", "|---|---:|---:|"]
    rep += [f"| {c} | {a:.1f} | {b:.1f} |" for c, a, b in rows]
    rep += ["", "## Sebaran per merek", "", clean["merek"].value_counts().to_markdown(),
            "", "## Sebaran per platform", "", clean["platform"].value_counts().to_markdown()]
    for c in ["kondisi_keseluruhan", "kondisi_layar", "kondisi_bodi", "kerusakan_hardware", "kelengkapan", "status_garansi"]:
        rep += ["", f"## {c}", "", clean[c].value_counts().to_markdown()]
    rep += ["", "## Statistik harga (IDR)", "", clean["harga"].describe().round(0).to_markdown()]
    (LAPORAN / "laporan_missing.md").write_text("\n".join(rep), encoding="utf-8")

    print(f"dataset_clean: {len(clean)} baris, {clean.shape[1]} kolom")
    print(f"model tanpa spek: {len(tanpa)} model / {int(tanpa.sum())} baris")


if __name__ == "__main__":
    main()
