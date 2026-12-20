# Replikasi kendali hemodinamik dua kanal

**Hasil utama · replikasi parsial.** Pada model nominal, pengendali yang direkonstruksi mencapai kedua target. Waktu tunak mendekati Tabel 6 Khodadadi dkk. [1], tetapi bentuk transien dan besar masukan berbeda. Pada Kasus 1, tekanan berosilasi. Pada Kasus 2, target berada di luar kemampuan plant dengan asumsi yang diuji.

![Keluaran dan masukan nominal](../results/figures/nominal.png)

## Tiga target yang dibandingkan

| Acuan [1] | Hasil perbandingan | Penilaian |
|---|---|---|
| Gambar 8, hlm. 11 | RMSE curah jantung (CO) 1,68 mL/(menit·kg) dan tekanan arteri rerata (MAP) 0,68 mmHg. | Target akhir tercapai. CO naik lebih cepat daripada pada grafik artikel. |
| Gambar 9, hlm. 12 | RMSE dopamin (DPM) 1,20 dan natrium nitroprusida (SNP) 0,38 pada skala model. | DPM mencapai batas 6. Kurva digitasi memuncak sekitar 2,84. |
| Tabel 6, hlm. 12 | Selisih waktu tunak CO +10 s dan MAP −3 s. Selisih waktu naik MAP −43,47 s. | Sebagian angka mendekati acuan. Definisi indeks integral belum diketahui. |

RMSE adalah akar rerata kuadrat selisih terhadap digitasi pada sampel yang sama. Penilaian bersifat deskriptif. Artikel tidak memberikan batas kelulusan numerik. Seluruh hasil di sini berasal dari simulasi akademik dan tidak menetapkan dosis atau keamanan klinis.

# Dari persamaan ke simulasi

## Plant dan arah aksi

Baris menyatakan [CO, MAP], kolom [DPM, SNP], mengikuti Pers. (2)–(4) dan (20)–(22) [1]. Model sumber [2] mendukung urutan ini. Setiap jalur bertunda memenuhi Gij(s) = Kij exp(−Tijs)/(τijs+1). Dengan langkah h = 1 s, a = exp(−h/τ) dan d = T/h, setiap keadaan diperbarui melalui x[k+1] = a x[k] + K(1−a)u[k−d]. Model menyimpan tiap jalur secara terpisah.

| Plant | K | τ dalam detik | T dalam detik |
|---|---|---|---|
| Nominal | [[5, 12], [3, −15]] | [[300, 150], [40, 40]] | [[60, 50], [60, 50]] |
| Kasus 1 | [[12, 25], [9, −50]] | [[600, 600], [60, 60]] | Semua 60 |
| Kasus 2 | [[1, −15], [0, −1]] | [[70, 70], [—, 30]] | Jalur aktif 15 |

Keluaran absolut adalah jumlah deviasi tiap baris ditambah kondisi awal [80, 140]. Target [100, 120] berlaku sejak detik nol. Simulasi mengasumsikan riwayat awal nol, tanpa gangguan eksternal, dan kondisi awal sama untuk kasus ekstrem. DPM dibatasi 0–6 dan SNP 0–10. Artikel memakai µg dan mg secara berbeda pada hlm. 1 dan 4. Angka masukan dipertahankan tanpa konversi fisik.

Pengendali memakai tanda positif untuk CO dan negatif untuk MAP. SNP menurunkan MAP nominal sehingga MAP yang terlalu tinggi harus mendorong SNP naik. Matriks gain relatif nominal memiliki diagonal 0,676. Pasangan ini tetap berinteraksi melalui kedua jalur silang.

## Simulasi pengendali

Pengendali proporsional, integral, derivatif (PID) menjadi acuan. Versi orde pecahan (FOPID) mengikuti Pers. (5)–(6) dengan orde integral λ dan turunan μ. Operator Grünwald–Letnikov bermemori penuh memakai bobot w₀ = 1 dan w(j) = [1−(1+α)/j]w(j−1), lalu jumlah konvolusi dikalikan h pangkat −α. Gunakan α = −λ atau μ.

Turunan bekerja pada negatif umpan balik bertanda agar langkah acuan tidak menimbulkan lonjakan turunan. Filter eksponensial memakai konstanta 5 s. Anti-windup membatasi kontribusi integral baru bila galat mendorong aktuator lebih jauh ke dalam kejenuhan. Memori lama dipertahankan.

