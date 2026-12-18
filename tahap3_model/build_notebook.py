"""Bangun notebook Tahap 3 (tahap3_modelling.ipynb) dari sel-sel di bawah.

Jalankan dari folder tahap3_model/:
    ../tahap2_data/.venv/bin/python build_notebook.py
    ../tahap2_data/.venv/bin/jupyter nbconvert --to notebook --execute --inplace tahap3_modelling.ipynb
"""
import nbformat as nbf

C = []  # (jenis, isi)
md = lambda s: C.append(("md", s.strip("\n")))
code = lambda s: C.append(("code", s.strip("\n")))

md("""
# Tahap 3 – Pemodelan Prediksi Harga Smartphone Bekas

**Data:** `tahap2_data/data/3_final/dataset_clean.csv` (1.402 iklan OLX Indonesia, 5 merek).
**Target:** `harga` (harga penawaran, Rp).

Desain mengikuti Tahap 1:
1. **Train/Test Split 80:20** dilakukan *sebelum* preprocessing; imputasi & encoding di-fit hanya pada data latih (Pipeline) → bebas kebocoran data (Vabalas et al., 2019).
2. **Random Forest** (baseline) vs **Gradient Boosting** (pembanding utama) + **XGBoost** (opsional).
3. Metrik: **MAE, RMSE, R²** (pada skala Rupiah).
4. **Uji kontribusi sub-atribut kondisi fisik**: model *Spesifikasi saja* vs *Spesifikasi + Kondisi* (celah penelitian).
5. **Strategi missing values**: median (numerik), modus (`prosesor_tier`), kategori eksplisit "Tidak Disebutkan" (kondisi); dibandingkan untuk `battery_health_pct` (84% kosong).
6. **Learning curve** untuk menilai kecukupan ukuran sampel (Rajput et al., 2023).
""")

code("""
import warnings, json, time
warnings.filterwarnings("ignore")
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, RandomizedSearchCV, KFold, learning_curve, cross_validate
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.inspection import permutation_importance
from xgboost import XGBRegressor
import joblib

RS = 42
BASE = Path.cwd()
DATA = BASE.parent / "tahap2_data" / "data" / "3_final" / "dataset_clean.csv"
OUT = BASE / "output"; FIG = OUT / "gambar"
FIG.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False, "font.size": 10})
rp = lambda x: f"Rp{x:,.0f}".replace(",", ".")

df = pd.read_csv(DATA)
df["flag_mati_total"] = df["flag_mati_total"].astype(int)
print(df.shape)
""")

md("## 1. Pemilihan fitur")
code("""
SPEK_NUM = ["ram_gb", "storage_gb", "usia_bulan", "layar_inch", "kamera_mp", "baterai_mah"]
SPEK_CAT = ["merek", "prosesor_tier"]
LOKASI   = ["provinsi"]
KOND_NUM = ["battery_health_pct"]
KOND_BIN = ["rsk_layar", "rsk_kamera", "rsk_sinyal", "rsk_biometrik", "rsk_air", "rsk_lain",
            "pernah_servis", "flag_mati_total"]
KOND_CAT = ["kondisi_keseluruhan", "kondisi_layar", "kondisi_bodi", "kerusakan_hardware",
            "kelengkapan", "status_garansi"]
TARGET = "harga"
# Tidak dipakai: id, platform (semua OLX), tgl_* (usia sudah diwakili usia_bulan), ram_sumber (meta),
# tahun_rilis (redundan dg usia_bulan), model/prosesor/kota (kardinalitas tinggi -> diwakili merek/prosesor_tier/provinsi)

FITUR = {
    "Spesifikasi saja":     dict(num=SPEK_NUM, cat=SPEK_CAT + LOKASI, binr=[]),
    "Spesifikasi + Kondisi": dict(num=SPEK_NUM + KOND_NUM, cat=SPEK_CAT + LOKASI + KOND_CAT, binr=KOND_BIN),
}
ALL = SPEK_NUM + SPEK_CAT + LOKASI + KOND_NUM + KOND_BIN + KOND_CAT
pd.DataFrame({"tipe": df[ALL].dtypes.astype(str), "missing_%": (df[ALL].isna().mean() * 100).round(1)})
""")

