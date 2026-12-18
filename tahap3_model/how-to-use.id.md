# Cara Menggunakan Model Prediksi Harga Smartphone Bekas

Panduan ini menjelaskan cara mendapatkan prediksi harga dari model yang dilatih pada Tahap 3. Anda cukup memasukkan nama model HP dan kapasitas storage, ditambah detail kondisi yang diketahui. Script akan memprediksi **harga yang dipasang penjual di OLX Indonesia**.

---

## 1. Yang tersedia

Tahap 3 melatih **enam model**: tiga algoritma, masing-masing dengan dua set fitur.

| Kode | Algoritma | Set fitur | MAE uji | R² uji |
|---|---|---|---|---|
| `xgb` + `lengkap` **(default, terbaik)** | XGBoost | Spesifikasi + kondisi | Rp931 rb | 0,871 |
| `xgb` + `spek` | XGBoost | Spesifikasi saja | Rp928 rb | 0,878 |
| `gb` + `lengkap` | Gradient Boosting | Spesifikasi + kondisi | Rp1,006 jt | 0,840 |
| `gb` + `spek` | Gradient Boosting | Spesifikasi saja | Rp968 rb | 0,863 |
| `rf` + `lengkap` | Random Forest (baseline) | Spesifikasi + kondisi | Rp1,092 jt | 0,840 |
| `rf` + `spek` | Random Forest (baseline) | Spesifikasi saja | Rp953 rb | 0,874 |

MAE adalah rata-rata selisih prediksi dengan harga asli pada 281 HP data uji. R² adalah proporsi variasi harga yang bisa dijelaskan model (1,0 berarti sempurna).

**Model mana yang dipakai:** model default (**XGBoost, spesifikasi + kondisi**) adalah model yang ditetapkan sebagai model terbaik di laporan. Model ini juga punya galat cross-validation paling kecil. Model lain terutama berguna untuk membandingkan algoritma atau set fitur.

### File yang terlibat

```
tahap3_model/
├── prediksi.py                ← script yang dijalankan
├── how-to-use.id.md           ← panduan ini
└── output/
    ├── model/                 ← 6 model hasil pelatihan
    │   ├── xgb_lengkap.joblib    (default)
    │   ├── xgb_spek.joblib
    │   ├── gb_lengkap.joblib
    │   ├── gb_spek.joblib
    │   ├── rf_lengkap.joblib
    │   └── rf_spek.joblib
    ├── model_terbaik.joblib   ← sama dengan xgb_lengkap (disimpan demi kompatibilitas)
    └── hasil_metrik.csv       ← angka galat yang ditampilkan di output

tahap2_data/
├── .venv/                     ← environment Python dengan semua library terpasang
└── data/3_final/specs_lookup.csv   ← tabel spesifikasi (384 model HP)
```

---

## 2. Persiapan (sekali per sesi terminal)

**Langkah 1 – Buka terminal.**

**Langkah 2 – Masuk ke folder model.** Salin persis, termasuk tanda kutipnya. Nama folder `Artificial intelligence ` diakhiri spasi.

```bash
cd "/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap3_model"
```

**Langkah 3 – Buat shortcut ke Python milik proyek.** Shortcut ini berlaku sampai terminal ditutup.

```bash
PY="/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap2_data/.venv/bin/python"
```

> Selalu gunakan Python ini. Python bawaan sistem tidak memiliki scikit-learn dan XGBoost, sehingga `python prediksi.py` akan gagal dengan `ModuleNotFoundError: No module named 'joblib'`.

Untuk memastikan persiapan berhasil:

```bash
"$PY" prediksi.py --help
```

Jika daftar opsi muncul, Anda siap memakai model.

---

## 3. Prediksi pertama

### Langkah 1 – Cari nama model yang tepat

Nama harus sama **persis** dengan yang ada di tabel spesifikasi (huruf besar/kecil tidak berpengaruh). Cari dulu:

```bash
"$PY" prediksi.py --cari "iphone 13"
```

```
iPhone 13 Mini
iPhone 13
iPhone 13 Pro
iPhone 13 Pro Max
```

Contoh pencarian lain: `--cari "galaxy a5"`, `--cari "redmi note 13"`, `--cari reno`, `--cari "vivo y"`, `--cari poco`.

Cara penulisan nama di tabel spesifikasi:

