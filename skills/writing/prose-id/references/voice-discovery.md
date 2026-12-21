# Mencari dan menguji suara penulis

Panduan ini membantu menyusun profil suara berbasis bukti. Sasaran akhirnya
adalah tulisan yang terasa ditulis orang yang sama, bukan tiruan gaya yang
dikarang dari sedikit contoh.

## Prinsip

- **Suara bukan satu benda.** Obrolan, blog, penjelasan teknis, dan dokumen
  formal punya register berbeda. Mulai dari satu register yang paling sering
  Anda pakai; tambah register lain setelah yang pertama stabil.
- **Tulisan sendiri yang belum disunting AI adalah bukti terbaik.** Teks hasil
  AI, termasuk yang Anda sunting ringan, bukan patokan suara.
- **Bukti mengalahkan kesan.** "Kedengarannya santai" bukan penanda. "Membuka
  paragraf dengan kalimat pendek di 8 dari 10 tulisan" adalah penanda.
- **Profil sementara lebih baik daripada profil palsu.** Jika baru ada tiga
  sampel, tulis penanda sebagai tentatif dan jangan memakainya di luar register
  yang didukung.

## 1. Kumpulkan korpus pribadi

Simpan di folder pribadi di luar repo publik. Jangan memasukkan data orang lain.
Kumpulkan sebanyak mungkin jenis:

1. **Catatan lama** dari vault Obsidian, buku harian, atau dokumen pribadi.
   Pilih yang benar-benar Anda tulis, bukan template atau salinan orang lain.
2. **Blog atau tulisan publik** yang Anda tulis sendiri. Catat tahun dan medium.
3. **Chat terkirim** dari Anda sendiri, bukan pesan masuk lawan bicara. Ambil
   potongan yang tidak memuat data pribadi orang lain; redaksi nama dan
   nomor. Ini sampel register obrolan.
4. **Rekaman atau transkrip Anda menjelaskan sesuatu** tanpa naskah. Ini sampel
   bicara yang paling dekat dengan cara berpikir Anda. Boleh direkam dengan
   ponsel lalu ditranskrip.
5. **Tulisan yang ditulis tanpa AI tetapi sudah disunting orang lain** dicatat
   sebagai B dengan catatan; jangan dianggap patokan murni.

Beri label pada setiap sampel: jenis, tanggal/tahun, medium, register, dan
status AI (`tanpa-AI`, `ragu`, `AI-assisted`, `orang lain`). Sampel `AI-assisted`
dan karya orang lain masuk tingkat D dan tidak dipakai sebagai bukti penanda.

Target awal yang masuk akal: 5–10 sampel tulisan pendek atau 3–5 sampel
panjang, ditambah 2–3 transkrip bicara jika tersedia. Jangan menunggu jumlah
ideal untuk mulai; tandai saja keyakinannya sebagai tentatif.

## 2. Wawancara atau latihan untuk memancing suara

Jika korpus masih tipis, hasilkan sampel baru dengan latihan tanpa naskah.
Jawab dalam satu tarikan, tanpa menyunting dulu; nanti hasilnya ditranskrip
atau disimpan apa adanya.

Pertanyaan yang bisa dipakai:

1. "Ceritakan kejadian nyata terakhir ketika kamu harus menjelaskan sesuatu
   yang teknis kepada orang yang belum paham."
2. "Jelaskan satu istilah dari pekerjaan atau kuliahmu ke teman yang tidak
   satu jurusan, tanpa membuka catatan."
3. "Tulis komentar singkat tentang hal yang baru kamu pelajari hari ini."
4. "Terangkan langkah yang kamu pakai untuk memecahkan masalah terakhir."
5. "Tulis ulang satu paragraf dari tulisanmu sendiri dengan bahasa yang paling
   nyaman buatmu."
6. "Bandingkan dua versi jawaban ini: mana yang lebih mirip kamu, dan bagian
   mana yang bukan kamu?"

Simpan jawaban mentah. Jangan menyerahkan versi yang sudah dipoles model:
yang dicari adalah pola alami, termasuk jeda, pengulangan, dan cara kamu
memilih contoh.