md("## 2. Train/Test Split 80:20 (sebelum preprocessing apa pun)")
code("""
X, y = df[ALL], df[TARGET]
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=RS, stratify=df["merek"])
print(f"train = {len(X_tr)}, test = {len(X_te)}")
pd.DataFrame({"train": X_tr.merek.value_counts(), "test": X_te.merek.value_counts()})
""")

md("""
## 3. Preprocessing (di-fit hanya pada data latih)
- Numerik: imputasi **median** (+ indikator missing untuk `battery_health_pct`).
- `prosesor_tier`: imputasi **modus**. Kategori kondisi sudah memuat "Tidak Disebutkan" → tetap jadi kategori sendiri.
- Kategorikal → One-Hot Encoding.
- Target ditransformasi **log** saat latih (`TransformedTargetRegressor`) karena distribusi harga sangat menceng kanan (Rp300 rb – Rp31,9 jt); prediksi dikembalikan ke Rupiah sebelum dihitung MAE/RMSE/R².
""")
code("""
def make_pre(num, cat, binr, bh="median+indikator"):
    num_plain = [c for c in num if c != "battery_health_pct"]
    tf = [("num", SimpleImputer(strategy="median"), num_plain)]
    if "battery_health_pct" in num and bh != "drop":
        tf.append(("bh", SimpleImputer(strategy="median", add_indicator=(bh == "median+indikator")), ["battery_health_pct"]))
    tf.append(("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")),
                                ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), cat))
    if binr:
        tf.append(("bin", "passthrough", binr))
    return ColumnTransformer(tf, remainder="drop")

def make_model(est, fs, bh="median+indikator"):
    f = FITUR[fs]
    pipe = Pipeline([("pre", make_pre(f["num"], f["cat"], f["binr"], bh)), ("est", est)])
    return TransformedTargetRegressor(regressor=pipe, func=np.log1p, inverse_func=np.expm1)

def metrik(y_true, y_pred):
    return dict(MAE=mean_absolute_error(y_true, y_pred),
                RMSE=np.sqrt(mean_squared_error(y_true, y_pred)),
                R2=r2_score(y_true, y_pred),
                MAPE_pct=np.mean(np.abs(y_true - y_pred) / y_true) * 100)
""")

md("""
## 4. Hyperparameter tuning (RandomizedSearchCV, 5-fold CV **di dalam data latih saja**)
Setiap kombinasi model × set fitur di-tuning terpisah agar perbandingannya adil. Data uji tidak disentuh sampai evaluasi akhir.
""")
code("""
GRID = {
    "Random Forest": (RandomForestRegressor(random_state=RS, n_jobs=1), {
        "n_estimators": [300, 500, 800], "max_depth": [None, 10, 20, 30],
        "min_samples_leaf": [1, 2, 4], "max_features": [0.3, 0.5, "sqrt", 1.0]}),
    "Gradient Boosting": (GradientBoostingRegressor(random_state=RS), {
        "n_estimators": [200, 400, 700, 1000], "learning_rate": [0.02, 0.05, 0.1],
        "max_depth": [2, 3, 4, 5], "subsample": [0.7, 0.85, 1.0], "min_samples_leaf": [1, 3, 5, 10]}),
    "XGBoost": (XGBRegressor(random_state=RS, n_jobs=1, tree_method="hist"), {
        "n_estimators": [200, 400, 700, 1000], "learning_rate": [0.02, 0.05, 0.1],
        "max_depth": [3, 4, 5, 6], "subsample": [0.7, 0.85, 1.0], "colsample_bytree": [0.6, 0.8, 1.0],
        "reg_lambda": [0.5, 1, 5], "reg_alpha": [0, 0.1, 1]}),
}
CV = KFold(5, shuffle=True, random_state=RS)
hasil, best, pred = [], {}, {}
for fs in FITUR:
    for nama, (est, grid) in GRID.items():
        t = time.time()
        s = RandomizedSearchCV(make_model(est, fs), {f"regressor__est__{k}": v for k, v in grid.items()},
                               n_iter=25, cv=CV, scoring="neg_mean_absolute_error", n_jobs=-1, random_state=RS)
        s.fit(X_tr, y_tr)
        yp = s.best_estimator_.predict(X_te)
        best[(nama, fs)], pred[(nama, fs)] = s.best_estimator_, yp
        cv_sd = s.cv_results_["std_test_score"][s.best_index_]
        hasil.append(dict(model=nama, fitur=fs, CV_MAE=-s.best_score_, CV_MAE_sd=cv_sd, **metrik(y_te, yp),
                          params={k.split("__")[-1]: v for k, v in s.best_params_.items()}, detik=round(time.time() - t)))
        print(f"{nama:18s} | {fs:22s} | test MAE {rp(hasil[-1]['MAE'])} | R2 {hasil[-1]['R2']:.3f} | {hasil[-1]['detik']} s")
H = pd.DataFrame(hasil)
""")

