"""Tahap 2 - langkah 2: ekstraksi atribut kondisi fisik dari teks iklan (rule-based).

Tidak ada imputasi di sini. Atribut yang tidak disebut penjual = "Tidak Disebutkan" / NaN
(sesuai Tahap 1 bab 6: imputasi di-fit hanya pada data latih di Tahap 3).
"""
import re

import numpy as np

TD = "Tidak Disebutkan"

# Frasa negasi dihapus dulu supaya "no minus" / "minus: tidak ada" tidak terbaca sebagai cacat.
NEGASI = [
    r"(no|tanpa|tidak ada|tdk ada|gak ada|ga ada|gk ada|bebas|zero|nol)\s?minus",
    r"minus\s?[:=\-]?\s?(tidak ada|tdk ada|gak ada|ga ada|gk ada|no|nihil|nothing|nol|0|-|aman|ngga ada|nggak ada)\b",
    r"(no|tanpa|tidak ada|tdk ada|gak ada|ga ada|bebas)\s?(shadow|burn ?in|dent|penyok|retak|lecet|bekas servis|kendala)",
    r"(no|tanpa|tidak|tdk|gak|ga|belum pernah|blm pernah|tidak pernah|ga pernah|gak pernah)\s?(pernah\s)?(servis|service|bongkar|kena air|jatuh)",
    r"(no|tanpa|tidak ada|tdk ada|gak ada|ga ada|gk ada|bebas|aman dari|anti|aman|ok)\s?((green|pink|white|purple)\s?(screen|line|spot)|shadow|burn ?in|burn|dead ?pixel|garis|tompel|flicker|ghost ?touch|bintik|bleeding)(\s?[/,&]\s?(dan\s)?((green|pink|white|purple)\s?(screen|line|spot)|shadow|burn ?in|burn|dead ?pixel|garis|tompel|flicker|ghost ?touch|bintik|bleeding))*",
    r"minus\s?[:=\-]*\s?[-:]?\s?(tidak ada|tdk ada|gak ada|ga ada|gk ada|no|nihil|nothing|nol)\b",
    r"(silver|phantom|mystic|cosmic)\s?shadow",
]

def bersihkan(teks: str) -> str:
    t = teks.lower()
    t = re.sub(r"[^\w%/+.,: \n-]", " ", t)
    for i, p in enumerate(NEGASI):
        t = re.sub(p, " nominus " if "minus" in p else " ok ", t)
    return re.sub(r"[ \t]+", " ", t)


def ada(pola: str, t: str) -> bool:
    return re.search(pola, t) is not None


# ------------------------------------------------------------------ pola
P_RETAK_LAYAR = r"(layar|lcd|screen|kaca depan|oled|amoled|toskrin|touchscreen|touch screen)\s?(nya\s)?(retak|pecah|crack)|(retak|pecah)\s?(di\s)?(layar|lcd|screen)"
P_CACAT_TAMPIL = (r"minus\W{0,3}(\w+\W+){0,3}?(layar|lcd|screen|amoled)(?!\s?(udah |sudah |sdh |pernah )?(ganti|diganti))|\b(tompel|garis|green ?screen|jarong|shadow|burn ?in|bergaris|garis (hijau|ungu|putih|pink)|green ?line|pink ?line|dead ?pixel|"
                  r"bintik|ghost ?touch|layar (kuning|ungu|belang|bleeding)|lcd (kuning|rusak|belang|bleeding)|"
                  r"touch (error|rusak|ngaco)|white ?spot|flicker)")
P_LECET_LAYAR = r"(lecet|baret|gores)\w*\s?(halus|tipis|pemakaian|dikit|sedikit|pemakaian)?\s?(di\s)?(layar|lcd|screen)|(layar|lcd|screen)\s?(ada\s)?(lecet|baret|gores)"
P_LAYAR_MULUS = r"(layar|lcd|screen)\s?(nya\s)?(mulus|aman|normal|bersih|jernih|ori|original|ok)\b"

P_CACAT_BODI = (r"\b(dent|penyok|peyok|benjol|bengkok|backdoor (retak|pecah)|back ?door (retak|pecah)|"
                r"(kaca|tutup|cover) belakang (retak|pecah)|(bodi|body|frame|casing) (retak|pecah|penyok|dent)|"
                r"cat (ngelupas|mengelupas|terkelupas))")
P_LECET_BODI = r"(lecet|baret|gores|lecet2|lecet-lecet)\w*"
P_BODI_MULUS = r"(bodi|body|fisik|frame|unit)\s?(nya\s)?(mulus|bersih|kinclong|ok|aman)\b|\bmulus\b|\bmuluss+\b|\bmlus\b"

