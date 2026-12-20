# Audit teknis replikasi kendali hemodinamik

Studi Khodadadi dkk. [1] mengatur curah jantung (CO) dan tekanan arteri rerata (MAP) melalui dua masukan model, dopamin (DPM) dan natrium nitroprusida (SNP). Audit ini menguji dasar matematis replikasi yang akan dikerjakan kelompok.

**Keputusan fase 0.** Pertahankan persamaan plant dan gunakan implementasi baru yang sudah diuji untuk model bertunda tetap. Tunda penilaian keberhasilan pengendali sampai kode, skenario, dan metriknya tersedia dari rekonstruksi mandiri. Klaim “replikasi parsial” masih merupakan kesimpulan draf.

## Temuan yang menentukan desain eksperimen

**1. Kelayakan mendahului penalaan.** Dengan kondisi awal yang dipakai draf dan batas pada hlm. 4 artikel, Kasus 2 hanya memungkinkan CO hingga 86 dan MAP paling rendah 130 pada keadaan tunak. Targetnya 100 dan 120. Penalaan gain tidak dapat mengatasi kendala ini.

**2. Grafik perlu diperiksa berpasangan.** Ketika kurva masukan Gambar 9 diterapkan pada Pers. (20), galat RMS terhadap Gambar 8 mencapai 2,45 untuk CO dan 2,11 mmHg untuk MAP. Selisih ini timbul sebelum pemilihan pengendali. Riwayat awal, gangguan, skala, tunda dan digitasi masih perlu dibedakan sebagai kemungkinan penyebab.

**3. Sebagian asumsi bisa dikoreksi sekarang.** Artikel menyebut kondisi awal, batas bawah masukan dan rentang grafis fuzzy MAP. Satuan obat tetap ambigu. Hasil hanya berlaku pada skala model simulasi dan tidak dapat digunakan untuk menetapkan dosis.

## Inventaris awal dan asal bukti

| Sumber | Pemeriksaan | Fungsi dalam audit |
|---|---|---|
| Panduan dosen, DOCX | 48 paragraf dan 3 tabel | Syarat, langkah replikasi, enam bobot dan integritas akademik. |
| Artikel utama [1] | 17 halaman, versi penerbit | Semua 22 persamaan, 8 tabel dan 13 gambar ditelaah menurut konteksnya. |
| Draf kelompok, DOCX | 145 paragraf, 11 tabel dan 6 gambar | Isi utama, Lampiran A–G, cuplikan kode, struktur serta format. |
| PDF draf dari Downloads | 20 halaman | Pemeriksaan tata letak. Penomoran draf dalam audit merujuk ke PDF ini. |
| Instruksi pengguna, TXT | 13 bagian | Batas fase audit, keterlacakan dan prinsip kerja. |

Folder proyek awalnya kosong. Salinan sumber disimpan di references/ dan baseline/. Ukuran dan SHA-256 tercatat di docs/inventaris.csv. Ketiga salinan dari Downloads cocok dengan berkas asal. Pengguna mengonfirmasi persetujuan dosen dan ketiadaan paket lama. Tidak ada kode lengkap atau data mentah yang tertanam dalam draf.

# Kepatuhan terhadap panduan dosen

Tabel ini menilai bukti pada draf dan lampiran lama. Hasil baru dicatat terpisah. Bobot adalah bobot resmi, tanpa perkiraan nilai mahasiswa.

| Kriteria dan bobot | Bukti saat ini | Syarat yang masih perlu dipenuhi |
|---|---|---|
| Implementasi 20% | **Sebagian.** Bab 3 dan cuplikan Lampiran C. | Diagram blok belum ada. Buktikan tanda loop, tunda, GL, fuzzy, MSP dan saturasi dari kode yang dapat dijalankan. |
| Ketepatan hasil 20% | **Sebagian.** Gambar 1–3 dan Tabel 3 membandingkan hasil. | Tetapkan 2–3 target utama. Pisahkan kalibrasi B dan pengujian independen. Bandingkan angka serta kurva dengan definisi metrik setara. |
| Ekstraksi 15% | **Sebagian.** Lampiran A dan 14 asumsi di B. | Tambahkan halaman, semua persamaan dan skenario, perbaiki satuan, A-3, A-6, A-10 dan A-14. Uji asumsi dominan. |
| Analisis selisih dan reprodusibilitas 15% | **Terhambat.** Bab 6 kritis, paket lama tidak ada. | Rekonstruksi bersih. Semua gambar dan tabel harus muncul tanpa keadaan notebook tersembunyi. |
| Analisis lanjutan 15% | **Sebagian.** Bab 5 menyebut margin dan tiga jenis gangguan. | Tentukan titik buka loop dan model diskret. Pisahkan tracking dari kestabilan. Jalankan ulang variasi gain, tunda dan derau. |
| Penulisan dan sitasi 15% | **Sebagian.** Sepuluh bagian, 11 pustaka. | Lengkapi identitas, kontribusi, sitasi gambar, dukungan tiap klaim dan deklarasi AI. |