md("## 5. Hasil pada data uji (20%)")
code("""
tab = H[["model", "fitur", "MAE", "RMSE", "R2", "MAPE_pct", "CV_MAE", "CV_MAE_sd"]].copy()
tab.to_csv(OUT / "hasil_metrik.csv", index=False)
H[["model", "fitur", "params"]].to_json(OUT / "hyperparameter_terbaik.json", orient="records", indent=1)
show = tab.copy()
for c in ["MAE", "RMSE", "CV_MAE", "CV_MAE_sd"]: show[c] = show[c].map(rp)
show["R2"] = show["R2"].round(3); show["MAPE_pct"] = show["MAPE_pct"].round(1)
show
""")

md("""
## 6. Kontribusi sub-atribut kondisi fisik (uji celah penelitian)
Selisih galat *Spesifikasi saja* − *Spesifikasi + Kondisi* pada data uji. Agar tidak bergantung pada satu split, dihitung **interval kepercayaan 95% dengan paired bootstrap** (2.000 resampling baris uji yang sama untuk kedua model).
""")
code("""
rng = np.random.default_rng(RS)
idx = rng.integers(0, len(y_te), size=(2000, len(y_te)))
yt = y_te.to_numpy()
abl = []
for nama in GRID:
    a, b = pred[(nama, "Spesifikasi saja")], pred[(nama, "Spesifikasi + Kondisi")]
    ea, eb = np.abs(yt - a), np.abs(yt - b)
    dmae = ea[idx].mean(1) - eb[idx].mean(1)
    drmse = np.sqrt(((yt - a)[idx] ** 2).mean(1)) - np.sqrt(((yt - b)[idx] ** 2).mean(1))
    ma, mb = mean_absolute_error(yt, a), mean_absolute_error(yt, b)
    ra, rb = np.sqrt(mean_squared_error(yt, a)), np.sqrt(mean_squared_error(yt, b))
    abl.append(dict(model=nama, MAE_spek=ma, MAE_spek_kondisi=mb, turun_MAE_pct=(ma - mb) / ma * 100,
                    CI95_dMAE=f"[{rp(np.percentile(dmae, 2.5))} ; {rp(np.percentile(dmae, 97.5))}]",
                    RMSE_spek=ra, RMSE_spek_kondisi=rb, turun_RMSE_pct=(ra - rb) / ra * 100,
                    CI95_dRMSE=f"[{rp(np.percentile(drmse, 2.5))} ; {rp(np.percentile(drmse, 97.5))}]",
                    P_kondisi_lebih_baik=(dmae > 0).mean()))
A = pd.DataFrame(abl); A.to_csv(OUT / "uji_kontribusi_kondisi.csv", index=False)
show = A.copy()
for c in ["MAE_spek", "MAE_spek_kondisi", "RMSE_spek", "RMSE_spek_kondisi"]: show[c] = show[c].map(rp)
for c in ["turun_MAE_pct", "turun_RMSE_pct"]: show[c] = show[c].round(1)
show
""")
code("""
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
for i, m in enumerate(["MAE", "RMSE"]):
    p = H.pivot(index="model", columns="fitur", values=m).loc[list(GRID)] / 1e6
    p[list(FITUR)].plot.bar(ax=ax[i], color=["#9aa5b1", "#2b6cb0"], rot=0, width=0.75)
    ax[i].set_title(f"{m} pada data uji (juta Rp, lebih kecil = lebih baik)"); ax[i].set_xlabel("")
    ax[i].legend(title="", fontsize=8)
    for c in ax[i].containers: ax[i].bar_label(c, fmt="%.2f", fontsize=8)
plt.tight_layout(); plt.savefig(FIG / "01_perbandingan_model.png"); plt.show()
""")

