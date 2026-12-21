# UX writing: komponen antarmuka

Empat standar (jelas, ringkas, konsisten, berguna) diterjemahkan ke tiap komponen. Contoh memakai *kamu*; ganti menjadi *Anda* untuk produk formal, jangan dicampur.

## Suara produk

Personifikasi: tulis dulu tiga kata sifat persona produk (misalnya "teman yang sigap, hangat, tidak lebay"), lalu uji tiap teks dengan pertanyaan "apakah orang ini akan mengatakannya begini?"

Pilar suara Gojek bisa jadi contoh, bukan bawaan untuk semua produk: *colloquial* (bahasa sehari-hari, humor receh boleh), *bright* (saat gagal pun tidak mengeluh), *empathetic* (fokus menolong pengguna). Bank digital akan memilih pilar lain: tenang, presisi, meyakinkan.

Empati bukan berarti minta maaf berlebihan. Satu "maaf" untuk kegagalan sistem sudah cukup; tiga "mohon maaf atas ketidaknyamanannya" dalam satu alur terdengar seperti robot yang panik.

## Tombol dan tautan

- Verba + objek atau hasil: "Simpan perubahan", "Kirim ulasan", "Bayar Rp150.000" (menyebut nominal di tombol pembayaran mengurangi kaget).
- Dilarang: "Klik di sini", "Submit", "OK" untuk aksi berakibat, "Ya/Tidak" di dialog destruktif.
- Pasangan aksi: primer memakai verba aksi; sekunder "Batal" atau alternatif yang jujur ("Nanti saja").
- Tautan inline menyebut tujuannya: "Lihat syarat lengkap", bukan "di sini".
- Kapitalisasi label: bawaan paket ini gaya kalimat ("Simpan perubahan"), yang lazim di sistem desain. Kalau produk sudah memakai kapital di tiap kata ("Simpan Perubahan"), ikuti. Yang wajib: seragam seproduk, dan kata tugas tetap kecil ("Masuk dengan Google").

## Pesan galat

Pola: **[apa yang terjadi, bahasa awam] + [cara memperbaiki] (+ tombol aksi)**. Tanpa menyalahkan ("karena Anda…"), tanpa dramatisasi ("GAGAL TOTAL"), tanpa jargon ("unprocessable entity").

| Situasi | Buruk | Baik |
|---|---|---|
| Validasi email | "Email tidak valid" | "Formatnya belum lengkap. Contoh: nama@domain.com" |
| Login gagal | "Autentikasi gagal" | "Email atau kata sandi salah. Coba lagi, atau klik 'Lupa kata sandi'." |
| Koneksi | "Network error occurred" | "Internetmu terputus. Cek koneksi, lalu coba lagi." + [Coba lagi] |
| Server (5xx) | "Terjadi kesalahan sistem" | "Servernya lagi bermasalah, bukan salahmu. Tunggu sebentar, lalu coba lagi. Masih gagal? Hubungi kami di …" |
| Stok habis saat checkout | "Item unavailable" | "Yah, ukuran M baru saja habis. Ukuran L masih ada, atau simpan dulu di wishlist?" |

Metafora lokal (gaya Gojek: server sibuk itu "padat merayap") hanya bila persona produk memang memakainya, dan cara keluar dari masalah tetap wajib disebut.

### Jenis galat dan penempatannya

- **Validasi kolom:** tampil di dekat kolom, saat pengguna selesai mengisi atau mengirim. Sebut isian yang salah dan contoh yang benar; jangan hanya mewarnai kolom merah.
- **Galat sistem:** banner atau dialog yang menjelaskan apa yang gagal, apakah data pengguna aman, dan tindakan berikutnya ("Coba lagi" atau hubungi kami). Jangan hilang sendiri seperti toast.
- **Blocking / satu layar penuh:** hanya bila alur benar-benar tidak bisa lanjut. Sebut penyebabnya, apa yang bisa dilakukan sekarang, dan apakah data tersimpan.
- **Izin:** sebut manfaatnya dulu, izin apa yang diminta, dan kapan: "Nyalakan notifikasi biar tahu pas pesananmu sampai". Minta tepat sebelum fitur membutuhkannya, bukan di layar pertama.
- **Aksesibilitas:** pesan galat terhubung ke kolomnya (`aria-describedby`, `aria-invalid`), ikon galat tidak hanya mengandalkan warna, dan perubahan status penting diumumkan lewat `aria-live`.

## Form

- Label di atas kolom, selalu tampak. Placeholder berisi contoh isian ("cth: 081234567890") dan hilang saat diketik, jadi bukan pengganti label.
- Teks bantuan muncul *sebelum* galat untuk format ketat: "Min. 8 karakter dengan 1 angka".
- Validasi inline saat kolom selesai diisi, bukan setelah tombol kirim.
- Satu pesan galat per kolom, spesifik. Jangan hanya merangkum "Ada 3 kesalahan pada form" tanpa menandai kolomnya.
- Kolom opsional ditandai "(opsional)", bukan menandai yang wajib dengan asterisk saja.
- Minta data seperlunya; tiap kolom tambahan menurunkan penyelesaian form.

## Empty state

Tiga tugas: (1) nyatakan kosong, (2) katakan cara mengisi, (3) satu tombol mulai.

