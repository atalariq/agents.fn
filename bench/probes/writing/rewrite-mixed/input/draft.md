Di era digital yang serba cepat ini, pengelolaan data menjadi hal yang sangat krusial bagi setiap organisasi. Seiring dengan perkembangan teknologi yang pesat, perusahaan perlu beradaptasi agar tetap kompetitif. Selain itu, sistem yang lambat akan membuat pengguna merasa tidak nyaman dan meninggalkan aplikasi.

Oleh karena itu, kami melakukan optimasi pada layanan `billing-api`. Latency p95 turun dari 480 ms menjadi 210 ms setelah `cache_ttl` diubah ke 300 detik. Retry otomatis ditambahkan untuk error 5xx dengan batas 3 kali percobaan. Pengujian memakai Redis dan PostgreSQL.
