# Ringkasan anotasi, review label dan adjudikasi CERNO

Ringkasan agregat dari master review yang disetujui dan formulir finalisasi. Tidak memuat teks SMS, URL, sample ID, alasan per sampel, catatan pribadi atau token dari model. Penghitungan label bukan evaluasi classifier. Tidak ada dataset test yang diprediksi ulang.

## Cakupan dan penyelesaian review

| Tahap | Jumlah |
| --- | ---: |
| Baris dalam master review | 1143 |
| Label final terisi sebelum penggabungan adjudikasi | 993 |
| Subset yang dinilai dua anotator | 150 |
| Baris formulir adjudikasi yang diserahkan | 150 |
| Label final lengkap setelah penggabungan | 1143 |
| Label final belum terselesaikan | 0 |

Formulir adjudikasi memuat seluruh 150 baris subset berpasangan, bukan 150 perbedaan label. Di dalam subset tersebut terdapat 10 perbedaan dan 140 kesepakatan. Sisa 993 baris master telah memiliki label final sebelum formulir subset tersebut digabungkan.

## Label awal pada subset berpasangan

Anotator ditulis A dan B agar ringkasan berfokus pada hasil penilaian tanpa mengungkap identitas individual. Kontribusi Nabila pada pekerjaan data/model mengikuti pembagian kerja tim, sedangkan review melibatkan tim.

| Label | Anotator A | Anotator B |
| --- | ---: | ---: |
| non_risky | 100 | 100 |
| risky | 28 | 32 |
| exclude | 22 | 18 |

## Kesepakatan awal, sebelum adjudikasi

| Ukuran | Hasil |
| --- | ---: |
| Label sama | 140 dari 150 |
| Label berbeda | 10 dari 150 |
| Agreement | 93.33% |
| Cohen kappa | 0.8662 |

Agreement dan kappa berasal dari ringkasan yang sudah tersimpan. Kappa memakai tiga label nominal termasuk exclude dan dihitung sebelum keputusan final. Angka ini bukan akurasi model, bukan kesepakatan sesudah adjudikasi, dan tidak mewakili seluruh 1.143 baris.

## Hasil penyelesaian 10 perbedaan label

| Label final | Jumlah kasus |
| --- | ---: |
| non_risky | 1 |
| risky | 3 |
| exclude | 6 |

Keputusan akhir mengikuti label A pada 7 kasus dan B pada 3 kasus. Tidak ada label baru di luar kedua pilihan pada 10 kasus tersebut. Sebanyak 0 dari 140 kesepakatan awal berubah pada master final. Hasil ini ditelusuri ke formulir adjudikasi yang diterima dan master yang hash-nya sesuai freeze. Ringkasan tidak mengatribusikan seluruh adjudikasi ke satu orang.

## Distribusi master dan hasil kurasi

| Label | Master setelah review/adjudikasi | Data bersih setelah kurasi |
| --- | ---: | ---: |
| non_risky | 824 | 823 |
| risky | 194 | 192 |
| exclude | 125 | Tidak disertakan |

Dari 1.143 baris master, 125 dikeluarkan pada tahap kurasi awal sehingga tersisa 1018. Sebanyak 3 duplikat dihapus berikutnya dan 0 baris konflik dikeluarkan pada tahap deduplikasi. Jumlah akhir data bersih adalah 1015. Angka master dan data bersih berbeda tahap, sehingga tidak boleh dipertukarkan.

## Kontribusi dan batas publikasi

Nabila berkontribusi pada persiapan data, anotasi/review, training, tuning dan handover model. Formulir berasal dari proses review tim, sedangkan penggabungan, pemeriksaan dan finalisasi melibatkan Galang serta tim. Ringkasan ini mendukung bukti pekerjaan AI tanpa menyatakan semua anotasi atau adjudikasi dilakukan satu anggota saja.

Hanya jumlah label dan hasil agregat yang dibagikan. Formulir lengkap, alasan keputusan, contoh pesan, raw dataset, split dan binary model tetap lokal. Publikasi ringkasan ini tidak mengubah status kelayakan publikasi binary model.
