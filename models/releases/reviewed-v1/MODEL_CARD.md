# CERNO reviewed-v1

Release classifier: final-review-v1. Identitas freeze dan ketujuh file ada pada checksums.sha256. Status distribusi: HOLD, lihat PUBLICATION_STATUS.md.

## Tujuan dan implementasi

Model teks membedakan non_risky/risky menggunakan FeatureUnion TF-IDF word dan character, lalu LogisticRegression. Model URL membedakan benign/phishing menggunakan 17 fitur leksikal/struktur yang dihitung CERNO dari URL, StandardScaler dan LogisticRegression. Ini bukan pemakaian langsung seluruh kolom fitur dataset penerbit. URL tujuan tidak di-fetch.

Threshold teks 0.575 dan URL 0.675. Parameter akhir: C=10, class_weight=balanced, max_iter=2000, random_state=42. Teks memakai word n-gram (1,1) dan char n-gram (3,4), sublinear_tf=True dan min_df=1.

## Evaluasi historis, tidak dijalankan ulang

| Model | Split | Jumlah sampel | Macro-F1 | Recall kelas positif | Precision kelas positif |
| --- | --- | ---: | ---: | ---: | ---: |
| Teks | Test | 152 | 97.75% | 96.30% | 96.30% |
| URL | Test | 17201 | 86.43% | 90.50% | 67.68% |

Angka bersumber dari manifest final, bukan evaluasi baru pada pekerjaan publikasi. Split, distribusi kelas dan metrik lengkap ada pada ringkasan manifest publik. Text test hanya memiliki 27 contoh positif sehingga ketidakpastian penting. Data SMS historis, bias sumber URL, ambiguitas label, false positive URL dan perubahan pola pesan membatasi generalisasi.

Sinyal classifier belum dikalibrasi sebagai probabilitas penipuan. Skor produk hybrid-risk-v1 juga merupakan indeks kebijakan, bukan persentase peluang. Bukti aturan bukan atribusi internal classifier. Artefak final tidak dilatih ulang atau disesuaikan berdasarkan hasil demo.

## Runtime dan reproduksi

Versi referensi model memakai Python 3.13.14, numpy 2.3.5, scikit-learn 1.8.0, joblib 1.5.3 dan pandas 2.2.3 pada proses training. Dependency inferensi ada di apps/api/requirements-ai.txt dan kebutuhan reproduksi di ml/requirements.txt. PSL/libpsl diperlukan untuk fitur URL. Gunakan implementasi runtime CERNO yang sudah ditinjau, bukan menjalankan preprocessing dari ZIP secara sembarang.

Kode reproduksi offline tersedia pada ml/. Input raw, adjudikasi dan split historis tetap diperoleh melalui jalur privat yang sesuai. Tanpa input privat tersebut reproduksi penuh belum tersedia bagi publik. Pipeline yang dirapikan belum dieksekusi, sehingga ekuivalensi numerik dan reproduksi byte-for-byte tidak diklaim.

## Bukti data dan eksperimen yang disanitasi

[Tabel tuning validation dan ringkasan anotasi/adjudikasi](evidence/README.md) tersedia sebagai hasil agregat untuk laporan. Penyiapan bukti tidak menjalankan ulang training atau evaluasi dataset. Status publikasi binary terpisah dan tetap mengikuti PUBLICATION_STATUS.md.