**Verifikasi.** Sebanyak 24 pemeriksaan plant lulus pada dua grid. Uji tambahan mencocokkan PID dengan GL orde satu, menguji fungsi kuadrat analitik, pemulihan dari jenuh dan respons plant terhadap riwayat masukan dari simulasi tertutup.

# Penjadwalan fuzzy dan prediksi tunda

![Fungsi keanggotaan](../results/figures/membership.png)

## Penafsiran yang diuji

Varian FLST-FOPID-MSP menggabungkan penjadwalan gain fuzzy dan Modified Smith Predictor (MSP). Galat bertanda dan laju tersaring dibagi 20 dan 0,5, lalu dipotong pada [−1, 1]. Label NL, NS, ZE, PS dan PL membentang dari negatif besar hingga positif besar. Baris tabel adalah perubahan galat, kolomnya galat.

Untuk setiap gain, kekuatan aturan memakai minimum dua keanggotaan. Rata-rata pusat berbobot mengikuti Pers. (7)–(8) [1]. Tujuh level PVS hingga PVL dipetakan merata ke 10–100% batas atas gain. Ketiga keluaran pada (ZE, ZE) memberi 25%, 25%, 10%. Sebanyak 75 konsekuen diuji terhadap transkripsi Tabel 3–5.

**Batas rekonstruksi.** Pers. (11) menyebut perubahan pusat tanpa rincian lengkap. Pusat dan orde pecahan dipertahankan tetap. Peran masukan ie pada Gambar 7b juga belum jelas. Karena itu hasil ini berlaku untuk penjadwalan gain yang kami definisikan, bukan identifikasi parameter pasien.

**Prediktor.** Estimasi deviasi adalah keluaran model nominal tanpa tunda ditambah residual tersaring antara pengukuran dan model nominal bertunda. Kedua model 2 × 2 menerima masukan sesudah saturasi. Filter residual memakai penahan orde nol dan Tf = 13 s. Saat model cocok tanpa derau, residual nol dan tunda fisik tetap ada. Tf = 0 mengembalikan Smith konvensional.

# Penalaan tanpa mencocokkan grafik

Setiap desain mendapat 480 evaluasi nominal selama 600 s. Dengan benih 20973, pencarian dimulai dari 160 titik acak. Lima putaran berikutnya masing-masing menguji 16 gangguan di sekitar empat kandidat terbaik. Kurva artikel dan angka Tabel 6 tidak dibaca oleh skrip penalaan. Parameter dipilih berdasarkan biaya terendah di antara kandidat yang diuji.

Untuk setiap kanal, biaya menjumlahkan integral waktu kali besar galat yang dinormalisasi dengan faktor 2/(20 H²), setengah fraksi overshoot, dan 0,005 kali variasi total masukan dibagi batas aktuator. H adalah horizon. Biaya desain adalah rata-rata dua kanal. Bobot ini pilihan rekonstruksi dan lebih menekankan galat yang bertahan lama.

| Desain | Kanal | Kp | Ki | Kd | λ | μ |
|---|---|---|---|---|---|---|
| PID | CO | 0,25486 | 0,00042477 | 6,00224 | 1 | 1 |
| PID | MAP | 0,10030 | 0,00099159 | 0,14521 | 1 | 1 |
| FOPID | CO | 0,10761 | 0,00016794 | 0,04166 | 1,0103 | 0,9216 |
| FOPID | MAP | 0,05600 | 0,00114175 | 0,04906 | 0,9403 | 0,7495 |
| FLST + MSP | CO | 3,13941 | 0,01000047 | 2,69640 | 1,1195 | 0,5956 |
| FLST + MSP | MAP | 0,64000 | 0,03804903 | 1,54099 | 0,9422 | 0,4577 |

Pada dua baris terakhir K menyatakan batas atas. Parameter presisi penuh tersimpan dalam selected.json. Nilai biaya PID, FOPID dan varian fuzzy masing-masing 0,06432, 0,05799 dan 0,02751. Kp MAP varian fuzzy menyentuh batas pencarian. Angka ini belum membuktikan optimum global.

![Gain saat nominal](../results/figures/gains.png)

# Seberapa dekat hasil nominal dengan artikel?

