# Adapter AI kandidat — penggunaan lokal

Dibuat 2 Desember 2026 pada branch ai-adapter. Kandidat handover masih provisional dan hanya memiliki evaluasi validation. Adapter memberi sinyal tambahan; skor, level risiko, evidence dan rekomendasi utama tetap dari baseline-rules-v1. Tidak ada training, prediksi test dataset atau kebijakan skor gabungan pada tahap ini.

## Instalasi dan aktivasi

Dari root repo, siapkan virtualenv API seperti panduan lokal, lalu:

```powershell
./apps/api/.venv/Scripts/python.exe -m pip install -r apps/api/requirements-ai.txt
./apps/api/.venv/Scripts/python.exe scripts/prepare_ai.py
$env:AI_MODE = 'candidate'
./scripts/dev.ps1 api
```

Script persiapan hanya menyalin binary dan manifest dari integration_candidate/artifacts ke models/local setelah memeriksa checksum binary dan threshold kandidat yang dikenal. Tidak menjalankan kode handover. Lokasi handover dan models/local diabaikan Git. Default AI_MODE pada konfigurasi contoh tetap disabled. Untuk menonaktifkan pada shell yang sama, hentikan API lalu `Remove-Item Env:AI_MODE`, dan nyalakan kembali. Kandidat ditolak pada konfigurasi production.

AI_MODEL_DIR dapat menunjuk direktori lokal lain yang dipercaya. Jangan memuat joblib/pickle dari pengirim tidak dikenal; hash hanya memverifikasi kecocokan file. Artefak di luar paket yang sudah ditinjau memerlukan review/versioning ulang. Dependency inferensi dipisahkan dari requirements dasar; numpy, scikit-learn, joblib harus cocok dengan manifest saat load. Modul runtime tidak mengimpor atau mengeksekusi file Python dari handover.

## URL dan snapshot PSL

Model teks dapat digunakan tanpa PSL. Model URL membutuhkan AI_PSL_LIBRARY berupa path absolut libpsl dan AI_PSL_DATA berupa path absolut snapshot sumber PSL dengan SHA-1 **4fbf845143fc9b0c7bb11d3956a13ab0d8ff3bd3**. Daftar bawaan Git Windows pada mesin ini berbeda dan tidak dipakai diam-diam.

Contoh lokasi library: C:/Program Files/Git/mingw64/bin/libpsl-5.dll. Minta Nabila/Farand mengirim public_suffix_list.dat yang benar-benar dipakai saat training; belum tersedia dalam handover. Jangan menggantinya dengan unduhan latest. Tanpa snapshot/library yang cocok, status URL unavailable dengan PSL_MISSING/PSL_MISMATCH. Jika file memenuhi hash tetapi tidak bisa dibaca libpsl, PSL_INVALID. Tidak ada download, fetch URL tujuan atau update PSL saat request.

Runtime memakai fungsi dan urutan 17 fitur kandidat dengan load PSL eksternal. Hilangnya cache registered/lexical dan pemisahan dependensi PSL tidak mengubah rumus fitur. Adapter diberi versi candidate-adapter-v1 terpisah dari preprocessing sumber 83841398aab9; checksum modul runtime memang berbeda karena portabilitas/cache, bukan diklaim identik byte. Kesetaraan inferensi URL nyata masih menunggu snapshot tersebut.

## Respons dan status

POST/GET /analyses mempertahankan field lama serta menambah:

- ai_signals: task text/url, status, code, model_score (0–1 atau null), label, threshold, calibrated=false, model_version, dataset_version, preprocessing_version, adapter_version, duration_ms, truncated; URL memiliki url_index yang merujuk urutan url_results.
- models: metadata kandidat yang dikonfigurasi dengan versi, runtime_status, kode kegagalan, evaluasi validation dan flag provisional/gate. Tidak berisi path file atau input mentah.
- risk_policy_version: baseline-rules-v1, sama dengan version selama skor utama masih aturan.

Mode disabled mengembalikan sinyal/models kosong dan checks AI not_checked. Teks/OCR yang telah direview memakai adapter teks; URL eksplisit dan maksimal lima URL hasil ekstraksi memakai adapter URL. Checks yang tidak relevan not_applicable. Kegagalan model/library/checksum/inferensi dinyatakan sebagai unavailable/error, skor/label sinyal null dan limitations eksplisit; analisis aturan tetap tersedia. Model yang belum termuat tidak menghalangi model lain.

Model teks tetap memotong **4000 karakter setelah normalisasi**, sesuai kandidat. API tetap menerima hingga 10000; truncated dan limitations menyatakan pemotongan. Tidak ada cache URL/host lintas request, pencetakan input/vocabulary/token, atau exception payload. Model dimuat sekali pada startup API.

