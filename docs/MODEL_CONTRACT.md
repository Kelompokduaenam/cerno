# Kesepakatan awal AI dan evaluasi CERNO

Ditetapkan untuk tahap 0 pada 2 Desember 2026 berdasarkan keputusan pengguna. Ini kontrak serah-terima untuk tahap dataset/training/integrasi; belum berarti model atau pipeline training sudah tersedia.

## Batas tugas dan target awal

| Bagian | Keputusan |
|---|---|
| Teks | Label biner non_risky/risky; bukan kategori jenis scam |
| URL | Label benign/phishing pada dataset yang mendukung; ciri hanya dari URL mentah tanpa fetch tujuan |
| Baseline teks | TF-IDF word/character n-gram + Logistic Regression; pembanding kelas mayoritas dan aturan |
| Baseline URL | Logistic Regression pada fitur leksikal yang bisa direproduksi; pembanding aturan URL |
| Skor produk | Indeks risiko 0–100, tiga level low/medium/high; berbeda dari label/probabilitas model |
| Runtime | Model di proses backend melalui adapter; training terpisah di ml/ pada tahap berikutnya |
| Model lanjutan | IndoBERT/perbandingan model tambahan menjawab kekurangan evaluasi baseline, bukan syarat awal menjalankan integrasi |
| Reputasi | Boleh disabled dengan keterbatasan eksplisit; mock tes tidak menjadi bukti integrasi live |

Target kerja awal model teks adalah macro-F1 ≥0,80 dan recall risky ≥0,85 pada test terkunci, dengan precision/F1 per kelas, confusion matrix, PR-AUC, FP/FN serta jumlah sampel. Angka risky merupakan adaptasi label biner dari contoh high-risk pada konsep; jangan menyamakan keduanya. Untuk model URL, target numerik ditetapkan Farand bersama Galang setelah audit label/distribusi pada tahap 1, sebelum training final/test; syarat minimum ialah mengungguli baseline kelas mayoritas dan melaporkan hasil domain-grouped terhadap aturan. Ini keputusan proses evaluasi yang sudah dikunci; nilainya tidak boleh dipilih setelah melihat test.

Target OCR awal: CER≤15% pada gambar jelas, URL extraction recall≥90%, ditambah laporan kelompok sulit dan failure rate. Target latensi lokal awal mengikuti konsep: p95 teks≤2 detik, URL≤3 detik, OCR mesin≤10 detik. Catat perangkat/beban dan pisahkan waktu review manusia. Target ini rencana evaluasi, bukan capaian atau kewajiban standar eksternal.

Farand memimpin audit dataset dan validasi label, Nabila/Galang membantu anotasi independen serta adjudikasi sebagian data. Galang menyetujui perubahan kontrak dan dampak UI bersama Nabila. Perubahan target harus memiliki versi dan alasan sebelum evaluasi pada test; hasil test tidak digunakan untuk tuning.

## Artefak dan manifest

Farand menyerahkan pipeline preprocessing+model yang bisa dimuat lokal, checksum SHA-256, skrip reproduksi, model card dan manifest. Jangan menyerahkan notebook tanpa pipeline inferensi yang bisa diuji. Artefak sensitif/berukuran besar tidak dimasukkan ke repo; dokumentasikan cara memperoleh file dan checksum tanpa menyertakan rahasia.

Manifest target minimal, menggunakan nilai aktual saat model tersedia:

```json
{
  "schema_version": 1,
  "model_name": "cerno-text-risk",
  "model_version": "VERSION",
  "task": "text_risk",
  "labels": ["non_risky", "risky"],
  "positive_label": "risky",
  "dataset_version": "VERSION",
  "split_version": "VERSION",
  "preprocessing_version": "VERSION",
  "trained_at": "UTC_TIMESTAMP",
  "artifact": {"file": "PIPELINE_FILE", "sha256": "SHA256"},
  "runtime": {"python": "VERSION", "libraries": {}},
  "evaluation": {"split": "test", "sample_count": 0, "metrics": {}},
  "threshold": 0.5
}
```

Nilai di atas placeholder kontrak, bukan manifest model yang telah dilatih. Model URL memakai task url_risk, label benign/phishing serta feature_extractor_version dan daftar/urutan fitur. Ambang 0,5 pada contoh wajib diganti jika validasi memilih ambang lain. Catat lisensi dan provenance dataset di model card/manifest terkait.