| Merek | Contoh nama |
|---|---|
| Apple | `iPhone 11`, `iPhone 13 Pro Max`, `iPhone SE`, `iPhone XR`, `iPhone Air` |
| Samsung | `Galaxy A55`, `Galaxy A05s`, `Galaxy S23 Ultra`, `Galaxy S24+`, `Galaxy Z Flip5`, `Galaxy Note 20` |
| Xiaomi | `Redmi Note 13`, `Redmi Note 13 Pro`, `Redmi 13C`, `POCO X6 Pro`, `Xiaomi 14T` |
| Oppo | `Oppo A78`, `Oppo A5S`, `Oppo Reno11 F`, `Oppo Find X5 Pro`, `Oppo F11` |
| Vivo | `Vivo Y17s`, `Vivo V29E`, `Vivo X200 Pro`, `Vivo Y36` |

### Langkah 2 – Jalankan prediksi

Tulis nama model di dalam tanda kutip dan storage dalam GB:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128
```

```
iPhone 13 4/128 GB | usia 64 bulan | Flagship | Jakarta D.K.I.
Model: XGBoost – Spesifikasi + Kondisi  (model terbaik)
Prediksi harga: Rp6.210.000
(pada data uji model ini meleset rata-rata ±22% / ±Rp931.000, R² 0.871; rentang kasar Rp4.816.000 – Rp7.604.000)
```

### Langkah 3 – Baca hasilnya

| Baris | Arti |
|---|---|
| `iPhone 13 4/128 GB \| usia 64 bulan \| Flagship \| Jakarta D.K.I.` | Data yang dipakai model. RAM (4 GB), usia (64 bulan sejak rilis), dan tier prosesor (Flagship) diisi otomatis dari tabel spesifikasi. Lokasi default-nya Jakarta. |
| `Model: XGBoost – Spesifikasi + Kondisi` | Model mana dari keenam model yang membuat prediksi |
| `Prediksi harga: Rp6.210.000` | Prediksi **harga pasang** (asking price) |
| `meleset rata-rata ±22% / ±Rp931.000` | Rata-rata galat model ini pada data uji |
| `rentang kasar Rp4.816.000 – Rp7.604.000` | Perkiraan rentang: prediksi ± rata-rata galat dalam persen. Baca prediksinya sebagai "sekitar Rp4,8–7,6 juta". |

Rentang ini hanya patokan kasar berdasarkan rata-rata galat, bukan selang kepercayaan statistik. HP tertentu bisa meleset lebih jauh, terutama model yang langka atau sangat mahal.

---

## 4. Menambahkan detail HP (semua opsi)

Tambahkan opsi berikut setelah `--storage`. **Opsi yang tidak diisi dianggap "Tidak Disebutkan"**, sama seperti perlakuan pada data latih ketika penjual tidak menjelaskan hal tersebut.

### Spesifikasi dan lokasi

| Opsi | Nilai | Default | Contoh |
|---|---|---|---|
| `--storage` | GB, **wajib** | – | `--storage 256` |
| `--ram` | GB | RAM standar model (kosong jika model punya beberapa varian RAM) | `--ram 8` |
| `--provinsi` | nama provinsi, persis seperti daftar di bawah | `"Jakarta D.K.I."` | `--provinsi "Jawa Barat"` |

Provinsi yang valid (yang muncul di data latih):
`"Aceh D.I."`, `"Bali"`, `"Banten"`, `"Jakarta D.K.I."`, `"Jawa Barat"`, `"Jawa Tengah"`, `"Jawa Timur"`, `"Kalimantan Selatan"`, `"Lampung"`, `"Riau"`, `"Sulawesi Selatan"`, `"Sumatra Barat"`, `"Sumatra Selatan"`, `"Sumatra Utara"`, `"Yogyakarta D.I."`.
Provinsi lain tetap diterima, tetapi diperlakukan sebagai tidak dikenal.

### Kondisi fisik

| Opsi | Nilai yang diperbolehkan | Arti |
|---|---|---|
| `--keseluruhan` | `"Like New"`, `Baik`, `Cukup`, `Buruk` | kondisi keseluruhan |
| `--layar` | `Mulus`, `Lecet`, `"Cacat Tampilan"`, `Retak` | layar: mulus / lecet / cacat tampilan (garis, shadow, burn-in) / retak |
| `--bodi` | `Mulus`, `Lecet`, `"Cacat (Dent/Retak)"` | bodi: mulus / lecet / penyok atau retak |
| `--kelengkapan` | `Fullset`, `"Unit + Aksesoris"`, `Batangan` | lengkap dengan dus / unit + sebagian aksesoris / unit saja |
| `--garansi` | `"Resmi Aktif"`, `"Resmi Habis"`, `"Resmi (masa tidak disebut)"`, `"Inter/Distributor"`, `"Garansi Toko"` | garansi resmi masih aktif / resmi sudah habis / resmi, masa tidak disebut / unit internasional atau distributor / garansi toko |
| `--bh` | angka 50–100 | battery health dalam %, misalnya `--bh 87` |
| `--rusak` | satu atau lebih dari `layar kamera sinyal biometrik air lain` | komponen rusak: layar, kamera, sinyal, sidik jari/Face ID, kena air, lainnya |
| `--servis` | (tanpa nilai) | HP pernah diservis atau ganti part |
| `--mati-total` | (tanpa nilai) | HP tidak bisa menyala sama sekali |

Aturan penulisan nilai:
- **Huruf besar/kecil berpengaruh.** `"Like New"` diterima; `"like new"` menghasilkan error `invalid choice`.
- **Nilai yang mengandung spasi harus diberi tanda kutip:** `"Like New"`, `"Resmi Aktif"`, `"Unit + Aksesoris"`.
- **`--rusak` bisa diisi beberapa nilai yang dipisah spasi:** `--rusak layar kamera`.
- Jika `--rusak` diisi, kerusakan hardware otomatis diset menjadi "Ada".

### Contoh

```bash
# iPhone seperti baru, fullset, garansi resmi masih aktif
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --kelengkapan Fullset --garansi "Resmi Aktif" --bh 92

