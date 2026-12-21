---
name: website-copy
description: "Menulis teks situs dan antarmuka berbahasa Indonesia: UX writing, microcopy, label tombol, pesan galat, empty state, form, notifikasi, onboarding, halaman landing, produk, tentang kami, FAQ, dan 404. Dipakai saat pengguna meminta copy website, teks landing page, microcopy, pesan error, wording tombol, atau konten halaman berbahasa Indonesia."
---

# Website copy

Berkas ini berada di atas `core-rules`; semua larangannya berlaku penuh, termasuk `../scripts/check.py`. Untuk copy halaman penuh, baca juga [banned-phrases.md](banned-phrases.md); untuk microcopy, L1–L10 sudah cukup.

Teks antarmuka dibaca sekilas, di tengah tugas, dan sering dalam keadaan kesal. Empat standarnya (rumusan praktisi UX writing Indonesia; UX writer Gojek dan tiket.com memakai varian serupa): **jelas** (tidak multitafsir), **ringkas** (tidak berbelit), **konsisten** (istilah dan nada sama di seluruh produk), **berguna** (memandu tindakan berikutnya). Kalau harus memilih: jelas mengalahkan ringkas, dan keduanya mengalahkan lucu.

## Tiga keputusan sebelum menulis

1. **Persona produk.** Anggap produk ini manusia: teman, asisten, atau konsultan? Semua teks keluar dari satu mulut itu.
2. **Sapaan.** *kamu* untuk aplikasi konsumen, *Anda* untuk finansial, B2B, atau dokumen legal. Satu produk satu sapaan, sampai ke pesan galat terdalam.
3. **Glosarium istilah.** Sebelum menulis banyak layar, tetapkan sebutan untuk konsep yang berulang (lihat tabel di bawah). Kalau produk sudah berjalan, ikuti istilah yang ada; jangan menambah sinonim.

## Istilah antarmuka baku

Tidak ada standar nasional "Masuk vs Login"; yang mutlak adalah **konsistensi internal**. Bawaan paket ini: padanan Indonesia.

| Konsep | Bawaan | Catatan |
|---|---|---|
| Log in / Sign in | **Masuk** | |
| Sign up / Register | **Daftar** | |
| Log out | **Keluar** | |
| Password | **Kata sandi** | |
| Submit | **Kirim** (atau verba hasilnya: Simpan, Bayar) | jangan "Submit" |
| Save / Cancel / Delete | **Simpan / Batal / Hapus** | |
| Next / Back | **Lanjut / Kembali** | |
| Retry | **Coba lagi** | |
| Search | **Cari** | |
| Settings | **Pengaturan** | |
| Upload / Download | **Unggah / Unduh** | |
| Edit | **Ubah** | "Edit" diterima; pilih satu |
| Sign in with Google | **Masuk dengan Google** | |

Kalau produk sudah terlanjur memakai "Login", pakai "Login" di semua layar. Campuran "Masuk" di satu tempat dan "Login" di tempat lain lebih buruk daripada pilihan mana pun.

## Aturan per komponen

**Tombol.** Verba yang menyebut hasil aksinya, maksimal sekitar tiga kata: "Simpan perubahan", "Buat akun", "Bayar Rp150.000". Jangan "Klik di sini", "OK", atau "Ya/Tidak" untuk aksi yang punya akibat. Register tombol mengikuti teks di atasnya: badan formal dengan tombol "Gaskeun" adalah cacat konsistensi.

**Pesan galat.** Pola wajib: **apa yang terjadi (bahasa awam) + cara memperbaiki**, tanpa menyalahkan, tanpa jargon, tanpa kode telanjang.
- ❌ "Terjadi kesalahan. Silahkan coba lagi." (kosong, dan salah eja)
- ❌ "Error 422: Unprocessable Entity"
- ❌ "Karena Anda salah memasukkan data…" (menyalahkan)
- ✅ "Kata sandi salah. Coba lagi, atau atur ulang lewat 'Lupa kata sandi'."
- ✅ "Koneksi terputus. Cek Wi-Fi atau kuotamu, lalu coba lagi." (+ tombol "Coba lagi")

