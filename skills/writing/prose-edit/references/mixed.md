# Mixed Indonesian-English

Many Indonesian technical writers switch languages inside a sentence. That is
normal. The problem is switching that adds no meaning or hides a vague claim.

## Keep in English

- Code identifiers, commands, paths, flags, environment variables, file names.
- Error messages and log lines. Quote them as they are.
- Technical terms with no settled Indonesian equivalent: deploy, build, commit,
  merge, branch, pull request, issue, plan, brief, review, scope, test, check,
  runtime, config, cache, provider, prompt, token.
- Product names and protocol names.

## Keep in Indonesian

- The sentence frame: subjects, verbs, connectors, and the writer's tone.
- Everyday actions: jalan, buka, tutup, hapus, pindah, cek, simpan, kirim.
- The writer's slang and particles: sih, dong, kok, nih, tuh, deh, gak, udah.

## Do not

- Translate a term and then put the English in parentheses every time. Pick the
  form the writer uses and stay with it.
- Switch mid-clause just to sound technical. "Aku udah verify the deployment"
  is fine in chat; "Aku telah melakukan verifikasi terhadap deployment" is
  filler.
- Mix formal and casual registers in one paragraph unless the writer does it on
  purpose.
- Translate quoted text, code comments, or error messages.
- Invent an English term when the Indonesian word is the natural one. "Buka
  file" is better than "open file" in a procedure.

## Examples

Chat, before:

> Selanjutnya, kita akan melakukan proses deployment ke environment produksi
> setelah seluruh test case telah berhasil dijalankan.

Chat, after:

> Setelah test-nya lolos, kita deploy ke production.

Report, before:

> Proses validasi dilakukan untuk memastikan bahwa seluruh input telah sesuai
> dengan aturan yang telah ditetapkan.

Report, after:

> Validasi memeriksa input terhadap aturan `required`, `in`, dan `exists`.
> Input yang gagal dikembalikan ke form dengan pesan kesalahan.

## Checklist

- [ ] Code, commands, paths, and error messages are unchanged.
- [ ] Technical terms use the form the writer already uses.
- [ ] The sentence frame stays in the writer's language.
- [ ] No translation for show, no mid-clause switch without a reason.
- [ ] The register matches the place: chat stays casual, report stays formal.
