# Alat offline model CERNO

Tidak ada kode training/evaluasi yang berjalan pada import, CI/CD, atau startup API. Pekerjaan penyiapan ini tidak menjalankan training, tuning, evaluasi validation/test, atau membuat split baru. Frozen model tetap identik.

## Struktur

- common.py: checksum, penanganan output privat dan alias preprocessing runtime tepercaya.
- audit_release.py: inspeksi objek model dan metadata, tanpa dataset atau prediksi.
- prepare_data.py: reproduksi kurasi berdasarkan raw input, adjudikasi dan split historis yang tepat.
- reproduce.py: pemeriksaan split, training dengan konfigurasi final tetap, atau evaluasi eksplisit.
- package_release.py: ZIP allowlist setelah seluruh gate review disetujui, tidak mengunggah ke GitHub.

Gunakan Python 3.13 dan dependency yang dicatat. Dari root repo, buat virtual environment terpisah lalu pasang ml/requirements.txt jika ingin menggunakan tooling ML. Libpsl dan snapshot beku diperlukan untuk fitur URL. Library inferensi tidak diinstal ulang oleh script.

## Audit yang aman

```powershell
./apps/api/.venv/Scripts/python.exe -m ml.audit_release --source models/local/final-75701caa --output .local/audit-release-baru
```

Perintah memverifikasi checksum sebelum memuat joblib yang sudah dikenal. Tidak menjalankan sumber Python dari handover, fit, predict atau CSV. Output hanya boleh di luar repo atau .local, harus direktori baru. Rincian vocabulary dan kandidat sensitif tidak boleh dipindahkan ke Git, issue atau log CI. Laporan agregat tidak membuktikan tidak adanya informasi pribadi. Sebagian angka/hash/URL dokumentasi dapat menjadi false positive.

## Reproduksi di masa depan, bukan instruksi untuk menjalankan ulang sekarang

Input yang diperlukan adalah raw SMS/URL dengan hash sesuai freeze, master adjudikasi dengan hash review yang tepat, dan CSV split historis beserta hash tepercaya dari manifest lama. Tidak ada input ini yang dibundel atau diunduh otomatis. Jangan mengambil dataset baru dari tautan untuk mengganti file yang hash-nya berbeda.

prepare_data menerima --source-release, --text-raw, --url-raw, --review, --original-text-splits, --original-url-splits, dua --original-*-splits-sha256, serta --output. Semua path eksplisit. Kode mengulangi mapping label, normalisasi, adjudikasi, penghapusan konflik/duplikat dan pencocokan kelompok historis. Tidak membuat pembagian baru atau menghitung ulang near-duplicate groups yang sudah beku. Hasil harus cocok dengan checksum split final atau proses berhenti. Hasil sementara tetap privat untuk diagnosis.

Untuk memeriksa split yang sudah dikurasi tanpa training:

```text
python -m ml.reproduce prepare --task text --splits PRIVATE_TEXT_SPLITS --source-release PRIVATE_FROZEN_RELEASE --output NEW_PRIVATE_OUTPUT
```

Untuk eksperimen training baru dengan konfigurasi final tetap, ganti prepare menjadi train. Kode hanya fit baris train dan tidak melakukan grid search, tuning threshold atau scoring validation/test. Artefak keluaran adalah eksperimen baru dan tidak otomatis diterima loader production. Nama/byte model baru tidak dijamin identik dengan frozen model, termasuk referensi module pickle dan timestamp/runtime.

Evaluasi memakai command evaluate dengan --model, --model-sha256 dan --trust-local-artifact. SHA bukan bukti keamanan pickle. Gunakan hanya model sendiri atau release yang sudah dipercaya. Default --split validation. Test ditolak kecuali --split test --allow-test-evaluation dipilih dengan otorisasi evaluasi baru yang sesuai. Jangan memakai test historis sebagai feedback tuning. Tidak ada notebook runner yang mengeksekusi semua cell dan membuka test otomatis.

Semua perintah menolak output yang sudah ada atau output di bagian publik repo. Nilai baris/prediksi tidak dicetak. CSV split tetap dapat memuat data pribadi, jadi jangan mengunggah output prepare_data sekalipun teks sudah teredaksi.

## Packaging

Salin models/releases/reviewed-v1/publication-review.template.json ke direktori privat. Selesaikan gate berdasarkan bukti nyata, bukan untuk mengatasi blok script. Setiap keputusan harus memuat reviewer dan evidence. Review harus cocok dengan hash semua artefak. Jangan menyimpan nama/evidence privat dalam template publik.

```text
python -m ml.package_release --source PRIVATE_FROZEN_RELEASE --review PRIVATE_COMPLETED_REVIEW.json --output NEW_PRIVATE_OUTPUT
```

Saat ini proses harus menolak karena gate belum tuntas. Jika sudah disetujui, perbarui status/lisensi publik terlebih dahulu (PUBLICATION_STATUS.md harus memuat **Status: READY_FOR_PUBLICATION**) dan bangun ZIP lokal untuk pemeriksaan sebelum upload. Tidak ada script yang membuat GitHub Release atau menulis ke models/local. Jangan mengubah manifest beku untuk menghapus referensi internal tanpa merencanakan identitas release baru.

## Provenance kode dan batas verifikasi

Recipe dirapikan dari notebook finalisasi lokal yang dipakai tim, dengan runtime preprocessing dari apps/api/app/ai/features.py. Tidak menyalin data, cell output, approval chat, path laptop, atau formulir internal. History tuning tercatat pada manifest, tetapi tooling reproduksi ini menggunakan konfigurasi terpilih, bukan menjalankan ulang pencarian hyperparameter. Kode belum dijalankan pada data privat sehingga reproduksi numerik belum diverifikasi. Metrik yang didokumentasikan berasal dari evaluasi historis saja.