## Pemeriksaan format dan kelengkapan

**Memenuhi pada salinan yang diperiksa.** PDF memuat 15 halaman sebelum lampiran, termasuk pustaka di hlm. 15. Abstrak Indonesia 224 kata dan Inggris 242 kata dengan pemisahan spasi, masing-masing di bawah 250. Ada kata kunci dua bahasa. DOCX berukuran A4, prosa utama Times New Roman 12 pt, spasi 1,5.

**Perlu disesuaikan.** Tabel isi memakai 9–10 pt dan spasi tunggal, keterangan gambar umumnya 11 pt. Panduan tidak menyebut pengecualian. Bagian pendahuluan dan metode tampak singkat dibanding alokasi. Lengkapi diagram dan periksa ulang panjang setelah ekspor.

**Belum dapat dinilai.** Kelompok 3–4 orang, eksklusivitas artikel, pemeriksaan kemiripan maksimal 20%, kepatuhan kebijakan AI kampus, kanal pengumpulan, serta kesiapan presentasi 10 menit dan tanya jawab 5 menit.

# Model yang dapat dipertahankan

## P0 · Tetapkan urutan sinyal dan satuan

Daftar singkatan [1, hlm. 1–2] menempatkan SNP dan MAP lebih dahulu. Pers. (2)–(4) dan (20)–(22), serta model sumber [2, Pers. (1)–(2)], justru memetakan **u = [DPM, SNP]ᵀ** ke **y = [CO, MAP]ᵀ**. Urutan kedua inilah yang digunakan draf dan kode baru. Pengujian satu masukan pada satu waktu membedakan kolom yang tertukar.

| Jalur nominal | K | τ (s) | T (s) | Arti perubahan menurut model |
|---|---|---|---|---|
| DPM → CO | 5 | 300 | 60 | CO bertambah secara lambat. |
| SNP → CO | 12 | 150 | 50 | SNP ikut menaikkan CO nominal. |
| DPM → MAP | 3 | 40 | 60 | DPM juga menaikkan MAP. |
| SNP → MAP | −15 | 40 | 50 | Kenaikan SNP menurunkan MAP. |

K menyatakan perubahan tunak keluaran per satuan masukan model. T adalah waktu tunda, sedangkan τ mengatur kecepatan respons setelah tunda. Nilai berasal dari Tabel 1 dan Pers. (20) [1, hlm. 4 dan 9]. Rincian dua kasus ekstrem ada di configs/plant.csv.

**CO.** Hlm. 4 dan 9, sumbu Gambar 8, serta [2, bagian 2 dan 4] mendukung mL/(menit·kg) untuk 80 → 100. Daftar singkatan menulis L/menit. Jika massa tubuh M kg diketahui, nilai dalam L/menit ialah CO per kg dikali M/1000. Jangan hilangkan dimensi CO seperti A-14. Hanya baris pertama K yang terkait satuan CO.

**Masukan.** Hlm. 1 memakai µg/(kg·menit), sedangkan hlm. 4 dan teks [2, bagian 2] memakai mg/(menit·kg). Faktor skalanya 1.000. Pertahankan angka model tanpa menyatakan dosis fisik. Bila unit masukan diubah, gain, batas dan pengendali harus dikonversi secara konsisten.

## P0 · Pisahkan keadaan awal dari riwayat sebelum simulasi