# Samsung di Jawa Barat, layar retak
"$PY" prediksi.py "Galaxy A55" --storage 256 --ram 8 --provinsi "Jawa Barat" --layar Retak --rusak layar

# iPhone lama, batangan, baterai lemah, pernah diservis
"$PY" prediksi.py "iPhone 11" --storage 64 --kelengkapan Batangan --bh 79 --servis

# Xiaomi dengan kamera dan sidik jari rusak, unit internasional
"$PY" prediksi.py "Redmi Note 13" --storage 256 --ram 8 --rusak kamera biometrik --garansi "Inter/Distributor"
```

---

## 5. Memilih model

Ada dua opsi untuk memilih model:

| Opsi | Nilai | Default |
|---|---|---|
| `--algoritma` | `xgb` (XGBoost), `gb` (Gradient Boosting), `rf` (Random Forest) | `xgb` |
| `--fitur` | `lengkap` (spesifikasi + kondisi), `spek` (spesifikasi saja) | `lengkap` |

```bash
# Random Forest (baseline di laporan)
"$PY" prediksi.py "iPhone 13" --storage 128 --algoritma rf

# Gradient Boosting, spesifikasi saja
"$PY" prediksi.py "iPhone 13" --storage 128 --algoritma gb --fitur spek
```

Dengan `--fitur spek`, model tidak pernah melihat data kondisi, sehingga opsi kondisi yang diisi akan **diabaikan**. Script akan menampilkan catatan:

```
Catatan: --fitur spek tidak memakai informasi kondisi; opsi kondisi yang diisi diabaikan.
```

Angka galat di output selalu milik model yang dipilih. Misalnya, Random Forest menampilkan ±25% / ±Rp1.092.000.

---

## 6. Membandingkan keenam model sekaligus

Tambahkan `--bandingkan` untuk menjalankan keenam model pada HP yang sama:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --garansi "Resmi Aktif" --bandingkan
```

```
Algoritma           Spesifikasi saja    Spek + Kondisi   (MAE uji, set lengkap)
XGBoost                  Rp6.632.000       Rp6.631.000   (Rp931.009)  <- terbaik
Gradient Boosting        Rp6.560.000       Rp6.616.000   (Rp1.006.127)
Random Forest            Rp6.075.000       Rp6.643.000   (Rp1.091.834)
```