md("## 7. Model terbaik: prediksi vs aktual, galat per merek")
code("""
bk = H[H.fitur == "Spesifikasi + Kondisi"].sort_values("MAE").iloc[0]
BEST = (bk.model, "Spesifikasi + Kondisi"); yp = pred[BEST]
print("Model terbaik:", BEST[0], "| MAE", rp(bk.MAE), "| R2", round(bk.R2, 3))
joblib.dump(best[BEST], OUT / "model_terbaik.joblib")
# simpan keenam model agar bisa dipilih di prediksi.py
KODE = {"Random Forest": "rf", "Gradient Boosting": "gb", "XGBoost": "xgb",
        "Spesifikasi saja": "spek", "Spesifikasi + Kondisi": "lengkap"}
(OUT / "model").mkdir(exist_ok=True)
for (nama, fs), m in best.items():
    joblib.dump(m, OUT / "model" / f"{KODE[nama]}_{KODE[fs]}.joblib")

fig, ax = plt.subplots(figsize=(5, 5))
ax.scatter(y_te / 1e6, yp / 1e6, s=12, alpha=0.6, color="#2b6cb0")
lim = [0, max(y_te.max(), yp.max()) / 1e6 * 1.05]; ax.plot(lim, lim, "--", color="grey", lw=1)
ax.set(xlim=lim, ylim=lim, xlabel="Harga aktual (juta Rp)", ylabel="Harga prediksi (juta Rp)",
       title=f"{BEST[0]} – data uji (R² = {bk.R2:.3f})")
plt.tight_layout(); plt.savefig(FIG / "02_prediksi_vs_aktual.png"); plt.show()

pm = pd.DataFrame({"merek": X_te.merek, "aktual": y_te, "pred": yp})
per_merek = pm.groupby("merek").apply(lambda g: pd.Series(metrik(g.aktual, g.pred) | {"n": len(g)}))
per_merek.to_csv(OUT / "galat_per_merek.csv"); per_merek.round(3)
""")

md("## 8. Kepentingan fitur (permutation importance pada data uji, model terbaik)")
code("""
pi = permutation_importance(best[BEST], X_te, y_te, scoring="neg_mean_absolute_error",
                            n_repeats=10, random_state=RS, n_jobs=-1)
imp = pd.DataFrame({"fitur": X_te.columns, "kenaikan_MAE": pi.importances_mean, "sd": pi.importances_std})
imp["kelompok"] = np.where(imp.fitur.isin(KOND_NUM + KOND_BIN + KOND_CAT), "Kondisi fisik",
                   np.where(imp.fitur.isin(LOKASI), "Lokasi", "Spesifikasi"))
imp = imp.sort_values("kenaikan_MAE", ascending=False); imp.to_csv(OUT / "kepentingan_fitur.csv", index=False)
col = {"Spesifikasi": "#9aa5b1", "Kondisi fisik": "#2b6cb0", "Lokasi": "#d69e2e"}
t = imp.head(20).iloc[::-1]
fig, ax = plt.subplots(figsize=(7, 6))
ax.barh(t.fitur, t.kenaikan_MAE / 1e3, xerr=t.sd / 1e3, color=t.kelompok.map(col))
ax.set_xlabel("Kenaikan MAE jika fitur diacak (ribu Rp)"); ax.set_title(f"Kepentingan fitur – {BEST[0]}")
for k, c in col.items(): ax.barh([], [], color=c, label=k)
ax.legend(loc="lower right"); plt.tight_layout(); plt.savefig(FIG / "03_kepentingan_fitur.png"); plt.show()
imp.head(20).round(0)
""")

