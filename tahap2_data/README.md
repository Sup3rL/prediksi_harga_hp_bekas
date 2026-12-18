# Tahap 2 – Dataset Harga Smartphone Bekas (OLX Indonesia)

```
tahap2_data/
├── data/
│   ├── 1_raw/          olx_raw.json  – hasil observasi mentah (2.518 iklan)
│   ├── 2_interim/      normalized.csv, dropped.csv (iklan dibuang + alasan), model_tanpa_spek.csv
│   └── 3_final/        dataset_clean.csv  ← DIPAKAI DI TAHAP 3 (1.402 baris)
│                       dataset_raw.csv (+ judul & deskripsi), specs_lookup.csv (spek resmi per model)
├── scripts/            make_specs → normalize → build_dataset → validate (+ extract_condition)
├── laporan/            kamus_data.md (kamus data & aturan), laporan_missing.md (missing values & sebaran)
├── validasi/           validation_sample.xlsx (150 baris untuk dicek manual) → laporan_validasi.md
└── .venv/              environment Python
```

Cara menjalankan ulang: lihat `laporan/kamus_data.md` bagian F.
