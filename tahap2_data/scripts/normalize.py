"""Tahap 2 - langkah 1: gabung data mentah, bersihkan, normalisasi merek/model/RAM/ROM.

Input : raw/olx_raw.json (ekspor dari collector browser), raw/tokopedia_shopee.csv (opsional)
Output: interim/normalized.csv, interim/dropped.csv (baris yang dibuang + alasannya)
"""
import json
import re
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data" / "1_raw"
INTERIM = BASE / "data" / "2_interim"
INTERIM.mkdir(parents=True, exist_ok=True)

COLS = ["id", "platform", "url", "tgl_ambil", "tgl_posting", "provinsi", "kota",
        "judul", "deskripsi", "harga", "olx_merek", "olx_kondisi"]

# --------------------------------------------------------------------------- load
def load_raw() -> pd.DataFrame:
    frames = []
    for f in sorted(RAW.glob("olx_raw*.json")):
        frames.append(pd.DataFrame(json.loads(f.read_text(encoding="utf-8"))))
    for f in sorted(p for p in RAW.glob("*.csv") if not p.name.startswith("olx_raw")):  # olx_raw.csv = salinan JSON
        frames.append(pd.read_csv(f, dtype=str))
    df = pd.concat(frames, ignore_index=True)
    for c in COLS:
        if c not in df.columns:
            df[c] = ""
    df = df[COLS].copy()
    df["id"] = df["platform"].astype(str) + "-" + df["id"].astype(str)
    df["harga"] = pd.to_numeric(df["harga"], errors="coerce")
    df[["judul", "deskripsi"]] = df[["judul", "deskripsi"]].fillna("")
    return df


# --------------------------------------------------------------------------- filters
WTB = re.compile(r"^\s*\W*(di\s?beli|dicari|cari|beli|terima|menerima|butuh|wtb|kami beli)\b|\b(dibeli|dicari|wtb)\b|"
                 r"(?<!baru )(?<!udah )(?<!sudah )(?<!pas )\b(beli|buy)\b(?!\s(di|dari|bulan|tahun|thn|tgl|tanggal|bln|\d))|\bbuy\b|\biphone duo\b", re.I)
NOT_PHONE = re.compile(
    r"\b(casing|case|softcase|hardcase|tempered|anti ?gores|lcd only|lcd saja|sparepart|spare part|"
    r"mesin (saja|only)|board|charger saja|kabel data saja|baterai saja|batre saja|kotak|dus saja|box saja|"
    r"tab|tablet|ipad|pad|watch|band|buds|airpods|tws|earphone|headset)\b", re.I)
DEAD = re.compile(r"\b(mati total|matot|for parts|kanibal|minus (berat|parah)|bootloop)\b", re.I)


def _brand_in(t: str) -> str:
    t = re.sub(r"\b(xiomi|xioami|xiaomy|xaomi|xiaomii)\b", "xiaomi", t.lower())
    if re.search(r"\b(iphone|apple|ip ?\d{1,2}\b)", t):
        return "Apple"
    for b in ["samsung", "galaxy", "xiaomi", "redmi", "poco", "oppo", "vivo", "iqoo"]:
        if b in t:
            return {"redmi": "Xiaomi", "poco": "Xiaomi", "iqoo": "Vivo", "galaxy": "Samsung"}.get(b, b.capitalize())
    return ""


def brand_of(row) -> str:
    # judul diutamakan: kolom merek OLX kadang salah diisi penjual
    return _brand_in(str(row["judul"])) or _brand_in(str(row["olx_merek"]))


