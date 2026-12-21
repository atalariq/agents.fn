---
name: writing-skills
description: >-
  Authors or reviews a SKILL.md so it fires on the right prompts and stays
  readable. Use when creating a skill, editing one, or asking whether a skill is
  well written. Trigger on "write a skill", "create a skill", "new SKILL.md",
  "review this skill", "is this skill good", "improve this description", or any
  time the frontmatter or body of a SKILL.md is being worked on.
---

# Writing skills

A skill earns its place by saying something the agent would get wrong without
it. Before writing, answer this: what does the agent do today that this skill
would change? If the answer is "nothing, it handles this fine", the skill is
overhead with a maintenance cost.

## 1. Name the one job

State the job in one sentence, without "and". A skill that needs "and" is two
skills, or a coherent unit that has not been named yet. Confirm the job with the
maintainer before writing.

## 2. Write the description first

`name` and `description` are the only text loaded before the skill fires, so the
description carries the whole trigger. Write it before the body; a body nobody
loads is dead weight.

- State **what it does and when to use it**, in the words a user would type.
- **Err on the side of pushy.** Name the cases where it applies, including when
  the user does not name the domain: "even if they do not say 'Indonesian'".
- Make it **distinguishable from its nearest neighbour** by saying what it does
  *not* do. Near-miss pairs are where selection fails.
- Imperative phrasing: "Use for …" rather than "This skill does …".
- Keep it under 1024 characters and front-loaded. In a plain YAML scalar,
  quote a description containing `: ` or use a block scalar.

## 3. Test the description before trusting it

Twenty queries, half that should fire and half near-misses that should not, three
runs each, and a trigger rate per query. Do not tune against every query you
wrote: hold some back, or you will fit the wording to your own test set.
Procedure in [references/description-evals.md](references/description-evals.md);
load it when a skill misfires or before publishing a new one.

## 4. Write the body to the fragility of each step

Calibrate per part. This is the rule most skills get wrong, in both directions.

- **Fragile** — a command sequence, a security boundary, a format a tool parses:
  give the exact command and say not to change it.
- **Flexible** — judgement, review, analysis, writing: state the intent and the
  reason, then let the agent choose. An agent that understands why makes better
  decisions in cases you did not foresee.

Two further rules:

- **Defaults, not menus.** Pick one approach and mention the alternative briefly.
  A list of four equal options produces four half-answers.
- **Templates beat descriptions** for output shape. Agents pattern-match against
  a concrete structure far better than against a paragraph about structure.

Aim for moderate detail. Concise steps with one working example beat exhaustive
coverage; when you find yourself enumerating every edge case, most of them belong
to the agent's judgement.

## 5. Make the checkable part a script, and record what bites

When the agent reinvents the same logic on every run — parsing, validating,
counting — write it once in `scripts/` and call it. A script must be
non-interactive, take input by flag or stdin, print a `--help` that is short
enough to read, and fail with a message that says what to try next. Structured
output (JSON, TSV) over aligned text.

Then keep a **Gotchas** section in the body. Every correction you make twice goes
there: the field that is `uid` here and `user_id` there, the endpoint that returns
200 while the database is down. These are not general advice; they are the places
a reasonable agent will be wrong. A gotchas list is the cheapest way a skill
improves over time, and it is usually the most valuable part of the file.

## 6. Load detail on demand

Keep `SKILL.md` under 500 lines. Move long reference material to `references/`,
one level deep, and tell the agent **when** to open each file. Naming the file and
the condition — open the error reference when the response is not 200 — beats a
bare "see references/". A reference nobody knows when to load is a reference
nobody loads.

## 7. Register, validate, and declare

In `agents.fn`: add the slug to `skills.sh.json` and the group table in
`docs/reference.md`, then run `python3 scripts/check-skills.py`. That check also
rejects a reference that does not resolve, so a moved file cannot leave a dead
path behind. `docs/how-to.md` carries the rest.

Use `compatibility` when the skill needs a tool, a shell, or a Python version.
Use `disable-model-invocation: true` when the model must not start the skill and
a human invokes it by name, and ship its `agents/openai.yaml` with it.

**For material that is not yours:** record where it came from and add a row to
`THIRD_PARTY_NOTICES.md`. A vendored or copied skill ships its license file
beside it and follows the credit its terms require; a rule folded into an
existing skill needs no separate license file and is credited in both
`THIRD_PARTY_NOTICES.md` and `README.md`. If the terms are not MIT, say so
there rather than inheriting the repository's license silently. Scan it before
adding it — see the decision in the triage note.

## Review checklist

- [ ] One job, statable without "and"
- [ ] `name` matches the directory: lowercase, digits, hyphens, ≤64 characters
- [ ] Description states what and when, names its nearest neighbour's boundary, ≤1024 characters
- [ ] Description tested, or the test gap is stated
- [ ] Body calibrates control per step rather than uniformly
- [ ] Defaults chosen, not menus offered
- [ ] Output shape given as a template where shape matters
- [ ] Checkable logic in `scripts/`, not prose
- [ ] Gotchas present, and specific enough to be wrong in a useful way
- [ ] References one level deep, each with a stated trigger
- [ ] Passes `python3 scripts/check-skills.py`
- [ ] Third-party: license, provenance, notice row, scan

## Gotchas

- A description that names one intent will not fire on its sibling. Measured
  here: "rewrites prose" fired at 0.33 on "check this text for AI tells" until
  the audit case was named. Add the category, never the failing phrase.
- A made-up example path in the body trips the repository's path check, because
  a reader cannot tell an example from a real reference. Describe the file
  instead of inventing one.
- The gotchas list is the part that improves. A skill with none has not been
  used yet, or its corrections were never written down.
- A colon followed by a space is valid text inside a YAML block scalar such as
  `>-`. In an unquoted plain scalar it can be parsed as a mapping; quote the
  value or use a block scalar, then run the skill checker.
