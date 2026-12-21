---
name: seo
description: "Menulis artikel SEO berbahasa Indonesia untuk pembaca manusia, bukan untuk mesin: riset kata kunci, search intent, title tag, meta description, struktur heading, snippet, dan pembaruan konten lama. Dipakai saat pengguna meminta artikel SEO, konten blog, riset keyword, meta description, optimasi artikel, atau rencana konten organik berbahasa Indonesia."
---

# SEO

Berkas ini berada di atas `core-rules`; semua larangan dan pemeriksaannya tetap berlaku, termasuk `../scripts/check.py`. Artikel SEO adalah tempat slop AI paling sering muncul, jadi aturannya di sini paling ketat. Sebelum menulis artikel penuh, baca [banned-phrases.md](banned-phrases.md); untuk judul, meta, atau satu paragraf, L1–L10 plus `check.py --seo` sudah memadai.

Pegangan yang menggantikan semua trik: **tulis untuk manusia lebih dulu; Google menghukum konten yang dibuat untuk mesin.** Dokumen resmi Google tentang helpful content menyebut tanda-tanda konten bermasalah: merangkum tulisan orang lain tanpa nilai tambah, produksi massal, dan **menulis demi mencapai jumlah kata tertentu**. Karena itu:

- **Tidak ada target jumlah kata.** Panjang mengikuti isi. Artikel 600 kata yang menjawab tuntas mengalahkan 2.000 kata yang berputar.
- **Jangan menulis artikel yang tidak menambah apa-apa.** Sebelum mulai, jawab: apa yang dimiliki artikel ini dan tidak dimiliki sepuluh hasil teratas (data sendiri, pengalaman nyata, contoh lokal, angka terbaru)? Kalau tidak ada jawabannya, jangan langsung menulis; usulkan sudut baru. Tanpa akses ke hasil pencarian, ambil sudut dari materi pengguna, catat sebagai asumsi, dan jangan mengaku sudah membandingkan pesaing.

## Empat keputusan sebelum menulis

1. **Kata kunci utama dan variannya.** Dari pengguna, atau usulkan sambil menyebut asumsinya; tanpa akses data volume, sebut bahwa angkanya perlu diverifikasi di tool.
2. **Search intent.** Tentukan dari bentuk kuerinya; intent menentukan format halaman:

| Intent | Penanda kueri Indonesia | Format yang menang |
|---|---|---|
| Informasional | cara, apa itu, kenapa, contoh, panduan | Artikel atau panduan |
| Komersial | terbaik, review, vs, rekomendasi, kelebihan kekurangan | Daftar perbandingan, ulasan |
| Transaksional | harga, beli, promo, murah, terdekat, jasa, paket | Halaman produk/layanan, **bukan artikel blog** |
| Navigasional | nama merek | Halaman resmi merek |

Menulis artikel blog untuk kueri transaksional adalah salah format; usulkan halaman layanan.

3. **Ragam kata kunci: ikuti cara orang mencari.** Orang Indonesia mengetik "hp", bukan "ponsel"; "cara bikin" dan "cara membuat" dua-duanya hidup. Kata kunci mengikuti ketikan pengguna (verifikasi lewat Google Autocomplete dan People Also Ask); **prosa di sekitarnya tetap rapi dan baku**. Bentuk nonbaku boleh tampil apa adanya di judul atau heading bila memang dominan ("HP 2 jutaan terbaik"); jangan dipaksa jadi kaku ("telepon seluler dua jutaan").
4. **Pembaca dan pengetahuannya.** Artikel "apa itu SEO" dan "audit teknikal" berbeda kedalaman; jangan menjelaskan hal dasar di artikel lanjutan. Blog bersapaan *kamu* memakai ragam santai yang rapi: kata baku, kalimat luwes, tanpa partikel percakapan (*sih, dong, banget*) kecuali merek memang begitu.

## Struktur artikel

- **Pembuka adalah jawaban, bukan janji.** Kalimat pertama langsung merangkum inti (kalimat ini juga yang dikutip untuk featured snippet). Terlarang: "Dalam artikel ini kita akan membahas…", "Di era digital…". Untuk kueri "cara membuat website": "Membuat situs sendiri butuh tiga hal: domain, hosting, dan CMS. Total biaya mulai Rp300 ribuan per tahun."
- **Satu H1** untuk judul. **H2** untuk subtopik utama (minimal tiga, urutan logis mengikuti alur pengerjaan atau pemahaman, bukan acak). **H3** untuk rincian di dalam H2. Jangan lompat level.
- Judul dan subjudul memakai satu gaya kapital: ikuti gaya situs; tanpa informasi, pakai EYD V (kapital tiap kata kecuali kata tugas seperti *di, dan, untuk, dengan*). Subjudul informatif, boleh memuat varian kata kunci **bila wajar**. Heading yang semua dijejali kata kunci adalah keyword stuffing model baru.
- Tiap seksi H2 membawa informasi baru. Seksi yang hanya memparafrasakan seksi lain dihapus.
- **Penutup** berisi keputusan, langkah berikutnya, atau ringkasan keputusan. Bukan "Demikianlah…", bukan mengulang semua isi.
- **FAQ** hanya kalau ada pertanyaan nyata (dari People Also Ask atau keluhan pengguna) yang belum terjawab di badan artikel; jawabannya spesifik, bukan slot kata kunci.

