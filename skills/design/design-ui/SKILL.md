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

## Direction and material

- **Inventory the material first:** real content, pictures, and data that is
  absent. Build with the real words and numbers. Never invent metrics,
  testimonials, customer logos, case studies or filler labels, and do not
  rewrite a standard UI label just to match a theme.
- **Pick one signature.** Name the one memorable detail or composition choice
  that belongs to this product. Test it with the mirror question: would a
  neighbouring prompt produce this same combination? If yes, it is a default,
  not a direction.
- **Report what you had to assume.** When a brief leaves a dimension open
  (mood, density, type scale, imagery), say which default you chose so the
  person can correct it instead of discovering it in review.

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

## Tokens and component states

- **Use three token layers:** primitive palette → semantic roles (`surface`,
  `on-surface`, `primary`, `on-primary`, `container`, `outline`) → component
  usage. Components consume semantic roles, never raw palette values.
- **Pair roles deliberately.** A new component role belongs in `DESIGN.md`
  with its reason; do not hardcode a value that cannot be overridden. Expose
  semantic CSS custom properties and dark-mode overrides where the project
  uses vanilla CSS.
- **Define every interactive state:** default, hover, focus, active, disabled
  and loading, with the trigger that changes each. State precedence is
  `disabled > loading > active > focus > hover > default`.
- **Keep disabled perceivable:** about 0.5 opacity or a system disabled token,
  with `aria-disabled` where the control stays in the accessibility tree.
- **Build on accessible primitives.** Use the native element for the role and
  platform/system keyboard and focus behaviour; do not rebuild keyboard or
  focus handling by hand. Use a confirmation dialog for destructive or
  irreversible actions, with a verb as the confirm label.
- **Compose, don't hardcode.** A component should accept content and variants
  without a deep inheritance tree or fixed styles that cannot be overridden.
  A new component needs a reason the system cannot express.

## Accessible by default

- Semantic HTML first; ARIA only when native semantics cannot express it. One
  `h1`, no skipped heading levels.
- Every control needs an accessible name; icon-only buttons get a label and
  decorative icons are hidden from assistive technology. `tabindex` is never
  greater than 0.
- A dialog moves focus inside on open, traps focus while open, closes on Escape
  and returns focus to the trigger. Forms connect each error to its field
  (`aria-describedby`, `aria-invalid`) and announce dynamic status with
  `aria-live`/`aria-busy`.
- Never disable pinching/zooming with `user-scalable=no` or a fixed maximum
  scale. Never block paste in an input. Media needs captions and does not
  autoplay sound.
- Respect `prefers-reduced-motion`. Automated accessibility tools catch only a
  subset of barriers: a perfect score is not WCAG conformance. The detailed
  checklist and WCAG 2.2 criteria live in [the critique](references/critique.md).

## Craft floor

These are floors, not a style menu. A stricter project token in `DESIGN.md`
wins; say when you depart from a floor and why.

| Area | Floor |
| --- | --- |
| Contrast | Body text ≥ 4.5:1, large text ≥ 3:1, meaningful UI boundaries and graphics ≥ 3:1, computed from token values |
| Type | Body ≥ 16px; measure 65–75 characters; display sizes capped around 6rem; tight display tracking floor about −0.04em; more space above a heading than below; tabular numerals in tables |
| Surfaces | Declare elevation once (border or shadow, not both by accident); card radii 12–16px; theme selection, caret, scrollbar, focus ring and underline |
| Layout | Content cap around 1920px; first-screen content visible at 1280×800; check 1440, 1024, 768 and 390 widths; accent used sparsely (about 3–5 placements per viewport); every section earns its space; one signature detail |
| Interaction | Visible focus ring about 2px with 2px offset; targets at least 24×24 CSS px (44×44 recommended); errors next to the action; empty states give one next action; destructive actions use a confirmation with a verb label |
| Motion | Feedback ≤ 200ms; UI transitions under 300ms except modals/drawers/sheets/toasts; never `transition: all` or animate layout properties; see [motion](references/motion.md) |

## Critique before showing

Run [the critique](references/critique.md) against the built result, not against
the intention. When the interface animates, also run the checks in
[the motion rules](references/motion.md). Fix what the critique finds, tag any
remaining finding critical, serious or moderate, then show the result with the
states and the critique outcome.

An automated check is a smoke test. Contrast, hierarchy, and whether the page
says the right thing need a reader, so say plainly which parts you checked and
which you judged. A perfect automated score is not WCAG conformance.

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
- Do not ship a conversion trick built on false urgency, false scarcity,
  confirmshaming, hidden costs, preselection, obstruction or a hard-to-cancel
  flow. Report the mechanism, not the imagined intent.

## Output

- The paths changed, and which states are implemented.
- The critique findings and what was fixed.
- What is unproven: contrast ratios, real device rendering, or copy that is
  still a placeholder.
