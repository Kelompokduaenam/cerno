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
