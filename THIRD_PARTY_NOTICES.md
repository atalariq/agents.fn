# Third-party notices

The root [LICENSE](LICENSE) is MIT and covers this repository. Some skill
directories carry work by someone else, and one of them is not MIT. This
file lists them so a reader does not have to infer it from the tree.

| Path | Upstream | License | Ship with |
|---|---|---|---|
| `skills/write/prose-id/` | [alvinindra/bahasa-skills](https://github.com/alvinindra/bahasa-skills) | MIT, © 2026 Alvin Indra | `skills/write/prose-id/LICENSE` |
| `skills/write/eli5/` | [DreambigOu/ELI5](https://github.com/DreambigOu/ELI5) | MIT, © 2026 | `skills/write/eli5/LICENSE` |
| `skills/write/summarize/` | [sgharlow/claude-code-recipes](https://github.com/sgharlow/claude-code-recipes) | Custom terms, **not** MIT | `skills/write/summarize/LICENSE.md` |
| `skills/write/technical-writing/` | [michael-denyer/pstack-claude](https://github.com/michael-denyer/pstack-claude) | MIT, © 2026 Lauren Tan and Michael Denyer | `skills/write/technical-writing/LICENSE` |
| `skills/deliver/design-ui/` | [diego3g/craft](https://github.com/diego3g/craft) | MIT, © 2026 Diego Fernandes | `skills/deliver/design-ui/LICENSE` |
| `skills/deliver/implement/`, `skills/deliver/review-diff/` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | MIT, © 2026 DietrichGebert | rules folded in; no license file shipped, credited in `README.md` |
| `skills/plan/herdr-core/` | [herdrdev/herdr-core](https://github.com/herdrdev/herdr-core) | Apache-2.0 | `skills/plan/herdr-core/LICENSE` |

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
- `technical-writing`: reorganised from the pstack skill into one file, keeping
  its four layers and dropping what duplicated `prose-edit`. Those layers are
  Diátaxis by Daniele Procida, the Google developer documentation style guide,
  ASD-STE100 Simplified Technical English, and Global English. No rule text is
  copied from any of them.
- `design-ui`: reorganised from the craft skill. Keeps its `DESIGN.md` contract,
  its states-first order, its token discipline and its rule that a stop is never
  decided for the person. Drops its per-tool adapters, because this repository
  renders to HTML rather than to five design tools, and its sub-skill fan-out,
  because a bundled skill cannot call a sibling.
- `implement`, `review-diff`: rules folded in from ponytail: the ordered
  reuse ladder, the `shortcut:` marker convention, lean review findings, and
  the whole-repo audit path. The skills keep their own structure and wording;
  the folded rules are credited here and in `README.md`, with no license file
  shipped beside them.

If you take a vendored skill directory out of this repository, take its license
file with it. The folded rules in `implement` and `review-diff` carry their
credit above.
