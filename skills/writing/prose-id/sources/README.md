# Sumber

Folder ini mendokumentasikan semua rujukan yang dicari dan dipakai saat menyusun paket bahasa-skills (riset pertama 1 Agustus 2026 lewat empat penelusuran web; riset kedua 21 November 2026 untuk memverifikasi kaidah ke sumber primer dan memperbarui penanda slop). Tujuannya dua: transparansi (tiap aturan bisa dilacak asal-usulnya) dan pemeliharaan (saat memperbarui skill, mulai dari sini).

| Berkas | Isi | Dipakai di skill |
|---|---|---|
| [ivan-lanin-and-rules.md](ivan-lanin-and-rules.md) | Prinsip Ivan Lanin, padanan istilah, kata baku, EYD V, kesalahan struktur kalimat | core-rules |
| [ai-slop.md](ai-slop.md) | Ciri tulisan AI (Indonesia & internasional), kajian frekuensi kata, penanda format | core-rules (banned-phrases) |
| [copywriting-ux-writing.md](copywriting-ux-writing.md) | UX writing praktisi Indonesia, sapaan/register, konvensi platform, CTA, aturan iklan EPI, bahasa Jaksel | marketing, website-copy |
| [seo-and-academic.md](seo-and-academic.md) | Perilaku pencarian Indonesia, on-page, helpful content Google, kalimat efektif akademik, sitasi & referensi fiktif | seo, research-writing |

## Penanda mutu sumber

- **[P] Primer/praktisi**: dokumen resmi, tulisan pelaku langsung (Google Search Central, Medium tim Gojek/tiket.com, tulisan Ivan Lanin sendiri).
- **[S] Sekunder**: blog agensi/media; mutunya campuran. Angka dari sumber [S] tanpa sitasi primer tidak dijadikan aturan keras.
- **[A] Akademik**: jurnal/repositori kampus.

## Aturan pemeliharaan

1. Klaim kebahasaan diverifikasi ke kbbi.kemendikdasmen.go.id, ejaan.kemendikdasmen.go.id, atau pasti.kemendikdasmen.go.id sebelum diubah di skill.
2. Tiap berkas mencantumkan "catatan keandalan": butir yang sumbernya lemah atau bertentangan. Jangan menghapus catatan itu; perbarui bila ada bukti baru.
3. Daftar frasa AI-slop bahasa Indonesia sebagian besar bersifat kualitatif (belum ada studi korpus Indonesia). Kalau kelak ada studi frekuensi kata untuk korpus Indonesia, jadikan dasar revisi banned-phrases.md.
4. Pola baru di banned-phrases.md yang bisa dikenali dari kata ditambahkan juga ke `../scripts/check.py` beserta satu kasus uji di repositori asal. Jalankan uji di sana sebelum merilis.