Nilai awal [80, 140] dan sasaran [100, 120] tertulis di hlm. 9. Batas 0 ≤ DPM ≤ 6 dan 0 ≤ SNP ≤ 10 tercetak di hlm. 4. Hanya riwayat nol, implementasi saturasi dan anti-windup yang perlu diasumsikan di sini. Hlm. 15 menyatakan saturasi aktuator tidak dimodelkan secara eksplisit dalam desain artikel.

Untuk offset tetap gunakan y(t) = y₀ + Δy(t), dengan ΔY(s) = G(s)ΔU(s) + D(s). Dalam transformasi Laplace, offset konstan menjadi y₀/s. Bentuk y(s) = y₀ + G(s)u(s) pada Bab 3.2 mencampur dua domain. Audit memakai D = 0 dan masukan awal nol.

# Uji plant sebelum integrasi pengendali

## Bukti numerik baru · 24 dari 24 pemeriksaan lulus

Untuk tiap jalur aktif, Pers. (4) memberi respons langkah satuan nol sampai T, lalu K[1 − exp(−(t−T)/τ)]. Dengan masukan ditahan tetap selama h, tetapkan a = exp(−h/τ) dan d = T/h. Rekursi di src/plant.py adalah x[k+1] = a x[k] + K(1−a)u[k−d]. Keadaan mula-mula nol. Jumlahkan dua jalur sebaris dan tambahkan offset sekali.

Setiap kolom diberi langkah satuan terpisah selama 12.600 s pada h = 1 dan 0,5 s. Keluaran tetap nol dalam koordinat deviasi sampai t = T dan sampel pertama yang berubah muncul pada T+h. Uji memeriksa 63,21% gain pada T+τ, nilai akhir dan galat seluruh deret. Tunda pecahan sampel ditolak secara eksplisit.

| Skenario | Maksimum galat absolut | DPM tunak | SNP tunak | Layak |
|---|---|---|---|---|
| Nominal | 6,66 × 10⁻¹³ | 0,541 | 1,441 | Ya |
| Kasus 1 | 1,55 × 10⁻¹² | 0,606 | 0,509 | Ya |
| Kasus 2 | 1,40 × 10⁻¹³ | 320 | 20 | Tidak |

Batas galat numerik 10⁻¹⁰ dan toleransi selisih akhir terhadap K sebesar 10⁻⁷ dipenuhi. Nilai di atas berasal dari implementasi baru. Klaim draf bahwa galat paket lama di bawah 10⁻¹² belum diuji. Sumber angka ada di results/tables/open_loop.csv dan steady.csv.

## Mengapa Kasus 2 gagal mencapai target

Pers. (22) mencetak K = [[1, −15], [0, −1]]. Jalur DPM → MAP nol sehingga τ dan T jalur ini tidak teridentifikasi. Dengan offset dan target yang sama seperti nominal, keadaan tunak memenuhi CO = 80 + DPM − 15 SNP dan MAP = 140 − SNP.

Syarat MAP = 120 memerlukan SNP = 20, lalu syarat CO = 100 memerlukan DPM = 320. Bahkan jika sasaran diperiksa satu per satu, CO ≤ 86 dan MAP ≥ 130 untuk seluruh kotak masukan. Nilai −64 dalam draf adalah hasil di sudut (6, 10), bukan maksimum CO. Nilai negatif menandai keterbatasan ekstrapolasi linear.

Solusi K u = r − y₀ cocok dengan Bab 4.1. Relative Gain Array (RGA) nominal memberi elemen diagonal 75/111 = 0,676. Ini mendukung pemeriksaan pasangan diagonal pada keadaan tunak, tanpa menjamin kestabilan dinamis atau menyelesaikan masalah saturasi.

# Konsistensi grafik masukan dan keluaran

![Perbandingan keluaran hasil digitasi dan simulasi plant](../results/figures/audit_io.png)

## Eksperimen tanpa pengendali

Kurva DPM dan SNP yang didigitasi dari artikel menjadi satu-satunya masukan dinamis. Setelah penahanan orde nol, keluaran model dibandingkan dengan kurva CO dan MAP artikel pada waktu yang sama. Tidak ada penalaan, pergeseran waktu untuk mengejar kecocokan, atau koreksi gain.

