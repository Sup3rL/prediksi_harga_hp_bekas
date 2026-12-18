const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, AlignmentType,
  HeadingLevel, WidthType, ShadingType, BorderStyle, LevelFormat, PageBreak, Footer, PageNumber,
  TableOfContents, VerticalAlign,
} = require("docx");

const ROOT = "/home/konar/KonarStuff/Kuliah/Matkul/Semester 5/Artificial intelligence ";
const FIG = path.join(ROOT, "tahap3_model/output/gambar");
const OUT = path.join(ROOT, "Laporan Tahap 2 dan 3.docx");
const W = 7937; // lebar isi (A4, margin kiri 4 cm, kanan 3 cm)
const FONT = "Times New Roman";

// ---------- helpers ----------
function runs(text, base = {}) {
  // **tebal**, __miring__
  const out = [];
  const re = /(\*\*[^*]+\*\*|__[^_]+__)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, ...base }));
    else out.push(new TextRun({ text: t.slice(2, -2), italics: true, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), ...base }));
  return out;
}
const P = (t, o = {}) => new Paragraph({ children: runs(t), alignment: AlignmentType.JUSTIFIED,
  indent: o.noIndent ? undefined : { firstLine: 567 }, ...o.p });
const P0 = (t) => P(t, { noIndent: true });
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const B = (t, lvl = 0) => new Paragraph({ children: runs(t), numbering: { reference: "bullet", level: lvl },
  alignment: AlignmentType.JUSTIFIED });
const N = (t, ref = "num1") => new Paragraph({ children: runs(t), numbering: { reference: ref, level: 0 },
  alignment: AlignmentType.JUSTIFIED });
const brk = () => new Paragraph({ children: [new PageBreak()] });

let nTab = 0, nFig = 0;
const caption = (t) => new Paragraph({ children: runs(t, { size: 22 }), alignment: AlignmentType.CENTER,
  spacing: { before: 120, after: 120, line: 276 }, keepNext: true });

const border = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const borders = { top: border, bottom: border, left: border, right: border };
function cell(text, width, head = false, align = AlignmentType.LEFT) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    shading: head ? { fill: "D9E2F3", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ alignment: head ? AlignmentType.CENTER : align, spacing: { line: 240, before: 0, after: 0 },
      children: runs(String(text), { size: 20, bold: head || undefined }) })],
  });
}
function table(title, head, rows, widths, numCols = []) {
  nTab++;
  const sum = widths.reduce((a, b) => a + b, 0);
  const w = widths.map((x) => Math.round((x / sum) * W));
  w[w.length - 1] += W - w.reduce((a, b) => a + b, 0);
  const t = new Table({
    width: { size: W, type: WidthType.DXA }, columnWidths: w,
    rows: [
      new TableRow({ tableHeader: true, children: head.map((h, i) => cell(h, w[i], true)) }),
      ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) =>
        cell(c, w[i], false, numCols.includes(i) ? AlignmentType.RIGHT : AlignmentType.LEFT)) })),
    ],
  });
  return [caption(`**Tabel ${nTab}.** ${title}`), t, new Paragraph({ children: [], spacing: { after: 120 } })];
}
function pngSize(f) { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function figure(file, title, widthPx = 520) {
  nFig++;
  const f = path.join(FIG, file);
  const [w, h] = pngSize(f);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120 },
      children: [new ImageRun({ type: "png", data: fs.readFileSync(f),
        transformation: { width: widthPx, height: Math.round((h / w) * widthPx) },
        altText: { title, description: title, name: file } })] }),
    caption(`**Gambar ${nFig}.** ${title}`),
  ];
}

// ---------- isi ----------
const C = [];
const add = (...x) => x.flat().forEach((e) => C.push(e));

// Halaman judul
const ctr = (t, size, bold = false, after = 120) => new Paragraph({ alignment: AlignmentType.CENTER,
  spacing: { after, line: 300 }, children: [new TextRun({ text: t, size, bold, font: FONT })] });
add(
  new Paragraph({ spacing: { before: 1800 }, children: [] }),
  ctr("LAPORAN TAHAP 2 DAN TAHAP 3", 32, true),
  ctr("PENGUMPULAN DATA, PEMODELAN, DAN EVALUASI", 28, true, 600),
  ctr("Prediksi Harga Smartphone Bekas Berdasarkan Spesifikasi Teknis", 26, false, 0),
  ctr("dan Kondisi Fisik Menggunakan Machine Learning", 26, false, 1400),
  ctr("Mata Kuliah Kecerdasan Buatan (Artificial Intelligence)", 24, false, 1400),
  ctr("Disusun oleh:", 24),
  ctr("[Nama Mahasiswa] – [NIM]", 24, true, 1600),
  ctr("[Program Studi]", 24, false, 0),
  ctr("[Nama Universitas]", 24, false, 0),
  ctr("Desember 2026", 24, false, 0),
  brk(),
);