> ❌ "Belum ada data."
> ✅ "Belum ada transaksi bulan ini. Transaksi pertamamu akan muncul di sini begitu ada penjualan. [Buat transaksi]"

Bedakan tiga jenisnya:

- **First-use:** pengguna baru pertama datang. Jelaskan manfaat ruang ini dan beri satu langkah awal yang konkret.
- **User-cleared:** pengguna sudah menghapus atau menyelesaikan semuanya. Akui hasil kerjanya, lalu tawarkan cara menambah lagi.
- **No-results (pencarian atau filter):** sebut kata kunci atau filter yang tidak menemukan apa-apa, tawarkan hapus filter, ejaan lain, atau pencarian berbeda. Jangan menyebutnya "data belum ada" padahal yang kosong filternya.

Pola Tokopedia (wishlist): "Yah, Wishlist-mu masih kosong" + cara menambah ("ketuk ♡ pada produk idamanmu") + [Telusuri Produk]. "Produk idaman" enak dibaca karena padanan yang wajar, bukan terjemahan kaku "daftar keinginan".

## Pesan sukses

Pola: **[aksi yang selesai] + [hasil atau manfaat]**, dengan verba bentuk selesai: "Perubahan tersimpan." · "Pesanan dikirim. Perkiraan tiba Kamis." · "Akun dibuat. Kami sudah mengirim tautan verifikasi ke emailmu."

- Sebut detail yang membuat pengguna tidak perlu menebak langkah berikutnya.
- Toast singkat untuk sukses yang tidak menuntut tindakan; jangan memakai toast untuk galat yang harus ditindaklanjuti.
- Jangan mengulang ucapan selamat untuk hal rutin: "Perubahan tersimpan." sudah cukup, tanpa "Selamat!".

## Onboarding dan izin

- Minta izin (notifikasi, lokasi, kamera) dengan alasan yang bernilai bagi pengguna, tepat sebelum dibutuhkan: "Nyalakan notifikasi biar tahu pas pesananmu sampai". Bukan di detik pertama aplikasi dibuka.
- Layar perkenalan maksimal 3, masing-masing satu manfaat konkret; sediakan "Lewati".
- Jangan mengajari hal yang sudah jelas ("Ini tombol beranda").

## Notifikasi, toast, dialog

- Toast sukses: kabar plus detail penting ("Tersimpan. Draf bisa diakses di menu Draf."). Hilang sendiri; jangan untuk galat yang butuh tindakan.
- Push notification: baris pertama berisi intinya, bukan "Halo!", karena pengguna memutuskan dari lockscreen. Jangan mengirim "Kami kangen kamu 🥺" tanpa isi.
- Dialog interupsi hanya untuk keputusan yang benar-benar menghentikan alur. Judul berupa pertanyaannya; tombol berupa jawabannya ("Simpan sebagai draf?" [Buang] [Simpan]).

## Aksesibilitas teks antarmuka

- Label kolom terlihat dan terhubung ke kolomnya; placeholder bukan label. Pesan galat dibacakan bersama kolomnya lewat `aria-describedby` dan `aria-invalid`.
- Tombol ikon tanpa teks butuh nama untuk pembaca layar (`aria-label`); ikon dekoratif diberi `aria-hidden="true"` agar tidak dibacakan dua kali.
- Tautan dan tombol menyebut tujuan atau hasilnya: "Lihat syarat pengembalian", bukan "Klik di sini" atau "Selengkapnya" tanpa konteks.
- Warna tidak boleh jadi satu-satunya penanda status; sertakan ikon, teks, atau bentuk. Berlaku untuk galat, sukses, dan status kolom.
- Teks alternatif gambar menjelaskan isi atau fungsi gambar; gambar dekoratif diberi teks alternatif kosong.
- Instruksi penting diletakkan sebelum kolom, dan urutan fokus mengikuti urutan visual. Jangan mengandalkan tenggat waktu yang tidak bisa diatur pengguna.
- Bahasa yang bisa dipahami tanpa jargon; kalimat pendek lebih mudah dibaca pembaca layar dan penerjemah. Teks harus tetap masuk akal saat diterjemahkan atau memanjang 30–40%.

## Panjang teks yang jadi patokan

Angka patokan berasal dari riset UX writing berbahasa Inggris, jadi anggap pengingat, bukan hukum untuk bahasa Indonesia: tombol 2–4 kata (maksimal sekitar 6), judul 3–6 kata atau sekitar 40 karakter, pesan galat 12–18 kata. Untuk bahasa Indonesia, utamakan kejelasan, spesifisitas, dan uji ke pengguna nyata; jangan memotong kalimat sampai maknanya hilang demi angka ini.

## Mikrodetail yang sering salah

- "Silakan", bukan *silahkan*. Kebanyakan perintah antarmuka bahkan tidak butuh "silakan": "Masukkan email" sudah sopan.
- "Gratis" tidak perlu "100%".
- Angka format Indonesia: Rp1.500.000; "10rb" boleh untuk ruang sempit, asal konsisten.
- Tanggal: "14 Sep 2026" atau "14 September 2026"; jangan campur "Sep 14".
- Zona waktu disebut bila relevan: "Webinar 19.00 WIB".
- Elipsis proses berjalan: "Mengunggah…", bukan "Mengunggah...." (empat titik).