/admin/models tetap memerlukan Admin dan menyajikan baseline serta kandidat yang benar-benar dikonfigurasi. Metrik disertai evaluation_split=validation, provisional=true, gate_passed=false; runtime ready tidak berarti gate evaluasi lulus. AI hanyalah sinyal tambahan yang belum terkalibrasi, bukan peluang penipuan atau indeks risiko produk.

JSON hasil dan snapshot menyimpan metadata AI tanpa migrasi tabel. Hasil lama mendapat default field tambahan pada GET analisis dan snapshot lama tetap dibaca apa adanya. Tidak menghitung ulang AI saat membuka riwayat. Retensi metadata mengikuti hasil/riwayat yang menaunginya.

## Verifikasi dan batasnya

Empat tes terarah lulus: checksum/manifest salah, normalisasi/pemotongan/cache, PSL hilang/tidak cocok, dan kegagalan inferensi yang tidak mengekspos input. Satu smoke lokal pada PostgreSQL disposable + API memakai binary teks asli di Windows berhasil memeriksa inferensi, skor aturan tidak berubah, pemotongan, GET hasil, penyimpanan/pembacaan metadata riwayat, snapshot lama serta /admin/models. Model teks ready; URL unavailable PSL_MISSING sesuai batas yang disepakati. Script smoke lokal: .local/ai-adapter-smoke.py (tidak masuk Git).

Belum menguji inferensi URL nyata karena snapshot PSL belum tersedia. Tidak menjalankan seluruh suite backend, build/smoke frontend, training, benchmark besar atau evaluasi test. Tidak ada persetujuan label/target/gate yang dibuat otomatis. Frontend tidak berubah; sinyal baru dapat diperiksa melalui API dan endpoint Admin. Finalisasi dataset/model dan kebijakan skor gabungan masih langkah terpisah.

## Model final — pembaruan 2 Desember 2026

Branch `final-ai-integration` menambahkan `AI_MODE=final`. Model teks dan URL dari rilis `final-review-v1` telah memenuhi gate test classifier, tetapi belum menentukan skor utama produk. Threshold final: teks **0.575**, URL **0.675**. Skor risiko, evidence utama dan rekomendasi masih mengikuti baseline-rules-v1. Kalibrasi dan risk policy gabungan tetap terpisah.

### Menyiapkan dan mengaktifkan lokal

Dari root repo setelah environment lokal/database disiapkan:

```powershell
./apps/api/.venv/Scripts/python.exe -m pip install -r apps/api/requirements-ai.txt
./apps/api/.venv/Scripts/python.exe scripts/prepare_ai.py --mode final --activate-local
./scripts/dev.ps1 api
```

Script default membaca hasil freeze lokal pada `.local/ai-finalization/run-review-v1/cerno_ml_output/final-review-v1/artifacts`. Gunakan `--source <folder-artifacts-final>` untuk paket identik yang diperoleh lewat jalur privat; freeze.json harus berada di parent folder artifacts. Script menyalin dua binary/manifest, sumber preprocessing, PSL dan freeze ke `models/local/final-75701caa`. Direktori final tidak menimpa kandidat/handover atau artefak freeze, dan tidak ditimpa jika isi berbeda. Direktori staging yang gagal validasi tetap lokal untuk diagnosis. Script tidak menjalankan modul Python dari paket.

`--activate-local` mengubah hanya kunci AI pada `.env` lokal yang sudah ada. Tanpa flag ini, script hanya menyiapkan file. Restart API setelah aktivasi. Setup ulang environment yang membuat ulang `.env` dapat menghapus pilihan AI; jalankan aktivasi setelah setup tersebut. Konfigurasi contoh tetap disabled dan tidak membawa path/rahasia lokal.

Rollback: set `AI_MODE=disabled` pada `.env` lokal lalu restart API. Untuk kandidat, gunakan `--mode candidate --activate-local`; kandidat tetap memakai direktori sebelumnya dan tidak diperbolehkan pada environment production. Kedua mode memiliki perilaku kegagalan berbeda, jadi jangan mengganti mode diam-diam sebagai fallback runtime.

### Validasi dan PSL

Loader final memeriksa katalog rilis yang disanitasi pada kode repo: SHA-256 freeze `75701caa1822f3659154c6e99a7059fef19cda1521bbd0e67a9386902bf3befa`, manifest/binary/preprocessing sumber, threshold, label, encoding kelas, flag gate/provisional serta split test. Katalog tidak memuat dataset, vocabulary atau keputusan privat. Hash sumber preprocessing beku dipisahkan dari kode adapter runtime `final-adapter-v1` yang mempertahankan semantik. Tidak mengeksekusi file `cerno_features.py` paket saat startup API; referensi pickle diarahkan ke modul runtime repo yang sudah ditinjau.

