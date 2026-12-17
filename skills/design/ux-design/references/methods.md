# UX methods and checklists

Load this reference when the skill needs a concrete template for research,
synthesis, IA, wireframes or validation. Keep artifacts short; the goal is a
decision, not documentation volume.

## Evidence ledger

Use one row per claim. Keep facts and guesses visibly separate.

| Claim | Type | Source and date | Confidence | What would change it |
| --- | --- | --- | --- | --- |
| People retype receipts from email | Interview | P3, 2026-11-04 | Medium | A larger sample showing another workflow |
| A summary card saves a step | Assumption | Team guess | Low | First-click test against the current flow |
| Search is used before navigation | Observation | Session 12, 2026-11-06 | Medium | Tree test showing category browsing first |

Type is `Fact`, `Observation`, `Assumption` or `Decision`. Quote only words
that were actually said; paraphrase the rest and keep the participant id
pseudonymous.

## Interview plan

- **Recruit:** 5–8 people who match the target and have done the task in the
  last 30 days. Include one or two edge users if the risk is at the edge.
- **Warm-up:** explain consent, recording and how findings will be used; no
  selling and no leading.
- **Core questions:** ask for the last real occurrence. "Walk me through the
  last time you did X." "What did you do just before that?" "What broke?"
  "What did you do instead?" "What did it cost you?" Then ask why and what
  they would have needed.
- **Avoid:** "Would you use this?", "Would you pay?", "Don't you think this
  is useful?", "Imagine that...", and demonstrating a solution before the
  problem is understood.
- **Close:** ask what we did not ask and who else to talk to. Record time,
  role, context, consent and notes within 24 hours.
- **Synthesis input:** one nugget per observation with participant id. Do not
  merge two participants into one unnamed "user".

## Synthesis ladder

1. **Nugget:** one observable fact or quote from one participant.
2. **Pattern:** the same behaviour in at least three data points. Name the
   counterexample.
3. **Insight:** why the pattern happens, in one sentence. Separate why from
   what.
4. **Recommendation:** the smallest change or test that follows. Mark it
   `Strong`, `Moderate` or `Emerging`; a weak or single-source pattern cannot
   carry a recommendation.
5. **Contradiction:** list evidence that points the other way instead of
   deleting it. Note what would resolve the contradiction.

Synthetic participants and AI role-play are hypothesis generators only. Label
them and never count them as research evidence.

## Information architecture checklist

- Organization: is the scheme by task, topic, audience, chronology or
  alphabet? Say which and why. Avoid mixing schemes at one level.
- Labeling: use the words participants use, not internal names. Keep one
  name per concept. Check that labels still make sense out of context.
- Navigation: global, local, contextual and utility navigation have clear
  jobs; active state and current location are visible; breadcrumbs exist
  where depth needs them; URLs are meaningful where applicable.
- Search: entry point is clear; empty query, zero results and partial query
  each have a next action; results show why they matched.
- Structure: target three to four levels deep and five to nine siblings per
  level. Count depth and breadth; if a branch is deeper, check whether it is
  really two tasks.
- Content model: list each content type, its fields, owner and where it
  appears. A page with no content owner will ship empty.
- Coverage: every required feature in the brief has a home, or is listed as
  an open question with an owner.

### Flow notation

Use consistently: rectangle = screen or step, diamond = decision, arrow =
transition, label on the arrow = action or condition. Show entry points, the
main path, branches, validation errors, cancel/back, permission states and
dead-end recovery. A flow that never returns from an error is unfinished.

## Wireframe review checklist

- Displacement: no colour, final typography or decorated components.
- Content inventory: primary content, secondary content, navigation, actions,
  chrome and the empty/loading/error states are listed.
- Scan pattern: the layout follows the task; the primary action is visible
  within two seconds and is unique on the screen.
- Grid: flexible columns; no fixed width that breaks a longer label; container
  and spacing follow the 4/8 point scale.
- Hierarchy: one primary action per screen or zone; at most one or two button
  level actions; everything else is secondary or a link; headings follow a
  logical order.
- Spacing: related items are closer than unrelated ones; container padding is
  at least the child gap.
- Rhythm: squint test — the primary action, main content and grouping remain
  visible when details blur. Equal-weight blocks need hierarchy work.
- Coverage: empty, loading, error, permission, long-content and partial-data
  frames are included where relevant.
- Traceability: each important element points to a requirement or user need;
  no feature appears only because a template had room.

## Validation plan

- **Question:** write the one costly decision the prototype must settle.
- **Fidelity:** paper or wireframe for structure and flow; clickable for
  interaction; final visual only when the question is visual and the visual
  direction is already locked by `design-ui`.
- **Participants:** 5 representative users per round; include at least one
  unfamiliar with the product.
- **Tasks:** realistic goal prompts without naming the UI control or path.
  Start with the user's goal, not "click the blue button".
- **Measures:** task success, time on task, error count, first-click accuracy,
  zero-result rate, pogo-sticking and the place a participant stops. Add a
  think-aloud note only if it does not distract.
- **Extremes:** 320px width, 200% zoom, long translation, empty and huge data,
  slow network, error state, keyboard-only and RTL where supported.
- **Report:** per participant what happened, what the prototype failed to
  explain, what changed, what stays open, and the decision it settled. Do not
  average away a blocking failure.

## Human gate and handoff checklist

- The person saw the evidence, alternatives, trade-offs and recommendation.
- The selected direction is named; rejected alternatives have a one-line
  reason.
- Corrections are recorded as rules with their reason.
- Open questions and assumptions that remain are listed with owners.
- The handoff to `design-ui` includes problem, audience, success signal,
  evidence links, sitemap/flow, wireframes, state list, constraints and open
  questions.
- AI drafts are labelled as drafts; a person curated, corrected and completed
  them before handoff.

## Sources and credit

The method wording here is original synthesis. Concept sources whose rules
informed this skill are credited in `THIRD_PARTY_NOTICES.md` and `README.md`.
Do not paste upstream skill text into this file when extending it.