| Skenario dan horizon | RMSE CO | RMSE MAP | CO akhir model / grafik | MAP akhir model / grafik |
|---|---|---|---|---|
| Nominal, 600 s | 2,45 | 2,11 | 97,29 / 100,14 | 122,34 / 120,00 |
| Kasus 1, 1.000 s | 2,03 | 1,58 | 97,50 / 100,19 | 121,49 / 119,85 |
| Kasus 2, 1.000 s | 114,14 | 12,84 | −20,53 / 100,00 | 133,19 / 120,05 |

Hasil pada h = 1 s dari replay.csv, dalam mL/(menit·kg) dan mmHg. Akar rerata kuadrat galat (RMSE) mengukur selisih dua kurva, berbeda dari galat pelacakan terhadap target. Angka akhir grafik merupakan estimasi, termasuk pengisian bagian yang tertutup. Kasus 2 bermasalah bahkan tanpa digitasi, sesuai bukti pada halaman sebelumnya.

# Digitasi dan batas interpretasi metrik

## P1 · Ketidakpastian pembacaan kurva

Audit memakai PDF penerbit 300 dpi, bingkai Lampiran D1 yang dicek terhadap sumbu, ambang warna draf, dan masker legenda baru di configs/panels.csv. Setiap kolom piksel menyimpan median, minimum, maksimum dan jumlah piksel. Celah tetap ditandai pada CSV mentah. Saat membandingkan kurva, celah diinterpolasi linear dan ujung kosong memakai titik terdekat.

Pada Gambar 8b, 153 dari 698 kolom tidak memiliki titik merah terpilih. Titik terakhir terbaca sekitar 584,5 s. Gambar 10b Kasus 1 memiliki jarak antartitik sampai 61,1 s. Rentang vertikal awal Gambar 9b mencapai 5,54 satuan model. Klaim galat seragam ±1 piksel tidak cukup. Masker memisahkan legenda berwarna dari sinyal. Penyebab lekukan pada data lama belum dapat ditetapkan tanpa CSV lama.

| Indikator nominal | CO grafik 8 | CO Tabel 6 | MAP grafik 8 | MAP Tabel 6 |
|---|---|---|---|---|
| Waktu 10–90% (s) | 156,67 | 60 | 16,32 | 65 |
| Waktu tunak pita 2% (s) | 297 | 140 | 225 | 150 |
| Lewatan maksimum (%) | 0,68 | 1,9 | 1,59 | 2,3 |
| IAE dibagi 20 vs IAE cetak | 112,79 | 52,1 | 59,37 | 48,7 |

Waktu naik memakai kemajuan bertanda (y−y₀)/(r−y₀), sehingga berlaku juga untuk penurunan MAP. Waktu tunak adalah sampel pertama setelah pelanggaran terakhir pita ±0,4 hingga akhir rekaman. Lewatan dihitung relatif terhadap besar perubahan, dan integral memakai trapesium. Definisi serta normalisasi artikel belum dipastikan. Angka draf 156/297 s dan 16/225 s mendekati hasil baru. Lewatan CO 0% dan IAEn MAP 58,6 tidak identik.

## Sensitivitas terhadap posisi bingkai dan interval sampling

Menggeser keempat bingkai nominal bersama-sama sebesar −1, 0, atau +1 piksel pada kedua sumbu menghasilkan sembilan kombinasi. RMSE tetap 2,22–2,68 untuk CO dan 1,78–2,51 untuk MAP. Pada h = 0,5 s tanpa pergeseran, RMSE menjadi 2,48 dan 2,15. Variasi ini tidak mencakup seluruh sumber galat.

Gambar 8b mencapai 10% perubahan pada 45,2–47,0 s menurut uji bingkai. Respons model diam sampai 50 s. Ini alasan meminta riwayat awal dan profil tunda. Waktu mulai tepat 42 s dalam draf belum terbukti.

# Batas bawah galat dan klaim artikel

## P1 · Uji klaim Tabel 6 dengan syarat eksplisit

IAE mengintegralkan nilai absolut galat, ISE mengintegralkan kuadrat galat, dan ITAE mengintegralkan nilai absolut galat berbobot waktu.

Anggap langkah target terjadi pada t = 0, riwayat masukan dan keadaan deviasi nol, tidak ada gangguan, tunda nominal tetap, pengukuran keluaran aktual, serta waktu dalam detik. Untuk 50 s pertama, besar galat tiap keluaran adalah 20. Maka IAE ≥ 1.000, ISE ≥ 20.000 dan ITAE ≥ 25.000 untuk horizon minimal 50 s.

