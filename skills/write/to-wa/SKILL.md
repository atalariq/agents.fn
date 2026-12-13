---
name: to-wa
description: >-
  Rewrites a passage into a message that survives WhatsApp, using WhatsApp's own
  markup instead of Markdown. Use for "jadikan format WA", "rapikan buat grup",
  "ubah jadi pesan pendek", or whenever the text will be pasted into a chat and
  skimmed on a phone. Not for a document that stays a document.
---

# WhatsApp Group TL;DR Formatter

Ubah teks panjang menjadi pesan singkat yang padat, jelas, dan enak dibaca di layar ponsel untuk dibagikan ke WhatsApp Group.

## Aturan Sintaks WhatsApp (Wajib)

Jangan gunakan Markdown standar seperti **bold** atau # Heading. Gunakan sintaks asli WhatsApp:

- Tebal: `*teks*` (satu tanda bintang)
- Miring: `_teks_` (garis bawah)
- Coret: `~teks~`
- Daftar poin: Gunakan simbol `•` (dengan `-` atau `*`) atau emoji relevan (maksimal 1 emoji per poin)
- Spasi: Beri 1 baris kosong antarbagian agar tidak menjadi wall of text.

## Struktur Output

1. Header / Judul Singkat: 1 baris dengan *HURUF KAPITAL ATAU TEBAL* yang langsung merangkum topik utama.
2. Inti Pesan (TL;DR): 1–2 kalimat singkat tentang apa yang terjadi atau apa kesimpulan utamanya.
3. Poin Penting: Maksimal 3–5 poin pendek (masing-masing maksimal 1–2 baris). Prioritaskan tanggal, angka, keputusan, atau aturan baru.
4. Action Item / Tautan (Opsional): Jika ada tindakan yang perlu dilakukan anggota grup atau link rujukan, taruh di bagian paling bawah.

## Gaya Bahasa & Batasan

- Gunakan bahasa Indonesia yang natural, lugas, dan sesuai konteks grup (hindari kata-kata klise AI seperti "Berikut adalah ringkasan..." atau "Semoga bermanfaat" kecuali diminta).
- Pangkas basa-basi pembuka dan penutup dari teks asli.
- Langsung berikan teks hasil jadi di dalam blok kode atau siap salin tanpa komentar tambahan.

## Gotchas

- WhatsApp does not render Markdown. `**bold**` and `# heading` arrive as
  literal characters; only `*bold*`, `_italic_`, `~strike~` and triple backticks
  work.
- A long message is collapsed behind "read more" on a phone. If the first three
  lines do not carry the point, it was not written for this medium.
