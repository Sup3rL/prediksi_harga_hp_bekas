# How to Use the Used-Smartphone Price Model

This guide explains how to get a price prediction from the models trained in Tahap 3. You give a phone model and storage size, plus any condition details you know. The script predicts its **asking price on OLX Indonesia**.

---

## 1. What you have

Tahap 3 trained **six models**: three algorithms, each with two feature sets.

| Code | Algorithm | Feature set | Test MAE | Test R² |
|---|---|---|---|---|
| `xgb` + `lengkap` **(default, best)** | XGBoost | Specs + condition | Rp931k | 0.871 |
| `xgb` + `spek` | XGBoost | Specs only | Rp928k | 0.878 |
| `gb` + `lengkap` | Gradient Boosting | Specs + condition | Rp1.006M | 0.840 |
| `gb` + `spek` | Gradient Boosting | Specs only | Rp968k | 0.863 |
| `rf` + `lengkap` | Random Forest (baseline) | Specs + condition | Rp1.092M | 0.840 |
| `rf` + `spek` | Random Forest (baseline) | Specs only | Rp953k | 0.874 |

MAE is the average prediction error on the 281 test phones. R² is the share of price variation the model explains (1.0 would be perfect).

**Which one to use:** the default (**XGBoost, specs + condition**) is the model named as best in the report. It also had the lowest cross-validation error. Use the others mainly to compare algorithms or feature sets.

### Files involved

```
tahap3_model/
├── prediksi.py                ← the script you run
├── how-to-use.md              ← this guide
└── output/
    ├── model/                 ← the 6 trained models
    │   ├── xgb_lengkap.joblib    (default)
    │   ├── xgb_spek.joblib
    │   ├── gb_lengkap.joblib
    │   ├── gb_spek.joblib
    │   ├── rf_lengkap.joblib
    │   └── rf_spek.joblib
    ├── model_terbaik.joblib   ← same as xgb_lengkap (kept for compatibility)
    └── hasil_metrik.csv       ← error figures shown in the output

tahap2_data/
├── .venv/                     ← Python environment with all libraries installed
└── data/3_final/specs_lookup.csv   ← spec table (384 phone models)
```

---

## 2. One-time setup per terminal session

**Step 1 – Open a terminal.**

**Step 2 – Go to the model folder.** Copy it exactly, including the quotes. The folder name `Artificial intelligence ` ends with a space.

```bash
cd "/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap3_model"
```

**Step 3 – Create a shortcut to the project's Python.** It lasts until you close the terminal.

```bash
PY="/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap2_data/.venv/bin/python"
```

> Always use this Python. Your system Python does not have scikit-learn and XGBoost installed, so `python prediksi.py` will fail with `ModuleNotFoundError: No module named 'joblib'`.

To check that the setup works:

```bash
"$PY" prediksi.py --help
```

You should see the list of options. If you do, you're ready.

---

## 3. Your first prediction

### Step 1 – Find the exact model name