Jika galat dibagi 20 sebelum diintegralkan, ketiga batas menjadi 50 s, 50 s dan 1.250 s². Dengan batas ini saja, IAE dan ITAE CO pada Tabel 6 masih di atas ambang. Abstrak draf terlalu luas. Batas yang lebih kuat dapat diturunkan dari besar masukan dan laju respons maksimum.

## Perhitungan independen dengan kendala aktuator

Definisikan f(T,τ,t) = 1 − exp(−max(t−T,0)/τ). Karena respons impuls setiap jalur memiliki tanda tetap, kenaikan CO paling cepat dibatasi 30 f(60,300,t) + 120 f(50,150,t). Penurunan MAP paling cepat dibatasi 150 f(50,40,t), dengan DPM nol. Maksimum ini dihitung terpisah untuk setiap keluaran.

Jika B adalah batas perubahan tersebut, g(t) = max(0,1−B(t)/20) membatasi besar galat ternormalisasi dari bawah. Integralkan g, g² dan t g. scripts/verify.py memakai jumlah bawah pada interval 0–100 s dengan langkah 0,01 s. Ambil g di ujung kanan dan faktor waktu di ujung kiri. Kontribusi setelah 100 s tidak negatif.

| Keluaran | IAE / 20 (s) | ISE / 400 (s) | ITAE / 20 (s²) |
|---|---|---|---|
| CO, batas bawah baru | 62,60 | 58,44 | 1.985,64 |
| CO, angka cetak FLST | 52,1 | 34,8 | 1.360 |
| MAP, batas bawah baru | 52,78 | 51,83 | 1.394,42 |
| MAP, angka cetak FLST | 48,7 | 29,6 | 1.240 |

Batas dipotong ke bawah pada dua desimal. Sumber perhitungan ada di bounds.csv. Enam indeks FLST berada di bawah batas jika angka cetak dianggap menggunakan normalisasi tersebut. Ini menunjukkan ketidakcocokan bersyarat. Definisi lain, jendela berbeda atau riwayat awal berbeda harus ditelusuri sebelum menyimpulkan kesalahan artikel.

# Audit algoritma dan asumsi pengendali

## P0 · Tanda umpan balik dan prediktor

P0 menandai masalah yang harus diselesaikan sebelum integrasi. P1 menandai risiko yang mengubah interpretasi atau keadilan perbandingan. Desain usulan menggabungkan PID orde pecahan (FOPID), penjadwalan fuzzy dan Modified Smith Predictor (MSP).

Dengan e = r − y, mula-mula e = [+20, −20]. Karena K₂₂ negatif, aksi langsung dengan gain positif pada galat MAP akan memerintahkan SNP negatif dan dapat tertahan di batas nol. Nyatakan satu pembalikan tanda pada jalur MAP. Tetapkan apakah fuzzy melihat galat asli atau yang sudah dibalik. Aturan tidak simetris. Uji arah perintah pertama dan perubahan masing-masing keluaran.

Untuk model deviasi, bentuk kandidat dari Pers. (12) adalah Δyfb = Gm,0 Δu + F(Δy − Gm,d Δu). Gunakan masukan yang benar-benar diterapkan setelah pembatasan. F adalah filter keluaran dengan konstanta waktu Tf. Jika model dan keadaan cocok tanpa gangguan, residual hilang. Tunda fisik keluaran tetap ada. Dengan Tf = 0 diperoleh Smith konvensional.

Gambar 4 dan 6 serta Pers. (12) belum menentukan perluasan MIMO secara unik. Dokumentasikan model penuh 2 × 2 sebagai keputusan rekonstruksi. Tf = 13 s berada di rentang anjuran. Nilai 8 dan 20 s adalah titik batas uji, karena Pers. (15) memakai pertidaksamaan ketat. Uji mismatch, offset nol, dan gangguan secara terpisah.

## P1 · Operator fraksional dan fuzzy

