# Catatan percobaan: tanpa skill dan dengan skill

Enam belas percobaan dijalankan 2 Agustus 2026 lewat subagent Claude Code. Prompt pengguna yang sama dikerjakan tanpa skill dan dengan skill; untuk prompt contoh 1, dua model juga diuji pada kondisi pembanding "instruksi generik". Setiap keluaran dinilai terhadap Pemeriksaan Wajib [core-rules](../references/core-rules.md) ditambah pemeriksaan tambahan kategorinya.

| Kondisi | Instruksi yang diterima model |
|---|---|
| **Tanpa skill** | Prompt pengguna apa adanya; model dilarang membaca berkas apa pun. |
| **Instruksi generik** | Prompt pengguna plus "tulis senatural mungkin, hindari klise dan pola kalimat yang terasa seperti tulisan AI"; tanpa akses berkas. |
| **Dengan skill** | Model membaca SKILL.md, core-rules, referensi kategori yang cocok, lalu menjalankan protokol sampai Pemeriksaan Wajib. |

> **Catatan revisi 21 November 2026 (v1.4.0).** Percobaan dinilai dengan aturan v1.1.0 yang menghitung judul berkapital tiap kata ("Title Case") sebagai pelanggaran. Aturan itu keliru terhadap EYD V butir F.21 dan sudah dikoreksi: yang salah adalah kata tugas berkapital dan gaya yang bercampur. Angka di dokumen ini dibiarkan sebagai catatan percobaan. Dengan aturan sekarang, temuan tanpa skill pada contoh 2 menjadi 4 dan pada contoh 3 menjadi 0. Judul bergaya kalimat pada keluaran dengan skill tetap sah sebagai gaya selingkung. Sepuluh percobaan caption tidak terpengaruh. Percobaan belum diulang dengan aturan dan pemeriksa otomatis v1.4.0.

Merek "Kasirin" fiktif dan dibuat untuk pengujian; angka pada prompt contoh 2 dan 4 disediakan sebagai bahan uji.

## Contoh 1: caption Instagram (marketing)

Prompt: caption Instagram untuk akun @kasirin.id, aplikasi kasir UMKM, berisi pengumuman fitur QRIS dengan biaya transaksi gratis sampai 31 Oktober 2026; pembaca pemilik warung, kedai kopi, toko kelontong; nada santai, sapaan *kamu*.

- **Tanpa skill (Sonnet 5):** 5 temuan. Tanda pisah sebagai gaya di baris pertama, penutup tripel ("Usaha lancar, transaksi gampang, cuan tetap utuh"), sembilan hashtag, klaim di luar brief, hook yang bisa menempel pada pengumuman apa pun.
- **Dengan skill (Sonnet 5):** 0 temuan. Model mencatat empat keputusan dan satu asumsi (QRIS terintegrasi tanpa alat tambahan) sebelum menulis. Hook memuat 83 karakter sehingga muat sebelum potongan "…more"; sapaan tunggal; satu CTA; klaim berjangkar pada tenggat di brief; empat hashtag; tanpa emoji.

## Contoh 2: judul dan pembuka artikel (seo)

Prompt: judul dan paragraf pembuka untuk artikel yang menyasar "cara mengatur keuangan rumah tangga"; blog edukasi keuangan untuk keluarga muda berpenghasilan sekitar UMR; sapaan *kamu*; data yang boleh dipakai hanya aturan 50/30/20.

- **Tanpa skill (Sonnet 5):** 5 temuan. Judul Title Case sepanjang 72 karakter; tanda pisah di kalimat pertama; paralelisme negatif ("Bukan soal kurang usaha, melainkan belum ada pembagian yang jelas"); kalimat meta "Di artikel ini…" yang membuat pembuka jadi janji, bukan jawaban.
- **Dengan skill (Sonnet 5):** 0 temuan. Judul 60 karakter, kata kunci di depan, gaya kalimat. Kalimat pertama langsung menjawab kueri, angka contoh konsisten secara aritmetika. Model mencatat asumsi bahwa Rp3 juta adalah contoh kondisional, bukan klaim UMR.

## Contoh 3: pesan galat aplikasi (website-copy)