Cara membacanya:
- **Per baris:** seberapa besar penambahan kondisi mengubah prediksi algoritma tersebut. Untuk XGBoost di sini selisihnya hanya Rp1.000, jadi kondisi hampir tidak berpengaruh. Ini sesuai dengan temuan Tahap 3 bahwa sub-atribut kondisi tidak menurunkan galat.
- **Per kolom:** seberapa jauh ketiga algoritma berbeda pendapat. Makin besar perbedaannya, makin kurang yakin Anda sebaiknya terhadap satu prediksi saja.

**Saran demo untuk presentasi:** jalankan `--bandingkan` dua kali untuk HP yang sama, sekali dalam kondisi bagus dan sekali dalam kondisi rusak, lalu tunjukkan betapa kecil perubahan harganya:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --kelengkapan Fullset --bandingkan
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan Buruk --layar Retak --rusak layar kamera --bandingkan
```

---

## 7. Memakai model dari Python atau notebook

### Satu HP

Jalankan Python dari folder `tahap3_model` agar `prediksi.py` bisa di-import:

```python
from prediksi import prediksi

harga, fitur = prediksi("Galaxy A55", 256, ram_gb=8, keseluruhan="Baik")
print(harga)          # mis. 3956000 (int, dalam Rupiah)
print(fitur)          # dict berisi semua fitur yang diterima model

# memilih model
harga_rf, _ = prediksi("Galaxy A55", 256, algoritma="rf", fitur="spek")
```

Argumen `prediksi()`:

| Argumen | Tipe | Default |
|---|---|---|
| `model` | str, nama dari tabel spesifikasi | wajib |
| `storage_gb` | angka | wajib |
| `algoritma` | `"xgb"`, `"gb"`, `"rf"` | `"xgb"` |
| `fitur` | `"lengkap"`, `"spek"` | `"lengkap"` |
| `ram_gb` | angka atau `None` | `None` (RAM standar) |
| `provinsi` | str | `"Jakarta D.K.I."` |
| `keseluruhan`, `layar`, `bodi`, `kelengkapan`, `garansi` | str (nilai sama seperti bagian 4) | `"Tidak Disebutkan"` |
| `bh` | angka atau `None` | `None` |
| `rusak` | list, mis. `["layar", "kamera"]` | `[]` |
| `servis`, `mati_total` | bool | `False` |
| `tanggal` | string tanggal, mis. `"2026-06-01"` | hari ini; dipakai untuk menghitung usia HP |

Nama model yang tidak dikenal memunculkan `ValueError` beserta saran nama yang mirip.

### Banyak HP dari file CSV

Buat file CSV, misalnya `daftar_hp.csv`:

```csv
model,storage_gb,keseluruhan,garansi
iPhone 13,128,Like New,Resmi Aktif
Galaxy A55,256,Baik,Tidak Disebutkan
Redmi Note 13,128,Cukup,Inter/Distributor
```

Lalu jalankan kode ini dari `tahap3_model/` dengan `"$PY"`:

```python
import pandas as pd
from prediksi import prediksi

