---
name: design-ui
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

The job starts from the request "design the pricing page" and ends with an
interface that has been checked against the project's own rules and the
critique reference, not with a hopeful first draft.

## Before any drawing

1. **Find the contract.** Look for `DESIGN.md` in the project root: colours,
   type scale, spacing, components, and open questions. Without one, read the
   tokens already in the code, propose a `DESIGN.md` from them, and never
   introduce a token the code does not hold.
2. **Code beats brief.** If the request and the code disagree, follow the code,
   note the conflict in one line, and list it under `DESIGN.md` › Open
   questions. A page's own styles never override the token set.
3. **Write the scope down.** For each screen or element, state its job and its
   single next action. When a phrase is ambiguous, pick one plain reading
   ("pricing page = the bakery's price list, not subscription tiers").
   **Confirm the list first** whenever it has more than one item or the request
   is vague. With one clear item, continue.

## Direction and material

- **Check the material you actually have:** real copy, pictures, numbers.
  Anything missing stays missing. Never invent a metric, testimonial, logo,
  case study, or filler label, and do not rewrite a standard interface label to
  fit a theme.
- **Choose one signature.** Name the single detail or composition choice that
  belongs to this product and would not appear in a neighbouring brief. If the
  mirror question ("would the next prompt produce the same combination?") has a
  yes, you have a default rather than a direction.
- **Say what you assumed.** When a dimension is open (mood, density, type
  scale, imagery), name the default you chose so the reader can correct it now
  instead of finding it in review.

## States before pixels

Write the list of states before drawing anything. A screen that only handles
the happy path is half a screen, and the missing half is what review finds
first.

For each screen, cover: empty, loading, error, long or overflowing content,
partial data, and the case that screen exists to handle. Say what the user sees
and what they can do in each. A state you cannot describe is an open product
question: stop and ask.

## Prototype only when a decision needs it

When an expensive interaction question is still open, build a disposable
prototype the maintainer can actually operate. A static sketch answers a visual
question and nothing about what happens across actions and states. Keep the
prototype out of production code, and record which decision it settled with a
pointer to the evidence. If nobody can try it, leave the question open instead
of guessing.

## Build from the system's pieces

- Reuse the components that exist. A new component is justified only when the
  system cannot express the need, and the reason goes into `DESIGN.md`.
- Compose the tokens; never redefine them from a page.
- Semantic markup first, then layout, then decoration. Real text rather than
  lorem ipsum, so the layout holds the length it will really carry.
- Every control works from the keyboard and every input has a visible label.
  That is part of the build, not a finishing pass.

## Tokens and component states

- **Three layers:** primitive palette → semantic roles (`surface`,
  `on-surface`, `primary`, `on-primary`, `container`, `outline`) → component
  usage. A component reads semantic roles and never a raw palette value.
- **Add a role on paper first.** A new component role gets a line in
  `DESIGN.md` with its reason. Never hardcode a value that cannot be
  overridden; expose semantic CSS custom properties and dark-mode overrides
  where the project writes plain CSS.
- **Name every state:** default, hover, focus, active, disabled, loading, and
  the trigger that moves between them. Precedence runs
  `disabled > loading > active > focus > hover > default`.
- **Disabled stays visible:** roughly 0.5 opacity or a system disabled token,
  with `aria-disabled` whenever the control stays in the accessibility tree.
- **Start from accessible primitives.** Use the native element for the role
  and its platform keyboard and focus behaviour; do not re-implement focus or
  keyboard handling by hand. Destructive or irreversible actions ask for
  confirmation in a dialog whose confirm button names the verb.
- **Make components take content and variants.** No deep inheritance chain,
  no fixed style that cannot be overridden, no new component without a reason.

## Accessible by default

- Semantic HTML first; ARIA only where native semantics cannot say it. One
  `h1`, no skipped heading level.
- Every control has an accessible name. An icon-only button carries a label;
  decorative icons are hidden from assistive technology. `tabindex` is never
  above 0.
- A dialog receives focus when it opens, keeps focus while open, closes on
  Escape, and returns focus to its trigger. Form errors link to their field
  with `aria-describedby` and `aria-invalid`; dynamic status is announced with
  `aria-live` and `aria-busy`.
- Never block zoom with `user-scalable=no` or a fixed maximum scale. Never
  block paste. Media is captioned and never autoplays sound.
- Honour `prefers-reduced-motion`. An accessibility tool catches a slice of
  the barriers and nothing more: a perfect score is not WCAG conformance. The
  full checklist and the WCAG 2.2 items sit in
  [the critique](references/critique.md).

## Craft floor

A floor, not a style menu. A stricter token in `DESIGN.md` wins; when you
depart from a floor, say so and why.

| Area | Floor |
| --- | --- |
| Contrast | Body text ≥ 4.5:1, large text ≥ 3:1, meaningful UI boundaries and graphics ≥ 3:1, computed from token values |
| Type | Body ≥ 16px; measure 65–75 characters; display sizes capped around 6rem; tight display tracking floor about −0.04em; more space above a heading than below; tabular numerals in tables |
| Surfaces | Declare elevation once (border or shadow, not both by accident); card radii 12–16px; theme selection, caret, scrollbar, focus ring and underline |
| Layout | Content cap around 1920px; first-screen content visible at 1280×800; check 1440, 1024, 768 and 390 widths; accent used sparsely (about 3–5 placements per viewport); every section earns its space; one signature detail |
| Interaction | Visible focus ring about 2px with 2px offset; targets at least 24×24 CSS px (44×44 recommended); errors next to the action; empty states give one next action; destructive actions use a confirmation with a verb label |
| Motion | Feedback ≤ 200ms; UI transitions under 300ms except modals/drawers/sheets/toasts; never `transition: all` or animate layout properties; see [motion](references/motion.md) |

## Critique before showing

Run [the critique](references/critique.md) against what was built, not against
the plan. If the interface has motion, run
[the motion checks](references/motion.md) too. Fix what the critique returns,
tag whatever remains as critical, serious, or moderate, and show the result
together with the states and the critique outcome.

An automated pass is a smoke test. Contrast, hierarchy, and whether the page
says the right thing need a person reading it, so state which parts you
measured and which you judged.

## Gotchas

- A value read off a screenshot is an estimate; say so or read the token.
- Never make a stop decision on the maintainer's behalf to save a round trip.
  The question costs seconds; a wrong guess costs the rebuild.
- "Make it look better" is not a brief. Name the one job of the screen before
  changing a line of it.
- Adding a state after the build is acceptable; discovering it in review is
  the same work at a higher price.
- The second time you make the same correction, it becomes a `DESIGN.md` rule
  with its reason. Fixing only the screen hands the next screen the same
  correction.
- Test the worst case, not the fixture: the longest plausible label, the empty
  table, a 320px viewport, 200% zoom. A layout that only survives your monitor
  does not survive.
- Never ship a conversion trick built on false urgency, false scarcity,
  confirmshaming, hidden costs, preselection, obstruction, or a hard-to-cancel
  flow. Report the mechanism, not a guess about intent.

## Output

- Paths changed and which states are now implemented.
- Critique findings and what was fixed for each.
- What remains unproven: contrast ratios, real-device rendering, copy that is
  still a placeholder.