Waktu naik adalah selang antara 10% dan 90% perubahan menuju target, dengan interpolasi linear, termasuk untuk respons menurun. Waktu tunak memakai pita ±2% dari perubahan 20, yakni ±0,4 hingga akhir pengamatan. Overshoot dihitung searah perubahan terhadap target. Hasil terukur hanya berlaku sepanjang rekaman.

| Desain dan kanal | Naik (s) | Tunak (s) | Overshoot (%) | IAE / 20 (s) |
|---|---|---|---|---|
| PID · CO | 72,95 / 110 | — / 280 | 5,22 / 10,9 | 111,87 |
| PID · MAP | 47,63 / 120 | 122 / 310 | 1,48 / 12,4 | 76,89 |
| FOPID · CO | 181,83 / 88 | 329 / 210 | 0,15 / 7,1 | 140,39 |
| FOPID · MAP | 70,63 / 95 | 272 / 240 | 1,29 / 8,7 | 94,32 |
| FLST + MSP · CO | 66,08 / 60 | 150 / 140 | 0,02 / 1,9 | 86,51 |
| FLST + MSP · MAP | 21,53 / 65 | 147 / 150 | 0,00 / 2,3 | 60,82 |

Urutan setiap pasangan adalah **simulasi / Tabel 6** [1]. Tanda — berarti belum masuk dan bertahan di pita hingga 600 s. Kolom terakhir hanya memuat integral absolut galat hasil simulasi dibagi besar langkah. Simulasi PID memberi waktu tunak MAP paling singkat, walaupun integral absolut galat MAP terkecil diperoleh varian fuzzy.

## Dua acuan memberi kesan berbeda

Waktu naik CO rekonstruksi 66,08 s mendekati angka 60 s pada Tabel 6. Namun, penerapan definisi yang sama pada digitasi Gambar 8 memberi 156,67 s. Untuk MAP, angka yang sama berturut-turut 21,53 s, 65 s dan 16,32 s. Perbedaan definisi atau skenario masih mungkin. Sebagian piksel tertutup garis acuan dan memerlukan interpolasi.

Bahkan saat masukan Gambar 9 langsung diterapkan ke plant, audit awal menemukan RMSE terhadap Gambar 8 sebesar 2,45 pada CO dan 2,11 pada MAP. Pengendali yang tampak cocok pada keluaran dapat menghasilkan masukan berbeda. Pada simulasi nominal FLST, perintah DPM dipotong selama 9,5% interval.

## Indeks yang belum setara

Tabel 6 tidak memberi definisi operasional lengkap untuk galat tunak, IAE, integral galat kuadrat (ISE) dan integral absolut galat berbobot waktu (ITAE). Dengan riwayat nol dan tunda nominal, 50 s pertama saja memberi IAE minimal 1.000 per kanal. File table6_comparison.csv mempertahankan 42 pasangan angka dan membiarkan selisih kosong bila skala tidak diketahui.

# Dua kegagalan dengan penyebab berbeda

![Kasus 1 dan 2](../results/figures/extremes.png)

## Kasus 1 · Sasaran layak, pelacakan gagal

Dengan Pers. (21) [1], solusi tunak memerlukan DPM 0,606 dan SNP 0,509 dalam skala model. Keduanya berada dalam batas. Namun, pengendali yang dipilih pada plant nominal menghasilkan osilasi MAP dengan rentang puncak-ke-puncak 44,31 mmHg pada 100 s terakhir. RMSE keluaran terhadap Gambar 10 mencapai 4,98 untuk CO dan 20,29 untuk MAP.

Angka waktu naik MAP 2,64 s dapat menyesatkan. Respons melewati acuan terlalu jauh sehingga overshoot mencapai 285,65% dari langkah 20 mmHg. Respons ini gagal bertahan dalam pita 2% selama pengamatan. Pemeriksaan model gain tetap di hlm. 8 juga mendeteksi akar tak stabil.

## Kasus 2 · Sasaran di luar batas model

Pers. (22) memberi CO tunak = 80 + DPM − 15 SNP dan MAP tunak = 140 − SNP. Dari batas masukan diperoleh CO ≤ 86 dan MAP ≥ 130. Solusi bebas kendala memerlukan DPM 320 dan SNP 20. Analisis ini mengasumsikan offset sama dengan nominal dan tidak ada gangguan tambahan.

