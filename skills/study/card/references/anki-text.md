# Anki text import

One row per card, tab-separated, three columns: front, back, tags.

## Header lines

```
#separator:tab
#html:false
#tags column:3
#notetype:Basic
```

`#notetype:Basic` needs a note type of that name in the target collection. The
`#tags column:3` line tells the importer that column three holds tags rather
than a note field. Anki's importer shows the resolved mapping in its preview
before anything is written; confirm the three columns there instead of trusting
this file. If the target collection names its basic type differently, change the
header, not the rows.

## Rows

```
In a left-to-right grid, what does the column index do one step right?	It increases by one.	dsa-indexing learning-card-b1ac79b6
```

- **Front:** one question, answerable without the note.
- **Back:** short enough to say aloud in one breath. No markdown, no heading.
- **Tags:** space-separated inside the row. One topic tag plus one stable
  identity tag per note, so a retry can find what an earlier attempt created.

Plain text only: `#html:false` means a `<` in the answer stays a `<`. Use the
literal characters, not markup.

## Refusals

Do not emit a row when:

- the `A:` line is empty;
- the answer only restates the question;
- the answer runs past one sentence, in which case split the card first;
- the same front already appears earlier in the block.

Report each refusal with the question it belongs to.