P_LIKE_NEW = r"\b(like ?new|seperti baru|kaya baru|kayak baru|99\s?%|98\s?%|mulus (100|parah|banget|bgt|sekali|kinclong)|ln\b|no ?minus|ok ok)"
P_BAIK = r"\b(nominus|mulus|muluss+|mlus|normal|terawat|aman semua|semua (normal|aman|lancar)|fungsi normal|kondisi (bagus|baik|ok|oke|joss?)|bagus|joss?)\b"
P_CUKUP = r"\b(lecet|baret|gores|pemakaian wajar|bekas pemakaian|minus|ada kekurangan|kekurangan)\b"

F_KAMERA = r"kamera\s?(depan|belakang|utama|wide|tele)?\s?(rusak|blur|buram|goyang|getar|mati|jamur|berembun|error|gak|ga|tidak)\b|\bjamur\b|ois (rusak|goyang|error)"
F_SINYAL = (r"\b(sinyal|signal)\s?(hilang|ilang|lemah|kadang|error|gak|ga|tidak|no)|no (signal|sinyal|service)|"
            r"imei (blokir|terblokir|kena blokir|unknown|null|hilang)|wifi only|kena blokir|blokir imei|tidak bisa (sim|telp|telepon)")
F_BIOMETRIK = (r"face ?id\s?(mati|off|hilang|error|tidak|tdk|gak|ga|non|rusak)|(no|tanpa)\s?face ?id|"
               r"(fingerprint|finger ?print|sidik jari|\bfp)\s?(mati|off|of\b|error|tidak|tdk|gak|ga|rusak|lemot)|(no|tanpa)\s?(fp|fingerprint)\b|"
               r"true ?tone\s?(mati|off|hilang|tidak)")
F_AIR = r"\b(kena air|water ?damage|kecebur|terendam|masuk air|kemasukan air|bekas air)\b"
F_LAIN = (r"\b(speaker|mic|microphone|mik)\s?(pecah|rusak|mati|sember|kecil|error|tidak)|"
          r"(tombol|button|power|volume)\s?(rusak|keras|mati|macet|error)|"
          r"(charging|cas|ngecas|port)\s?(rusak|lemot|error|susah|longgar)|restart sendiri|\bhang\b|ngelag parah|"
          r"(baterai|batre|batrai|battery)\s?(bocor|drop|kembung|boros|rusak|cepat habis)|nfc (mati|rusak)|"
          r"wifi (mati|rusak|error)|bluetooth (mati|rusak)|getar (mati|rusak)|"
          r"service battery|service baterai")
SERVIS = r"(lcd|layar|baterai|batre|battery)\s?(udah|sudah|sdh|pernah)?\s?(ganti|diganti)\b|(ganti|udah ganti|sudah ganti|pernah ganti)\s?(lcd|layar|baterai|batre|battery|backdoor|kamera)|bekas servis|pernah (servis|service|bongkar)|lcd (copotan|kw|oem|non ori)|baterai (kw|non ori)"
P_FUNGSI_NORMAL = r"nominus|(semua|all|fitur|fungsi|semua fitur|semua fungsi)\s?(normal|aman|lancar|berfungsi|ok|on)|normal semua|aman semua|no minus|fullfungsi|full fungsi"

K_FULLSET = r"\b(full ?set|fulset|fullst|lengkap|dus\s?(book|buku)|box\s?\+?\s?(charger|cas|kabel)|dus\s?\+?\s?(charger|cas|kabel)|kotak lengkap|kelengkapan lengkap)\b"
K_BATANG = r"\b(batangan|unit only|unit saja|hp saja|only unit|batang|unit doang|hp doang|tanpa (dus|box|charger)|no (box|dus|charger))\b"
K_AKS = r"\b(box|dus|kotak|charger|cas|casan|kabel|adaptor|kepala cas)\b"

G_TOKO = r"garansi toko|garansi \d+\s?(hari|minggu)|garansi (mesin|personal|pribadi)"
G_AKTIF = (r"garansi\s?(?:\w+\s){0,2}(masih|aktif|on|sampai|smp|s\.?d|hingga|panjang|sisa|\d+\s?bulan lagi|ampe|until)|"
           r"(sisa|masih)\s?garansi|garansi\s?(resmi\s)?(sampai|sd|s/d|hingga|thru)\s?\w+|apple ?care\+?\s?(aktif|on|sampai)")
G_HABIS = r"garansi\s?(?:\w+\s){0,2}(sudah |udah |sdh |dah )?(habis|off|expired|abis|mati|selesai|lewat)|(ex|lepas|habis)\s?garansi|tidak bergaransi|no garansi|tanpa garansi"
G_INTER = r"\b(inter|internasional|international|ex inter|exinter|ex jepang|ex japan|ex singapore|ex sg|ex hk|ex usa|beacukai|bea cukai|global version|garansi distributor|distributor|ll/a|j/a|zp/a)\b"
G_RESMI = r"\b(garansi resmi|resmi indonesia|resmi indo|ibox|sein|tam|erafone|digimap|imei terdaftar|imei aman|resmi)\b"