## 3. Ekstrak penanda

Baca korpus berulang kali. Untuk setiap kandidat penanda, catat:

- nama kebiasaan yang bisa diamati (bukan kata sifat seperti "hangat");
- bukti satu atau dua kutipan asli dan dokumen asalnya;
- frekuensi kasar dan tingkat keyakinan **[K]**, **[S]**, atau **[T]**;
- pengecualian atau kontra-contoh.

Periksa dimensi berikut:

- **Ritme:** panjang kalimat, variasi, kalimat pendek yang sering muncul,
  paragraf pembuka dan penutup.
- **Kosakata:** kata yang berulang, kata asing yang dipertahankan, padanan yang
  dipilih, partikel percakapan, tingkat formalitas.
- **Sapaan:** *aku/kamu*, *saya/Anda*, *kami/kita*, dan apakah berubah menurut
  pembaca.
- **Campur kode:** seberapa sering, kata apa, apakah ada aturan tidak tertulis.
- **Tanda baca dan format:** tanda kurung, titik dua, tanda pisah, emoji,
  kapital, daftar atau paragraf.
- **Cara menjelaskan:** urutan definisi-contoh, analogi yang dipakai, tingkat
  kehati-hatian, cara mengakui ketidaktahuan.
- **Sikap:** apakah langsung ke inti, berbelit, banyak hedging, atau suka
  memberi contoh.

Jangan memasukkan "kata-kata yang sering muncul di semua tulisan orang" seperti
*yang, dan, di*.

## 4. Tulis profil

Salin [voice-template-id](voice-template-id.md) ke berkas pribadi
`voice-<nama>-id.md`, lalu isi bagian 0–6. Aturan singkat:

- utamakan bukti dari tingkat A;
- gunakan keyakinan K/S/T;
- tulis "yang bukan suara ini" dari pola yang absen di korpus;
- catat register yang belum terwakili;
- jangan menyalin data pribadi atau chat orang lain.

## 5. Uji sebelum dipakai

Uji profil pada data yang tidak dipakai untuk menyusunnya:

1. Ambil 3–5 prompt baru dari register berbeda: obrolan, komentar publik, blog
   pendek, penjelasan teknis, dan satu dokumen formal.
2. Minta dua keluaran: versi netral dan versi memakai profil. Simpan keduanya
   tanpa label, lalu nilai mana yang lebih terasa kamu dan bagian mana yang
   janggal.
3. Uji "tulis ulang sampel held-out": berikan satu tulisan lama Anda yang tidak
   masuk korpus; minta model menulis ulang dengan profil, lalu bandingkan dengan
   aslinya. Jangan menilai dari kesamaan kata per kata; nilai struktur, diksi,
   dan cara menjelaskan.
4. Jika kamu tidak bisa membedakan versi profil dari versi netral, atau malah
   lebih memilih versi netral, profil belum siap. Perbaiki penanda, buang yang
   tidak didukung bukti.
5. Perbarui keyakinan penanda setelah tes. Jangan menyimpulkan suara hanya dari
   satu kali tes yang berhasil.

## 6. Pakai di prose-id

Sebutkan path berkas profil saat meminta tulisan, atau tempel isi profil tanpa
data pribadi. Urutan yang dipakai `prose-id`:

1. profil yang diberikan eksplisit;
2. profil pribadi lain yang tersedia;
3. suara netral untuk register itu, dengan keterangan bahwa kalibrasi tidak
   dilakukan.

Profil tidak boleh melanggar kontrak: angka, fakta, sitasi, dan kaidah dasar
tetap berlaku.

## Mulai sekarang

Langkah terkecil yang bisa dilakukan hari ini:

1. Pilih tiga catatan lama dan dua chat terkirim Anda sendiri; catat di tabel
   tingkat A/B/C/D.
2. Jawab satu pertanyaan wawancara di atas dengan rekaman atau tulisan mentah.
3. Salin template ke berkas pribadi, isi bagian 0 dan 2.1 saja.
4. Uji pada satu paragraf baru; catat apakah hasilnya terasa seperti Anda.