df = pd.read_csv("daftar_hp.csv")
df["prediksi_harga"] = [
    prediksi(r.model, r.storage_gb, keseluruhan=r.keseluruhan, garansi=r.garansi)[0]
    for r in df.itertuples()
]
df.to_csv("daftar_hp_dengan_prediksi.csv", index=False)
print(df)
```

### Memuat file model secara langsung (lanjutan)

```python
import joblib
model = joblib.load("output/model/xgb_lengkap.joblib")
harga = model.predict(X)   # X = DataFrame dengan 24 kolom fitur
```

`X` harus memiliki kolom yang persis sama dengan saat model dilatih: `ram_gb, storage_gb, usia_bulan, layar_inch, kamera_mp, baterai_mah, merek, prosesor_tier, provinsi, battery_health_pct, rsk_layar, rsk_kamera, rsk_sinyal, rsk_biometrik, rsk_air, rsk_lain, pernah_servis, flag_mati_total, kondisi_keseluruhan, kondisi_layar, kondisi_bodi, kerusakan_hardware, kelengkapan, status_garansi`. Model `spek` mengabaikan kolom kondisi, tetapi kolom tersebut tetap harus ada. `prediksi.py` sudah membuatkan tabel ini, jadi gunakan script tersebut kecuali ada kebutuhan khusus. Transformasi log harga ditangani di dalam model, sehingga `predict` langsung mengembalikan nilai dalam Rupiah.

---

## 8. Mengatasi masalah

| Pesan | Penyebab | Solusi |
|---|---|---|
| `Model '...' tidak ada di specs_lookup.csv. Mungkin maksudnya: [...]` | Nama tidak cocok dengan tabel spesifikasi | Salin salah satu nama yang disarankan, atau gunakan `--cari` |
| `isi nama model dan --storage` | `--storage` belum diisi | Tambahkan `--storage <GB>` |
| `invalid choice: 'like new'` | Huruf besar/kecil atau ejaan salah | Gunakan nilai persis dari bagian 4, mis. `"Like New"` |
| `invalid choice: 'Like'` | Nilai yang mengandung spasi tidak diberi tanda kutip | `--keseluruhan "Like New"` |
| `ModuleNotFoundError: No module named 'joblib'` (atau `sklearn`, `xgboost`) | Memakai Python bawaan sistem | Gunakan `"$PY"` dari bagian 2 |
| `No such file or directory: prediksi.py` | Berada di folder yang salah | Ulangi bagian 2, langkah 2 |
| `FileNotFoundError: ... output/model/...` | File model tidak ada | Jalankan ulang notebook (bagian 10) |
| Output diawali `Catatan: --fitur spek ...` | Opsi kondisi diisi pada model spesifikasi saja | Bukan error. Gunakan `--fitur lengkap` jika ingin kondisi ikut dihitung. |

---

## 9. Keterbatasan

- **Yang diprediksi adalah harga pasang, bukan harga terjual.** Model belajar dari harga iklan OLX, yang biasanya lebih tinggi daripada harga transaksi sebenarnya.
- **Data diambil pada Desember 2026.** Harga berubah seiring waktu, dan model tidak mengetahui perubahan pasar setelahnya. Usia HP dihitung dari tanggal hari ini (atau dari `tanggal` di Python), sehingga HP yang sama bisa mendapat prediksi berbeda di hari lain. Perubahannya belum tentu turun, karena model berbasis pohon mempelajari pola harga–usia secara bertingkat, bukan sebagai kurva yang mulus.
- **Hanya mencakup HP yang ada di tabel spesifikasi.** Yaitu Samsung, Apple, Xiaomi, Oppo, dan Vivo, total 384 model. Merek lain (Realme, Infinix, dll.) tidak bisa diprediksi.
- **Kurang andal untuk HP langka dan mahal.** Oppo Find X dan HP lipat hanya punya sedikit contoh di data latih, sehingga galat untuk Oppo besar.
- **Pengaruh kondisi kecil.** Ini temuan penelitian, bukan bug: kondisi yang ditulis di teks iklan hanya menambah sedikit informasi di luar spesifikasi.
- **Label kondisi di data latih diekstraksi secara otomatis dan tidak divalidasi manual**, sehingga efek kondisi yang dipelajari model bisa mengandung noise.

---

## 10. Melatih ulang model

Jika dataset berubah (misalnya ada data tambahan), bangun ulang semuanya:

```bash
# 1. bangun ulang dataset (dari tahap2_data/)
cd "/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap2_data"
.venv/bin/python scripts/make_specs.py
.venv/bin/python scripts/normalize.py
.venv/bin/python scripts/build_dataset.py

# 2. latih ulang dan simpan keenam model (dari tahap3_model/, sekitar 2 menit)
cd ../tahap3_model
../tahap2_data/.venv/bin/python build_notebook.py
../tahap2_data/.venv/bin/jupyter nbconvert --to notebook --execute --inplace tahap3_modelling.ipynb
```

`prediksi.py` otomatis memakai model dan angka galat yang baru. Peringatan `RuntimeWarning: Unexpected value in sys.prefix` bisa muncul saat Python dipanggil lewat path `../`; peringatan ini tidak berbahaya dan boleh diabaikan.

Untuk menambahkan model HP yang belum ada di tabel spesifikasi, tambahkan satu baris ke tabel di dalam `tahap2_data/scripts/make_specs.py` dengan format `nama|tahun|bulan|layar|kamera_mp|baterai_mah|chipset|ram_default`, lalu jalankan ulang langkah 1 (dan langkah 2 jika ingin iklan model baru tersebut ikut dipakai dalam pelatihan).