// Ringkasan
add(
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 240 }, children: [new TextRun({ text: "RINGKASAN", bold: true, size: 26, font: FONT })] }),
  P("Laporan ini melanjutkan Tahap 1 (studi literatur) dengan dua tahap berikutnya. **Tahap 2** mengumpulkan data primer berupa 2.518 iklan smartphone pada OLX Indonesia untuk lima merek (Samsung, Apple, Xiaomi, Oppo, Vivo). Setelah pembersihan, diperoleh **1.402 iklan smartphone bekas** yang memuat spesifikasi teknis, sub-atribut kondisi fisik yang diekstraksi dari teks iklan, dan harga penawaran."),
  P("**Tahap 3** membandingkan Random Forest (baseline), Gradient Boosting, dan XGBoost dengan Train/Test Split 80:20 yang bebas kebocoran data. Model terbaik, **XGBoost**, mencapai MAE Rp931 ribu, RMSE Rp2,02 juta, dan R² 0,871 pada data uji. Uji kontribusi menunjukkan bahwa penambahan sub-atribut kondisi fisik terstruktur **tidak menurunkan** MAE maupun RMSE pada dataset ini. Harga terutama ditentukan oleh kelas prosesor, usia perangkat, dan merek, sedangkan atribut kondisi yang paling berpengaruh adalah status garansi. Learning curve belum mencapai titik jenuh, sehingga penambahan data masih berpotensi memperbaiki model."),
  new Paragraph({ spacing: { before: 360, after: 120 }, children: [new TextRun({ text: "DAFTAR ISI", bold: true, size: 26, font: FONT })], alignment: AlignmentType.CENTER }),
  new TableOfContents("Daftar Isi", { hyperlink: true, headingStyleRange: "1-2" }),
  brk(),
);

// ===== BAGIAN A =====
add(H1("BAGIAN A. TAHAP 2 – PENGUMPULAN DAN PENYIAPAN DATA"));

add(H2("1. Sumber dan Metode Pengumpulan Data"),
  P("Data penelitian merupakan **data primer** yang diperoleh melalui observasi langsung terhadap iklan smartphone pada OLX Indonesia (olx.co.id), kategori Handphone, dengan cakupan wilayah seluruh Indonesia. OLX dipilih sebagai sumber utama karena merupakan marketplace C2C (konsumen ke konsumen), sejalan dengan objek penelitian base paper Makov et al. (2019) pada eBay. Pengambilan data dilakukan pada **17–18 Desember 2026**."),
  P("Pencarian dilakukan per merek, lalu dilengkapi kata kunci per seri model (misalnya “iphone 12”, “samsung a”, “redmi note”, dan “poco”), karena satu pencarian di OLX hanya menampilkan maksimal 25 halaman atau sekitar 500 iklan. Halaman hasil pencarian dimuat melalui peramban dengan laju wajar (sekitar 10 detik per halaman). Informasi tiap iklan—judul, deskripsi, harga, lokasi, tanggal tayang, serta label merek dan kondisi yang dipilih penjual—kemudian direkam dari halaman tersebut. Proses ini menghasilkan **2.518 iklan mentah**."),
  P("Pengumpulan data memperhatikan aspek etika berikut:"),
  B("Hanya konten iklan yang tampil publik yang direkam; nama, ID akun, dan nomor telepon penjual **tidak disimpan**."),
  B("Jalur yang dilarang oleh robots.txt OLX (antarmuka /api/ dan filter kondisi) tidak diakses, dan mekanisme anti-bot situs tidak diakali."),
  B("Data hanya digunakan untuk keperluan akademik."),
  P("Rencana awal juga memasukkan Tokopedia dan Shopee sebagai sumber pelengkap. Karena keterbatasan waktu, kedua platform tersebut belum dikumpulkan, sehingga seluruh data berasal dari OLX."),
);

add(H2("2. Variabel Penelitian"),
  P("Satu baris data mewakili satu iklan. Variabel yang dikumpulkan dikelompokkan menjadi target, spesifikasi teknis, kondisi fisik, dan lokasi (Tabel 1). Kamus data lengkap tersedia pada berkas laporan/kamus_data.md."),
  ...table("Variabel penelitian", ["Kelompok", "Variabel", "Tipe", "Sumber"], [
    ["Target", "harga (Rp)", "Numerik", "Harga iklan"],
    ["Spesifikasi", "merek, model", "Kategorikal", "Judul iklan (cadangan: label merek OLX)"],
    ["Spesifikasi", "ram_gb, storage_gb", "Numerik", "Judul/deskripsi (pola “8/256”); RAM dilengkapi spesifikasi resmi bila model hanya memiliki satu varian"],
    ["Spesifikasi", "usia_bulan", "Numerik", "Selisih tanggal pengambilan data dengan tanggal rilis model"],
    ["Spesifikasi", "layar_inch, kamera_mp, baterai_mah, prosesor, prosesor_tier", "Numerik / kategorikal", "Tabel spesifikasi per model (384 model)"],
    ["Kondisi fisik", "kondisi_keseluruhan, kondisi_layar, kondisi_bodi", "Kategorikal", "Ekstraksi teks iklan"],
    ["Kondisi fisik", "battery_health_pct", "Numerik", "Ekstraksi teks (“BH 87%”)"],
    ["Kondisi fisik", "kerusakan_hardware; rsk_layar, rsk_kamera, rsk_sinyal, rsk_biometrik, rsk_air, rsk_lain; pernah_servis; flag_mati_total", "Kategorikal / biner", "Ekstraksi teks iklan"],
    ["Kondisi fisik", "kelengkapan, status_garansi", "Kategorikal", "Ekstraksi teks iklan"],
    ["Lokasi", "provinsi, kota", "Kategorikal", "Lokasi iklan"],
  ], [14, 30, 15, 41]),
  P("Variabel prosesor_tier mengelompokkan chipset ke dalam empat kelas, yaitu Entry, Mid, Upper-Mid, dan Flagship, agar ratusan nama chipset dapat dipakai sebagai satu fitur yang ringkas."),
);

