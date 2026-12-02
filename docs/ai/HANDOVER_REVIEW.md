# Review handover AI CERNO terbaru

Tanggal pemeriksaan: 2 Desember 2026. Sumber internal lokal: docs/CERNO_AI_Handover/. Acuan: MODEL_CONTRACT.md, ROADMAP.md, dan review paket sebelumnya pada ../AI_HANDOFF_REVIEW.md. Folder sumber diabaikan Git; laporan ini hanya berisi temuan teknis dan agregat.

## Keputusan penggunaan

Paket cocok sebagai acuan integrasi development dan finalisasi evaluasi; belum menjadi model final/default MVP. Gunakan integration_candidate/artifacts sebagai referensi kandidat terkini, bukan artifacts/ historis. Jangan mencampur manifest baru dengan laporan lama. Belum ada binary, notebook atau dataset paket yang disalin ke runtime/repo publik pada pemeriksaan ini.

## Pemeriksaan independen

- Seluruh 100 entri SHA256SUMS.txt cocok dengan file yang dikirim.
- Hash kedua binary, manifest snapshot, modul preprocessing, raw CSV dan split cocok dengan manifest/snapshot terkait. Binary teks dan URL identik dengan paket sebelumnya; fitur juga tidak berubah. URL memperoleh versi threshold baru.
- Split teks: 798/171/171 untuk train/validation/test; URL: 80489/17371/17201. Tidak ditemukan group ID melintasi split. Ini tidak menjamin tidak ada leakage semantik atau bias sumber.
- Form finalization A/B masing-masing 150 baris dengan 0 label terisi; master review 1143 baris dengan 0 final_label. Approval label/provenance/target dan test approval masih kosong. Target numerik di approval.json adalah usulan, bukan persetujuan.
- Root CERNO_Finalisasi.ipynb identik byte dengan salinan finalization/. Kode memeriksa approval/checksum, mempertahankan split historis melalui input kanonis, membekukan artefak/threshold/data sebelum test, memverifikasi hash sebelum evaluasi, dan mencatat marker test_started. Ini kontrol proses yang baik, bukan bukti bahwa evaluasi final telah berjalan atau mustahil dilewati manual.
- Menelaah skrip anotasi, preflight dan retuning secara statis. Tidak menjalankan skrip paket (sebagian menulis ulang file sumber), training, unpickle/joblib, atau prediksi test. Tidak mengunjungi URL sampel.

## Perubahan dibanding paket sebelumnya

| Ukuran URL validation | Sebelumnya | Kandidat terbaru |
|---|---:|---:|
| Threshold | 0.725 | 0.675 |
| Recall phishing | 83.42% | 85.60% |
| Precision phishing | 69.58% | 65.86% |
| Macro-F1 | 85.69% | 84.71% |
| False negative | 411 | 357 |
| False positive | 904 | 1100 |

Angka berasal dari laporan/manifest yang konsisten, tidak direproduksi lewat inferensi pada mesin ini. Retuning memenuhi usulan macro-F1 >=0.80 dan recall >=0.85 pada validation, dengan pertukaran 54 FN lebih sedikit dan 196 FP lebih banyak. Threshold tidak boleh langsung menjadi batas indeks risiko produk. Model teks tetap: precision validation 100%, recall 90%, macro-F1 96.36% pada 171 sampel. Keduanya masih provisional, gate_passed=false, belum terkalibrasi dan belum memiliki hasil test final.

Tambahan yang berguna: instruksi handover, kandidat integrasi dengan manifest threshold terkini, formulir anotasi, skrip agreement/adjudikasi yang tidak mengarang label, approval terpisah, notebook freeze/test, preflight, dan checksum paket. Gate smoke pada paket memakai fixture sintetis; kappa fixture bukan kappa anotasi CERNO.

## Provenance

