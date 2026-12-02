# Crosscheck handoff AI CERNO

Tanggal: 2 Desember 2026. Sumber lokal: paket CERNO_AI_Lengkap_Finalisasi dari Nabila. Dokumen ini tidak menyalin dataset, pesan, URL contoh, vocabulary, atau binary model. Acuan keputusan: MODEL_CONTRACT.md dan ROADMAP.md.

## Kesimpulan

Paket layak menjadi bahan finalisasi tahap dataset/training dan persiapan adapter tahap 6. Belum layak menggantikan baseline aturan sebagai model final/default MVP. Nama folder tidak menunjukkan status kelulusan: kedua manifest mencatat provisional=true, gate_passed=false, score_calibrated=false dan evaluation.split=validation.

## Pemeriksaan yang dilakukan

- SHA-256 kedua binary model cocok dengan manifest; hash modul fitur cocok dengan versi preprocessing; hash file split cocok dengan manifest.
- Pemeriksaan independen CSV split: teks 798 train / 171 validation / 171 test; URL 80489 / 17371 / 17201. Tidak ditemukan group ID yang melintasi split pada kedua dataset. Ini tidak membuktikan tidak ada kemiripan semantik atau bias sumber.
- Form blind A/B masing-masing berisi 150 sampel, seluruh label masih kosong. Review teks 1143 baris belum memiliki final_label. Agreement/kappa manusia belum tersedia.
- Menelaah kode fitur, notebook baseline, manifest, laporan evaluasi, checklist dan benchmark. Tidak menjalankan kode paket, memuat pickle/joblib, menginstal library, melakukan training, memprediksi test, atau membuka URL dataset.

## Hasil model yang dilaporkan paket

| Model | Validation | Precision positif | Recall positif | Macro-F1 | Threshold |
|---|---:|---:|---:|---:|---:|
| TF-IDF word/char + Logistic Regression teks | 171 | 1.0000 | 0.9000 | 0.9636 | 0.55 |
| 17 fitur leksikal + Logistic Regression URL | 17371 | 0.6958 | 0.8342 | 0.8569 | 0.725 |

Angka tersebut konsisten antara manifest dan evaluation.json, tetapi bukan hasil reproduksi inferensi lokal atau test final. Teks melampaui target numerik pada validation; kontrak meminta kelulusan pada test terkunci. URL memiliki 904 false positive dan 411 false negative pada validation; target URL resmi belum disetujui. Status target_met=false URL tidak otomatis berarti model gagal suatu target numerik: target masih null. Perbandingan rules dalam paket memakai proxy, bukan pengujian engine backend saat ini secara utuh.

## Penghambat dan pekerjaan koreksi

1. **Validasi label dan gate final.** Dua anotator mengisi review secara independen, lakukan adjudikasi/kappa, selesaikan final_label. Jika label berubah, versi dataset/split/model perlu diperbarui. Jangan mengubah flag gate secara manual untuk meluluskan kandidat.
2. **Target dan provenance URL.** Tetapkan target numerik sebelum membuka test. Paket menyebut lisensi/sumber URL, tetapi kesetaraan dengan unduhan resmi belum diverifikasi independen. Klaim lisensi SMS/URL di paket belum diverifikasi ulang terhadap penerbit pada review ini.
3. **Runtime Windows.** cerno_features.py memuat libpsl lewat ctypes di tingkat import, dengan fallback Linux libpsl.so.5. Ini juga menghalangi model teks yang mengimpor modul yang sama. Pisahkan preprocessing teks dari dependensi PSL; untuk URL gunakan implementasi offline yang menghasilkan fitur identik dengan fingerprint PSL yang dicatat. Jika semantik berubah, versi ulang dan evaluasi/retrain; jangan mengganti parser diam-diam.
4. **Dependensi backend belum ada.** Virtualenv API saat review belum memiliki numpy, pandas, scikit-learn atau joblib. Versi paket mencatat Python 3.13.5, numpy 2.3.5, pandas 2.2.3, scikit-learn 1.8.0, joblib 1.5.3. Pisahkan dependensi training dari kebutuhan inferensi; lakukan uji muat kandidat di lingkungan terisolasi setelah kode ditinjau.
5. **Retensi input runtime.** lexical(raw) memakai lru_cache hingga 200000 entri dengan URL mentah sebagai key. Hilangkan cache input runtime atau ganti kebijakan yang tidak mempertahankan input mentah lintas request. Jangan membawa cache penelitian langsung ke service.
6. **Kontrak preprocessing.** clean_text memotong ke 4000 karakter, sedangkan API menerima hingga 10000. Nyatakan batas pemeriksaan atau tetapkan ulang melalui versi preprocessing/evaluasi; jangan mengklaim seluruh teks dianalisis model bila dipotong.
7. **Privasi artefak.** Pipeline TF-IDF dapat mengandung vocabulary sensitif. Audit sebelum distribusi. Checksum membuktikan kecocokan file, bukan keamanan pickle/joblib atau kelayakan publikasi.
8. **Skor dan penjelasan produk.** Probabilitas mentah belum terkalibrasi; threshold label bukan batas risiko produk. Adapter memberi sinyal/versi/status, sedangkan risk engine menetapkan indeks 0–100 melalui kebijakan yang divalidasi. Pertahankan sumber evidence aturan, jangan menyebutnya penjelasan internal model.
9. **Benchmark.** p95 yang dilaporkan sekitar 1.02 ms teks dan 0.27 ms URL berasal dari Linux dan sampel sintetis. Bukan bukti latensi API Windows, beban konkuren, atau kelulusan SLA MVP. IndoBERT opsional belum dilatih.

## Yang dapat dikerjakan berikutnya

- **Nabila + Farand:** finalisasi anotasi/provenance/target, freeze versi, lalu evaluasi test sesuai kontrak. Tidak perlu mengulang training semata-mata karena backend belum terhubung.
- **Galang, paralel:** siapkan adapter inferensi dan loader manifest/checksum, portabilitas preprocessing, status candidate yang eksplisit serta metadata model di API/Admin. Kandidat dapat dipakai untuk uji integrasi lokal terisolasi; jangan otomatis mengganti mode baseline/default atau menyatakan tahap AI selesai.
- **Setelah gate:** integrasikan model yang disetujui ke risk engine, tetapkan versi kebijakan dan uji satu alur teks/URL/OCR-ke-model. Bobot agregasi tidak ditentukan dari angka validation classifier saja.

## Penempatan komponen saat integrasi disetujui

| Tujuan | Isi yang layak dipindahkan setelah ditinjau |
|---|---|
| ml/ | Kode training/evaluasi yang dibersihkan dari output/dataset privat, pedoman label, dependency training dan instruksi reproduksi |
| apps/api/app/ai/ | Loader/adapter inferensi dan preprocessing runtime yang portabel, tanpa training dan cache input mentah |
| models/local/ (diabaikan Git saat dibuat) | Binary kandidat/final yang diperoleh lokal; distribusi lewat jalur artefak terpisah sampai audit privasi/lisensi selesai |
| docs/ai/ | Manifest publik yang disanitasi, model card, metrik agregat dan instruksi memperoleh/verifikasi model, tanpa contoh privat |

Belum ada komponen paket yang disalin ke folder runtime atau diaktifkan pada API dalam review ini. Folder sumber sudah diabaikan lewat .gitignore, dan tidak boleh ikut commit/push. Pemisahan file saja bukan pengganti pemeriksaan isi notebook/log/CSV sebelum dipublikasikan.