## Batas adapter inferensi yang akan diimplementasikan

- Teks masuk berupa teks final yang disetujui pengguna; preprocessing training dan runtime harus identik, mempertahankan makna indikator sambil menangani data sensitif sesuai arsitektur.
- URL masuk melalui normalisasi dan feature extractor versi yang sama dengan training. Domain/template terkait tidak tersebar ke test dari train.
- Adapter memberi label, sinyal model (probability_risky/probability_phishing hanya jika benar-benar probability), status, versi model/dataset/preprocessing dan durasi. Ia tidak menetapkan skor produk langsung.
- Risk engine menggabungkan sinyal yang tersedia, aturan, reputasi dan komunitas. Bobot serta threshold produk ditetapkan berdasarkan validation set, memiliki risk_policy_version, dan diuji terhadap false positive/negative.
- Hasil/snapshot mendatang menambahkan daftar versi model dan risk_policy_version; field version lama bisa dipertahankan sebagai versi kebijakan. Ini perubahan API aditif pada tahap 6, bukan field yang sudah dikeluarkan baseline sekarang.
- Model wajib gagal menghasilkan kegagalan yang jelas; mode rules development harus dinyatakan. Tidak mengarang sinyal/model metrics atau mengklaim inferensi berhasil.
- Evidence aturan menjelaskan kecocokan aturan. Jangan menganggapnya atribusi internal model. Hasil menyertakan keterbatasan, status tiap pemeriksaan, rekomendasi dan sumber bukti.

Training memakai train/validation/test berbasis kelompok template/domain; rasio 70/15/15 adalah rancangan awal, disesuaikan sebelum test bila jumlah kelompok/kelas tidak memungkinkan. Fit vocabulary/scaler hanya pada train. Laporan komunitas dan feedback tidak otomatis menjadi ground truth. Dataset spam/promosi harus ditinjau ulang terhadap label risiko.

## Adapter kandidat development (2 Desember 2026)

Adapter tambahan sudah tersedia; lihat [panduan adapter](ai/ADAPTER.md). Mode disabled tetap default. Candidate menjalankan inferensi tetapi tidak menentukan risk_score. Respons menambah ai_signals/models/risk_policy_version secara kompatibel dan snapshot menyimpannya. Kegagalan kandidat opsional dilaporkan eksplisit tanpa menggagalkan skor aturan, sesuai keputusan integrasi development. Ketentuan model wajib gagal tetap berlaku untuk tahap model final/wajib mendatang. Kandidat URL sementara unavailable sampai snapshot PSL yang cocok tersedia; runtime ready bukan persetujuan gate test.

## Integrasi model final sebagai sinyal tambahan

Pembaruan 2 Desember 2026 (`final-ai-integration`): mode final memuat model rilis beku yang gate test-nya lulus, threshold teks 0.575 dan URL 0.675. Sinyal tetap terpisah dari skor aturan dan belum terkalibrasi. Saat mode final aktif, kegagalan AI yang relevan menghasilkan 503 tanpa hasil parsial; disabled/candidate tetap mode eksplisit dengan perilaku masing-masing. Riwayat lama tidak dihitung ulang. Metadata Admin memakai split test dan runtime status sebenarnya. Identitas/checksum rilis disanitasi masuk repo; data, approval lengkap, snapshot PSL dan binary tetap lokal. Pengujian integrasi memakai input sintetis dan satu smoke API, tidak mengulang test dataset. Lihat docs/ai/ADAPTER.md.

## Kebijakan skor hybrid-risk-v1

Keputusan pengguna 2 Desember 2026: 80% indeks sinyal AI terkuat + 20% maksimum aturan ternormalisasi; komunitas maksimum 15 poin global dan tidak menciptakan high. Bobot ditetapkan sebelum satu evaluasi validation, tanpa training/threshold tuning atau membuka ulang test dataset. Hasil memenuhi syarat non-regresi yang disepakati, bukan kelulusan test kebijakan independen. Skor tetap indeks produk, belum terkalibrasi. Lihat [rumus, batas dan hasil](ai/HYBRID_POLICY.md); mode rules-v1 menjadi rollback eksplisit. Final/candidate classifier lama tetap memiliki versi/evaluasi masing-masing.