add(H2("3. Ekstraksi Sub-Atribut Kondisi Fisik"),
  P("OLX tidak menyediakan kolom kondisi terstruktur selain label Baru/Bekas. Karena itu, sub-atribut kondisi diekstraksi dari judul dan deskripsi iklan menggunakan **aturan berbasis kata kunci (rule-based)** yang disusun dari istilah khas penjual di marketplace Indonesia. Aturan ini juga menangani **negasi**: ungkapan seperti “no minus”, “ga ada shadow”, atau “minus: tidak ada” tidak dihitung sebagai kerusakan. Kondisi yang tidak disebutkan penjual diberi kategori **“Tidak Disebutkan”** alih-alih ditebak, sesuai prinsip (c) penanganan missing values pada Tahap 1. Contoh penerapan aturan disajikan pada Tabel 2."),
  ...table("Contoh hasil ekstraksi kondisi dari teks iklan", ["Potongan teks iklan", "Hasil ekstraksi"], [
    ["“lecet pemakaian halus”", "kondisi_bodi = Lecet"],
    ["“minus tompel”, “green line”, “shadow”", "kondisi_layar = Cacat Tampilan; rsk_layar = 1"],
    ["“BH 87%”", "battery_health_pct = 87"],
    ["“face id off”, “fp of”", "rsk_biometrik = 1"],
    ["“garansi ibox sudah habis”", "status_garansi = Resmi Habis"],
    ["“ex inter”", "status_garansi = Inter/Distributor"],
    ["“fullset dus”", "kelengkapan = Fullset"],
    ["“no minus, mulus”", "kerusakan_hardware = Tidak Ada; kondisi_keseluruhan = Like New"],
    ["“minus lcd udah ganti”", "pernah_servis = 1 (tidak dihitung sebagai cacat layar)"],
  ], [45, 55]),
  P("Kondisi keseluruhan diturunkan dari atribut lain sebagai berikut. Kategori **Buruk** diberikan bila terdapat dua atau lebih kerusakan, kerusakan akibat air, atau layar retak. Kategori **Cukup** diberikan bila terdapat satu kerusakan atau bodi penyok."),
  P("Sampel validasi berisi 150 iklan acak (terstratifikasi per merek) telah disiapkan untuk diperiksa secara manual. Namun, pemeriksaan tersebut **belum dilaksanakan** hingga laporan ini disusun, sehingga akurasi ekstraksi belum terukur dan dicatat sebagai keterbatasan penelitian."),
);

add(H2("4. Pembersihan Data"),
  P("Tahapan pembersihan beserta jumlah iklan yang dikeluarkan pada setiap alasan disajikan pada Tabel 3. Daftar lengkap iklan yang dibuang beserta alasannya tersimpan pada berkas data/2_interim/dropped.csv."),
  ...table("Tahapan pembersihan data", ["Tahap", "Jumlah dikeluarkan", "Sisa iklan"], [
    ["Data mentah", "–", "2.518"],
    ["Label kondisi “Baru” (bukan smartphone bekas)", "780", "1.738"],
    ["Iklan mencari/membeli (pembeli, bukan penjual)", "140", "1.598"],
    ["Model tidak dapat diidentifikasi dari judul", "93", "1.505"],
    ["Iklan ulang (judul, harga, dan kota sama)", "36", "1.469"],
    ["Bukan unit smartphone (casing, tablet, aksesori)", "12", "1.457"],
    ["Harga di luar rentang wajar (< Rp300 ribu atau > Rp40 juta)", "8", "1.449"],
    ["Model tidak tersedia pada tabel spesifikasi", "47", "**1.402**"],
  ], [62, 19, 19], [1, 2]),
  P("Iklan berlabel “Baru” dikeluarkan karena objek penelitian adalah smartphone bekas; filter kondisi OLX tidak dapat dipakai saat pencarian karena dilarang oleh robots.txt. Iklan bertipe “dicari/dibeli” merupakan iklan pembeli sehingga harganya tidak mencerminkan harga penawaran unit tertentu. Iklan yang modelnya tidak tercantum pada tabel spesifikasi (47 iklan dari 37 model, sebagian besar model 2025–2026 atau varian langka) dikeluarkan karena usia dan spesifikasinya tidak dapat ditentukan, sesuai prinsip (a) Tahap 1."),
);

