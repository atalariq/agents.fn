# Third-party notices

The root [LICENSE](LICENSE) is MIT and covers this repository. Three vendored
skill directories carry work by someone else, and one of them is not MIT. This
file lists them so a reader does not have to infer it from the tree.

| Path | Upstream | License | Ship with |
|---|---|---|---|
| `skills/write/prose-id/` | [alvinindra/bahasa-skills](https://github.com/alvinindra/bahasa-skills) | MIT, © 2026 Alvin Indra | `skills/write/prose-id/LICENSE` |
| `skills/write/eli5/` | [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5) | MIT, © 2026 | `skills/write/eli5/LICENSE` |
| `skills/write/summarize/` | [sgharlow/claude-code-recipes](https://github.com/sgharlow/claude-code-recipes) | Custom terms, **not** MIT | `skills/write/summarize/LICENSE.md` |

## What the custom terms require

The `summarize` skill comes from a collection whose license permits personal
use, commercial application, modification and internal sharing. It forbids
resale, removing attribution, and using substantial portions to build a
competing collection for sale. Credit is requested under the title
"Top 100 Claude Code Recipes for Knowledge Workers".

This repository is not sold and does not compete with that collection. The
attribution is kept in the root `README.md` and in the license file shipped
beside the skill, which is what the no-rebranding clause asks for.

## What was changed here

Each vendored skill keeps the upstream body. What changed:

- `prose-id`: files reorganised from nested `skills/` directories into one
  `references/` tree; two set literals, one list comprehension and one error
  path edited in `periksa.py`; four internal paths corrected.
- `eli5`: the frontmatter description was rewritten; the body is unchanged.
- `summarize`: the frontmatter description was rewritten; the body and the
  `evals/` file are unchanged.

If you take one of these directories out of this repository, take its license
file with it.
