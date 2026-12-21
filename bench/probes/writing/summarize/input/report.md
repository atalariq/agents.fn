# Laporan evaluasi cache billing

## Latar belakang
Layanan billing mengalami latency tinggi pada jam sibuk. Tim menguji perubahan cache_ttl untuk mengurangi beban database.

## Metode
Uji beban 2.000 permintaan per menit dijalankan selama 14 hari pada dua klaster. Pengukuran memakai latency p95 dan jumlah error 5xx.

## Hasil
Latency p95 turun dari 480 ms menjadi 210 ms. Biaya Redis naik 18%. Sebanyak 12 pengguna melihat data lama selama 40 menit pada hari pertama.

## Risiko
Data lama dapat muncul setelah cache_ttl diubah. Tim belum menyepakati prosedur rollback.

## Rekomendasi
Lanjutkan uji coba terbatas selama dua minggu sebelum rollout penuh.
