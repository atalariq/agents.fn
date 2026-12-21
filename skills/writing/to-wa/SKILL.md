---
name: to-wa
description: >-
  Rewrites a passage into a short message that survives WhatsApp, using
  WhatsApp's own markup instead of Markdown. Use for "jadikan format WA",
  "rapikan buat grup", "ubah jadi pesan pendek", or whenever the text will be
  pasted into a chat and skimmed on a phone. Not for a document that stays a
  document.
---

# WhatsApp message formatter

Turn long text into a short, clear message that reads well on a phone and can be
pasted straight into a WhatsApp group.

## WhatsApp syntax

Do not use Markdown such as `**bold**`, `# heading`, or task lists. WhatsApp
renders only its own markup:

- Bold: `*text*` (one asterisk pair, no space after the opening or before the
  closing asterisk).
- Italic: `_text_`.
- Strikethrough: `~text~`.
- Bullets: start the line with `- ` (preferred) or `* `, followed by one space.
  Never use `•`, `·`, or another dot character.
- Spacing: one blank line between sections so the message does not become a
  wall of text.

## Output structure

1. Header: one line, bold or capitals, naming the topic (`*RAPAT DIMULAI 14.00*`).
2. TL;DR: one or two sentences on what happened or what the main conclusion is.
3. Key points: at most 3–5 short bullets, each at most 1–2 lines. Lead with
   dates, numbers, decisions, or new rules.
4. Action or link (optional): what the group should do, at the bottom.

## Style and limits

- Write in the language of the source; keep it natural and direct.
- Cut preamble and closing from the source.
- No "Here is a summary" or "Hope this helps".
- Return only the finished message, without commentary.

## Copy-ready output

- Every line starts at column zero: no leading spaces, no indentation, no nested
  bullets, no blockquote `>` markers, and no blank line before the header.
- Do not wrap the message in extra markup. If you use a code block, keep every
  line flush left inside it; otherwise output the plain message.
- The result must survive a direct copy-paste into the WhatsApp input box as is.

## Gotchas

- WhatsApp does not render Markdown. `**bold**` and `# heading` arrive as literal
  characters; only `*bold*`, `_italic_`, `~strike~`, and triple backticks work.
- A long message is collapsed behind "read more" on a phone. If the first three
  lines do not carry the point, it was not written for this medium.
- A line starting with `* ` is a bullet, not bold, and an asterisk pair inside a
  line is bold. Prefer `- ` for bullets so the two never collide.
