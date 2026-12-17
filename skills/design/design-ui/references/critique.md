# Critique a built interface

Review the thing that exists, not the plan for it. Each item gets a pass, a
finding, or a "needs a person" and nothing else. Tag each finding `critical`
(blocks the task or access), `serious` (causes confusion, loss or an
accessibility barrier) or `moderate` (polish). Review in the order **Value →
Ease of Use → Delight**.

## Value and content

- Does the screen do the job it exists for? Can you tell the primary action
  within two seconds, and is there exactly one?
- Is the content real and honest? No placeholder text, filler labels,
  invented metrics, customers, testimonials, logos or case studies.
- Standard interface copy is not rewritten to fit a theme. One name per
  concept, the same everywhere on the screen.
- Does every section earn its space? Is the page focused on the user's task,
  not on showing off a component library?

## Hierarchy

- Does the heading order match the reading order? No level skipped for size;
  one `h1`.
- Is anything emphasized that does not matter? Emphasis spent everywhere is
  emphasis spent nowhere.
- Are related items grouped closer than unrelated ones, and can you see the
  grouping when the details are blurred (the squint test)?

## States

- Every state on the list is built, not described.
- Empty states say what to do next instead of reporting emptiness; distinguish
  first use, cleared content and no search results.
- Errors say what happened, what to do, and whether the user's data survived;
  they sit next to the action, not in a distant banner.
- Loading, disabled, focus, validation, partial, offline, permission and
  overflow states exist where the product needs them.
- Long content and partial data do not break the layout.

## Text

- Real words in the labels. The label says the outcome, not the mechanism
  ("Save and close", not "Submit").
- Button labels are specific; links describe their destination. No "Click
  here", "OK" for consequential actions, or themed replacement of standard UI
  copy.
- Errors follow `[what happened] + [how to fix]`; destructive confirmations
  name the object and the consequence. Empty states give one next action.
- Read the longest label, a longer translation and the smallest viewport.
  Truncation is a finding unless the full text remains reachable.

## Access

- Keyboard reaches everything in a sensible order with a visible focus ring.
  `tabindex` is never greater than 0. Escape closes a dialog and returns focus
  to its trigger.
- A dialog moves focus inside when opened and traps it while open. An input
  has a visible label tied to it; placeholder is not a label.
- Icon-only controls have an accessible name; decorative icons are hidden from
  assistive technology. Dynamic status uses `aria-live` where appropriate.
- Form errors are linked with `aria-describedby` and `aria-invalid`; required
  fields are announced. Native semantic elements win over ARIA role hacks.
- Interactive targets are at least 24×24 CSS px (44×44 recommended). Colour
  is never the only signal for state; pair it with text, icon or shape.
- Contrast computed from tokens: body text ≥ 4.5:1, large text ≥ 3:1,
  meaningful UI boundaries and graphics ≥ 3:1. Focus indicator ≥ 3:1 against
  its background.
- Zoom and text resize work: 320px width, 200% zoom, no `user-scalable=no`,
  no fixed `maximum-scale=1`, no blocked paste.
- Media has captions; nothing autoplays sound; animation respects
  `prefers-reduced-motion`.
- Check the WCAG 2.2 criteria that often get missed: focus not obscured
  (2.4.11), target size (2.5.8), dragging alternatives (2.5.7), redundant
  entry (3.3.7), accessible authentication (3.3.8), consistent help (3.2.6).
- Automated tools detect only a subset of barriers. A perfect score is not
  WCAG conformance. Say what you measured and what you judged.

## Manipulative design

Report the mechanism, not the imagined intent. Flag:

- false urgency or false scarcity (countdowns that reset, "only 2 left" with
  no stock truth);
- confirmshaming or guilt-tripping in decline options;
- hidden costs, drip pricing or a fake free path;
- preselected options or opt-outs that look like opt-ins;
- hard-to-cancel, obstruction, roach-motel flows or sneaky additions;
- visual interference that makes the decline action hard to see or reach;
- countdowns or distractions that push a decision the user did not ask for.

## Cheap checks to run

| Check | How | Pass |
| --- | --- | --- |
| Contrast | computed from the token values, not the screenshot | body ≥ 4.5:1, large ≥ 3:1, UI/graphics ≥ 3:1 |
| Heading order | read the document outline | no skipped level, one `h1` |
| Labels | grep the form markup for inputs without an associated label | none |
| Names | list buttons and links out of context | every one says its outcome or destination |
| Targets | measure interactive elements in CSS px | ≥ 24×24, 44×44 recommended |
| Focus | tab through the built page | nothing unreachable, nothing invisible when focused |
| Zoom | 320px and 200% zoom | no clipped text, no hidden primary action |
| States | toggle disabled, loading, empty, error and long content | every expected state is present |

Contrast, heading order, labels and target sizes can be measured in markup or
tokens; focus, zoom and states need a person. Say which you did and which you
judged rather than measured.

## Interaction, if there is motion

- Reverse a transition mid-flight. A dialog that jumps on cancel was never
  tested, only demoed.
- Toggle rapidly. The final state must be the last one asked for, not the last
  animation frame that won.
- Escape closes and returns focus to where it came from.
- Check whether the motion should exist at all and run the frequency gate in
  [the motion rules](motion.md); test `prefers-reduced-motion`, off-screen
  pausing and layout shift.

If the interface does not animate, skip this section and say so.