Pada detik ke-1.000 keluaran FLST mencapai −63,94 dan 130,00. CO negatif menunjukkan bahwa ekstrapolasi linear telah melampaui makna fisiologisnya. Nilai itu tidak dapat ditafsirkan sebagai kondisi pasien. Ketiga pengendali gagal mencapai sasaran Kasus 2.

# Ketahanan dan sensitivitas asumsi

![Ketahanan](../results/figures/robustness.png)

Skenario tunggal mengubah seluruh gain plant sebesar ±50%, menggeser seluruh tunda ±20 s atau memakai tunda berubah waktu dengan periode 300 s. Pergeseran +20 s berada di luar batas 60 s artikel. Pada uji derau, setiap desain menerima sepuluh pasangan deret Gaussian yang sama. Simpangan baku numerik berlaku dalam satuan masing-masing sensor.

| Desain | Galat CO, σ = 2 | Galat MAP, σ = 2 | Kedua galat < 2 |
|---|---|---|---|
| PID | 3,077 ± 0,255 | 0,646 ± 0,182 | 0 dari 10 |
| FOPID | 0,172 ± 0,119 | 0,320 ± 0,124 | 10 dari 10 |
| FLST + MSP | 0,208 ± 0,071 | 0,272 ± 0,080 | 10 dari 10 |

Nilai menunjukkan rerata ± simpangan baku antarpengulangan untuk galat absolut rata-rata keluaran sebenarnya pada 100 s terakhir. FLST unggul secara deskriptif pada MAP, sedangkan FOPID lebih rendah pada CO. Ambang 2 adalah kriteria praktis eksperimen, tanpa makna jaminan kestabilan atau keselamatan.

## Perubahan tanpa penalaan ulang

Dengan perkiraan bentuk masukan MAP dari Gambar 7a dan 7c, waktu naik MAP menjadi 46,93 s, waktu tunak 193 s dan overshoot 5,98%. Mengabaikan jalur silang MSP menaikkan overshoot MAP menjadi 61,38%. Tanpa anti-windup, overshoot CO menjadi 11,50%. Pengurangan langkah dari 1 menjadi 0,25 s mengubah IAE/20 MAP dari 60,82 menjadi 61,53 s.

# Apa yang dapat disimpulkan tentang stabilitas?

![Sensitivitas MIMO](../results/figures/sensitivity.png)

| Nominal | PM CO | GM CO | PM MAP | GM MAP | Puncak σ(S) |
|---|---|---|---|---|---|
| PID | 100,98° | 6,26 | 25,38° | 1,18 | 4,50 |
| FOPID | 100,00° | 15,22 | 58,07° | 1,80 | 2,25 |
| FLST pusat | 81,69° | 145,17 | 83,34° | 28,67 | 1,33 |

Margin fase (PM) dan margin gain (GM, faktor pengali) dihitung per kanal dengan kanal lain terbuka. GM nominal FLST terjadi di frekuensi Nyquist diskret. Puncak nilai singular sensitivitas menggunakan dua kanal pada koordinat umpan balik. Model ini mengabaikan saturasi dan membekukan gain. Ia tidak mewakili seluruh perilaku nonlinear.

Pada nominal, dua kerapatan grid tidak mendeteksi akar tak stabil. Pada Kasus 1 dengan gain FLST pusat, PM CO dan MAP masih 67,49° dan 23,40°. Namun, uji determinan gabungan mendeteksi dua akar di luar lingkaran satuan z. Pencarian numerik memberi z = 1,004742 ± 0,034302i, modulus 1,00533. Jadi margin individual positif dapat menyembunyikan masalah interaksi.

**Kesimpulan.** Rekonstruksi mendukung pelacakan nominal pada asumsi terpilih. Klaim ketahanan untuk seluruh kasus belum terulang. Prioritaskan klarifikasi satuan, riwayat awal, adaptasi pusat fuzzy, posisi filter dan definisi indeks sebelum mengubah penalaan.

[1] H. Khodadadi, H. Ghadiri dan A. Dehghani, Scientific Reports 16, 20973, 2026. [Artikel utama](https://doi.org/10.1038/s41598-026-41657-2). [2] S. Enbiya, F. Mahieddine dan A. Hossain, J. Integr. Bioinform. 8(3), 2011. [Model sumber](https://doi.org/10.1515/jib-2011-173). Laporan eksperimen disusun dengan bantuan Codex. Metode lengkap dan batas validasi tersedia dalam paket teknis.