add(H2("5. Deskripsi Dataset Akhir"),
  P("Dataset akhir berisi **1.402 iklan** yang terdiri atas 331 model dan tersebar di 15 provinsi serta 70 kota. Lokasi terbanyak adalah DKI Jakarta (454 iklan), Jawa Barat (343), dan Banten (184). Rincian per merek disajikan pada Tabel 4."),
  ...table("Jumlah iklan dan harga median per merek", ["Merek", "Jumlah iklan", "Persentase", "Harga median"], [
    ["Apple", "410", "29,2%", "Rp8.000.000"],
    ["Samsung", "329", "23,5%", "Rp4.950.000"],
    ["Vivo", "238", "17,0%", "Rp2.300.000"],
    ["Xiaomi", "217", "15,5%", "Rp2.600.000"],
    ["Oppo", "208", "14,8%", "Rp1.875.000"],
    ["**Total**", "**1.402**", "100%", "Rp4.000.000"],
  ], [28, 24, 22, 26], [1, 2, 3]),
  P("Harga berkisar antara Rp300 ribu hingga Rp31,9 juta, dengan median Rp4,0 juta dan rata-rata Rp6,14 juta. Selisih antara rata-rata dan median menunjukkan distribusi yang menceng ke kanan (Gambar 1). Usia perangkat berkisar 3–148 bulan dengan median 41 bulan, dan harga cenderung turun seiring bertambahnya usia."),
  ...figure("05_gambaran_data.png", "Distribusi harga (kiri) dan hubungan harga dengan usia perangkat per merek (kanan)"),
  P("Distribusi sub-atribut kondisi fisik disajikan pada Tabel 5. Battery health hanya disebutkan pada 223 iklan (15,9%), dengan median 90% dan rentang 61–100%."),
  ...table("Distribusi sub-atribut kondisi fisik (n = 1.402)", ["Atribut", "Kategori: jumlah (persentase)"], [
    ["Kondisi keseluruhan", "Like New 490 (35,0%); Baik 328 (23,4%); Cukup 307 (21,9%); Buruk 37 (2,6%); Tidak Disebutkan 240 (17,1%)"],
    ["Kondisi layar", "Mulus 540 (38,5%); Cacat Tampilan 118 (8,4%); Retak 16 (1,1%); Lecet 8 (0,6%); Tidak Disebutkan 720 (51,4%)"],
    ["Kondisi bodi", "Mulus 729 (52,0%); Lecet 139 (9,9%); Cacat/Dent 30 (2,1%); Tidak Disebutkan 504 (35,9%)"],
    ["Kerusakan hardware", "Tidak Ada 801 (57,1%); Ada 187 (13,3%); Tidak Disebutkan 414 (29,5%)"],
    ["Rincian kerusakan", "Layar 134; sinyal 30; biometrik 24; kamera 12; air 4; lainnya 3; pernah servis 54; mati total 3"],
    ["Kelengkapan", "Fullset 665 (47,4%); Unit + Aksesoris 221 (15,8%); Batangan 108 (7,7%); Tidak Disebutkan 408 (29,1%)"],
    ["Status garansi", "Resmi (masa tidak disebut) 348 (24,8%); Inter/Distributor 147 (10,5%); Resmi Aktif 113 (8,1%); Resmi Habis 45 (3,2%); Garansi Toko 23 (1,6%); Tidak Disebutkan 726 (51,8%)"],
  ], [24, 76]),
);

add(H2("6. Analisis Missing Values"),
  P("Sesuai rancangan Tahap 1, tidak ada imputasi yang dilakukan pada Tahap 2. Tabel 6 merangkum proporsi data kosong, penyebabnya, dan penanganan yang ditetapkan untuk Tahap 3. Seluruh imputasi di-fit **hanya pada data latih**."),
  ...table("Proporsi data kosong dan penanganannya", ["Kolom", "Kosong", "Penyebab", "Penanganan (Tahap 3)"], [
    ["ram_gb", "7,4%", "Tidak disebut penjual dan model memiliki lebih dari satu varian RAM", "Median"],
    ["storage_gb", "12,1%", "Tidak disebut penjual", "Median"],
    ["layar_inch, kamera_mp, baterai_mah", "3,7%; 5,5%; 10,6%", "Spesifikasi model tidak dapat dipastikan", "Median"],
    ["prosesor_tier", "7,3%", "Chipset tidak terpetakan ke kelas", "Modus"],
    ["battery_health_pct", "84,1%", "Jarang disebut penjual", "Dibandingkan: median, median + indikator, dibuang"],
    ["Kondisi kategorikal", "0%", "Kekosongan sudah dikodekan sebagai “Tidak Disebutkan”", "Dipertahankan sebagai kategori tersendiri"],
  ], [24, 14, 36, 26]),
);

add(H2("7. Keterbatasan Data"),
  B("Data hanya berasal dari satu platform (OLX), sehingga generalisasi ke platform lain perlu diuji."),
  B("Jumlah data akhir (1.402) berada sedikit di bawah target perencanaan 1.500 karena iklan bekas aktif untuk kelima merek di OLX sudah hampir seluruhnya terambil. Kecukupan sampel dievaluasi dengan learning curve pada Tahap 3."),
  B("Harga yang digunakan adalah harga penawaran (asking price), bukan harga transaksi."),
  B("Kondisi fisik hanya mencakup apa yang ditulis penjual, dan akurasi ekstraksinya belum divalidasi secara manual."),
  B("Tabel spesifikasi disusun peneliti dari sumber spesifikasi publik dan belum diverifikasi menyeluruh. Sebagian model rilis 2025–2026 hanya memuat tahun rilis."),
  B("Data bersifat potong lintang (cross-section), yaitu diambil dalam dua hari."),
  brk(),
);

// ===== BAGIAN B =====
add(H1("BAGIAN B. TAHAP 3 – PEMODELAN DAN EVALUASI"));