Halaman penerbit [URL-Phish V2](https://data.mendeley.com/datasets/65z9twcx3r/2) dicek saat review ini: versi 2, 9 Maret 2026, DOI 10.17632/65z9twcx3r.2, 116600 URL dan lisensi yang dinyatakan CC BY 4.0 cocok dengan handover. CSV distribusi resmi tidak diunduh/dibandingkan byte, dan hak distribusi ulang sumber pihak ketiga tidak dipastikan melalui pemeriksaan metadata ini. Dataset mentah tetap lokal; metadata penerbit tidak otomatis menuntaskan audit privasi artefak.

## Hal yang masih harus diselesaikan

1. Nabila/Farand/tim melengkapi anotasi independen, agreement/kappa dan adjudikasi. Master memerlukan final_label lengkap, bukan sekadar kedua subset 150 baris. Jangan mengisi otomatis dari label/prediksi kandidat.
2. Sepakati target URL beserta trade-off FP/FN dan penggunaan data sebelum final training/test; persetujuan belum diberikan oleh review ini. Usulan sekarang sudah dipengaruhi pengamatan validation, sehingga validation tidak boleh disebut evaluasi independen.
3. Ikuti freeze dan approval test yang terpisah, lalu evaluasi sesuai kontrak. Jika label berubah, versi data/model perlu berubah; tidak cukup mengubah flag provisional. Jangan tuning ulang berdasarkan test yang telah dibuka. Notebook finalisasi belum diuji end-to-end dengan approval dan label nyata.
4. Runtime Windows masih terhambat import ctypes libpsl dengan fallback Linux libpsl.so.5, termasuk model teks yang bergantung pada modul sama. Pisahkan kebutuhan teks; jaga kesamaan fitur URL dan fingerprint PSL ketika membuat implementasi portabel. Jika berubah semantik, versi ulang/evaluasi ulang.
5. Cache lexical(raw) menyimpan hingga 200000 URL mentah, dan registered(h) menyimpan host. Jangan membawanya menjadi cache runtime lintas request. clean_text masih memotong 4000 karakter, sedangkan API menerima 10000; tampilkan batas atau rancang perubahan versi, jangan mengubah preprocessing diam-diam.
6. Dependency ML belum tersedia di virtualenv API pada pemeriksaan sebelumnya dan tidak dipasang pada review ini. Sebelum inferensi, cocokkan versi library, checksum, encoding kelas dan threshold manifest. Audit vocabulary/privacy sebelum publikasi model. Hash yang cocok tidak membuktikan keamanan isi pickle/joblib.
7. Risk policy gabungan tetap belum ada: model memberi sinyal, backend menentukan indeks risiko 0–100 melalui kebijakan tervalidasi. Evidence aturan bukan atribusi model. Metadata Admin harus membedakan candidate validation dari model final dan menampilkan metrik beserta split-nya.

## Pembagian langkah berikutnya dan lokasi repo

**Galang dapat mulai paralel:** adapter/loader manifest-checksum di apps/api/app/ai/, portabilitas preprocessing, penghapusan cache input dan pengujian inferensi lokal terisolasi. Gunakan kandidat terbaru dengan status development yang eksplisit. Jangan mengganti baseline default/menetapkan bobot risk policy tanpa keputusan integrasi.

**Nabila + Farand:** anotasi/adjudikasi, provenance/approval target, freeze dan test final; serahkan output final per run beserta model card, manifest/checksum, freeze dan laporan test. IndoBERT tetap opsional.

**Lokasi komponen setelah implementasi disetujui:** kode training/evaluasi yang disanitasi di ml/; adapter runtime di apps/api/app/ai/; dokumentasi/manifest yang sudah diaudit di docs/ai/; binary di models/local/ yang harus ditambahkan ke gitignore sebelum dibuat/diisi. Jangan menyalin seluruh folder sumber, internal_private, notebook output, atau contoh pesan/URL ke repo publik. Belum perlu menyalin model apa pun untuk tahap review ini.

Batas pemeriksaan: checksum/CSV metadata dan inspeksi kode, bukan retraining, audit penuh semua notebook, pembuktian integritas lingkungan Linux, uji inferensi Windows atau hasil test final. Tidak ada perubahan backend, training atau approval tim yang dilakukan.
