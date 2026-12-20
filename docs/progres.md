# Catatan perkembangan UAS SKB

**20 Desember 2026 · Fase 9, penulisan makalah.** Codex menyiapkan [Word](../output/Makalah_SKB.docx) dan [PDF](../output/Makalah_SKB.pdf) berdasarkan [hasil](Replikasi.md) dan [protokol](Metode_replikasi.md). Status replikasi parsial. Pengguna memilih mempertahankan sampul berisi enam nama dan meminta usulan pembagian tugas. Kontribusi individu, persetujuan jumlah anggota di luar pedoman 3–4 mahasiswa, dan skor kemiripan masih perlu dikonfirmasi. Persetujuan dosen atas pilihan artikel telah dikonfirmasi pengguna.

| Komponen baru | Status | Bukti dan batas |
|---|---|---|
| PID dan FOPID | VERIFIED | Kesetaraan integer, urutan tanda, uji fungsi kuadrat serta pelepasan saturasi lulus. Konfigurasi hasil penalaan sendiri. |
| Penjadwalan fuzzy | IMPLEMENTED | Uji 75 konsekuen serta pusat lulus. Pusat tetap. Hukum pembaruan Pers. (11) belum bisa ditetapkan dari informasi artikel. |
| Prediktor dan model | VERIFIED | Model penuh nominal, residual model ideal, mismatch, tunda variabel, respons terhadap masukan aktual. Ini satu interpretasi MSP. |
| Target Gambar 8, 9 dan Tabel 6 | IN PROGRESS | Simulasi dan pembandingan selesai. Replikasi parsial, definisi indeks dan parameter artikel belum tersedia secara lengkap. |
| Pelacakan ekstrem | FAILED | Kasus 1 berosilasi pada gain nominal. Kasus 2 gagal karena target tidak terjangkau. |
| Analisis lanjutan | IMPLEMENTED | Margin per kanal, determinan multivariabel, sensitivitas, gain ±50%, tunda dan derau. Tidak ada klaim pembuktian global. |
| Reproduksibilitas | VERIFIED | 29 uji lulus, 52 berkas eksperimen identik per bita di folder bersih pada mesin sama, termasuk penalaan. |

**Kontribusi baru.** Pengguna meminta replikasi mandiri. Codex menulis dan menjalankan pengendali, pengujian, penalaan, analisis, grafik dan laporan teknis. Kontribusi tiap anggota masih perlu dicatat sesuai aktivitas nyata.

**Langkah berikutnya.** Tinjau bersama pengaruh tanda galat MAP dan geometri Gambar 7, perbedaan Gambar 8 versus Tabel 6, serta batas klaim kestabilan. Lengkapi kontribusi sesuai pekerjaan nyata dan perbarui PDF setelah peninjauan kelompok.

## Arsip fase 0 sebelum integrasi

| Bagian | Status | Bukti atau pekerjaan terbuka |
|---|---|---|
| Sumber dan ketentuan | VERIFIED | [Inventaris](inventaris.csv), [audit](Audit_Fase_0.md), panduan dan draf dibaca. Persetujuan kasus dilaporkan pengguna. |
| Paket lama | BLOCKED | Pengguna menyatakan paket tidak diberikan. Hanya dua cuplikan metode di Lampiran C. Status ini tidak menghalangi pembuatan ulang. |
| Satuan dan arsitektur | IN PROGRESS | Urutan mengikuti Pers. (20). CO dibaca per kg. Skala obat tetap numerik. Perlu telaah riwayat dan penetapan asumsi. |
| Plant tunda tetap | VERIFIED | 24 kombinasi, dua grid, uji pulsa kedua masukan dan offset. Galat maksimum 1,54543 × 10⁻¹². Lihat [open_loop.csv](../results/tables/open_loop.csv). |
| Kelayakan Kasus 2 | FAILED | Kriteria mencapai target dengan masukan dalam batas gagal untuk model draf. Ini hasil analitik, bukan kegagalan unit test. |
| Digitasi ulang | IMPLEMENTED | 16 deret Gambar 8–12. Kurva asli numerik tidak tersedia. Estimasi diuji terhadap pergeseran bingkai pada kasus nominal. |
| Uji konsistensi I/O | VERIFIED | Prosedur menghasilkan selisih [replay.csv](../results/tables/replay.csv). Sumber selisih belum teridentifikasi. |
| Aturan fuzzy | IMPLEMENTED | 75 konsekuen ditranskripsikan. Uji struktur dan titik pusat lulus. Belum ada uji keseluruhan mesin inferensi. |
| PID, FOPID, fuzzy, MSP | NOT STARTED | Cuplikan telah ditinjau secara analitik. Implementasi dan integrasi baru belum dilakukan. |
| Replikasi loop tertutup, margin dan robustness | NOT STARTED | Tidak ada nilai hasil draf yang diadopsi sebagai hasil baru. |
| Makalah akhir | NOT STARTED | Draf lama disimpan utuh. |
| Eksekusi ulang mandiri | VERIFIED | Dalam direktori baru tanpa hasil terdahulu, 26 CSV dan satu grafik PNG identik per bita. Python dan pustaka berasal dari mesin yang sama. Instalasi baru pada mesin lain belum diuji. |

## Keputusan dan penanggung jawab

- Pengguna menetapkan urutan audit, memilih artikel, melampirkan panduan dan draf, mengonfirmasi persetujuan dosen, serta memilih rekonstruksi mandiri. Kontribusi teknis tiap mahasiswa belum dilaporkan.
- Codex menelaah sumber, mengekstrak tabel, menulis implementasi dan pengujian, mendigitasi gambar, mengeksekusi pemeriksaan serta menyusun artefak audit. Draf menyatakan bantuan Claude. Dokumentasikan dua tahap ini terpisah sesuai kebijakan kampus.
- Keputusan audit yang masih perlu dibahas adalah mempertahankan angka masukan pada skala model, memakai deviasi nol dan offset tetap, menguji grid 1 dan 0,5 s, serta mengusulkan Gambar 8, 9 dan Tabel 6 sebagai target utama. Tujuan utama kelompok dan persetujuan dosen atas artikel tidak berarti semua pilihan teknis ini telah disetujui.
- Catatan pengujian awal mencatat satu kegagalan pada nilai harapan waktu naik dalam data sintetis. Lintasan mencapai 10% pada t = 1 dan 90% pada t = 2. Nilai harapan diperbaiki dari 2 s menjadi 1 s dan kedua waktu lintas diuji secara terpisah. Kode metrik tidak diubah untuk memaksakan hasil. Dua belas uji kemudian lulus.

## Urutan tindakan

1. Tinjau [peta model](peta_model.md), khususnya asal offset, tanda kontrol dan pemisahan efek DPM dan SNP. Dokumentasikan pendapat dan alasan tiap anggota.
2. Tetapkan protokol uji PID nominal. Bandingkan gain bertanda dengan aksi balik tunggal, cegah pembalikan tanda ganda, ukur waktu jenuh dan pemulihan.
3. Uji operator fraksional pada skema integer yang sama sebelum mengaktifkan scheduling atau prediktor. Ikuti urutan hlm. 11 laporan.
4. Setelah tiap perubahan, catat tanggal, pelaksana nyata, konfigurasi, versi Git, hasil, alasan keputusan dan pertanyaan yang belum terjawab. Pertahankan bukti kegagalan.