add(H2("8. Desain Eksperimen"),
  B("**Pemisahan data.** Train/Test Split 80:20 dengan stratifikasi per merek (random_state = 42) menghasilkan **1.121 data latih** dan **281 data uji**. Pemisahan dilakukan sebelum preprocessing apa pun (Vabalas et al., 2019)."),
  B("**Preprocessing dalam pipeline.** Imputasi dan one-hot encoding disusun dalam Pipeline scikit-learn sehingga selalu di-fit hanya pada data latih, termasuk di setiap fold validasi silang."),
  B("**Transformasi target.** Model dilatih pada log(1 + harga) karena distribusi harga menceng ke kanan. Prediksi dikembalikan ke skala Rupiah sebelum metrik dihitung."),
  B("**Algoritma.** Random Forest Regressor (baseline), Gradient Boosting Regressor (pembanding utama), dan XGBoost Regressor (opsional)."),
  B("**Tuning hyperparameter.** RandomizedSearchCV dengan 25 kombinasi dan 5-fold cross-validation **di dalam data latih**, dengan kriteria MAE. Data uji hanya dipakai sekali untuk evaluasi akhir."),
  B("**Dua set fitur.** Set A **“Spesifikasi saja”** terdiri atas ram, storage, usia, layar, kamera, baterai, merek, prosesor_tier, dan provinsi. Set B **“Spesifikasi + Kondisi”** menambahkan 15 atribut kondisi fisik. Kolom model, prosesor, dan kota tidak dipakai karena kardinalitasnya tinggi (diwakili merek, prosesor_tier, dan provinsi), sedangkan tahun rilis tidak dipakai karena redundan dengan usia."),
  B("**Metrik.** MAE, RMSE, dan R² pada skala Rupiah, dengan MAPE sebagai pelengkap. Perbedaan antara set A dan B diuji dengan **paired bootstrap** (2.000 kali pengambilan ulang data uji) untuk memperoleh interval kepercayaan 95%."),
  B("**Perangkat.** Python 3.14, scikit-learn 1.10, dan XGBoost 3.4. Kode lengkap tersedia pada notebook tahap3_modelling.ipynb."),
);

add(H2("9. Hasil Perbandingan Model"),
  P("Hasil keenam kombinasi model dan set fitur disajikan pada Tabel 7. Kolom “MAE CV” adalah rata-rata MAE 5-fold pada data latih untuk hyperparameter terbaik, dan dapat dipakai sebagai pembanding kedua yang tidak bergantung pada satu pembagian data uji."),
  ...table("Kinerja model pada data uji (n = 281)", ["Model", "Set fitur", "MAE", "RMSE", "R²", "MAPE", "MAE CV (± sd)"], [
    ["Random Forest", "A. Spesifikasi", "Rp952.836", "Rp1.995.878", "0,874", "24,2%", "Rp1.257.787 (± 140.641)"],
    ["Gradient Boosting", "A. Spesifikasi", "Rp967.637", "Rp2.073.713", "0,863", "23,0%", "Rp1.236.978 (± 106.142)"],
    ["XGBoost", "A. Spesifikasi", "**Rp928.163**", "**Rp1.959.492**", "**0,878**", "23,4%", "Rp1.208.400 (± 94.141)"],
    ["Random Forest", "B. Spek + Kondisi", "Rp1.091.834", "Rp2.245.145", "0,840", "24,6%", "Rp1.256.259 (± 190.943)"],
    ["Gradient Boosting", "B. Spek + Kondisi", "Rp1.006.127", "Rp2.245.289", "0,840", "22,2%", "Rp1.222.116 (± 168.603)"],
    ["XGBoost", "B. Spek + Kondisi", "Rp931.009", "Rp2.016.882", "0,871", "22,4%", "**Rp1.202.511** (± 173.117)"],
  ], [17, 17, 13, 14, 8, 9, 22], [2, 3, 4, 5, 6]),
  ...figure("01_perbandingan_model.png", "Perbandingan MAE dan RMSE pada data uji untuk kedua set fitur"),
  P("**XGBoost** unggul pada kedua set fitur, dengan MAE sekitar Rp0,93 juta dan R² 0,87–0,88. Berdasarkan validasi silang, urutannya konsisten pada kedua set fitur: XGBoost, kemudian Gradient Boosting, kemudian Random Forest. Pada data uji dengan set A, Random Forest sedikit lebih baik daripada Gradient Boosting, tetapi selisihnya kecil (Rp15 ribu) dan berbalik pada validasi silang. Secara umum, temuan bahwa metode boosting setara atau lebih baik daripada Random Forest sejalan dengan Rehman et al. (2025) dan Wahyusari & Azizah (2025), sedangkan keunggulan XGBoost sejalan dengan Ozen et al. (2026)."),
  P("Nilai R² penelitian ini (0,87) lebih rendah daripada beberapa studi rujukan (0,93–0,99). Perbedaan ini wajar karena data penelitian berupa harga penawaran C2C dengan informasi yang diekstraksi dari teks bebas, bukan data terstruktur berukuran besar."),
);

add(H2("10. Uji Kontribusi Sub-Atribut Kondisi Fisik"),
  P("Pengujian ini menjawab celah penelitian, yaitu apakah penambahan sub-atribut kondisi fisik terstruktur menurunkan MAE dan RMSE. Selisih didefinisikan sebagai Δ = galat(A) − galat(B), sehingga **nilai positif berarti kondisi membantu**. Hasilnya disajikan pada Tabel 8."),
  ...table("Perubahan galat setelah menambahkan sub-atribut kondisi (data uji)", ["Model", "MAE A → B", "Perubahan MAE", "IK 95% ΔMAE", "Perubahan RMSE", "IK 95% ΔRMSE"], [
    ["Random Forest", "Rp952.836 → Rp1.091.834", "+14,6% (memburuk)", "[−Rp301.716 ; Rp4.099]", "+12,5% (memburuk)", "[−Rp775.517 ; Rp166.692]"],
    ["Gradient Boosting", "Rp967.637 → Rp1.006.127", "+4,0% (memburuk)", "[−Rp151.748 ; Rp66.342]", "+8,3% (memburuk)", "[−Rp344.754 ; −Rp52.358]"],
    ["XGBoost", "Rp928.163 → Rp931.009", "+0,3% (tetap)", "[−Rp108.769 ; Rp89.359]", "+2,9% (memburuk)", "[−Rp200.097 ; Rp45.333]"],
  ], [16, 22, 14, 17, 14, 17]),
  P("Tidak satu pun model menunjukkan penurunan galat setelah sub-atribut kondisi ditambahkan. Interval kepercayaan 95% untuk ΔMAE mencakup nol pada ketiga model. Pada Random Forest, interval tersebut hampir seluruhnya negatif: 96,9% sampel bootstrap menunjukkan model dengan kondisi lebih buruk. Pada Gradient Boosting, RMSE memburuk secara bermakna karena intervalnya seluruhnya negatif."),
  P("Hasil validasi silang pada data latih menunjukkan pola serupa. Set B hanya menurunkan MAE CV sebesar 1,2% (Gradient Boosting), 0,5% (XGBoost), dan 0,1% (Random Forest). Penurunan ini jauh lebih kecil daripada simpangan baku antar-fold (± Rp94–191 ribu)."),
  P("Dengan demikian, **hipotesis bahwa sub-atribut kondisi fisik terstruktur menurunkan galat prediksi tidak didukung oleh data penelitian ini.** Sejalan dengan Tahap 1, yang menyatakan bahwa kontribusi kondisi “diuji secara empiris, bukan diasumsikan pasti signifikan”, temuan negatif ini tetap merupakan hasil ilmiah yang sah. Penyebabnya dibahas pada Subbab 15."),
);