| Komponen | Penilaian dan koreksi | Pemeriksaan sebelum integrasi |
|---|---|---|
| Grünwald–Letnikov (GL) | Rekursi Lampiran C sesuai bentuk bobot binomial. Untuk α = −1 semua bobot 1. Untuk α = 1 bobot 1, −1, lalu 0. | Bandingkan dengan PID diskret memakai sampel awal, integral, filter dan memori yang sama. Tetapkan perlakuan saat jenuh. |
| Gambar 7, hlm. 10 | Sumbu MAP memperlihatkan e dari −10 sampai 40, ie dari −250 sampai 100, de dari −5 sampai 5 dan ketiga gain 0–10. | Selidiki peran ie, arti perubahan vs turunan dan skala CO. Segitiga seragam simetris draf adalah asumsi. |
| Tabel 3–5, hlm. 11 | Baris CE, kolom E. Pers. (7)–(8) mendukung minimum dan rata-rata pusat berbobot. | Periksa 75 konsekuen, batas, interpolasi dan indeks ZE. Uji perubahan pusat secara terpisah. |
| Pers. (11), Gambar 6 | Artikel menyatakan pembaruan pusat. Aturan kenaikan dan mekanisme λ, μ belum lengkap. | Pusat tetap dan orde tetap harus dinamai varian penjadwalan gain. Hindari klaim identifikasi pasien secara daring. |

# Kestabilan dan keadilan perbandingan

## P1 · Batasi kesimpulan sesuai bukti yang tersedia

**Tracking.** Bab 3.6 memakai horizon 800 s, keluaran terbatas dan rata-rata galat absolut pada 100 s terakhir di bawah 2. Laporkan sebagai proporsi uji yang memenuhi kriteria pelacakan. Respons terbatas dengan bias dapat gagal melacak, sedangkan osilasi kecil bisa lolos. Kasus 2 menunjukkan mengapa tracking dan kestabilan harus dipisahkan.

**Margin.** Hitung margin gain (GM), margin fase (PM) dan puncak sensitivitas (Ms) pada model linear yang dinyatakan. Bab 5.1 membekukan gain pada maksimum. Ini satu titik kerja yang belum terbukti paling konservatif. GM di bawah satu pada suatu persilangan fase tidak cukup untuk menyatakan sistem MIMO tidak stabil. Nilai tak hingga memerlukan pemeriksaan seluruh pita dan semua persilangan yang relevan. Tetapkan loop lain terbuka atau tertutup, satuan GM dan definisi Ms.

**Model frekuensi.** Untuk varian diskret, gunakan respons penahan orde nol (ZOH) dan z pangkat −d, serta operator GL berbasis (1−z⁻¹)/h pada lingkaran satuan. Periksa beberapa gain beku, rentang frekuensi sampai π/h, dan konvergensi. Dokumentasikan aproksimasi memori. Pada sistem linear yang sesuai, periksa stabilitas internal dan nilai singular terbesar (I+L)⁻¹ setelah penskalaan. Margin kanal saja tidak membuktikan kestabilan keseluruhan.

**Tunda.** Pers. (19) menyebut frekuensi lintas loop tertutup. Draf menggantinya dengan frekuensi lintas loop MAP dari gain hasil kalibrasi draf. Ini belum menguji jaminan artikel. Pers. (14)–(16) perlu norma dan definisi matriks yang jelas. Pergeseran tunda konstan +20 atau +40 s melebihi batas 60 s untuk model nominal. Pisahkan uji ekstrem itu dari tunda berubah waktu yang memenuhi Pers. (18), termasuk batas lajunya.

## P1 · Bandingkan desain dengan protokol yang sama

Pertahankan A sebagai rancangan penalaan nominal berbasis ITAE dan C sebagai rancangan dengan pelatihan dua plant. Kasus 1 bukan data uji independen bagi C. B memakai target Gambar 8 untuk kalibrasi sehingga RMSE B hanya mengukur kecocokan dalam sampel. Kecocokan satu hasil optimasi juga belum membuktikan bahwa penalaan itu satu-satunya cara.

Bandingkan PID, FOPID dan varian usulan dengan objektif, batas, biaya optimasi, sampel, horizon, derau dan filter yang setara. Simpan titik awal, benih, kendala, hasil gagal dan presisi penuh. Laporkan galat tiap kanal dan kejenuhan. Uji gain pasien ±50%, tunda dan derau sensor pada keadaan sebenarnya serta hasil ukur secara terpisah.

