# Catatan perkembangan UAS SKB

**20 Desember 2026 · Fase 0 selesai untuk bahan yang tersedia.** Rekonstruksi awal plant tetap dan pemeriksaan konsistensi sumber sudah dijalankan. Fase 1 masih terbuka untuk peninjauan kelompok. Pengendali belum diintegrasikan.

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
