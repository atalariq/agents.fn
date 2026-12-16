---
name: design-ui
license: MIT, with credit in LICENSE
description: >-
  Designs or redesigns a page, screen, or flow in code. It reads the project's
  design contract, lists every state before drawing, builds with the system's
  own pieces, then critiques the result before showing it. Use for "design this
  page", "mock up the onboarding", "redesign this screen", "rapikan UI ini", or
  when a feature needs an interface and nobody has decided what it looks like.
  Not for extracting tokens from an existing site, and not for reviewing a
  design that already shipped.
---

# Design UI

Turns "design the pricing page" into a finished, reviewed interface. It works
from the project's own contract, covers every state, and checks itself before
showing anything.

## Before you draw

1. **Read the contract.** Look for `DESIGN.md` at the project root: palette,
   type scale, spacing, components, and the open questions. If it is missing,
   derive it from the tokens already in the code and offer to write it. Never
   invent a token that the code does not have.
2. **When the brief and the code disagree**, follow the code, say so in one
   line, and add the conflict to `DESIGN.md` › Open questions. Never override a
   token inside a page's own styles.
3. **Scope in words.** List each screen and element with its job and its one
   next action. Resolve an ambiguous phrase into one plain interpretation
   ("pricing page = the bakery's price list, not subscription plans").
   **Stop and confirm the list** when there is more than one item or the request
   is vague. One clear item: go on.

## States before pixels

Write the state list before drawing. A screen with only its happy path is half a
screen, and the other half is what a reviewer finds first.

For each screen: empty, loading, error, long or overflowing content, partial
data, and the one case this screen exists to handle. Say what the user sees and
what they can do in each. A state you cannot describe is a product decision, not
a layout problem: stop and ask.

## Prototype only when a decision needs it

This local addition is inspired by [Compound Engineering](https://github.com/everyinc/compound-engineering-plugin/tree/main/skills/ce-prototype), not the original craft skill.

If a costly interaction decision is still open, use an authorized disposable
prototype the maintainer can operate. A static sketch can answer a visual question,
not what happens across actions or states. Keep the prototype out of production
code and record the decision it settled, with a pointer to the evidence. If no
one can try it, leave the interaction decision open rather than guessing.

## Build with the system's pieces

- Reuse the existing components. A new component needs a reason the system
  cannot express, and that reason goes in `DESIGN.md`.
- Keep the page's styles out of the tokens. A page may compose them; it may not
  redefine them.
- Semantic HTML first, then layout, then decoration. Real text, not lorem ipsum,
  so the layout meets the length it will actually hold.
- Every interactive element is reachable and operable by keyboard, and every
  input has a visible label. This is not a polish step at the end.

## Critique before showing

Run [the critique](references/critique.md) against the built result, not against
the intention. Fix what it finds, then show the result with the states and the
critique outcome.

An automated check is a smoke test. Contrast, hierarchy, and whether the page
says the right thing need a reader, so say plainly which parts you checked and
which you judged.

## Gotchas

- A value read from a screenshot is an estimate. Say so, or read the token.
- Never decide a stop for the maintainer to save a round trip. The question costs
  seconds; guessing wrong costs the rebuild.
- "Make it look better" is not a brief. Name the one thing the screen is for
  before changing anything.
- Adding a state after the build is fine. Discovering it in review is the
  expensive version of the same work.
- A correction you make twice becomes a `DESIGN.md` rule with its reason. Fixing
  the screen without recording the rule means the next screen gets the same
  correction.
- Check the worst case, not the fixture you built: the longest plausible label,
  the empty table, the 320px width, and 200% zoom. A layout that only holds on
  your monitor is a layout that does not hold.

## Output

- The paths changed, and which states are implemented.
- The critique findings and what was fixed.
- What is unproven: contrast ratios, real device rendering, or copy that is
  still a placeholder.