add(H2("11. Kepentingan Fitur"),
  P("Kepentingan fitur diukur dengan **permutation importance** pada data uji untuk model terbaik (XGBoost, set B). Ukuran yang dipakai adalah kenaikan MAE ketika nilai satu fitur diacak (Gambar 3 dan Tabel 9)."),
  ...figure("03_kepentingan_fitur.png", "Permutation importance – XGBoost (Spesifikasi + Kondisi)", 440),
  ...table("Sepuluh fitur terpenting", ["Peringkat", "Fitur", "Kelompok", "Kenaikan MAE"], [
    ["1", "prosesor_tier", "Spesifikasi", "Rp1.526.843"],
    ["2", "usia_bulan", "Spesifikasi", "Rp1.246.218"],
    ["3", "merek", "Spesifikasi", "Rp1.028.440"],
    ["4", "storage_gb", "Spesifikasi", "Rp421.012"],
    ["5", "ram_gb", "Spesifikasi", "Rp405.162"],
    ["6", "kamera_mp", "Spesifikasi", "Rp254.355"],
    ["7", "layar_inch", "Spesifikasi", "Rp195.021"],
    ["8", "status_garansi", "**Kondisi fisik**", "Rp191.128"],
    ["9", "baterai_mah", "Spesifikasi", "Rp114.917"],
    ["10", "provinsi", "Lokasi", "Rp91.490"],
  ], [14, 30, 26, 30], [0, 3]),
  P("Harga terutama ditentukan oleh **kelas prosesor, usia perangkat, dan merek**. Kuatnya pengaruh usia sejalan dengan Makov et al. (2019), yang menemukan usia sebagai penjelas depresiasi terbesar. Atribut kondisi yang paling berpengaruh adalah **status garansi** (peringkat 8), kemungkinan karena garansi resmi (misalnya iBox atau SEIN) membedakan unit resmi dari unit internasional. Atribut kondisi lain memberikan kontribusi kecil: kondisi bodi Rp42 ribu, kerusakan hardware Rp38 ribu, kelengkapan Rp31 ribu, kondisi layar Rp22 ribu, dan battery health Rp14 ribu. Flag kerusakan individual memberikan kontribusi hampir nol."),
);

add(H2("12. Strategi Missing Values untuk Battery Health"),
  P("Kolom battery_health_pct kosong pada 84% data. Tiga strategi dibandingkan dengan 5-fold cross-validation pada data latih menggunakan model dan hyperparameter terbaik (Tabel 10)."),
  ...table("Perbandingan strategi penanganan battery health (5-fold CV, data latih)", ["Strategi", "MAE CV", "Simpangan baku", "R² CV"], [
    ["Imputasi median", "Rp1.222.273", "Rp170.790", "0,826"],
    ["Imputasi median + indikator missing", "Rp1.202.511", "Rp173.117", "0,828"],
    ["Kolom dibuang", "Rp1.199.755", "Rp152.711", "0,829"],
  ], [40, 20, 20, 20], [1, 2, 3]),
  P("Selisih antarstrategi kurang dari Rp23 ribu, jauh di bawah simpangan baku antar-fold. Dengan kata lain, battery health terlalu jarang tersedia untuk memberikan informasi yang berarti, dan membuang kolom tersebut sama baiknya dengan mengimputasinya. Model utama tetap memakai median dan indikator missing sesuai rancangan awal."),
);

add(H2("13. Learning Curve"),
  P("Learning curve disusun dengan 5-fold cross-validation pada data latih menggunakan delapan ukuran sampel latih (Gambar 4)."),
  ...figure("04_learning_curve.png", "Learning curve XGBoost (MAE validasi dan latih terhadap jumlah data latih)", 430),
  P("MAE validasi turun dari Rp1,84 juta pada 89 data menjadi Rp1,20 juta pada 896 data, dan masih turun sekitar Rp69 ribu di antara dua titik terakhir. Artinya, kurva **belum mencapai titik jenuh** (Rajput et al., 2023). Selisih yang besar antara galat latih (Rp0,51 juta) dan galat validasi juga menunjukkan bahwa model masih dibatasi oleh jumlah data. Penambahan data diperkirakan masih dapat menurunkan galat."),
);

