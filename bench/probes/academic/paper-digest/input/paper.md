# Efek caching lokal pada aplikasi kampus (naskah konstruksi)

P1: Studi ini menguji caching lokal di gateway kampus selama 8 minggu. Bebannya 1.200 permintaan per menit.

P2: Metode: dua kelompok pengguna, satu memakai cache lokal dan satu langsung ke server pusat. Latency p95 diukur tiap jam.

P3: Hasil: kelompok cache lokal punya latency p95 42 ms, kelompok pusat 180 ms. Tingkat error turun 18% pada kelompok cache lokal.

P4: Keterbatasan: hanya satu kampus, masa uji 8 minggu, dan tidak ada pengukuran biaya operasional.

P5: Inferensi penulis: cache lokal layak untuk beban di atas 1.000 permintaan per menit.

P6: Pertanyaan terbuka: bagaimana efeknya pada data nilai yang bersifat pribadi?