# Klaim yang dapat dipakai dan yang ditahan

| Klaim dalam draf | Status audit dan alasan |
|---|---|
| Matriks nominal dan ekstrem, solusi tunak, RGA | **Terverifikasi bersyarat.** Angka sesuai Pers. (20)–(22) dengan offset yang dijelaskan. K₂₂ = −50 adalah magnitudo terbesar, bukan maksimum aljabar. |
| Sel (ZE, ZE) memberi rasio sekitar 0,3 / 0,5 / 0,15 | **Perlu koreksi.** Tabel 3–5 memberi PS, PS, PVS. Dengan urutan PVS = 1 hingga PVL = 7 dan Pers. (3) draf, rasionya 0,25 / 0,25 / 0,10. Periksa apakah sinyal benar-benar mencapai pusat. |
| RMSE Kasus 1 varian C lebih baik pada kedua keluaran | **Salah jika dibaca per kanal.** Bab 4.3 mencetak CO 3,46 untuk C dan 2,97 untuk B. MAP membaik dari 21,5 menjadi 4,02. Angka simulasi asal belum dapat diperiksa. |
| Tabel 6 bertentangan dengan Tabel 8 artikel | **Belum terbukti.** Pembanding dan gambar berbeda. Tabel 8 hanya memuat overshoot dan waktu tunak. Waktu naik CO 258 s berasal dari narasi hlm. 14. |
| Keunggulan terhadap derau, margin, Monte Carlo dan RMSE B | **Belum terverifikasi.** Persentase 62–70%, angka 0,26 / 0,60 dan margin belum direproduksi. Hlm. 15 artikel membatasi klaim derau. |
| Sembilan CSV identik, semua hasil dapat dijalankan ulang | **Tidak dapat diaudit pada paket lama.** Lampiran C juga mengakui ketergantungan kernel. Draf menyebut 9 + 3 CSV, tetapi daftar E memuat 11 nama CSV hasil. |

## Audit struktur dan sitasi

Pemisahan parameter, plant, GL, fuzzy, pengendali, simulasi, metrik dan penalaan di Lampiran C layak dipertahankan sebagai rancangan. Cuplikan tidak memuat impor NumPy, CENTERS atau isi tabel. Implementasi anti-windup, tanda, buffer, filter, solver dan pengolahan derau belum dapat ditelaah. Ketiadaan paket tidak membuktikan bahwa eksperimen lama tidak pernah dijalankan.

Dari 11 pustaka, 10 DOI sesuai judul pada Crossref, termasuk 9 artikel jurnal dan satu bab prosiding. Buku [10] draf tercatat dengan ISBN 9780125588409. Pemeriksaan metadata tidak mengesahkan isi. Rincian per entri ada di docs/sitasi.md. Keterangan Gambar 1–3 draf perlu menyebut [1] secara eksplisit. Koreksi rujukan silang Bab 5.1 ke Gambar 4 dan Lampiran A Kasus 2 ke Bab 4.4.

# Rencana rekonstruksi dan validasi

## Urutan kerja yang direkomendasikan

| Tahap | Produk dan kriteria untuk melanjutkan |
|---|---|
| 0–2 · Model | Audit dokumen dan uji plant tetap sudah tersedia. Kelompok memeriksa konvensi satuan, menggambar diagram blok, menurunkan respons satu jalur serta menjelaskan kelayakan Kasus 2. |
| 3 · PID | Tetapkan arah aksi dan satuan gain. Uji perubahan target naik dan turun, filter turunan, waktu jenuh dan pemulihan integral. Jangan gunakan kurva target untuk memilih gain acuan. |
| 4 · FOPID | Verifikasi λ = μ = 1 terhadap PID pada masukan yang sama. Uji orde pecahan pada fungsi analitik, kondisi awal, panjang memori dan konvergensi h. |
| 5–6 · Fuzzy dan MSP | Uji semua sel dan permukaan interpolasi. Pisahkan pusat tetap dari Pers. (11). Uji model sempurna, Tf = 0 dan mismatch satu per satu sebelum penggabungan. |
| 7 · Target primer | Usulan Gambar 8, Gambar 9 dan Tabel 6. Bandingkan CO, MAP, DPM dan SNP serta metrik per kanal. Gambar 10–11 menjadi uji kelayakan tambahan. |
| 8 · Analisis | Laporkan margin dengan batas interpretasi. Uji gain ±50%, tunda dan derau. Bandingkan pengendali dengan skenario berpasangan. Catat kegagalan. |
| 9 · Validasi akhir | Jalankan paket dari salinan bersih. Hubungkan setiap angka ke konfigurasi dan hasil. Perbarui naskah, kontribusi, deklarasi AI dan latihan presentasi. |