## On-page

| Elemen | Aturan |
|---|---|
| Title tag | 50–60 karakter (permintaan "judul artikel" tanpa keterangan: satu judul ≤60 karakter yang bisa dipakai sebagai H1 sekaligus title tag); kata kunci di depan; menyebut nilai spesifik; tanpa clickbait. Contoh: "Harga Website Company Profile 2026 + Rincian Biayanya" |
| Meta description | 120–158 karakter (±120 aman di ponsel); aktif; kata kunci wajar; janji yang ditepati isi |
| URL/slug | pendek, berisi kata kunci, tanpa kata tugas: /harga-website-company-profile |
| 100 kata pertama | memuat kata kunci utama secara alami karena memang membahasnya, bukan disisipkan |
| Gambar | nama berkas dan alt deskriptif (alt menjelaskan gambar untuk yang tidak melihatnya, bukan slot kata kunci) |
| Tautan | internal ke artikel atau halaman terkait dengan anchor deskriptif; eksternal ke sumber data yang dikutip |
| Featured snippet | jawaban langsung ±50 kata di bawah heading berbentuk pertanyaan; langkah pakai daftar bernomor; perbandingan pakai tabel |

**Keyword stuffing dilarang dalam semua bentuknya**, termasuk bentuk baru: menumpuk varian di heading, alt text, anchor internal, dan blok FAQ. Ujinya: baca nyaring; kalimat yang disusun demi kata kunci selalu terdengar janggal.

## E-E-A-T dalam praktik

- Pengalaman nyata disebut eksplisit ("kami uji di 12 situs klien", "saat kami memigrasikan…"), dan hanya kalau benar; jangan mengarang pengalaman.
- Klaim berangka disertai sumber bernama dan tahun; "menurut penelitian" tanpa nama dilarang (aturan inti L8).
- Penulis dan kredensialnya jelas (byline); sarankan ini kalau situs pengguna belum punya.
- Data yang cepat basi diberi penanda waktu: "per Agustus 2026".

## Larangan khusus SEO

1. Padding: paragraf yang mengulang paragraf sebelumnya dengan kata lain demi jumlah kata.
2. Pembuka "Dalam artikel ini…", "Seperti yang kita ketahui…", dan semua L1 di inti.
3. Artikel daftar yang semua butirnya generik ("1. Buat konten berkualitas") tanpa cara, contoh, atau angka.
4. FAQ generik hasil templat ("Apakah X penting? Ya, X sangat penting karena…").
5. Kesimpulan yang mengulang seluruh isi ("Jadi, kita telah membahas…").
6. Menjanjikan jawaban yang tidak dimiliki ("Berapa gaji X?" lalu angka tidak pernah muncul).
7. Topik YMYL (kesehatan, finansial, hukum) tanpa sumber kompeten; sarankan peninjau ahli.
8. Mengganti tanggal tanpa pembaruan isi yang nyata.

## Contoh transformasi

> ❌ "Di zaman modern ini, website merupakan hal yang sangat penting bagi bisnis. Dalam artikel ini, kita akan membahas secara lengkap dan mendalam tentang cara membuat website. Tanpa berlama-lama lagi, yuk simak ulasannya!"

> ✅ "Membuat situs bisnis sendiri butuh tiga komponen: domain (±Rp150 ribu/tahun), hosting (mulai Rp25 ribu/bulan), dan CMS seperti WordPress (gratis). Tujuh langkah di bawah membawa situsmu sampai tayang, termasuk kesalahan yang paling sering membuat pemula bayar dobel."

> ❌ Meta: "Website adalah kumpulan halaman yang saling terhubung. Pelajari lebih lanjut tentang website di artikel ini yang membahas secara lengkap."
> ✅ Meta: "Rincian biaya bikin website 2026: domain, hosting, desain, plus 7 langkah agar situsmu tayang dalam seminggu tanpa jasa mahal."

## Pemeriksaan tambahan SEO

Setelah pemeriksaan `core-rules`:

1. Kalimat pertama menjawab kueri? (Uji: layakkah jadi featured snippet?)
2. Ada minimal satu hal yang tidak dimiliki artikel pesaing (data, contoh lokal, pengalaman, angka)?
3. Title 50–60 karakter, meta 120–158, kata kunci di depan title?
4. Heading berurut logis, tidak lompat level, tidak dijejali kata kunci, satu gaya kapital?
5. Tidak ada paragraf yang bisa dihapus tanpa kehilangan informasi?
6. Semua klaim berangka bersumber dan bertahun?
7. Kalau kuerinya transaksional: ini halaman layanan, bukan artikel?

## Referensi

| Berkas | Isi | Baca ketika |
|---|---|---|
| [keyword-research.md](keyword-research.md) | Perilaku pencarian Indonesia, sumber diksi audiens, long-tail, pemetaan intent ke format | Tahap riset dan perencanaan konten |
| [on-page.md](on-page.md) | Detail title, meta, heading, snippet, dan checklist helpful content Google | Tahap penulisan dan optimasi |