The name must match the spec table **exactly** (capitalisation doesn't matter). Search first:

```bash
"$PY" prediksi.py --cari "iphone 13"
```

```
iPhone 13 Mini
iPhone 13
iPhone 13 Pro
iPhone 13 Pro Max
```

More search examples: `--cari "galaxy a5"`, `--cari "redmi note 13"`, `--cari reno`, `--cari "vivo y"`, `--cari poco`.

How names are written in the spec table:

| Brand | Example names |
|---|---|
| Apple | `iPhone 11`, `iPhone 13 Pro Max`, `iPhone SE`, `iPhone XR`, `iPhone Air` |
| Samsung | `Galaxy A55`, `Galaxy A05s`, `Galaxy S23 Ultra`, `Galaxy S24+`, `Galaxy Z Flip5`, `Galaxy Note 20` |
| Xiaomi | `Redmi Note 13`, `Redmi Note 13 Pro`, `Redmi 13C`, `POCO X6 Pro`, `Xiaomi 14T` |
| Oppo | `Oppo A78`, `Oppo A5S`, `Oppo Reno11 F`, `Oppo Find X5 Pro`, `Oppo F11` |
| Vivo | `Vivo Y17s`, `Vivo V29E`, `Vivo X200 Pro`, `Vivo Y36` |

### Step 2 – Predict

Give the model name in quotes and the storage in GB:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128
```

```
iPhone 13 4/128 GB | usia 64 bulan | Flagship | Jakarta D.K.I.
Model: XGBoost – Spesifikasi + Kondisi  (model terbaik)
Prediksi harga: Rp6.210.000
(pada data uji model ini meleset rata-rata ±22% / ±Rp931.000, R² 0.871; rentang kasar Rp4.816.000 – Rp7.604.000)
```

### Step 3 – Read the output

| Line | Meaning |
|---|---|
| `iPhone 13 4/128 GB \| usia 64 bulan \| Flagship \| Jakarta D.K.I.` | What the model used. RAM (4 GB), age (64 months since release) and processor tier (Flagship) were filled in from the spec table. Location defaults to Jakarta. |
| `Model: XGBoost – Spesifikasi + Kondisi` | Which of the six models made the prediction |
| `Prediksi harga: Rp6.210.000` | The predicted **asking price** |
| `meleset rata-rata ±22% / ±Rp931.000` | This model's average error on the test set |
| `rentang kasar Rp4.816.000 – Rp7.604.000` | A rough range: prediction ± the average % error. Read the prediction as "around Rp4.8–7.6 million". |

The range is a rule of thumb based on the average error, not a statistical confidence interval. Individual phones can be off by more, especially rare or very expensive models.

---

## 4. Adding phone details (all options)

Add any of these after `--storage`. **Anything you leave out is treated as "Tidak Disebutkan" (not mentioned)**, the same way the training data handled sellers who didn't describe something.

### Specs and location

| Option | Value | Default | Example |
|---|---|---|---|
| `--storage` | GB, **required** | – | `--storage 256` |
| `--ram` | GB | the model's standard RAM (blank if the model has several RAM versions) | `--ram 8` |
| `--provinsi` | province name, exactly as listed below | `"Jakarta D.K.I."` | `--provinsi "Jawa Barat"` |

Valid provinces (the ones seen in the training data):
`"Aceh D.I."`, `"Bali"`, `"Banten"`, `"Jakarta D.K.I."`, `"Jawa Barat"`, `"Jawa Tengah"`, `"Jawa Timur"`, `"Kalimantan Selatan"`, `"Lampung"`, `"Riau"`, `"Sulawesi Selatan"`, `"Sumatra Barat"`, `"Sumatra Selatan"`, `"Sumatra Utara"`, `"Yogyakarta D.I."`.
Any other province is accepted but treated as unknown.

### Physical condition

| Option | Allowed values | Meaning |
|---|---|---|
| `--keseluruhan` | `"Like New"`, `Baik`, `Cukup`, `Buruk` | overall condition |
| `--layar` | `Mulus`, `Lecet`, `"Cacat Tampilan"`, `Retak` | screen: flawless / scratched / display defect (lines, shadow, burn-in) / cracked |
| `--bodi` | `Mulus`, `Lecet`, `"Cacat (Dent/Retak)"` | body: flawless / scratched / dented or cracked |
| `--kelengkapan` | `Fullset`, `"Unit + Aksesoris"`, `Batangan` | full box / phone + some accessories / phone only |
| `--garansi` | `"Resmi Aktif"`, `"Resmi Habis"`, `"Resmi (masa tidak disebut)"`, `"Inter/Distributor"`, `"Garansi Toko"` | official warranty active / official expired / official, period unknown / international or distributor unit / shop warranty |
| `--bh` | number 50–100 | battery health in %, e.g. `--bh 87` |
| `--rusak` | one or more of `layar kamera sinyal biometrik air lain` | broken parts: screen, camera, signal, fingerprint/Face ID, water damage, other |
| `--servis` | (no value) | the phone has been repaired or had parts replaced |
| `--mati-total` | (no value) | the phone doesn't turn on at all |

Rules for typing values:
- **Values are case-sensitive.** `"Like New"` works; `"like new"` gives an `invalid choice` error.
- **Values with spaces must be in quotes:** `"Like New"`, `"Resmi Aktif"`, `"Unit + Aksesoris"`.
- **`--rusak` takes several values separated by spaces:** `--rusak layar kamera`.
- If you use `--rusak`, hardware damage is automatically set to "Ada" (present).

### Examples

```bash
# Like-new iPhone with box and active official warranty
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --kelengkapan Fullset --garansi "Resmi Aktif" --bh 92

# Samsung in Jawa Barat, cracked screen
"$PY" prediksi.py "Galaxy A55" --storage 256 --ram 8 --provinsi "Jawa Barat" --layar Retak --rusak layar

# Old iPhone, phone only, low battery, repaired before
"$PY" prediksi.py "iPhone 11" --storage 64 --kelengkapan Batangan --bh 79 --servis

# Xiaomi with broken camera and fingerprint, international unit
"$PY" prediksi.py "Redmi Note 13" --storage 256 --ram 8 --rusak kamera biometrik --garansi "Inter/Distributor"
```

---

## 5. Choosing a model

Two options select the model:

| Option | Values | Default |
|---|---|---|
| `--algoritma` | `xgb` (XGBoost), `gb` (Gradient Boosting), `rf` (Random Forest) | `xgb` |
| `--fitur` | `lengkap` (specs + condition), `spek` (specs only) | `lengkap` |

```bash
# Random Forest (the baseline from the report)
"$PY" prediksi.py "iPhone 13" --storage 128 --algoritma rf

# Gradient Boosting, specs only
"$PY" prediksi.py "iPhone 13" --storage 128 --algoritma gb --fitur spek
```

With `--fitur spek`, the model never saw condition data, so any condition options you give are **ignored**. The script prints a note saying so:

```
Catatan: --fitur spek tidak memakai informasi kondisi; opsi kondisi yang diisi diabaikan.
```

The error figures in the output always belong to the model you chose. For example, Random Forest reports ±25% / ±Rp1.092.000.

---

## 6. Comparing all six models at once

Add `--bandingkan` to run all six models on the same phone:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --garansi "Resmi Aktif" --bandingkan
```

```
Algoritma           Spesifikasi saja    Spek + Kondisi   (MAE uji, set lengkap)
XGBoost                  Rp6.632.000       Rp6.631.000   (Rp931.009)  <- terbaik
Gradient Boosting        Rp6.560.000       Rp6.616.000   (Rp1.006.127)
Random Forest            Rp6.075.000       Rp6.643.000   (Rp1.091.834)
```

How to read it:
- **Across a row:** how much adding condition changes that algorithm's prediction. For XGBoost it's Rp1,000 here, so condition barely matters. This matches the Tahap 3 finding that the condition sub-attributes did not lower the error.
- **Down a column:** how much the three algorithms disagree. Bigger disagreement means you should be less sure of any single prediction.

**Suggested demo for a presentation:** run `--bandingkan` twice for the same phone, once in good condition and once damaged, and show how little the price changes:

```bash
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan "Like New" --kelengkapan Fullset --bandingkan
"$PY" prediksi.py "iPhone 13" --storage 128 --keseluruhan Buruk --layar Retak --rusak layar kamera --bandingkan
```

---

## 7. Using the model from Python or a notebook

### One phone

Run Python from the `tahap3_model` folder, so that `prediksi.py` can be imported:

```python
from prediksi import prediksi

harga, fitur = prediksi("Galaxy A55", 256, ram_gb=8, keseluruhan="Baik")
print(harga)          # e.g. 3956000 (an int, in Rupiah)
print(fitur)          # dict of all features the model received

# choose a model
harga_rf, _ = prediksi("Galaxy A55", 256, algoritma="rf", fitur="spek")
```

Arguments of `prediksi()`:

| Argument | Type | Default |
|---|---|---|
| `model` | str, name from the spec table | required |
| `storage_gb` | number | required |
| `algoritma` | `"xgb"`, `"gb"`, `"rf"` | `"xgb"` |
| `fitur` | `"lengkap"`, `"spek"` | `"lengkap"` |
| `ram_gb` | number or `None` | `None` (standard RAM) |
| `provinsi` | str | `"Jakarta D.K.I."` |
| `keseluruhan`, `layar`, `bodi`, `kelengkapan`, `garansi` | str (same values as section 4) | `"Tidak Disebutkan"` |
| `bh` | number or `None` | `None` |
| `rusak` | list, e.g. `["layar", "kamera"]` | `[]` |
| `servis`, `mati_total` | bool | `False` |
| `tanggal` | date string, e.g. `"2026-06-01"` | today; used to compute the phone's age |

An unknown model name raises `ValueError` with suggested names.

### Many phones from a CSV file

Make a CSV, e.g. `daftar_hp.csv`:

```csv
model,storage_gb,keseluruhan,garansi
iPhone 13,128,Like New,Resmi Aktif
Galaxy A55,256,Baik,Tidak Disebutkan
Redmi Note 13,128,Cukup,Inter/Distributor
```

Then run this from `tahap3_model/` with `"$PY"`:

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

### Loading a model file directly (advanced)

```python
import joblib
model = joblib.load("output/model/xgb_lengkap.joblib")
harga = model.predict(X)   # X = DataFrame with the 24 feature columns
```

`X` must have exactly the columns the model was trained on: `ram_gb, storage_gb, usia_bulan, layar_inch, kamera_mp, baterai_mah, merek, prosesor_tier, provinsi, battery_health_pct, rsk_layar, rsk_kamera, rsk_sinyal, rsk_biometrik, rsk_air, rsk_lain, pernah_servis, flag_mati_total, kondisi_keseluruhan, kondisi_layar, kondisi_bodi, kerusakan_hardware, kelengkapan, status_garansi`. The `spek` models ignore the condition columns, but the columns must still exist. `prediksi.py` builds this table for you, so use it unless you need something special. The model handles the log-price transformation internally, so `predict` returns Rupiah directly.

---

## 8. Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `Model '...' tidak ada di specs_lookup.csv. Mungkin maksudnya: [...]` | The name doesn't match the spec table | Copy one of the suggested names, or use `--cari` |
| `isi nama model dan --storage` | `--storage` is missing | Add `--storage <GB>` |
| `invalid choice: 'like new'` | Wrong capitalisation or spelling | Use the exact values from section 4, e.g. `"Like New"` |
| `invalid choice: 'Like'` | A value with a space wasn't quoted | `--keseluruhan "Like New"` |
| `ModuleNotFoundError: No module named 'joblib'` (or `sklearn`, `xgboost`) | You used the system Python | Use `"$PY"` from section 2 |
| `No such file or directory: prediksi.py` | Wrong folder | Repeat section 2, step 2 |
| `FileNotFoundError: ... output/model/...` | Model files are missing | Rerun the notebook (section 10) |
| Output starts with `Catatan: --fitur spek ...` | You gave condition options with a specs-only model | Not an error. Use `--fitur lengkap` if you want condition to count. |

---

## 9. Limitations

- **It predicts asking prices, not sale prices.** The model learned from OLX listing prices, which are usually higher than what phones actually sell for.
- **The data covers December 2026.** Prices drift over time; the model doesn't know about later market changes. The phone's age is computed from today's date (or from `tanggal` in Python), so the same phone can get a different prediction on a later day. The change is not guaranteed to be downward, because tree models learn price–age patterns in steps rather than as a smooth curve.
- **It only covers phones in the spec table.** That's Samsung, Apple, Xiaomi, Oppo and Vivo, 384 models. Other brands (Realme, Infinix, etc.) won't work.
- **It is less reliable for rare and expensive phones.** Oppo Find X and foldables had few training examples, so the Oppo error was large.
- **Condition has only a small effect.** This is a finding of the research, not a bug: condition described in listing text added little beyond specs.
- **Condition labels in the training data were extracted automatically and not hand-validated**, so the condition effects the model learned may be noisy.

---

## 10. Retraining the models

If the dataset changes (for example, more data is collected), rebuild everything:

```bash
# 1. rebuild the dataset (from tahap2_data/)
cd "/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence /tahap2_data"
.venv/bin/python scripts/make_specs.py
.venv/bin/python scripts/normalize.py
.venv/bin/python scripts/build_dataset.py

# 2. retrain and save all 6 models (from tahap3_model/, takes about 2 minutes)
cd ../tahap3_model
../tahap2_data/.venv/bin/python build_notebook.py
../tahap2_data/.venv/bin/jupyter nbconvert --to notebook --execute --inplace tahap3_modelling.ipynb
```

`prediksi.py` automatically uses the new models and the new error figures. A harmless `RuntimeWarning: Unexpected value in sys.prefix` may appear when Python is called through a `../` path; ignore it.

To add a phone model that's missing from the spec table, add a line to the table inside `tahap2_data/scripts/make_specs.py` in the format `name|year|month|screen|camera_mp|battery_mah|chipset|default_ram`, then rerun step 1 (and step 2 if you want the new model's listings used in training).