Snapshot PSL disertakan lokal dengan SHA-1 `4fbf845143fc9b0c7bb11d3956a13ab0d8ff3bd3`. Default final menggunakan snapshot di direktori model bila AI_PSL_DATA kosong. Windows memakai AI_PSL_LIBRARY yang menunjuk DLL libpsl, misalnya Git/mingw64/bin/libpsl-5.dll. Pada Linux, AI_PSL_LIBRARY dapat kosong agar discovery library sistem bekerja; paket libpsl harus dipasang sebelumnya. Tidak melakukan download/model update ketika request. Dukungan discovery soname diuji terarah; deployment/inferensi Linux nyata belum dilakukan pada tahap ini.

### Perilaku final API

- Teks membutuhkan model teks; URL eksplisit membutuhkan model URL; teks/OCR dengan URL membutuhkan kedua model (maksimum lima URL sesuai engine yang ada).
- Model relevan gagal dimuat atau gagal inferensi menghasilkan **503 Problem Details** tanpa path, input, atau traceback. Analisis parsial tidak disimpan dan job OCR tidak ditandai digunakan.
- Kegagalan model URL tidak menghalangi teks tanpa URL. GET hasil/riwayat lama tetap memakai snapshot dan tidak menjalankan ulang model.
- Mode candidate tetap memberikan fallback aturan dengan status AI eksplisit. Mode disabled memberikan aturan saja.
- API/Admin menampilkan `trained_final`, `test_gate_passed`, runtime_status, versi, threshold, jumlah sampel dan metrik split test. Final yang gagal dimuat ditampilkan unavailable. Model/test readiness bukan kesiapan deployment atau kalibrasi.
- `provisional=false`, `gate_passed=true`, `score_calibrated=false`, `contributes_to_risk_score=false` membedakan kelulusan classifier dari skor produk. Field lama ai_signals/models/risk_policy_version dan snapshot tetap kompatibel, tanpa migrasi tabel atau perubahan frontend.

### Bukti dan batas verifikasi integrasi

Tujuh tes terarah adapter/release/PSL lulus (enam pada sesi utama, satu tes tambahan untuk perbaikan discovery library sistem). Satu pemeriksaan kompatibilitas pada **3 teks dan 5 URL sintetis** menunjukkan normalisasi, 17 fitur dan prediksi kedua model cocok dengan referensi beku pada toleransi 1e-12. Contoh mencakup teks panjang, path/query, IDN, IPv4 dan IPv6. Ini bukan evaluasi dataset.

Satu smoke PostgreSQL disposable/API lulus untuk model final teks/URL, metadata Admin, simpan/baca snapshot/legacy, skor aturan tidak berubah, teks review OCR melalui fixture job completed, serta kegagalan AI 503 tanpa hasil parsial atau konsumsi job OCR. Tidak menjalankan OCR mesin, build/smoke frontend, suite backend penuh, training atau test dataset ulang. Script smoke/kompatibilitas berada di `.local/final-ai-smoke.py` dan `.local/final-ai-compat.py`, tidak masuk Git.

Metrik test yang sudah ada: teks 152 sampel, macro-F1 97.75%, recall 96.30%; URL 17201 sampel, macro-F1 86.43%, recall 90.50%, precision 67.68%. Precision URL dan sampel positif teks yang kecil tetap keterbatasan. Data, binary, sumber handover, formulir dan laporan lengkap tetap lokal. Audit distribusi publik artefak dan deployment tetap pekerjaan terpisah.

## Kebijakan gabungan hybrid-risk-v1

Pembaruan 2 Desember 2026: AI_MODE=final dan RISK_POLICY=hybrid-v1 memakai indeks dari sinyal AI terkuat (80%) + maksimum aturan ternormalisasi (20%), ditambah komunitas maksimum 15 poin global yang tidak boleh menciptakan high. Model classifier/threshold tetap beku. Kebijakan, breakdown API, aktivasi/rollback dan satu evaluasi validation dijelaskan pada [HYBRID_POLICY.md](HYBRID_POLICY.md). Ini menggantikan pernyataan sinyal tidak memengaruhi skor hanya ketika hybrid aktif; mode rules-v1 tetap memberi skor aturan. Precision triage URL validation 53.63% adalah keterbatasan yang harus ditampilkan, bukan probabilitas keamanan.
