# Calon paket model CERNO

Status distribusi saat ini HOLD. Dokumen ini menjelaskan format, bukan tautan unduh yang sudah tersedia.

Format calon ZIP:

```text
freeze.json
artifacts/text_model.joblib
artifacts/text_manifest.json
artifacts/url_model.joblib
artifacts/url_manifest.json
artifacts/cerno_features.py
artifacts/public_suffix_list.dat
SHA256SUMS.txt
MODEL_CARD.md
ATTRIBUTION.md
LICENSE_STATUS.md
PUBLICATION_STATUS.md
README_SETUP.md
notices/MPL-2.0.txt
```

Seluruh tujuh artefak runtime identik dengan release beku yang dipakai importer. checksums.sha256 pada repo memakai nama file flat, sedangkan SHA256SUMS.txt di dalam ZIP memakai path anggota ZIP. Periksa keduanya sesuai konteks. Ringkasan *.public.json pada repo adalah dokumentasi yang disanitasi, bukan pengganti manifest runtime asli.

Setelah ZIP benar-benar tersedia dan disetujui, importer Linux yang ada dapat dipakai:

```bash
sudo python3 deploy/linux/prepare.py models /srv/cerno-private/models.zip /srv/cerno-private/models-reviewed-v1
```

Pilih tujuan baru di luar repo. Importer memverifikasi identitas release, tidak memuat model atau menjalankan file preprocessing dari ZIP. Model diperoleh lokal secara eksplisit, bukan didownload otomatis saat API menerima request. Tidak mengubah model Azure yang sedang berjalan.

Joblib/pickle dapat mengeksekusi kode saat dimuat. Checksum memverifikasi identitas, bukan keamanan. Pakai hanya artefak dari sumber yang sudah dipercaya dan ditinjau. Tidak ada dataset, split, anotasi, hasil review lengkap, token, approval privat atau konfigurasi rahasia dalam allowlist paket.
