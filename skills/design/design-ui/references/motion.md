# Motion

Read this reference when an interface has a transition or animation, before
adding one and again during critique. Animation is a design decision with a
purpose, not decoration that arrives by default. Rules here are
stack-neutral; a stricter motion system in the project wins.

## Does it need to move?

Ask how often the interaction happens and whether the keyboard can trigger it.

| Frequency | Decision |
| --- | --- |
| 100+ times a day, or keyboard-initiated | No animation; change state at once |
| Tens of times a day | Near-imperceptible (≤ 100ms) or instant |
| Occasional | Standard duration and easing allowed |
| Rare or first-time | Bounded delight, still with a reduced-motion fallback |

Name one purpose: feedback, spatial consistency, state indication, softening a
jarring change, explanation, or delight. Delight belongs to the rare tier. If
no purpose survives, delete the animation.

## Timing and easing

| Motion | Easing |
| --- | --- |
| Entering or exiting | Ease-out |
| Moving or morphing position | Ease-in-out |
| Hover, colour, opacity | Ease |
| Continuous or progress | Linear |

Never use `ease-in` for an entrance; it reads as the interface dragging its
feet. Strong curves beat browser defaults; sensible starting points are
`cubic-bezier(0.23, 1, 0.32, 1)` for ease-out, `cubic-bezier(0.77, 0, 0.175, 1)`
for ease-in-out, and `cubic-bezier(0.32, 0.72, 0, 1)` for drawers.

| Element | Duration |
| --- | --- |
| Press or tap feedback | 100–160ms |
| Tooltip, small popover | 125–200ms |
| Dropdown, menu | 150–250ms |
| Modal, drawer, sheet | 200–500ms |
| General UI feedback | ≤ 200ms |

Keep UI transitions under 300ms; modals, drawers, sheets, and toasts are the
documented exceptions. An exit is simpler and faster than its entrance (about
75% of the enter duration) and leaves the way it came in.

## Physicality and sequencing

- Never animate from `scale(0)`; use `scale(0.96)`–`scale(0.97)` with opacity.
  A pressed control may drop to about `0.97`.
- Popovers scale from their trigger (`transform-origin`); modals stay centred.
- For anything a user can trigger rapidly or reverse mid-flight, prefer CSS
  transitions or springs over keyframes. A reversal keeps the last requested
  state instead of snapping through the previous keyframe.
- One authored entrance per container. Stagger 30–80ms, non-uniformly, and never
  block interaction while it runs. Static text and navigation do not animate on
  mount.
- Gate hover motion behind `@media (hover: hover) and (pointer: fine)`.
- Animate the cheapest property that answers the question: transform and
  opacity first, paint only on small isolated surfaces, layout last.

## Reduced motion

`prefers-reduced-motion: reduce` means less and gentler motion, not zero
feedback. Keep opacity or colour changes that carry state, drop movement and
transform transitions, stop looping ambient motion, and keep the state change
visible and announced. Do not blanket-set every animation to `0.01ms`; that can
hide a state change rather than simplify it.

## Performance

- Never use `transition: all`; never animate `width`, `height`, `top`, or
  `left` when transform or opacity can express the change.
- Do not interleave layout reads and writes; batch them, and use FLIP when
  geometry has to change.
- Do not drive animation from `scrollTop` or a scroll-event loop. Use
  IntersectionObserver or scroll/view timelines to pause off-screen work.
- A `requestAnimationFrame` loop has a stop condition. Pause or cancel work
  when the element is hidden or off-screen.
- Do not animate children's transforms through an inherited CSS variable.
- `will-change` is temporary and surgical; remove it once the animation ends.
- Keep animated blur small, about 2–5px with a hard cap near 8px, never
  continuous and never over a large surface.
- Do not migrate animation libraries unless asked. Use view transitions only
  for navigation-level changes.

## Anti-slop audit

Flag these when nothing states a purpose: pulsing indicators; blur everywhere;
hover-scale on every card and button; staggered entrance on every list in view;
bouncy springs on utility actions like dropdowns, toggles, or modals; the same
fade-in on every section; motion on static text or navigation at mount; and
motion gaps where a real state change gives no feedback at all. Count the
offenders, not only the worst one.

## Critique protocol

- Watch a transition at slow speed or frame by frame before trusting it.
- Reverse it mid-flight; the final state must be the requested one.
- Toggle rapidly; the sequence ends in the last state asked for.
- Escape closes a dialog and returns focus to the trigger.
- Test `prefers-reduced-motion`, off-screen pausing, and cumulative layout
  shift.
- State which checks were measured and which judged; with no motion, skip this
  reference and say so.
