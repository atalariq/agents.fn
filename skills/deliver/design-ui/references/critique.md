# Critique a built interface

Review the thing that exists, not the plan for it. Each item gets a pass, a
finding, or a "needs a person" and nothing else.

## Hierarchy

- Can you tell the primary action within two seconds? Is there exactly one?
- Does the heading order match the reading order? No level skipped for size.
- Is anything emphasized that does not matter? Emphasis spent everywhere is
  emphasis spent nowhere.

## States

- Every state on the list is built, not described.
- Empty states say what to do next instead of reporting emptiness.
- Errors say what happened, what to do, and whether the user's data survived.
- Long content and partial data do not break the layout.

## Text

- Real words in the labels. No placeholder, no "Lorem", no "Button 1".
- The label says the outcome, not the mechanism ("Save and close", not
  "Submit").
- One name per concept, the same name everywhere on the screen.

## Access

- Keyboard reaches everything, in a sensible order, with a visible focus ring.
- Every input has a label tied to it. Placeholder is not a label.
- Interactive targets are large enough to hit without aiming.
- Colour is never the only signal for state.

## Cheap checks to run

| Check | How | Pass |
| --- | --- | --- |
| Contrast | computed from the token values, not the screenshot | body text meets the pair ratio the project uses |
| Heading order | read the document outline | no skipped level, one `h1` |
| Labels | grep the form markup for inputs without an associated label | none |
| Focus | tab through the built page | nothing unreachable, nothing invisible when focused |

The first four need a person. Say which ones you did, and say which ones you
judged rather than measured.

## Interaction, if there is motion

- Reverse a transition mid-flight. A dialog that jumps on cancel was never
  tested, only demoed.
- Toggle rapidly. The final state must be the last one asked for, not the last
  animation frame that won.
- Escape closes and returns focus to where it came from.

If the interface does not animate, skip this section and say so.
