# Motion

Load this reference when an interface has a transition or animation, before
adding one and during critique. Motion is a design decision with a purpose, not
default decoration. These are stack-neutral rules; the project's existing
motion system wins when it is stricter.

## Should it animate?

Ask whether the interaction happens often and whether a keyboard triggered it.

| Frequency | Decision |
| --- | --- |
| 100+ times a day, or keyboard-initiated | No animation; change state immediately |
| Tens of times a day | Near-imperceptible (≤ 100ms) or instant |
| Occasional | Standard duration and easing allowed |
| Rare or first-time | Bounded delight; still provide reduced-motion fallback |

Name one purpose: feedback, spatial consistency, state indication, preventing
a jarring change, explanation or delight. Delight belongs to the rare tier.
If no purpose survives, remove the animation.

## Timing and easing

| Motion | Easing |
| --- | --- |
| Entering or exiting | Ease-out |
| Moving or morphing position | Ease-in-out |
| Hover, colour, opacity | Ease |
| Continuous or progress | Linear |

Never use `ease-in` for a UI entrance; it feels like the interface is dragging
its feet. Strong curves work better than browser defaults; useful starting
points are `cubic-bezier(0.23, 1, 0.32, 1)` for ease-out,
`cubic-bezier(0.77, 0, 0.175, 1)` for ease-in-out and
`cubic-bezier(0.32, 0.72, 0, 1)` for drawers.

| Element | Duration |
| --- | --- |
| Press or tap feedback | 100–160ms |
| Tooltip, small popover | 125–200ms |
| Dropdown, menu | 150–250ms |
| Modal, drawer, sheet | 200–500ms |
| General UI feedback | ≤ 200ms |

Keep UI transitions under 300ms; modals, drawers, sheets and toasts are the
documented exceptions. An exit is simpler and faster than its entrance (about
75% of the enter duration) and leaves the way it entered.

## Physicality and sequencing

- Never animate from `scale(0)`; use `scale(0.96)`–`scale(0.97)` with opacity.
  A pressed control may scale to about `0.97`.
- Popovers scale from the trigger (`transform-origin`); modals stay centred.
- Prefer CSS transitions or springs over keyframes for anything the user can
  trigger rapidly or reverse mid-flight. Reversals must preserve the final
  requested state, not snap through the last keyframe.
- One authored entrance per container. Stagger 30–80ms, non-uniform, and never
  block interaction while it runs. Static text and navigation do not need an
  entrance animation on mount.
- Gate hover motion behind `@media (hover: hover) and (pointer: fine)`.
- Animate the least expensive property that answers the question: transform
  and opacity first, paint only on small isolated surfaces, layout last.

## Reduced motion

`prefers-reduced-motion: reduce` means less and gentler motion, not zero
feedback. Keep opacity or colour changes that carry state, remove movement and
transform-based transitions, stop looping ambient motion, and keep the state
change visible and announced. Do not blanket-set every animation to
`0.01ms`; that can hide a state change instead of simplifying it.

## Performance

- Never use `transition: all`; never animate `width`, `height`, `top` or `left`
  when transform or opacity can express the change.
- Do not interleave layout reads and writes; batch reads and writes, use FLIP
  when geometry must change.
- Do not drive animation from `scrollTop` or a scroll-event loop. Use
  IntersectionObserver or scroll/view timelines to pause off-screen work.
- A `requestAnimationFrame` loop must have a stop condition. Pause or cancel
  work when the element is hidden or off-screen.
- Do not animate transforms on children through an inherited CSS variable.
- `will-change` is temporary and surgical; remove it after the animation.
- Keep animated blur small: about 2–5px, hard cap around 8px, never continuous
  or over a large surface.
- Do not migrate animation libraries unless the user asks. Use view
  transitions only for navigation-level changes.

## Anti-slop motion audit

Flag these when they appear without a stated purpose: pulsing indicators;
blur on everything; hover-scale on every card and button; staggered entrance on
every list in view; bouncy springs on utility actions such as dropdowns,
toggles or modals; the same uniform fade-in on every section; motion on static
text or navigation on mount; and motion gaps where a real state change gives
no feedback at all. Count the offenders, not just the worst one.

## Critique protocol

- Inspect a transition at slow speed or frame by frame before trusting it.
- Reverse a transition mid-flight; the final state must be the one asked for.
- Toggle rapidly; a rapid sequence must end in the last state requested.
- Escape closes a dialog and returns focus to the trigger.
- Test `prefers-reduced-motion`, off-screen pausing and cumulative layout
  shift.
- Say which checks were measured and which were judged; if there is no motion,
  skip this reference and say so.
