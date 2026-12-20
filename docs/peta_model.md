# Peta sumber ke model dan uji

[Artikel Khodadadi dkk.](https://doi.org/10.1038/s41598-026-41657-2) adalah acuan utama. Nomor di kolom pertama merujuk ke PDF penerbit. Tabel ini membedakan bagian yang sudah dikerjakan dan keputusan yang belum diuji.

| Halaman dan lokasi | Makna dalam replikasi | Jejak teknis |
|---|---|---|
| 3, Pers. (1) | Model MAP satu obat dengan resirkulasi sebagai pengantar. | Tidak ditambahkan lagi ke plant dua obat. |
| 4, Pers. (2)–(4), Tabel 1 | Dua keluaran menjumlahkan pengaruh kedua obat dan gangguan. | [plant.csv](../configs/plant.csv), [simulate dan analytic_step](../src/plant.py). Gangguan nol, K dalam satuan keluaran per satuan numerik masukan. |
| 4–5, Pers. (5)–(6), Gbr. 1–2 | PID orde pecahan pada e = r − y. | Persamaan diketahui, metode numerik dan parameter bebas belum ditetapkan. λ dan μ mengatur orde integral dan diferensial. |
| 5–6, Pers. (7)–(11) | Pembobotan minimum dan rata-rata pusat. Pers. (11) mengubah pusat. | Pembaruan membutuhkan nilai perubahan, inisialisasi, indeks waktu, batas dan periodenya. Draf tidak melaksanakannya. |
| 6–7, Gbr. 3–4, Pers. (12)–(13) | Prediktor Smith dan filter residual MSP. | Diagram usulan di bawah. Uji dengan model sama, perubahan model, derau dan sinyal masukan yang sudah dibatasi. |
| 7–8, Pers. (14)–(16), Tabel 2 | Syarat small-gain dan sensitivitas yang dicetak. | Perlu definisi interkoneksi dan norma untuk MIMO. Rentang Tf yang dianjurkan tidak memvalidasi gain pilihan. |
| 8–9, Pers. (17)–(19), Gbr. 5–6 | Mismatch terhadap tunda nominal, batas tunda dan laju. | Model sekarang hanya menerima tunda tetap. Simbol μ pada batas laju harus dibedakan dari orde derivatif. |
| 9, Pers. (20) | Plant nominal, kondisi awal dan sasaran ada di teks hlm. 9. | [experiment.json](../configs/experiment.json). Rujukan internal artikel ke Pers. (13) di paragraf nominal tampak keliru karena (13) mendefinisikan filter. |
| 10–11, Gbr. 7 dan Tabel 3–5 | Semesta MAP dan basis aturan. | [paper_rules.csv](../configs/paper_rules.csv). Sumbu e tidak berpusat pada nol, sehingga e awal MAP = −20 berada di luar [−10,40] bila digunakan mentah. Jangan memilih normalisasi sesudah melihat kecocokan kurva. |
| 11–12, Gbr. 8–9, Tabel 6–7 | Nominal dan pembanding. | [paper_table6.csv](../configs/paper_table6.csv) merupakan transkripsi. Tabel 7 bersifat kualitatif. Angka indeks tidak dijadikan fungsi biaya. |
| 13–14, Pers. (21)–(22), Gbr. 10–11 | Dua kasus ekstrem. | Cek semua sudut kotak input dan solusi tunak unik di [verify.py](../scripts/verify.py). Tanda K₁₂ berubah pada Kasus 2. |
| 14–15, Gbr. 12–13 dan Tabel 8 | Perbandingan MRAC terpisah. | Gbr. 12 didigitasi sebagai arsip. Gbr. 13 hanya diperiksa secara visual. Belum ada simulasi MRAC. |
| 15–17, keterbatasan, data dan daftar pustaka | Validasi numerik saja. | Pernyataan bahwa data berada dalam artikel tidak menyediakan berkas numerik untuk pemeriksaan ulang. |

## Diagram kerja

Aliran di bawah adalah rekonstruksi usulan. Yang telah dieksekusi hanya bagian plant, dengan uji langkah atau masukan digitasi menggantikan pengendali. Semua besaran dinamis memakai deviasi terhadap titik operasi.

```mermaid
flowchart LR
  R["Δr"] --> E["e = Δr − Δyfb"]
  E --> C["Dua pengendali dan arah aksi"]
  C --> U["Batas DPM dan SNP"]
  U --> P["Plant 2 × 2 bertunda"]
  P --> Y["Δy terukur"]
  U --> N["Model tanpa tunda"]
  U --> D["Model bertunda"]
  D --> M["Δy − Δym,d"]
  Y --> M
  M --> F["Filter residual"]
  F --> A["Jumlah prediksi dan residual"]
  N --> A
  A --> E
```

Untuk PID tanpa prediktor, gunakan Δyfb = Δy terukur. Pada pengujian ideal tanpa derau dan tanpa gangguan, Δy − Δym,d harus nol saat model sama dan riwayatnya cocok. Offset absolut ditambahkan satu kali untuk pelaporan. Saat saturasi aktif, model menerima masukan aktual. Bedakan pengukuran bising dari keluaran sebenarnya.

## Tiga pertanyaan latihan

1. Mengapa efek SNP muncul pada t = 51 s untuk h = 1 s jika T = 50 s? Keadaan masih kontinu pada t = T. Sampel berikutnya baru mencakup satu interval masukan efektif.
2. Mengapa DPM tidak dapat membantu menurunkan MAP pada Kasus 2? Elemen G₂₁ nol. Hanya SNP yang berkontribusi di baris MAP dan pengaruh tunaknya dibatasi.
3. Apa yang dibuktikan oleh selisih antargrafik? Hanya ketidakcocokan pada skenario rekonstruksi tersebut. Memilih gain agar kurva keluaran mirip tidak memastikan bahwa sinyal masukan ikut cocok.