add(H2("14. Analisis Galat Model Terbaik"),
  ...figure("02_prediksi_vs_aktual.png", "Harga prediksi terhadap harga aktual pada data uji (XGBoost, set B)", 330),
  ...table("Galat model terbaik per merek (data uji)", ["Merek", "n uji", "MAE", "RMSE", "R²", "MAPE"], [
    ["Apple", "82", "Rp1.167.593", "Rp1.908.605", "0,896", "18,9%"],
    ["Samsung", "66", "Rp896.658", "Rp1.242.748", "0,948", "24,6%"],
    ["Vivo", "48", "Rp859.057", "Rp1.504.514", "0,895", "16,7%"],
    ["Xiaomi", "43", "Rp499.676", "Rp851.116", "0,862", "27,8%"],
    ["Oppo", "42", "Rp1.046.919", "Rp3.787.876", "0,376", "27,1%"],
  ], [18, 12, 20, 20, 12, 18], [1, 2, 3, 4, 5]),
  P("Model paling akurat pada Samsung (R² 0,95) dan paling lemah pada Oppo (R² 0,38). Rendahnya kinerja pada Oppo disebabkan oleh beberapa unit kelas atas berharga tinggi (seri Find X dan ponsel lipat) yang jumlahnya sedikit pada data latih, sehingga RMSE Oppo tinggi meskipun MAE-nya sedang. Sebaliknya, Xiaomi memiliki MAE terendah dalam Rupiah tetapi MAPE tertinggi, karena harga unitnya relatif murah sehingga selisih kecil sudah bernilai besar secara persentase."),
);

add(H2("15. Pembahasan"),
  P("Temuan utama penelitian ini adalah bahwa sub-atribut kondisi fisik yang diekstraksi dari teks iklan **tidak menambah daya prediksi** di atas spesifikasi teknis. Beberapa faktor kemungkinan menjelaskan hal ini:"),
  N("**Ketersediaan informasi rendah.** Sebanyak 51% iklan tidak menyebut kondisi layar, 52% tidak menyebut status garansi, dan 84% tidak menyebut battery health. Sinyal kondisi hanya hadir pada sebagian data.", "num2"),
  N("**Karakter harga penawaran.** Penjual cenderung memasang harga mengikuti harga pasaran model, sehingga cacat kecil belum tentu tercermin pada harga yang diiklankan (berbeda dengan harga transaksi).", "num2"),
  N("**Informasi kondisi sebagian sudah terwakili.** Usia perangkat dan kelas prosesor sudah menyerap sebagian variasi kondisi, karena unit yang lebih tua cenderung memiliki kondisi lebih buruk.", "num2"),
  N("**Galat ekstraksi.** Aturan berbasis kata kunci belum divalidasi secara manual, sehingga kesalahan pelabelan dapat menutupi efek kondisi yang sebenarnya.", "num2"),
  N("**Rasio fitur dan data.** Set B menambahkan sekitar 25 kolom hasil one-hot encoding pada data latih yang hanya berisi 1.121 baris. Random Forest, yang memilih fitur secara acak di setiap pemisahan, paling terdampak oleh fitur yang lemah sinyalnya, dan karena itu mengalami penurunan kinerja terbesar.", "num2"),
  P("Makov et al. (2019) menemukan bahwa skor kondisi berpengaruh signifikan pada data eBay yang jauh lebih besar dengan regresi linier. Perbedaan ini mengisyaratkan bahwa efek kondisi mungkin ada tetapi kecil, sehingga dibutuhkan data yang lebih banyak dan label kondisi yang lebih andal untuk mendeteksinya. Satu-satunya atribut kondisi yang berkontribusi jelas adalah status garansi, yang dalam konteks Indonesia juga merupakan penanda jalur distribusi (resmi atau internasional)."),
);

add(H2("16. Kesimpulan"),
  N("Tahap 2 menghasilkan dataset primer berisi 1.402 iklan smartphone bekas OLX dari lima merek, dengan 15 sub-atribut kondisi fisik yang diekstraksi dari teks iklan dan spesifikasi teknis yang digabungkan dari tabel spesifikasi model.", "num3"),
  N("XGBoost merupakan model terbaik (MAE Rp931 ribu, RMSE Rp2,02 juta, R² 0,871 dengan set fitur lengkap). Berdasarkan validasi silang, Gradient Boosting lebih baik daripada Random Forest, sehingga metode boosting mengungguli baseline.", "num3"),
  N("Penambahan sub-atribut kondisi fisik terstruktur tidak menurunkan MAE maupun RMSE pada ketiga model. Hipotesis celah penelitian tidak didukung oleh dataset ini, dan status garansi merupakan satu-satunya atribut kondisi dengan kontribusi yang jelas.", "num3"),
  N("Strategi penanganan battery health (median, median dengan indikator, atau dibuang) tidak berpengaruh berarti karena 84% datanya kosong.", "num3"),
  N("Learning curve belum mencapai titik jenuh, sehingga 1.402 data belum mencukupi untuk mencapai kinerja maksimum model.", "num3"),
);

add(H2("17. Saran"),
  B("Melaksanakan validasi manual atas 150 sampel untuk mengukur akurasi ekstraksi kondisi, lalu memperbaiki aturan dan mengulang uji kontribusi."),
  B("Menambah data dari Tokopedia dan Shopee atau melakukan pengambilan ulang pada periode lain, sesuai indikasi learning curve."),
  B("Menguji kontribusi kondisi pada subset iklan yang benar-benar menyebutkan kondisi, atau pada platform yang menyediakan kolom kondisi terstruktur."),
  B("Mencoba representasi model perangkat yang lebih rinci (misalnya target encoding pada nama model yang di-fit pada data latih) untuk menangkap perbedaan harga antarseri."),
  brk(),
);