**Empty state.** Tiga tugas: nyatakan kosong, katakan cara mengisinya, beri satu tombol mulai. Contoh pola Tokopedia: "Wishlist-mu masih kosong" + cara menambah + tombol "Telusuri Produk".

**Form.** Label selalu terlihat (placeholder bukan pengganti label); pesan validasi spesifik per kesalahan ("Email belum pakai @" bukan "input tidak valid"); teks bantuan muncul sebelum kesalahan untuk format ketat (kata sandi, NIK).

**Konfirmasi aksi destruktif.** Sebut objek dan akibatnya; tombol menyebut aksinya. "Hapus 3 foto? Foto yang dihapus tidak bisa dikembalikan." [Batal] [Hapus]. Bukan "Apakah Anda yakin?" [Ya] [Tidak].

**Notifikasi dan toast.** Satu kalimat, kabar dulu baru detail: "Pesanan dikirim. Perkiraan tiba Kamis." Jangan membuka notifikasi dengan "Selamat! 🎉" untuk hal rutin.

## Halaman (landing, produk, tentang kami)

- **Headline landing**: manfaat spesifik sekitar 10 kata, bukan slogan. "Situs company profile tayang 14 hari, mulai Rp2 juta" mengalahkan "Solusi digital terbaik untuk bisnis Anda". Subheadline menjelaskan mekanisme atau untuk siapa.
- Bukti diletakkan dekat klaimnya: angka, logo klien, testimoni bernama, di layar yang sama dengan klaim.
- Satu halaman satu CTA primer, diulang, dengan label yang konsisten.
- **Tentang kami**: cerita yang spesifik (tahun berdiri, siapa, kenapa, angka), bukan "berkomitmen memberikan solusi terbaik dengan mengedepankan profesionalisme".
- **FAQ**: pertanyaan yang benar-benar ditanyakan pengguna, dijawab di kalimat pertama. Bukan tempat menjejalkan kata kunci.
- **404**: akui halamannya tidak ada, beri jalan pulang (Cari / Beranda / tautan populer). Boleh sedikit bermain kalau persona mendukung; jalan keluarnya tetap wajib.

Rincian komponen dan halaman: [ux-writing.md](ux-writing.md) dan [site-pages.md](site-pages.md).

## Contoh transformasi

> ❌ Tombol: "KLIK DISINI UNTUK INFORMASI SELENGKAPNYA!"
> ✅ "Lihat detail paket"

> ❌ Hero: "Selamat datang di website kami. Kami adalah perusahaan yang bergerak di bidang teknologi informasi yang berkomitmen memberikan solusi terbaik."
> ✅ "Aplikasi kasir untuk warung dan kafe kecil. Catat penjualan, stok, dan laba dari satu ponsel. Gratis untuk 1 outlet."

> ❌ Galat unggah: "Upload gagal. Silahkan ulangi kembali lagi."
> ✅ "Fotonya kebesaran (maks. 5 MB). Kompres dulu, lalu unggah lagi."

## Pemeriksaan tambahan website

Setelah pemeriksaan `core-rules`:

1. Label untuk konsep yang sama identik di seluruh layar dan halaman?
2. Sapaan seragam sampai pesan galat dan email transaksional?
3. Setiap pesan galat menyebut cara keluar dari masalah?
4. Tombol menyebut hasil aksinya?
5. Headline bisa dipahami sekali baca oleh orang yang baru tiba?
6. Teks tetap benar saat terpotong (tombol sempit, notifikasi satu baris)?
7. Satu gaya kapital untuk semua label dan judul halaman, tanpa kata tugas berkapital?

## Referensi

| Berkas | Isi | Baca ketika |
|---|---|---|
| [ux-writing.md](ux-writing.md) | Komponen antarmuka: tombol, galat, form, empty state, onboarding, notifikasi, aksesibilitas | Menulis microcopy aplikasi atau antarmuka |
| [site-pages.md](site-pages.md) | Halaman: landing, produk, harga, tentang kami, FAQ, 404 | Menulis copy halaman penuh |
