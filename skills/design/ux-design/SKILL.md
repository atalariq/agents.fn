---
name: ux-design
description: >-
  Designs the user experience before any visual UI exists. It frames the
  problem, plans or synthesizes user research, maps information architecture
  and flows, drafts low-fidelity wireframes, and validates a prototype before
  handing off to design-ui. Use for "design the flow", "user journey",
  "wireframe", "information architecture", "UX research plan", "design
  thinking", "rancang alur", or "bikin wireframe". Not for building the
  finished visual screen (use design-ui), a fundable market brief (use
  product-brief), or code implementation.
---

# Design UX

Turns a rough feature idea into an evidence-backed experience plan: who it is
for, what problem it solves, how the information and steps fit together, what
the low-fidelity screen needs, and what still has to be tested. The output is a
handoff to `design-ui`, not a finished interface.

AI may help generate drafts in the ideation and prototype stages. Treat every
draft as material to curate against evidence, correct for consistency and
accessibility, and complete with context a person supplies. The person owns the
final direction.

## Boundaries

- `design-ui` owns the finished visual screen, `DESIGN.md` tokens, code and the
  final critique. Do not restyle a wireframe into a finished product here.
- `product-brief` owns the business case, pricing, market and go-to-market.
- `research` owns cited external research. `grilling` settles open decisions.
- `prose-id` owns final Indonesian interface copy; this skill decides what a
  state needs to say, not the wording of every label.

## Choose the gate

Find the earliest gate that is still unresolved and start there. Do not repeat
a settled gate without new evidence.

1. **Frame** — the user, problem, context and success signal are clear.
2. **Research** — evidence exists or a research plan is written.
3. **IA and flows** — the structure and paths are mapped.
4. **Wireframe** — low-fidelity screens exist for the main and edge cases.
5. **Prototype and validate** — an open interaction question is tested.
6. **Human gate and handoff** — a person confirms the direction and `design-ui`
   receives a complete brief.

If the request spans several screens, a new product area, or has no clear
outcome, confirm the scope in one short list before going deep. If the request
is one clear step, continue without asking.

## Frame

Write the frame before proposing screens.

- **Who and where:** the person, their context (device, urgency, expertise,
  first visit or daily use), what they feel when they arrive, and what they
  want to finish.
- **Current workaround:** what they do today, including doing nothing. A
  painful problem has a workaround; no workaround is a warning sign.
- **Problem statement:** one or two sentences linking the person, the obstacle
  and the outcome they need. Separate facts from assumptions.
- **Evidence ledger:** a short table with claim, evidence, source/date, and
  confidence. Mark what came from an interview, an observation, a document or
  a guess. An assumption is not a finding.
- **Success signal:** what observable change would show the experience works,
  with a metric and threshold where one exists.
- **Constraints and risks:** platform, existing system, content, time, legal,
  accessibility and data limits. Rank assumptions by impact and risk; the top
  one should be tested before a costly build.
- **Out of scope:** name what this flow will not solve.

Use `product-brief` when the open question is whether the product is worth
building or how it makes money. Use `grilling` when a costly decision needs
consensus. Use `research` when a claim needs an external primary source.

## Research

Research exists to replace guesses with evidence from the people who will use
the experience. Plan the smallest study that tests the riskiest assumption.

- **Interviews:** 5–8 participants who match the target; 45–60 minutes; ask
  about the last time they did the task, what they tried, what broke, what it
  cost them and what they did next. Never ask "would you use this?" or "how
  much would you pay?" Ask past behaviour, not future intent.
- **Usability tests:** 5 participants on realistic tasks. Record task
  success, time on task, errors, first-click accuracy and where they get
  stuck. Do not ask them what they like; watch what they can do.
- **IA validation:** open card sort to learn the user's vocabulary, closed
  card sort or tree test to test a proposed structure, and first-click tests
  to test starting paths.
- **Surveys:** only after the questions and response options are stable;
  report sample size, drop-off and wording limits.
- **Consent and privacy:** ask before recording or quoting; keep identity
  separate from findings, redact quotes, and do not put participant data in a
  public repository. Synthetic participants can generate hypotheses, never
  evidence.
- **Synthesis:** turn raw data into atomic nuggets, group patterns that appear
  in three or more data points, write insights that explain why, and propose
  recommendations with a confidence label. Flag contradictions instead of
  smoothing them away. Never expose a quote that was not said, a participant
  who was not interviewed, or a test that was not run.
- **If research is unavailable:** say so. List the assumptions that move
  forward without evidence and the evidence that would overturn them.

## Information architecture and flows

Structure the content so the user can find and complete the job in their own
vocabulary.

- **Four IA systems:** organization (how content groups), labeling (what the
  user calls it), navigation (how they move and know where they are), and
  search (what happens when they look for something). Name the scheme you use
  and make labels consistent across all four.
- **Depth and breadth:** prefer broad and shallow, about three to four levels
  deep and five to nine siblings at a level. Do not split content for the
  org chart; navigation should read like the user's task list.
- **Wayfinding:** visible location for the active item, breadcrumbs where
  depth exists, meaningful URLs where the platform has them, and states for
  missing, loading, empty and zero-result pages. Search must offer a way out
  when it returns nothing.