## Informasi yang masih dibutuhkan

**Dari kelompok.** Identitas dan pekerjaan nyata tiap anggota, kebijakan AI yang berlaku, konfirmasi satu kelompok per artikel, tenggat serta kanal pengumpulan. Pembagian tugas belum diisi atas nama mahasiswa.

**Dari penulis artikel jika tersedia.** Satuan masukan dan basis operasi, riwayat input dan gangguan, profil tunda, definisi indeks dan jendela integrasi, konfigurasi fuzzy tiap kanal, Pers. (11), gain dan orde, filter, waktu sampling, arsitektur MSP serta data mentah Gambar 8–11. Tanpa jawaban, dokumentasikan setiap cabang asumsi dan sensitivitasnya.

**Keputusan berikutnya.** Bekukan protokol perbandingan pada skala numerik model. Mulai dengan uji arah respons tiap loop PID. Jangan mengoptimasi agar Kasus 2 mencapai sasaran yang secara aljabar tidak mungkin pada model tersebut.

# Sumber dan catatan pelaksanaan

## Sumber primer dan pembanding

[1] H. Khodadadi, H. Ghadiri, dan A. Dehghani, “Modified Smith predictor-based fuzzy self-tuning FOPID controller for mean arterial pressure regulation,” Scientific Reports, vol. 16, art. 20973, 2026. [DOI 10.1038/s41598-026-41657-2](https://doi.org/10.1038/s41598-026-41657-2). PDF versi penerbit, hlm. 1–17. Kurva digitasi dan grafik audit diadaptasi berdasarkan [lisensi CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

[2] S. Enbiya, F. Mahieddine, dan A. Hossain, “Model Reference Adaptive Scheme for Multi-drug Infusion for Blood Pressure Control,” Journal of Integrative Bioinformatics, vol. 8, no. 3, hlm. 43–56, 2011. [DOI 10.1515/jib-2011-173](https://doi.org/10.1515/jib-2011-173). Bagian 2, 4 dan Tabel 1. Ini adalah acuan [3] artikel utama dan [6] draf.

[3] J. E. Normey-Rico, T. L. M. Santos, R. C. C. Flesch, dan B. C. Torrico, “Control of dead-time process: From the Smith predictor to general multi-input multi-output dead-time compensators,” Frontiers in Control Engineering, vol. 3, art. 953768, 2022. [DOI 10.3389/fcteg.2022.953768](https://doi.org/10.3389/fcteg.2022.953768). Dasar interpretasi prediksi, kausalitas dan kompensasi multivariabel.

## Berkas internal dan cakupan

Panduan “Tugas Makalah Studi Kasus Sistem Kontrol Biomedis” menjadi dasar enam bobot, alokasi halaman, langkah replikasi dan aturan integritas. Makalah_Replikasi_FLST_FOPID_MSP adalah draf pembanding. Nomor dalam pembahasan pustaka draf mengikuti daftar aslinya. Nama dan sidik berkas tercatat di docs/inventaris.csv.

**Keterlacakan.** Konfigurasi dan tabel sumber berada di configs/. Instruksi eksekusi ada di README.md. Catatan perkembangan ada di docs/progres.md. Hasil yang diverifikasi mencakup plant bertunda tetap dan penghitungan ulang deskriptif atas gambar. Ketepatan representasi pasien nyata dan hasil pengendali belum ditetapkan.

**Kontribusi.** Pengguna menetapkan tujuan, memberikan dokumen dan mengonfirmasi status kasus. Codex membantu membaca sumber, mengaudit draf, menyusun kode baru, menjalankan uji dan menyiapkan laporan ini. Keterlibatan Claude pada draf hanya diketahui dari Lampiran G. Setiap anggota perlu memeriksa dan menjelaskan sendiri keputusan teknis yang akan diklaimnya.
