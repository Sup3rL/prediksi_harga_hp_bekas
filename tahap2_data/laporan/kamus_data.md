# Kamus Data – Dataset Harga Smartphone Bekas (Tahap 2)

**Sumber data:** iklan smartphone bekas pada marketplace OLX Indonesia (cakupan nasional),
diamati langsung oleh peneliti melalui peramban (data primer, metode observasi).
**Cakupan merek:** Samsung, Apple, Xiaomi (termasuk Redmi & POCO), Oppo, Vivo.
**Unit analisis:** satu baris = satu iklan aktif pada tanggal pengambilan.
**Etika:** hanya konten iklan publik; nama penjual, ID penjual, dan nomor telepon **tidak** disimpan.

## A. Metadata iklan
| Kolom | Tipe | Keterangan |
|---|---|---|
| `id` | teks | `OLX-<id iklan>`; kunci unik |
| `platform` | kategori | OLX / Tokopedia / Shopee |
| `tgl_ambil` | tanggal | tanggal data diamati |
| `tgl_posting` | tanggal | tanggal iklan pertama kali dipasang |
| `provinsi`, `kota` | kategori | lokasi iklan (level provinsi & kota/kabupaten) |
| `judul`, `deskripsi` | teks | teks asli iklan (hanya di `dataset_raw.csv`) |

## B. Variabel target
| Kolom | Tipe | Keterangan |
|---|---|---|
| `harga` | numerik (IDR) | harga penawaran pada iklan. Disaring 300.000–40.000.000 |

## C. Spesifikasi teknis
| Kolom | Tipe | Sumber | Keterangan |
|---|---|---|---|
| `merek` | kategori | judul iklan (fallback: field merek OLX) | 5 merek |
| `model` | kategori | regex judul/deskripsi → nama kanonik | mis. "Galaxy S23 Ultra", "iPhone 13 Pro Max" |
| `ram_gb` | numerik | iklan; bila tidak ada → spek resmi (hanya model dengan 1 varian RAM) | lihat `ram_sumber` |
| `ram_sumber` | kategori | – | iklan / spek resmi / Tidak Disebutkan |
| `storage_gb` | numerik | iklan (pola "8/256", "256GB") | kapasitas penyimpanan |
| `tahun_rilis` | numerik | `specs_lookup.csv` | tahun rilis global model |
| `usia_bulan` | numerik | dihitung | (tgl_ambil − tanggal rilis) / 30,44 hari |
| `layar_inch` | numerik | spek resmi | ukuran layar (inci) |
| `kamera_mp` | numerik | spek resmi | resolusi kamera utama (MP) |
| `baterai_mah` | numerik | spek resmi | kapasitas baterai (mAh) |
| `prosesor` | kategori | spek resmi | nama chipset |
| `prosesor_tier` | ordinal | dari nama chipset | Entry < Mid < Upper-Mid < Flagship |

## D. Kondisi fisik (ekstraksi rule-based dari judul + deskripsi)
Nilai **"Tidak Disebutkan"** = penjual tidak menyebut atribut tersebut (bukan berarti baik/buruk).
Tidak ada imputasi pada tahap ini — imputasi di-fit pada data latih di Tahap 3.

| Kolom | Tipe | Kategori | Contoh kata kunci |
|---|---|---|---|
| `kondisi_keseluruhan` | ordinal | Like New > Baik > Cukup > Buruk; Tidak Disebutkan | like new, 99%, mulus, normal, lecet, minus |
| `kondisi_layar` | kategori | Mulus, Lecet, Cacat Tampilan, Retak, Tidak Disebutkan | shadow, burn in, green line, tompel, retak |
| `kondisi_bodi` | kategori | Mulus, Lecet, Cacat (Dent/Retak), Tidak Disebutkan | dent, penyok, backdoor retak, lecet |
| `battery_health_pct` | numerik | 50–100, NaN bila tidak disebut | "BH 87%", "battery health 90%" |
| `kerusakan_hardware` | kategori | Ada, Tidak Ada, Tidak Disebutkan | gabungan flag di bawah |
| `rsk_layar` | biner | 1 = layar retak / cacat tampilan | |
| `rsk_kamera` | biner | kamera rusak/blur/jamur | |
| `rsk_sinyal` | biner | sinyal hilang, IMEI terblokir, wifi only | |
| `rsk_biometrik` | biner | Face ID / fingerprint / True Tone mati | |
| `rsk_air` | biner | kena air / water damage | |
| `rsk_lain` | biner | speaker, mic, tombol, port cas, baterai kembung, dll. | |
| `pernah_servis` | biner | pernah ganti LCD/baterai, LCD non-ori | |
| `kelengkapan` | kategori | Fullset, Unit + Aksesoris, Batangan, Tidak Disebutkan | fullset, dus book, batangan, unit only |
| `status_garansi` | kategori | Resmi Aktif, Resmi Habis, Resmi (masa tidak disebut), Inter/Distributor, Garansi Toko, Tidak Disebutkan | garansi on, sisa garansi, ex inter, iBox, SEIN |
| `flag_mati_total` | boolean | unit mati total / bootloop / kanibal | |

**Aturan negasi:** frasa seperti "no minus", "minus: tidak ada", "tidak ada shadow/garis/tompel",
"no dead pixel" dihapus sebelum pencocokan agar tidak terbaca sebagai cacat.

## E. Aturan pembersihan (normalize.py)
1. Duplikat ID dan repost (judul + harga + kota sama) dibuang.
2. Iklan berkondisi **Baru** dibuang (fokus penelitian: bekas).
3. Iklan mencari/membeli (WTB: "dibeli", "dicari", "cari …") dibuang.
4. Bukan unit smartphone (casing, LCD saja, tablet, jam tangan, TWS) dibuang.
5. Merek di luar 5 merek cakupan dibuang.
6. Model tidak teridentifikasi dari judul/deskripsi dibuang.
7. Harga < Rp300.000 atau > Rp40.000.000 dibuang.
8. Baris yang modelnya tidak ada di `specs_lookup.csv` tidak masuk `dataset_clean.csv`
   (daftar di `interim/model_tanpa_spek.csv`).

Semua baris yang dibuang beserta alasannya tercatat di `interim/dropped.csv`.

## F. Urutan menjalankan (dari folder `tahap2_data/`)
```bash
.venv/bin/python scripts/make_specs.py        # data/3_final/specs_lookup.csv
.venv/bin/python scripts/normalize.py         # data/2_interim/normalized.csv, dropped.csv
.venv/bin/python scripts/build_dataset.py     # data/3_final/dataset_*.csv, laporan/laporan_missing.md
.venv/bin/python scripts/validate.py sample   # validasi/validation_sample.xlsx (JANGAN dijalankan ulang setelah diisi!)
.venv/bin/python scripts/validate.py score    # validasi/laporan_validasi.md
```