# --------------------------------------------------------------------------- model
def _clean(t: str) -> str:
    t = re.sub(r"\b(xiomi|xioami|xiaomy|xaomi|xiaomii)\b", "xiaomi", t.lower()).replace("+", " plus ")
    t = re.sub(r"[^a-z0-9 ]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


SUF = r"(?:\s?(pro max|promax|pro plus|pro|ultra|plus|max|mini|fe|lite|neo|5g|e|s|t))?"

def model_of(brand: str, title: str) -> str:
    t = _clean(title)
    m = None
    if brand == "Apple":
        if re.search(r"\biphone\s?air\b", t):
            return "iPhone Air"
        m = re.search(r"\b(?:iphone|ip)\s?(1[0-7]|[6-9]|x[rs]?|se)(?:\s?(pro max|promax|pro|plus|mini|max|e))?\b", t)
        if m:
            gen, suf = m.group(1).upper(), (m.group(2) or "").replace("promax", "pro max")
            if gen == "XS" and suf == "max":
                return "iPhone XS Max"
            return ("iPhone " + gen + (" " + suf.title() if suf else "")).replace("Xr", "XR").strip()
    elif brand == "Samsung":
        m = (re.search(r"\b(?:galaxy\s)?z?\s?(fold|flip)\s?(\d)\b", t)
             or re.search(r"\b(?:galaxy\s)?(s|a|m|note)\s?(\d{1,3})(s)?\s?(ultra|plus|fe|lite|edge|5g)?\b", t))
        if m and "fold|flip" in m.re.pattern:
            return f"Galaxy Z {m.group(1).title()}{m.group(2)}"
        if m:
            suf = {"plus": "+", "fe": " FE", "ultra": " Ultra", "lite": " Lite", "edge": " Edge"}.get(m.group(4) or "", "")
            return f"Galaxy {m.group(1).upper() if m.group(1) != 'note' else 'Note '}{m.group(2)}{m.group(3) or ''}{suf}"
    elif brand == "Xiaomi":
        for pat, fmt in [
            (r"\b(?:redmi|xiaomi) note\s?(\d{1,2})\s?(pro plus|pro|s|t)?\b", "Redmi Note {}{}"),
            (r"\bpoco\s?([xfmc]\d{1,2})\s?(pro|gt|ultra)?\b", "POCO {}{}"),
            (r"\bredmi\s?(\d{1,2}[a-z]?)\s?(c|a|pro)?\b", "Redmi {}{}"),
            (r"\bredmi\s?(a\d)\s?(plus|pro)?\b", "Redmi {}{}"),
            (r"\b(?:xiaomi|mi)\s?(1[0-7](?:\s?t\b)?)\s?(pro|ultra|lite)?\b", "Xiaomi {}{}"),
        ]:
            m = re.search(pat, t)
            if m:
                a, b = m.group(1).upper().replace(" ", ""), m.group(2)
                b = {"pro plus": " Pro+", "pro": " Pro", "gt": " GT", "ultra": " Ultra", "lite": " Lite",
                     "s": "S", "t": "T", "c": "C", "a": "A", "t pro": "T Pro"}.get(b or "", "")
                return fmt.format(a, b)
    elif brand == "Oppo":
        for pat, fmt in [
            (r"\breno\s?(\d{1,2})\s?(pro plus|pro|f|z|t|5g)?\b", "Reno{}{}"),
            (r"\b(?:find\s?)?x\s?(\d)\s?(pro|ultra)?\b", "Find X{}{}"),
            (r"\bf\s?(\d{1,2})\s?(pro|plus)?\b", "F{}{}"),
            (r"\b(a[59] 2020)\b", "{}{}"),
            (r"\b(a\d{1,2}(?:\s?[skxitc])?)\b", "{}{}"),
        ]:
            m = re.search(pat, t)
            if m:
                b = {"pro plus": " Pro+", "pro": " Pro", "plus": " Plus", "f": " F", "z": " Z", "t": " T", "ultra": " Ultra"}.get(
                    (m.group(2) if m.re.groups > 1 else "") or "", "")
                return "Oppo " + fmt.format(m.group(1).upper().replace(" ", "") if "2020" not in m.group(1) else m.group(1).upper(), b)
    elif brand == "Vivo":
        m = re.search(r"\b(v|y|x|t|iqoo z|iqoo)\s?(\d{1,3}[a-z]?)\s?(pro|e|lite|5g)?\b", t)
        if m:
            suf = {"pro": " Pro", "e": "E", "lite": " Lite"}.get(m.group(3) or "", "")
            return f"Vivo {m.group(1).upper().replace('IQOO', 'iQOO')}{m.group(2).upper()}{suf}"
    return ""


# --------------------------------------------------------------------------- RAM / ROM
VALID_ROM = {16, 32, 64, 128, 256, 512, 1024}
VALID_RAM = {1, 2, 3, 4, 6, 8, 12, 16, 18, 24}

def ram_rom(text: str):
    t = re.sub(r"\b1\s?tb\b", "1024gb", text.lower())
    m = re.search(r"\b(\d{1,2})\s?(?:gb)?\s?[/|\\]\s?(\d{2,4})\s?(?:gb)?\b", t)
    if m and int(m.group(1)) in VALID_RAM and int(m.group(2)) in VALID_ROM:
        return int(m.group(1)), int(m.group(2))
    ram = re.search(r"\bram\s?:?\s?(\d{1,2})\s?gb?\b", t)
    rom = (re.search(r"\b(?:rom|internal|memori|storage|penyimpanan)\s?:?\s?(\d{2,4})\s?gb?\b", t)
           or re.search(r"\b(\d{2,4})\s?gb\b", t))
    ram = int(ram.group(1)) if ram and int(ram.group(1)) in VALID_RAM else None
    rom = int(rom.group(1)) if rom and int(rom.group(1)) in VALID_ROM else None
    return ram, rom


# --------------------------------------------------------------------------- main
def main():
    df = load_raw()
    n0 = len(df)
    dropped = []

    def drop(mask, reason):
        nonlocal df
        d = df[mask].copy(); d["alasan_drop"] = reason; dropped.append(d)
        df = df[~mask].copy()

    drop(df.duplicated("id"), "duplikat id")
    drop(df["harga"].isna(), "harga kosong")
    drop(df["olx_kondisi"].str.lower().eq("baru"), "kondisi baru (bukan bekas)")
    drop(df["judul"].str.contains(WTB), "iklan mencari/membeli (WTB)")
    drop(df["judul"].str.contains(NOT_PHONE), "bukan unit smartphone")
    df["merek"] = df.apply(brand_of, axis=1)
    drop(~df["merek"].isin(["Samsung", "Apple", "Xiaomi", "Oppo", "Vivo"]), "merek di luar cakupan")
    df["model"] = [model_of(b, f"{j}") or model_of(b, f"{j} {d[:200]}") for b, j, d in zip(df.merek, df.judul, df.deskripsi)]
    drop(df["model"].eq(""), "model tidak teridentifikasi")
    drop((df["harga"] < 300_000) | (df["harga"] > 40_000_000), "harga di luar rentang wajar (<300rb / >40jt)")
    df["_k"] = df["judul"].str.lower().str.replace(r"\W+", "", regex=True) + df["harga"].astype(str) + df["kota"]
    drop(df.duplicated("_k"), "repost (judul+harga+kota sama)")
    df = df.drop(columns="_k")

    rr = [ram_rom(f"{j} {d}") for j, d in zip(df.judul, df.deskripsi)]
    df["ram_gb"] = [r[0] for r in rr]
    df["storage_gb"] = [r[1] for r in rr]
    df["flag_mati_total"] = df["judul"].str.contains(DEAD) | df["deskripsi"].str.contains(DEAD)

    df.to_csv(INTERIM / "normalized.csv", index=False)
    dd = pd.concat(dropped) if dropped else pd.DataFrame()
    dd.to_csv(INTERIM / "dropped.csv", index=False)
    print(f"mentah: {n0} -> bersih: {len(df)}")
    print(dd["alasan_drop"].value_counts().to_string() if len(dd) else "tidak ada yang dibuang")
    print("\nper merek:\n" + df["merek"].value_counts().to_string())
    print(f"\nmodel unik: {df['model'].nunique()}")


if __name__ == "__main__":
    main()
