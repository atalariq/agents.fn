---
name: read-pdf
description: >-
  Reads and extracts evidence from local PDF documents, including scanned
  pages, tables, multi-column text, and mathematical formulas. Use for "read
  this PDF", "extract this paper", "baca materi kuliah", or when another
  task needs material from a PDF. Preserve page references and check important
  content against the rendered source. For the explanation or summary itself,
  use explain; for teaching and recording understanding, use distill.
compatibility: Needs anymd for PDF extraction and a PDF page renderer for visual verification. Scans need Tesseract and its language data.
---

# Read PDF

Extract the evidence needed for the task without treating OCR or reconstructed
layout as the source of truth. Work locally unless the user explicitly approves
sending the document elsewhere. Do not install tools, download models, change
MCP configuration, or overwrite source files without approval.

## Read

1. **Bound the request.** Identify the source and pages or sections needed.
   Inspect the document structure first for a long PDF. Check whether text is
   selectable or whether relevant pages are scans; a small or empty text result
   is not evidence that a page is blank.
2. **Extract digital text.** Use `anymd` with OCR disabled and images disabled
   unless the task needs them. For example, run `anymd --no-ocr --images none
   --pages 1-3 -- <pdf>` with the actual path and page range. Keep page anchors
   and report extraction errors or incomplete output. Read other pages as
   needed rather than assuming a short excerpt represents the document.
3. **Handle scans deliberately.** For Indonesian or mixed-language text, use
   the anymd MCP `inspect` operation `ocr_pages` with `languages` set to
   `["ind", "eng"]` and a locally configured Tesseract provider. In anymd
   8.5.19, `MCP_PDF_OCR_PRESET=tesseract-tsv` configures that provider when set
   before the MCP server starts. Supply the source path and page range in
   `sources`; request only needed pages. The CLI Tesseract path does not select those
   languages; do not claim it used Indonesian. If the provider or language data
   is missing, report the limitation and ask before changing setup. Never
   silently substitute English OCR for Indonesian.
4. **Check the page.** Render and inspect relevant pages for reading order,
   tables, quoted text, numbers, and formulas; compare every consequential
   formula or table cell with the image. OCR output and confidence scores are
   not proof. Mark unreadable content rather than guessing, and retain source
   page numbers in notes and answers.
5. **Read formulas from the page.** Crop a single formula from the rendered
   page and inspect it directly. Record the symbols, operators, subscripts,
   boundaries, and line breaks you can verify. If an external formula
   recognizer is available, treat its output only as a candidate and compare
   every symbol with the crop. This workflow does not bundle a formula
   recognizer; mark unreadable notation instead of guessing.
6. **Return evidence.** State the source and PDF page numbers, extracted or
   verified findings, and any unreadable or uncertain material. Hand off the
   resulting evidence to the task's owning skill; do not present extraction as
   a summary or interpretation.

## Gotchas

- Reconstructed columns and tables can be reordered or merged even when text
  looks fluent; check the actual page before using their meaning.
- CLI OCR in anymd 8.5.19 calls Tesseract without a language flag. Its separate
  MCP OCR provider supports language selection only when configured for it.
- A formula recognizer outside this workflow can produce confident but wrong
  notation, including added marks; never use its confidence as verification.
  It may emit LaTeX, not Typst syntax.
- `--images none` suppresses extracted image files, not the need to inspect a
  rendered page. Temporary renders and crops may contain private material;
  keep them local and follow the user's retention rules.
