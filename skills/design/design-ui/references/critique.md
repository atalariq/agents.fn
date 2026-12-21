# Critique a built interface

Judge what exists, not what was planned. Every item gets one of three marks:
pass, a finding, or "needs a person". Tag each finding `critical` (blocks the
task or access), `serious` (causes confusion, loss, or an accessibility
barrier), or `moderate` (polish). Work in the order **Value → Ease of Use →
Delight**.

## Value and content

- Does the screen do its job? Can a reader find the primary action within two
  seconds, and is there exactly one?
- Is the content real? No placeholder copy, filler labels, invented numbers,
  customers, testimonials, logos, or case studies.
- Standard interface copy stays standard; a theme is no reason to rename it.
  One name per concept, everywhere on the screen.
- Does every section earn its space, and is the page serving the reader's task
  rather than showing off a component library?

## Hierarchy

- Does the heading outline match reading order, with no level skipped for
  visual size and one `h1`?
- Is anything emphasised that does not matter? Emphasis everywhere is emphasis
  nowhere.
- Do related items sit closer than unrelated ones, and does the grouping
  survive the squint test?

## States

- Every listed state is built, not described.
- Empty states name the next step instead of reporting emptiness, and first
  use, cleared content, and zero search results read differently.
- Errors state what happened, what to do, and whether the data survived; they
  sit beside the action, not in a banner across the page.
- Loading, disabled, focus, validation, partial, offline, permission, and
  overflow states exist wherever the product needs them.
- Long content and partial data do not break the layout.

## Text

- Labels name the outcome, not the mechanism ("Save and close", not "Submit").
- Button labels are specific and link text names its destination. No "Click
  here", no "OK" for a consequential action, no themed replacement for a
  standard label.
- Errors read as `[what happened] + [how to fix]`; a destructive confirmation
  names the object and the consequence; an empty state offers one next action.
- Try the longest label, a longer translation, and the smallest viewport.
  Truncation is a finding unless the full text stays reachable.

## Access

- The keyboard reaches everything in a sensible order, with a visible focus
  ring. `tabindex` never exceeds 0. Escape closes a dialog and returns focus to
  its trigger.
- A dialog takes focus when it opens and traps it while open. Every input has
  a visible label tied to it; a placeholder is not a label.
- Icon-only controls have an accessible name; decorative icons are hidden from
  assistive technology. Dynamic status uses `aria-live` where it applies.
- Form errors link to their field with `aria-describedby` and `aria-invalid`,
  and required fields are announced. Native elements beat ARIA role patches.
- Targets are at least 24×24 CSS px (44×44 recommended). Colour is never the
  only state signal; pair it with text, icon, or shape.
- Contrast from token values: body text ≥ 4.5:1, large text ≥ 3:1, meaningful
  UI boundaries and graphics ≥ 3:1, focus indicator ≥ 3:1 against its
  background.
- Zoom and text resize hold: 320px width, 200% zoom, no `user-scalable=no`, no
  fixed `maximum-scale=1`, no blocked paste.
- Media carries captions, nothing autoplays sound, and animation respects
  `prefers-reduced-motion`.
- Check the WCAG 2.2 items that are usually missed: focus not obscured
  (2.4.11), target size (2.5.8), dragging alternatives (2.5.7), redundant
  entry (3.3.7), accessible authentication (3.3.8), consistent help (3.2.6).
- Automated tools catch a subset of barriers. A perfect score is not WCAG
  conformance. Say what you measured and what you judged.

## Manipulative design

Describe the mechanism, not an imagined intent. Flag:

- false urgency or false scarcity, such as countdowns that reset or "only 2
  left" with no stock truth;
- confirmshaming or guilt in the decline option;
- hidden costs, drip pricing, or a free path that is not free;
- preselected options, or an opt-out dressed as an opt-in;
- hard-to-cancel flows, obstruction, roach-motel patterns, sneaky additions;
- visual interference that makes the decline action hard to see or reach;
- countdowns or distractions pushing a decision the reader never asked for.

## Cheap checks

| Check | How | Pass |
| --- | --- | --- |
| Contrast | Compute from the token values, not a screenshot | body ≥ 4.5:1, large ≥ 3:1, UI and graphics ≥ 3:1 |
| Heading order | Read the document outline | no skipped level, one `h1` |
| Labels | Grep the form markup for inputs with no associated label | none |
| Names | List buttons and links out of context | each states its outcome or destination |
| Targets | Measure interactive elements in CSS px | ≥ 24×24, 44×44 recommended |
| Focus | Tab through the built page | nothing unreachable, nothing invisible while focused |
| Zoom | 320px and 200% zoom | no clipped text, no hidden primary action |
| States | Toggle disabled, loading, empty, error, and long content | every expected state is there |

Contrast, heading order, labels, and target sizes can be measured from markup
or tokens. Focus, zoom, and states need a person. Say which you did and which
you judged rather than measured.

## Interaction, when there is motion

- Reverse a transition mid-flight. A dialog that jumps on cancel was demoed,
  never tested.
- Toggle fast. The final state must be the one requested last, not the last
  frame that happened to win.
- Escape closes and returns focus where it came from.
- Ask whether the motion should exist at all, and apply the frequency test in
  [the motion rules](motion.md); then check `prefers-reduced-motion`,
  off-screen pausing, and layout shift.

An interface with no animation skips this section; say so.