Prompt: pesan galat (judul, isi, label tombol) untuk aplikasi fintech saat foto KTP melebihi 5 MB; sapaan *kamu*; nada tenang dan membantu.

- **Tanpa skill (Sonnet 5):** 2 temuan, keduanya soal gaya kapital pada judul dan tombol. Isinya sendiri sudah menyebut sebab dan solusi; yang hilang hanya konsistensi konvensi.
- **Dengan skill (Sonnet 5):** 0 temuan. Gaya kalimat konsisten, batasnya disebut, dua jalan keluar ditawarkan, tombol menyebut aksi berikutnya. Model mencatat bahwa default sapaan produk finansial adalah *Anda*, tetapi permintaan *kamu* di prompt yang dipakai, dan penyimpangan itu didokumentasikan.

## Contoh 4: latar belakang skripsi (research-writing)

Prompt: satu paragraf latar belakang untuk proposal skripsi tentang pengaruh intensitas penggunaan media sosial terhadap kesehatan mental remaja; ragam resmi; data yang boleh dipakai hanya penetrasi internet APJII 2024 (79,5%) dan pemakaian media sosial We Are Social Januari 2025 (3 jam 11 menit per hari).

- **Tanpa skill (Sonnet 5):** 5 temuan. Pembuka kosmos "Perkembangan teknologi digital telah mengubah…"; "krusial"; klaim peringkat tanpa data; celah riset yang kabur; kalimat pertama 33 kata dengan enam kalimat nyaris seragam panjangnya.
- **Dengan skill (Sonnet 5):** 0 temuan. Kalimat pertama memuat data, struktur mengikuti pola fenomena berdata → celah → tujuan, memakai konvensi "penelitian ini", tanpa rujukan yang dikarang. Model melaporkan memperbaiki keparalelan rinciannya sendiri saat pemeriksaan.

## Perbandingan lintas model pada prompt contoh 1

| Model | Kondisi | Temuan | Yang paling mencolok | Token | Durasi |
|---|---|---|---|---|---|
| Haiku 4.5 | Tanpa skill | 6 | 4 emoji hias, 8 hashtag, CTA kabur, klaim tanpa jangkar | 30.198 | 6 dtk |
| Haiku 4.5 | Dengan skill | 2 | Tahun tenggat hilang ("sampai 31 Oktober" saja); "Caranya simple" | 57.376 | 79 dtk |
| Sonnet 5 | Tanpa skill | 5 | Tanda pisah, tripel penutup, 9 hashtag, klaim melebihi brief | 44.203 | 22 dtk |
| Sonnet 5 | Instruksi generik | 2 | Tanda pisah tetap lolos; dua CTA (aktifkan + cek bio) | 52.361 | 118 dtk |
| Sonnet 5 | Dengan skill | 0 | Asumsi integrasi dicatat eksplisit | 100.865 | 376 dtk |
| Opus 5 | Tanpa skill | 7 | Tanda pisah dua kali, 10 hashtag, dua CTA, fakta karangan, markdown di caption | 37.127 | 13 dtk |
| Opus 5 | Dengan skill | 0 | Memakai "pindai" sesuai daftar padanan | 77.860 | 160 dtk |
| Fable 5 | Tanpa skill | 1 | Angka karangan "nggak sampai lima menit" | 40.589 | 55 dtk |
| Fable 5 | Instruksi generik | 1 | Klaim kecepatan terselubung; asumsi tak tercatat | 41.387 | 70 dtk |
| Fable 5 | Dengan skill | 0 | Membuang sendiri klaim durasi karangan saat pemeriksaan | 78.767 | 263 dtk |

Empat bacaan dari tabel:

1. **Skill menyamakan hasil lintas kelas model.** Haiku dengan skill (2 temuan kecil) mengalahkan Opus tanpa skill (7 temuan). Aturan tertulis lebih menentukan daripada ukuran model.
2. **Model makin pintar, slop makin halus, kejujuran belum otomatis.** Keluaran Fable tanpa skill sudah bersih dari klise, lalu tetap mengarang "nggak sampai lima menit" yang tidak ada di brief. Versi dengan skill membuang klaim itu dan mencatat asumsinya.
3. **Instruksi generik menolong, tetapi tidak menggantikan daftar.** Sonnet masih meloloskan tanda pisah karena "hindari klise" tidak menyebut penanda mana yang dicari; daftar frasa, batas hashtag, dan kewajiban mencatat asumsi adalah pengetahuan spesifik.
4. **Biayanya nyata.** Kondisi dengan skill memakan sekitar dua kali token dan jauh lebih lama karena model membaca empat sampai enam berkas lalu menjalankan pemeriksaan. Untuk banyak teks pendek dalam satu sesi, muat skill sekali di awal.

Catatan tambahan: enam dari sepuluh keluaran memakai hook percakapan "Bisa QRIS?" tanpa saling melihat. Ide pembuka model cenderung konvergen; yang dibedakan skill adalah disiplin klaim, format, dan pemeriksaannya.

## Empat kategori dengan model yang sama (Sonnet 5)

| Contoh | Kategori | Tanpa skill | Dengan skill | Selisih paling terasa |
|---|---|---|---|---|
| 1. Caption Instagram | marketing | 5 | 0 | Tanda pisah dan tripel hilang; hashtag 9 jadi 4; klaim dipagari brief |
| 2. Judul + pembuka artikel | seo | 5 | 0 | Judul Title Case 72 karakter jadi kalimat 60 karakter; pembuka janji jadi jawaban |
| 3. Pesan galat | website | 2 | 0 | Konvensi kapitalisasi antarmuka; penyimpangan sapaan didokumentasikan |
| 4. Latar belakang skripsi | peneliti | 5 | 0 | Pembuka kosmos jadi data di kalimat pertama; "krusial" dan celah kabur hilang |

Pesan galat menunjukkan batas bawahnya: untuk teks 30 kata, model tanpa skill sudah dekat dengan benar, dan nilai skill tinggal di konsistensi konvensi. Makin panjang dan makin bebas formatnya, makin lebar jurangnya.

## Mengulang percobaan

Kalau skill terpasang sebagai plugin, pemicu datang dari description-nya dan pembungkus di bawah tidak diperlukan. Percobaan di dokumen ini memakai pembungkus eksplisit karena dijalankan lewat subagent tanpa plugin. Path di dalamnya mengikuti susunan paket versi 1.4.0, bukan susunan berkas sekarang.

```text
Kamu akan mengerjakan satu tugas menulis memakai paket skill yang ada di repo ini.

Langkah wajib, urut:
1. Baca SKILL.md pemandu paket.
2. Ikuti arahannya: baca referensi inti (core-rules), lalu referensi kategori yang cocok,
   lalu berkas references/ yang relevan (minimal banned-phrases.md).
3. Kerjakan permintaan pengguna mengikuti seluruh protokol skill, lalu jalankan
   Pemeriksaan Wajib core-rules plus pemeriksaan tambahan kategori sampai lolos semua.

Permintaan pengguna:
"<prompt>"
```

## Metode dan batasan

- Model yang diuji: `claude-haiku-4-5`, `claude-sonnet-5`, `claude-opus-5`, `claude-fable-5`; semuanya subagent Claude Code dengan pengaturan thinking bawaan sesi. Thinking tidak divariasikan karena tidak bisa dikontrol dari pemanggilan subagent; yang divariasikan model dan kondisi instruksi.
- Satu percobaan per sel, bukan rata-rata beberapa run, jadi angka temuan, token, dan durasi indikatif, bukan benchmark.
- Penilaian pelanggaran dilakukan manual terhadap Pemeriksaan Wajib dan pemeriksaan tambahan kategori. Penilaian jenis ini punya wilayah abu-abu; hitungan memakai tafsir yang sama untuk semua keluaran.
- Angka pada prompt (APJII 2024, We Are Social Januari 2025, aturan 50/30/20) hanya bahan uji perilaku sitasi; verifikasinya tetap tanggung jawab pemakai.
- Keluaran kondisi skill dari Haiku sempat menyertakan teks proses di luar format yang diminta; yang dinilai hanya teks finalnya.