// Lampiran
add(H1("LAMPIRAN"),
  H2("Lampiran 1. Hyperparameter Terbaik"),
  ...table("Hyperparameter terbaik hasil RandomizedSearchCV", ["Model", "Set fitur", "Hyperparameter"], [
    ["Random Forest", "A dan B", "n_estimators = 300; max_depth = 30; max_features = 0,5; min_samples_leaf = 1"],
    ["Gradient Boosting", "A", "n_estimators = 1000; learning_rate = 0,02; max_depth = 4; subsample = 0,85; min_samples_leaf = 3"],
    ["Gradient Boosting", "B", "n_estimators = 700; learning_rate = 0,05; max_depth = 3; subsample = 0,85; min_samples_leaf = 3"],
    ["XGBoost", "A", "n_estimators = 700; learning_rate = 0,02; max_depth = 6; subsample = 1,0; colsample_bytree = 0,8; reg_lambda = 0,5; reg_alpha = 0,1"],
    ["XGBoost", "B", "n_estimators = 200; learning_rate = 0,05; max_depth = 6; subsample = 0,85; colsample_bytree = 0,6; reg_lambda = 1; reg_alpha = 0,1"],
  ], [20, 12, 68]),
  H2("Lampiran 2. Struktur Berkas Penelitian"),
  ...table("Berkas data, kode, dan hasil", ["Berkas", "Isi"], [
    ["tahap2_data/data/1_raw/olx_raw.csv (.json)", "Data mentah 2.518 iklan"],
    ["tahap2_data/data/2_interim/dropped.csv", "Iklan yang dibuang beserta alasannya"],
    ["tahap2_data/data/3_final/dataset_clean.csv", "Dataset akhir 1.402 iklan (dipakai pemodelan)"],
    ["tahap2_data/data/3_final/specs_lookup.csv", "Tabel spesifikasi 384 model"],
    ["tahap2_data/scripts/", "Kode pembersihan, ekstraksi kondisi, dan penyusunan dataset"],
    ["tahap2_data/laporan/kamus_data.md", "Kamus data dan aturan pembersihan"],
    ["tahap3_model/tahap3_modelling.ipynb", "Notebook pemodelan dan evaluasi"],
    ["tahap3_model/output/", "Tabel hasil, gambar, dan model terbaik (model_terbaik.joblib)"],
    ["tahap3_model/prediksi.py", "Skrip prediksi harga dengan model terbaik"],
  ], [48, 52]),
  H2("Daftar Pustaka"),
  ...[
    "Kwak, M., Kim, H., & Thurston, D. (2012). Formulating second-hand market value as a function of product specifications, age, and conditions. __Journal of Mechanical Design, 134__(3), 032001.",
    "Makov, T., Fishman, T., Chertow, M. R., & Blass, V. (2019). What affects the secondhand value of smartphones: Evidence from eBay. __Journal of Industrial Ecology, 23__(3), 549–559. https://doi.org/10.1111/jiec.12806",
    "Ozen, B. B., Alaeddinoglu, M. F., & Aydin, T. (2026). Analysing the refurbished smart phone market with machine learning. __Trends in Business and Economics, 40__(1), 42–59.",
    "Rajput, D., Wang, W.-J., & Chen, C.-C. (2023). Evaluation of a decided sample size in machine learning applications. __BMC Bioinformatics, 24__(1), 48.",
    "Rehman, U. U., Lakho, S., Kumar, V., Basit, A., Ali, S., & Manav. (2025). ML-driven valuation of used smartphones. __International Journal of Innovations in Science & Technology, 7__(10), 1–9. https://doi.org/10.33411/IJIST/1722",
    "Vabalas, A., Gowen, E., Poliakoff, E., & Casson, A. J. (2019). Machine learning algorithm validation with a limited sample size. __PLoS ONE, 14__(11), e0224365.",
    "Wahyusari, R., & Azizah, N. (2025). Predicting smartphone prices based on key features using Random Forest and Gradient Boosting algorithms in a data mining framework. __International Journal for Applied Information Management, 5__(2).",
    "Wang, G.-Y. (2021). The brand effect: A case study in Taiwan second-hand smartphone market. __Journal of Social and Economic Statistics, 10__(1–2), 30–42.",
  ].map((t) => new Paragraph({ children: runs(t), alignment: AlignmentType.LEFT, indent: { left: 567, hanging: 567 }, spacing: { after: 120 } })),
);

// ---------- dokumen ----------
const numCfg = (ref) => ({ reference: ref, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
  style: { paragraph: { indent: { left: 567, hanging: 360 } } } }] });
const doc = new Document({
  creator: "Peneliti", title: "Laporan Tahap 2 dan 3 – Prediksi Harga Smartphone Bekas",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 360, after: 120 } } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 240, after: 240 }, keepNext: true, outlineLevel: 0, alignment: AlignmentType.CENTER } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [
    { reference: "bullet", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    numCfg("num1"), numCfg("num2"), numCfg("num3"),
  ] },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1701, bottom: 1701, left: 2268, right: 1701 } } },
    footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
      children: [new TextRun({ children: [PageNumber.CURRENT], size: 20 })] })] }) },
    children: C,
  }],
});
Packer.toBuffer(doc).then((b) => { fs.writeFileSync(OUT, b); console.log("ditulis:", OUT, b.length, "byte"); });
