S1: Laporan mitigasi 2026-11-04. Setelah cache_ttl dinaikkan dari 60 ke 300 detik, latency p95 layanan billing turun dari 480 ms menjadi 210 ms pada 3 November 2026.

S2: Catatan insiden 2026-11-05. Kenaikan cache_ttl sempat membuat 12 pengguna melihat data lama selama 40 menit. Rollback tidak dilakukan.

S3: Rencana kuartal 2026-12-01. Tim berencana menambah dua replika Redis pada Januari 2027.

S4: Blog vendor (tanpa tanggal). Klaim tanpa data bahwa Redis lebih cepat 10x dari PostgreSQL.