BH = re.compile(r"(?:\bbh|battery health|batre health|baterai health|health|kesehatan (?:baterai|batre)|bat(?:tery|re|rai|erai)?)\s?[:=\-]?\s?(\d{2,3})\s?%")


def ekstrak(judul: str, deskripsi: str) -> dict:
    t = bersihkan(f"{judul}\n{deskripsi}")

    # kondisi layar
    if ada(P_RETAK_LAYAR, t):
        layar = "Retak"
    elif ada(P_CACAT_TAMPIL, t):
        layar = "Cacat Tampilan"
    elif ada(P_LECET_LAYAR, t):
        layar = "Lecet"
    elif ada(P_LAYAR_MULUS, t) or ada(P_LIKE_NEW, t):
        layar = "Mulus"
    else:
        layar = TD

    # kondisi bodi
    if ada(P_CACAT_BODI, t):
        bodi = "Cacat (Dent/Retak)"
    elif ada(P_LECET_BODI, t):
        bodi = "Lecet"
    elif ada(P_BODI_MULUS, t) or ada(P_LIKE_NEW, t):
        bodi = "Mulus"
    else:
        bodi = TD

    # kerusakan hardware
    flags = {
        "rsk_layar": layar in ("Retak", "Cacat Tampilan"),
        "rsk_kamera": ada(F_KAMERA, t),
        "rsk_sinyal": ada(F_SINYAL, t),
        "rsk_biometrik": ada(F_BIOMETRIK, t),
        "rsk_air": ada(F_AIR, t),
        "rsk_lain": ada(F_LAIN, t),
    }
    n_rusak = sum(flags.values())
    if n_rusak:
        kerusakan = "Ada"
    elif ada(P_FUNGSI_NORMAL, t) or ada(P_LIKE_NEW, t) or ada(r"\b(normal|aman)\b", t):
        kerusakan = "Tidak Ada"
    else:
        kerusakan = TD

    # kondisi keseluruhan (ordinal)
    if n_rusak >= 2 or flags["rsk_air"] or layar == "Retak":
        umum = "Buruk"
    elif n_rusak == 1 or bodi.startswith("Cacat"):
        umum = "Cukup"
    elif ada(P_LIKE_NEW, t):
        umum = "Like New"
    elif ada(P_CUKUP, t) and not ada(P_LIKE_NEW, t):
        umum = "Cukup" if not ada(r"(lecet|baret|gores)\w*\s?(halus|tipis|dikit|sedikit|pemakaian|wajar)", t) else "Baik"
    elif ada(P_BAIK, t):
        umum = "Baik"
    else:
        umum = TD

    # kelengkapan
    if ada(K_BATANG, t):
        lengkap = "Batangan"
    elif ada(K_FULLSET, t):
        lengkap = "Fullset"
    elif ada(K_AKS, t):
        lengkap = "Unit + Aksesoris"
    else:
        lengkap = TD

    # garansi
    if ada(G_TOKO, t) and not ada(G_RESMI, t):
        garansi = "Garansi Toko"
    elif ada(G_HABIS, t):
        garansi = "Resmi Habis" if not ada(G_INTER, t) else "Inter/Distributor"
    elif ada(G_AKTIF, t):
        garansi = "Resmi Aktif" if not ada(G_INTER, t) else "Inter/Distributor"
    elif ada(G_INTER, t):
        garansi = "Inter/Distributor"
    elif ada(G_RESMI, t):
        garansi = "Resmi (masa tidak disebut)"
    else:
        garansi = TD

    # battery health
    bh = np.nan
    vals = [int(v) for v in BH.findall(t) if 50 <= int(v) <= 100]
    if vals:
        bh = vals[0]

    return {
        "kondisi_keseluruhan": umum,
        "kondisi_layar": layar,
        "kondisi_bodi": bodi,
        "battery_health_pct": bh,
        "kerusakan_hardware": kerusakan,
        **{k: int(v) for k, v in flags.items()},
        "pernah_servis": int(ada(SERVIS, t)),
        "kelengkapan": lengkap,
        "status_garansi": garansi,
    }


if __name__ == "__main__":
    contoh = [
        ("Samsung S21 ultra 12/256 Sein fullst mluss like new josss", ""),
        ("iPhone 13 128GB", "BH 87%, minus: tidak ada, face id aman, garansi ibox sudah habis, batangan"),
        ("Redmi Note 12", "layar retak dikit, kamera blur, sinyal kadang hilang. dus charger lengkap"),
        ("Oppo A57", "lecet pemakaian wajar, semua fungsi normal, unit + charger"),
    ]
    for j, d in contoh:
        print(j, "->", ekstrak(j, d))
