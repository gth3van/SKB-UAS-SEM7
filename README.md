# UAS Sistem Kontrol Biomedis · Replikasi independen

**Makalah dan paket teknis, 20 Desember 2026.** [Makalah PDF](output/Makalah_SKB.pdf) dan [naskah Word](output/Makalah_SKB.docx). Replikasi parsial dengan loop tertutup. Target nominal tercapai, transien berbeda, Kasus 1 berosilasi dan Kasus 2 tidak layak pada asumsi model. Lampiran D memuat usulan tugas yang masih perlu disesuaikan dengan kontribusi nyata.

Kalau ingin langsung menjalankan simulasi, mulai dari [tutorial VS Code](#vs-code). Diagram blok tersedia di [docs/diagram_blok.png](docs/diagram_blok.png) dan dapat dibuat kembali dengan `python -m scripts.diagram`. Dokumen fase 0 merekam pemeriksaan sebelum implementasi pengendali.

## Kontribusi pada replikasi

- **gth3van** ikut menelaah artikel, meninjau kode, menjalankan ulang pengujian di VS Code, memeriksa grafik nominal, dan merevisi makalah. [Profil GitHub](https://github.com/gth3van)
- **OpenAI Codex** membantu telaah artikel, mengimplementasikan simulasi Python, menyiapkan pengujian dan grafik, serta menyusun draf awal makalah dan panduan menjalankan kode.

## Berkas proyek

- [Laporan replikasi PDF](output/pdf/Replikasi.pdf) · [Versi Markdown](docs/Replikasi.md) · [Metode dan persamaan](docs/Metode_replikasi.md)
- [Grafik nominal](results/figures/nominal.png) · [Kasus ekstrem](results/figures/extremes.png) · [Parameter terpilih](results/replication/selected.json)
- [Hasil utama](results/tables/closed_loop.csv) · [Perbandingan Tabel 6](results/tables/table6_comparison.csv) · [Margin](results/tables/margins.csv) · [Ketahanan](results/tables/robustness_summary.csv)

- [Laporan audit PDF](output/pdf/Audit_Fase_0.pdf) dan [versi Markdown](docs/Audit_Fase_0.md)
- [Progres dan isu terbuka](docs/progres.md) · [Peta persamaan dan diagram](docs/peta_model.md) · [Pemeriksaan panduan](docs/panduan.md)
- [Inventaris sumber awal](docs/inventaris.csv) · [Audit sitasi](docs/sitasi.md) · [Metadata DOI](docs/metadata_crossref.csv)
- [Grafik perbandingan masukan–keluaran](results/figures/audit_io.png) · [Verifikasi loop terbuka](results/tables/open_loop.csv)

## Menjalankan ulang

### VS Code

#### Setup sekali

1. Buka **File → Open Folder** dan pilih folder proyek yang berisi `README.md` dan `requirements.txt`.
2. Buka **Extensions** (`Ctrl+Shift+X)) dan pasang ekstensi **Python** dari Microsoft. Siapkan Python 3.11.
3. Tekan `Ctrl+Shift+P`, pilih **Python: Create Environment**, lalu pilih **Venv**, **Python 3.11**, dan `requirements.txt` saat diminta. Jika paket sudah terpasang, pilih interpreter tersebut lewat **Python: Select Interpreter**.

#### Jalankan simulasi

1. Buka **Run and Debug** (`Ctrl+Shift+D`).
2. Pilih **SKB — Simulasi dan buka grafik** dari menu di bagian atas, lalu tekan `F5`.
3. Ketika terminal menampilkan **Grafik nominal tersimpan**, grafik akan dibuka. Jika jendela grafik belum muncul, buka [grafik nominal](results/figures/nominal.png) dari Explorer VS Code.

Run ini memakai parameter pengendali yang sudah ditala dan membuat ulang tabel CSV serta grafik PNG. Baca [tabel hasil](results/tables/closed_loop.csv) untuk waktu tunak dan galat tiap kanal, atau buka [grafik kasus ekstrem](results/figures/extremes.png) untuk melihat respons kedua kasus.

Untuk mengulang digitasi, penalaan, simulasi, dan pengujian, pilih **SKB — Uji ulang lengkap** di menu yang sama. Verifikasi selesai saat terminal menampilkan `VERIFIED: 52 files identical in a clean working directory.` Pada komputer lain, perbedaan pustaka, font, rasterisasi, atau akhir baris dapat memengaruhi perbandingan berkas meskipun simulasi selesai.

Jika menu SKB belum terlihat, periksa bahwa folder yang dibuka memuat [konfigurasi Run and Debug](.vscode/launch.json). Jika muncul `ModuleNotFoundError`, pilih interpreter yang dipakai saat memasang `requirements.txt`.

### PowerShell

Diuji dengan Python 3.11.0 pada Windows. Gunakan direktori proyek sebagai direktori kerja. Eksekusi ulang menulis CSV dan PNG pada lokasi yang sama. Simpan hasil eksperimen pribadi di tempat terpisah sebelum mengubah konfigurasi.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m scripts.verify
.\.venv\Scripts\python.exe -m scripts.audit_figures
.\.venv\Scripts\python.exe -m scripts.tune
.\.venv\Scripts\python.exe -m scripts.experiments
.\.venv\Scripts\python.exe -m scripts.stability
.\.venv\Scripts\python.exe -m scripts.plots
.\.venv\Scripts\python.exe -m scripts.check_rebuild
```

Jika dependensi sudah tersedia, gunakan `python` langsung. Untuk **memeriksa seluruh paket dalam satu perintah**, jalankan `python -m scripts.check_rebuild` dari akar ZIP yang telah diekstrak. Skrip menjalankan ulang uji dan eksperimen di folder sementara dari kode, konfigurasi dan PDF, lalu membandingkan 52 berkas dengan salinan saat ini. Tidak diperlukan notebook atau layanan daring. Benih tercatat di configs/replication.json. Perbedaan rasterisasi, font, akhir baris atau pembulatan antarsistem dapat memengaruhi hash. Jalankan urutan lengkap di atas untuk membuat ulang hasil lokal. Bila hanya ingin memakai gain tersimpan, jalankan scripts.experiments, scripts.stability dan scripts.plots. Penalaan dan uji lengkap memerlukan waktu lebih lama.

Sumber digitasi adalah [PDF penerbit](https://www.nature.com/articles/s41598-026-41657-2.pdf) di `references/s41598-026-41657-2.pdf`. PDF akses terbuka tersebut sudah disertakan di repositori dan paket ZIP. Skrip memeriksa SHA-256 dari `configs/experiment.json`. Periksa ulang bingkai bila edisi berubah.

## Eksperimen dan hasil aktual

| Kode | Tujuan dan kriteria | Pelaksanaan dan keluaran |
|---|---|---|
| V1 | Unit test harus lulus sebelum membaca hasil. | 29 uji lulus termasuk 12 uji audit, pengendali, prediktor, tunda berubah dan analisis frekuensi. |
| V2 | 3 plant × 2 periode × 4 jalur. Galat langkah ≤ 10⁻¹⁰, waktu respons tepat, galat akhir terhadap K < 10⁻⁷. | `scripts.verify` menghasilkan 24 baris lulus pada open_loop.csv. Maksimum sekitar 1,55 × 10⁻¹². |
| V3 | Selesaikan K u = r − y₀ dan cek kotak batas. Uji batas indeks yang lebih kuat dari tunda saja. | steady.csv dan bounds.csv. Nominal dan Kasus 1 layak. Kasus 2 gagal melacak secara tunak dalam batas model. |
| D1 | Ekstrak 16 kurva dengan masker legenda. Kolom yang hilang harus terlihat. | `scripts.audit_figures` menulis data/digitized/*.csv dan coverage.csv. Nilai NaN berarti tidak terbaca. Batas jumlah kolom minimum hanya mendeteksi kegagalan ekstraksi besar. |
| D2 | Uji konsistensi Gambar 8–9 dan 10–11 tanpa memasang gain ke data. | replay.csv, replay_nominal.csv, replay_case1.csv, replay_case2.csv dan audit_io.png. Ada selisih pada ketiga skenario. |
| D3 | Bandingkan metrik 8a/8b dengan Tabel 6 dan geser seluruh bingkai ±1 piksel. | figure8_metrics.csv dan frame_sensitivity.csv. Terdapat 18 baris sensitivitas, dua keluaran untuk sembilan posisi. Tidak ada ambang penerimaan kesamaan yang ditetapkan artikel. |
| R1 | Penalaan nominal tanpa target grafik, 480 kandidat per desain. | tuning_history.csv memuat 1.440 baris. Parameter terbaik tiap desain di results/replication/selected.json. |
| R2 | Bandingkan 3 desain pada 3 plant. | Sembilan deret di results/replication, closed_loop.csv dan table6_comparison.csv. RMSE terhadap digitasi hanya untuk FLST. |
| R3 | Periksa kegagalan pelacakan, derau berpasangan dan ketergantungan asumsi. | robustness.csv, robustness_summary.csv dan controller_sensitivity.csv. Hasil uji 1.000 s berbeda dari ringkasan nominal 600 s. |
| R4 | Uji respons frekuensi linear beku dan konfirmasi akar di luar lingkaran satuan. | margins.csv, all_crossings.csv dan case1_characteristic_roots.csv. Cakupan analisis dijelaskan dalam metode. |
| R5 | Bangun grafik dari konfigurasi, deret waktu dan tabel. | nominal, extremes, membership, gains, sensitivity dan robustness dalam PNG. |

Nama tabel di atas relatif terhadap `results/tables/`. Data mentah digitasi menyimpan waktu dalam detik, median, nilai vertikal terendah dan tertinggi serta jumlah piksel per kolom. Parameter panel dan masker berbentuk fraksi luas sumbu disimpan di `configs/panels.csv`. Masker ditentukan sebelum perhitungan metrik. Gambar 12 hanya disimpan sebagai pembanding. Tabel cetak artikel dan aturan fuzzy ditranskripsi secara manual di configs. Laporan audit ditulis dari hasil ini dan tidak ikut berubah otomatis ketika program dijalankan.

## Asal dan batas penggunaan

H. Khodadadi, H. Ghadiri, dan A. Dehghani, Scientific Reports 16, 20973 (2026), [DOI](https://doi.org/10.1038/s41598-026-41657-2). Artikel dibagikan tanpa perubahan menurut [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Tabel, grafik dan CSV merupakan transkripsi atau olahan baru. Koordinat awal berasal dari D1 draf. Kode ditulis ulang dengan bantuan Codex. Kebijakan dosen mensyaratkan implementasi sendiri dan pengungkapan AI. Kelompok perlu meninjau, memahami dan mencatat kontribusi aktual sebelum memakai hasil dalam pengumpulan.

Seluruh perhitungan digunakan untuk studi simulasi. Satuan obat yang bertentangan belum terselesaikan. Hasil bukan pedoman penggunaan obat.