- **Sitemap:** pages and sections as a parent–child tree, with global access
  routes (home, search, settings, help) and auth-only pages marked. Every
  required feature from the brief must have a home, or be marked as an open
  question.
- **User flow:** from the entry point to the goal. Show the main path,
  decision points, possible branches, validation failures, cancel/back paths,
  permission states and dead ends that recover somewhere useful. Use one
  notation consistently: rectangle for a screen or step, diamond for a
  decision, arrow for a transition. List the screens and annotate each with
  the requirement or job it serves.
- **One primary action per screen.** If two actions compete, decide which is
  the goal of that screen and demote the other (secondary or link).
- **Scope discipline:** do not invent features outside the brief or add
  screens just to fill a template. Mark ambiguous requirements "needs
  confirmation" instead of guessing.

## Low-fidelity wireframe

A wireframe is a blueprint for structure and hierarchy, not a visual design.

1. **Displacement check:** state that this is disposable blueprint work.
   No colour, final typography, icons or polish. If the question is visual,
   hand it to `design-ui` after the structure is settled.
2. **Content inventory:** list primary content, navigation, actions, chrome,
   and the empty/loading/error states each screen must carry. Separate
   priority from optional detail.
3. **Task and scanning pattern:** the page should make the user's main task
   obvious at a glance. Choose the layout from the task (scan, compare,
   process, browse) rather than a default card grid.
4. **Grid:** use a simple column grid (12 columns is a useful mental model)
   and flexible widths. Never fix a button or text block to a width that
   breaks on a longer label or narrower viewport.
5. **Hierarchy:** one primary action per screen or zone, at most one or two
   button-level actions; everything else is secondary or a link. Use clear
   heading levels and grouping instead of decoration to show order.
6. **Spacing:** use a 4/8 point spacing scale; container padding should be at
   least the gap between children, and related items should sit closer than
   unrelated ones. Keep vertical rhythm consistent.
7. **Rhythm check:** squint at the screen. Can you still see the primary
   action, the main content and the grouping? If every block has equal weight,
   fix the hierarchy.
8. **Annotate:** every important element points to the brief or user need it
   solves. Include frames for empty, loading, error, permission and long
   content where relevant. A screen without its edge states is unfinished.

Wireframes can be simple markdown/ASCII sketches, a plain linear layout or
unstyled semantic HTML. Do not build styled components, choose a palette or
copy a finished UI from a screenshot.

## Prototype and validate

Build a prototype only when a costly interaction decision is still open. A
prototype is authorized, disposable and kept out of production code. Record
the decision it settled and the evidence produced.

- Match prototype fidelity to the question: paper or wireframe for flow and
  structure, clickable for interaction, never polish for a question that
  needs less.
- Test with 5 users or the closest available proxies. Give realistic prompts
  and content, not hypothetical opinions. Observe, do not lead.
- Check the extremes: 320px width, 200% zoom, long translated labels, empty
  and huge data, slow network, error state, keyboard-only use, and RTL where
  the product supports it.
- Record what each participant did, where they struggled and what changed.
  Keep unresolved questions open when nobody could test them.
- Separate a design decision that is settled by evidence from one that is
  still a guess. Do not present a preference as a test result.

## Human gate and handoff

Before handoff, a person must confirm the direction. Make the choice visible
instead of burying it in a mockup.

- Present the problem, the evidence, two or three materially different
  directions when the choice matters, the trade-offs and your recommendation.
  Let the person select or correct; treat their pick as the locked direction.
- Record corrections as rules with their reason so the next screen does not
  repeat the mistake. Reopen a settled choice only when named evidence
  challenges it.
- Curate AI drafts against the evidence; correct inconsistencies,
  accessibility and factual errors; intervene with context the model did not
  have. Do not present raw AI output as research or as a decided design.
- Hand off to `design-ui` with: problem and audience, success signal, evidence
  links and remaining assumptions, sitemap and user flow, wireframes and state
  list, visual constraints and open questions. `design-ui` owns the visual
  tokens, code and critique after that point.
- Stop at the confirmed outcome. Do not build the interface or write final
  copy unless the user asked for that next step.

## References

Load [the methods reference](references/methods.md) when planning interviews
or synthesis, mapping IA and flows, reviewing wireframes, or running
validation. It contains the checklists and compact templates; do not open it
for a one-line answer already covered here.

## Gotchas

- Jumping to a polished screen skips the evidence and the flow. That is a
  `design-ui` job after the gates above.
- A flow with only the happy path is incomplete. Check error, back, cancel,
  permission, empty and dead-end recovery.
- A best practice is a hypothesis, not evidence about this audience. Say
  where it came from.
- Do not ask one question per turn when several independent questions can be
  answered together; use `grilling` for a branching decision, not an
  interrogation over routine work.
- A wireframe with final colours and typography invites subjective feedback
  too early. Keep it low fidelity until the structure is agreed.
- A person's opinion is not a usability test. Separate preference, evidence
  and assumption in the report.
- If there is no user access, say what is unknown and list the cheapest test;
  do not invent research to make the story feel complete.

## Output

- The gates reached, the artifacts produced (frame, evidence ledger, IA/flow,
  wireframe, validation notes) and where they live.
- Decisions made or locked by a person, rejected alternatives and open
  questions.
- What was observed versus inferred, what is untested, and the handoff brief
  for `design-ui`.