md("""
## 9. Strategi missing values untuk `battery_health_pct` (84% kosong)
Dibandingkan dengan 5-fold CV pada data latih (bukan data uji, agar data uji tidak dipakai untuk memilih metode), memakai model & hyperparameter terbaik.
""")
code("""
est_best = best[BEST].regressor.named_steps["est"]
ms = []
for bh in ["median", "median+indikator", "drop"]:
    m = make_model(est_best, "Spesifikasi + Kondisi", bh)
    cv = cross_validate(m, X_tr, y_tr, cv=CV, scoring=["neg_mean_absolute_error", "r2"], n_jobs=-1)
    ms.append(dict(strategi_BH=bh, CV_MAE=-cv["test_neg_mean_absolute_error"].mean(),
                   CV_MAE_sd=cv["test_neg_mean_absolute_error"].std(), CV_R2=cv["test_r2"].mean()))
M = pd.DataFrame(ms); M.to_csv(OUT / "strategi_missing_bh.csv", index=False)
M.assign(CV_MAE=M.CV_MAE.map(rp), CV_MAE_sd=M.CV_MAE_sd.map(rp), CV_R2=M.CV_R2.round(3))
""")

md("## 10. Learning curve (kecukupan ukuran sampel)")
code("""
sizes, tr_s, va_s = learning_curve(make_model(est_best, "Spesifikasi + Kondisi"), X_tr, y_tr,
                                   train_sizes=np.linspace(0.1, 1.0, 8), cv=CV,
                                   scoring="neg_mean_absolute_error", n_jobs=-1, shuffle=True, random_state=RS)
va, tr = -va_s / 1e6, -tr_s / 1e6
LC = pd.DataFrame({"n_latih": sizes, "MAE_validasi": va.mean(1), "sd": va.std(1), "MAE_latih": tr.mean(1)})
LC.to_csv(OUT / "learning_curve.csv", index=False)
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(sizes, va.mean(1), "o-", color="#2b6cb0", label="Validasi (5-fold CV)")
ax.fill_between(sizes, va.mean(1) - va.std(1), va.mean(1) + va.std(1), color="#2b6cb0", alpha=0.15)
ax.plot(sizes, tr.mean(1), "o--", color="#9aa5b1", label="Latih")
ax.set(xlabel="Jumlah data latih", ylabel="MAE (juta Rp)", title=f"Learning curve – {BEST[0]}")
ax.legend(); plt.tight_layout(); plt.savefig(FIG / "04_learning_curve.png"); plt.show()
LC.round(3)
""")

md("## 11. Gambaran data (untuk laporan)")
code("""
fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
ax[0].hist(df.harga / 1e6, bins=50, color="#2b6cb0"); ax[0].set(title="Distribusi harga", xlabel="juta Rp", ylabel="jumlah iklan")
for m, g in df.groupby("merek"):
    ax[1].scatter(g.usia_bulan, g.harga / 1e6, s=6, alpha=0.5, label=m)
ax[1].set(title="Harga vs usia perangkat", xlabel="usia (bulan)", ylabel="juta Rp"); ax[1].legend(fontsize=7, markerscale=2)
plt.tight_layout(); plt.savefig(FIG / "05_gambaran_data.png"); plt.show()
""")

md("## 12. Ringkasan otomatis → `output/ringkasan_hasil.json`")
code("""
best_spek = H[H.fitur == "Spesifikasi saja"].sort_values("MAE").iloc[0]
gain = LC.MAE_validasi.iloc[-2] - LC.MAE_validasi.iloc[-1]
R = dict(n_total=len(df), n_train=len(X_tr), n_test=len(X_te),
         model_terbaik=BEST[0], MAE=bk.MAE, RMSE=bk.RMSE, R2=bk.R2, MAPE_pct=bk.MAPE_pct,
         urutan_model_MAE=H[H.fitur == "Spesifikasi + Kondisi"].sort_values("MAE").model.tolist(),
         kontribusi_kondisi=A[["model", "turun_MAE_pct", "turun_RMSE_pct", "CI95_dMAE", "P_kondisi_lebih_baik"]].to_dict("records"),
         strategi_bh_terbaik=M.sort_values("CV_MAE").strategi_BH.iloc[0],
         lc_penurunan_MAE_2_titik_terakhir_jt=gain,
         top10_fitur=imp.head(10)[["fitur", "kelompok"]].values.tolist())
(OUT / "ringkasan_hasil.json").write_text(json.dumps(R, indent=1, default=float))
R
""")

nb = nbf.v4.new_notebook()
nb.cells = [nbf.v4.new_markdown_cell(s) if k == "md" else nbf.v4.new_code_cell(s) for k, s in C]
nb.metadata["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, "tahap3_modelling.ipynb")
print("notebook ditulis:", len(C), "sel")
