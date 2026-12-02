# Hybrid risk policy v1

Implemented 2 Desember 2026. Branch hybrid-risk-score. Kebijakan ini adalah indeks produk, bukan probabilitas penipuan. Model dan threshold classifier tidak diubah; tidak mengevaluasi ulang test dataset.

## Rumus yang dikunci sebelum evaluasi

Threshold model teks t=0.575 dan URL t=0.675. Untuk model_score p, indeks A=50*p/t bila p<t, selain itu A=50+50*(p-t)/(1-t). Pilih maksimum A dari sinyal yang relevan; tie mempertahankan urutan teks, lalu URL. Model positif pada threshold berarti indeks A=50, bukan otomatis risiko high.

R_text=min(jumlah bobot aturan teks/90,1), R_url=min(bobot leksikal URL/20,1), R=max(R_text, maksimum R_url). Skor dasar B=round_half_up(0.8*A+20*R). Kontribusi komunitas C adalah maksimum kontribusi host unik, masing-masing min(15,3*laporan diterima dan belum kedaluwarsa). Tidak dijumlahkan antarhost. Jika B<70, skor akhir min(B+C,69); jika B>=70, min(B+C,100). Komunitas tidak dapat menciptakan high. Level low<30, medium 30–69, high>=70.

URL eksplisit hanya memakai URL. Teks/OCR memakai teks dan maksimal lima URL kanonis unik (normalisasi skema/host/IDN/default port, fragmen dihapus, path/query dipertahankan). Host yang sama memakai snapshot komunitas yang sama dalam satu request. URL duplikat dan banyak host tidak menggandakan komponen. Ada limitations/check incomplete bila URL unik tambahan tidak diperiksa.

## API dan snapshot

Mode final + RISK_POLICY=hybrid-v1 memakai version/risk_policy_version=hybrid-risk-v1 dan menyimpan score_breakdown:

- ai_index, selected_signal (task/url_index), ai_points, ai_weight.
- rules_normalized, rules_points, rules_weight.
- base_score, community_requested, community_applied, community_limited, final_score.
- calibrated=false, evidence_weights_additive=false dan policy_version.

Sinyal pemenang memiliki used_for_score=true; sinyal lain false. Metadata models pada hasil menunjukkan model yang dipakai skor request tersebut; metadata Admin menunjukkan eligibility model pada kebijakan aktif. Evidence.weight lama tetap bobot kecocokan aturan, bukan poin yang dijumlahkan ke skor baru atau atribusi internal model. Gunakan breakdown untuk menjelaskan kontribusi. Skor/label classifier berbeda dari tingkat risiko produk.

GET hasil/riwayat tidak menghitung ulang skor. Feedback mencatat versi policy saat hasil dibuat. Snapshot lama dan baseline tetap dapat dibuka, dengan breakdown opsional/null pada GET analisis. Tidak ada migrasi tabel. AI relevan gagal pada mode final tetap 503 tanpa analisis parsial/konsumsi job OCR. Reputasi eksternal tidak diperiksa tidak memberi poin.

/admin/models mempertahankan items model beserta metrik classifier test, dan menambah risk_policy berisi konfigurasi serta evaluasi **validation** kebijakan. Jangan menyebut metrik classifier test sebagai hasil test hybrid. Frontend diurus terpisah; Farand perlu membaca breakdown dan memperbarui kalimat baseline pada detail hasil, serta menampilkan skor sebagai indeks kebijakan dengan keterbatasan.

## Aktivasi dan rollback

Siapkan/aktifkan model final sesuai ADAPTER.md, lalu set RISK_POLICY=hybrid-v1 pada apps/api/.env lokal dan restart API. Mode final harus ready. Default config/contoh tetap rules-v1. Rollback ke RISK_POLICY=rules-v1 mempertahankan AI final sebagai sinyal tambahan dengan skor aturan; AI_MODE=disabled adalah mode aturan tanpa inferensi, dan candidate tetap development dengan aturan/fallback lama. Tidak ada fallback otomatis saat model final gagal. Setup environment yang membuat ulang .env dapat menghapus pengaturan; aktifkan ulang setelah setup.

Hybrid diaktifkan pada konfigurasi lokal setelah syarat validation non-regresi terpenuhi. Tidak menyimpulkan kesiapan deployment/public launch dari hasil ini.

## Satu evaluasi validation (tetap, tanpa pencarian bobot)

Komunitas diset nol, hanya validation difilter sebelum inferensi, dengan model/threshold beku. Evaluasi triage menganggap skor>=30 sebagai perlu ditinjau terhadap label positif biner.

| Validation | Sampel | Hybrid macro-F1 | Hybrid recall | Hybrid precision | Baseline macro-F1 | Baseline recall |
|---|---:|---:|---:|---:|---:|---:|
| Teks | 152 | 97.75% | 96.30% | 96.30% | 80.66% | 51.85% |
| URL | 17371 | 80.20% | 93.47% | 53.63% | 46.16% | 0% |

Kedua syarat non-regresi (macro-F1 dan recall tidak lebih rendah dari aturan) terpenuhi. Baseline URL aturan tanpa komunitas tidak mencapai skor 30 (maksimum leksikal 20), sehingga pembanding ini lemah dan tidak membuktikan kebijakan hybrid unggul pada seluruh metrik/produk. Hybrid URL menghasilkan 2003 FP/162 FN triage; 281 sampel negatif mendapat high. Teks 1 FP/1 FN triage dan 0 sampel negatif high. Tidak mengubah bobot/threshold untuk memperbaiki angka tersebut.

Validation sudah dipakai memilih classifier, sehingga hasil bukan evaluasi independen. Dataset memiliki label biner, bukan ground truth low/medium/high; tidak ada dataset gabungan pesan+URL+komunitas yang dianotasi. Kedua classifier lulus test secara terpisah, tetapi kebijakan hybrid belum dievaluasi pada holdout independen. Evaluasi penerimaan produk mendatang perlu data independen, tidak memakai ulang test yang sudah dibuka untuk tuning.

Metadata/agregat aman berada di policy_validation.json; laporan lengkap, marker satu eksekusi dan skrip evaluasi tetap di .local/hybrid-risk-v1-validation dan .local/evaluate_hybrid_validation.py. Tidak membawa data/raw URL atau binary ke repo.

## Verifikasi integrasi yang dilakukan

Empat tes fungsi kebijakan lulus (pemetaan/batas/pembulatan, sinyal terkuat/max aturan, cap komunitas, input sinyal gagal). Satu smoke PostgreSQL/API lulus untuk teks/URL/review OCR fixture, canonical dedup, cap komunitas dengan laporan accepted sintetis, snapshot lama/baru, versi feedback/Admin, dan kegagalan 503 tanpa hasil parsial/konsumsi job. Skrip smoke lokal .local/hybrid-ai-smoke.py. Tidak menjalankan suite backend penuh, OCR mesin, frontend, training atau evaluasi test dataset ulang.
