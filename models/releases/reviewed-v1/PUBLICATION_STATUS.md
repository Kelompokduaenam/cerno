# Status publikasi model final CERNO

**Status: HOLD**

Audit 3 Desember 2026. Model final aktif tetap identik. Lolos evaluasi classifier dan berhasil digunakan di Azure tidak otomatis berarti artefaknya sudah disetujui untuk distribusi publik.

| Komponen | Temuan | Status |
| --- | --- | --- |
| Identitas tujuh artefak | Seluruh checksum cocok dengan katalog final-review-v1 | Cocok |
| Model teks | Vocabulary word 3270 dan character 25944 entri. Pemindai menemukan 2 kecocokan angka panjang dalam string objek model | Dua kandidat dinyatakan aman berdasarkan konfirmasi tim, review privasi menyeluruh tetap pending |
| Model URL | Tidak ada kecocokan pola pemindai, tidak ada vocabulary teks yang ditemukan pada objek model | Pemeriksaan otomatis awal selesai, review manual tetap pending |
| Sumber dataset teks | Manifest menyebut CC BY-SA 4.0 berdasar arsip asli. Halaman Kaggle tidak memberikan konten terbaca pada pemeriksaan ini | Bukti primer dan atribusi lengkap perlu dilengkapi |
| Sumber URL | Metadata URL-Phish V2 menampilkan CC BY 4.0 dan sumber ROR/PhishTank | Basis distribusi model dan atribusi sumber penyusun perlu dicatat, bukan mengasumsikan seluruh hak selesai |
| PSL | Snapshot asli memiliki header MPL 2.0, teks lisensi Mozilla disiapkan | Notice tersedia, snapshot tidak diubah |
| Manifest/freeze/preprocessing | Ada referensi persetujuan internal dan path library Windows. Hit regex numerik pada metadata juga dapat berasal dari hash atau angka metrik | Review publikasi metadata dan portabilitas pending |
| Kepemilikan kode/model | Belum ada penetapan lisensi rilis model oleh pemilik yang tercatat | Pending |
| Publikasi | Persetujuan terdahulu untuk penggunaan internal tidak otomatis menjadi persetujuan publikasi | Pending keputusan terpisah setelah review |

## Tindak lanjut yang konkret

1. Konfirmasi tim atas dua kandidat angka panjang sudah dicatat secara privat. Lanjutkan review vocabulary untuk nama/potongan pesan yang tidak dicakup regex. Dokumentasikan batas review, jangan menuliskan tokennya dalam laporan publik. Konfirmasi tim tidak menggantikan bukti lisensi sumber.
2. Lengkapi bukti lisensi/provenance SMS dari arsip sumber asli dan sumber penerbit. Catat penilaian atribusi serta dasar distribusi artefak model URL. Lisensi dataset tidak otomatis ditetapkan sebagai lisensi model.
3. Pemilik kode/model menyepakati hak distribusi dan lisensi yang memang dapat diberikan. Tidak menetapkan lisensi atas karya pihak lain secara sepihak.
4. Putuskan apakah manifest/freeze asli layak disertakan tanpa perubahan, termasuk referensi chat internal. Hash persetujuan tidak mengungkap isi dokumennya, tetapi tetap perlu keputusan publikasi. Header/path library pada preprocessing perlu dijelaskan, file tersebut tidak dieksekusi loader CERNO.
5. Simpan review bertanda reviewer/evidence secara privat dengan hash tepat dari template. Jika semuanya disetujui, perbarui status publik dan lisensi, lalu bangun calon ZIP untuk ditinjau sebelum upload.

Tidak ada binary yang telah dipublikasikan oleh pekerjaan ini. Jika perbaikan membutuhkan perubahan model atau metadata beku, hentikan publikasi versi ini dan rencanakan release turunan. Jangan menghapus vocabulary, mengubah threshold, menulis ulang manifest, atau memperbarui checksum release aktif diam-diam.

## Bukti dan batas audit

Rincian ada dalam AUDIT_SUMMARY.json. Nilai token/vocabulary dan kecocokan metadata disimpan hanya pada laporan lokal yang diabaikan Git. Pemindai tidak mendeteksi semua nama orang, fragmen character n-gram, data yang di-encode, atau risiko rekonstruksi. Tidak ada pembacaan CSV, fit, predict, training, tuning atau evaluasi dataset dalam audit ini. Tidak adanya hit tidak membuktikan tidak ada informasi sensitif.
