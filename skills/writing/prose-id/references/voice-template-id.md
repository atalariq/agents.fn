# Preset suara: [NAMA] (bahasa Indonesia)

Kerangka generik untuk menyusun profil suara penulis. Salin berkas ini ke luar
repo publik, ganti namanya menjadi `voice-<nama>-id.md`, lalu isi dari tulisan
Anda sendiri. Berkas yang masih memuat tanda `[NAMA]` atau placeholder lain
bukan profil siap pakai dan tidak boleh dipakai untuk menulis.

Panduan mengumpulkan bukti ada di [voice-discovery](voice-discovery.md).

---

## 0. Korpus dan dasar bukti

Daftar tulisan yang menjadi dasar profil. Hanya tulisan yang Anda susun sendiri
yang boleh masuk tingkat A atau B. Tulisan yang dihasilkan atau disunting AI,
tulisan orang lain, dan pesan masuk orang lain masuk tingkat D.

| Tingkat | Dokumen | Tahun | Register | Alasan |
|---|---|---|---|---|
| A. Patokan | [judul] | [tahun] | [santai/blog/public/academic] | [penulis tunggal, tanpa AI] |
| B. Pendukung | [judul] | [tahun] | [register] | [catatan lama, blog, atau chat terkirim] |
| C. Perlu dipastikan | [judul] | [tahun] | [register] | [tahun atau status AI belum jelas] |
| D. Tidak dipakai | [judul] | [tahun] | [register] | [AI-assisted, banyak penulis, atau karya orang lain] |

Aturan:

- Utamakan tulisan sebelum 2023 atau tulisan yang Anda yakini tanpa bantuan AI.
- Jika tahun atau status AI tidak pasti, masukkan C; jangan dipakai sebagai
  patokan sampai dikonfirmasi.
- Jangan memasukkan chat lawan bicara, dokumen orang lain, atau teks AI ke
  tingkat A/B/D sebagai bahan suara.
- Tingkat keyakinan penanda di bagian 2:

  - **[K]** terkonfirmasi: muncul di tiga dokumen A/B atau lebih;
  - **[S]** stabil: muncul di tulisan lama dan baru;
  - **[T]** tentatif: baru muncul di satu dokumen atau satu kesempatan.

## 1. Metrik opsional

Bagian ini opsional. Isi hanya jika Anda mengukur sendiri atau alat ukur
tersedia. Angka diambil dari korpus, bukan dari norma umum.

| Dokumen | Rerata panjang kalimat | Simpangan baku | Konektor per 100 kata | Kata khas yang dihitung |
|---|---|---|---|---|
| [judul] | [angka] | [angka] | [angka] | [angka] |

Prinsipnya: tulisan Anda sendiri harus lulus ambang yang kamu tulis. Jika
tulisan manusia dalam korpus melanggar ambang, perbaiki ambangnya, bukan
tulisannya.

## 2. Penanda suara

Satu subbagian untuk setiap kebiasaan yang benar-benar terlihat di korpus.
Tulis bukti, bukan kesan.

### 2.1 [Nama kebiasaan] **[K/S/T]**

[Uraian singkat: misalnya "membuka paragraf dengan kalimat pendek", "memakai
*kita* saat menjelaskan penalaran", "menggunakan tanda kurung untuk sisipan".]

> [Contoh kalimat asli dari dokumen tingkat A atau B.]

### 2.2 [Nama kebiasaan] **[K/S/T]**

[Uraian dan contoh asli.]

### 2.3 [Nama kebiasaan] **[K/S/T]**

[Uraian dan contoh asli.]

## 3. Yang bukan suara ini

Pola yang tidak pernah muncul di korpus Anda atau jelas terasa asing. Jika pola
ini muncul di hasil, anggap sisipan model, bukan gaya Anda.

| Pola yang absen | Tindakan |
|---|---|
| [pola] | [ganti dengan apa] |
| [pola] | [ganti dengan apa] |

## 4. Perbedaan antar-register

Nyatakan apakah profil ini berlaku untuk semua register atau hanya sebagian.

| Register | Dipakai? | Catatan |
|---|---|---|
| Obrolan/chat | [ya/tidak/sebagian] | [misalnya: partikel boleh, emoji jarang] |
| Blog/media sosial | [ya/tidak/sebagian] | [catatan] |
| Penjelasan teknis | [ya/tidak/sebagian] | [catatan] |
| Dokumen formal | [ya/tidak/sebagian] | [catatan] |

## 5. Contoh penerapan

Satu paragraf keluaran netral dan versi yang sudah disunting ke profil ini.
Gunakan paragraf yang bahannya nyata atau tandai sebagai ilustrasi.

**Sebelum:**

> [paragraf netral]

**Sesudah:**

> [paragraf dengan suara ini]

## 6. Bukti yang masih kurang

[Register yang belum terwakili, dokumen yang tahunnya belum pasti, penanda yang
masih tentatif, atau pertanyaan yang perlu dijawab.]

---

## Catatan penggunaan

- Simpan berkas profil dan korpusnya di luar repo publik, misalnya catatan
  pribadi atau folder lokal yang tidak ikut git.
- Jangan menempelkan kutipan chat orang lain, data pribadi, atau isi dokumen
  rahasia ke dalam profil.
- Profil mengatur cara menyampaikan, bukan mengubah fakta, angka, sitasi, atau
  kaidah dasar. Jika profil bertentangan dengan kontrak, kontrak yang menang.
- Perbarui profil saat ada sampel baru; turunkan keyakinan penanda yang tidak
  lagi muncul.
