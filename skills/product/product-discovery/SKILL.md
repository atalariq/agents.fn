---
name: product-discovery
description: >-
  Runs product discovery before a product brief. It plans and synthesizes user
  interviews, validates whether a problem is worth solving, and prioritizes
  opportunities with a defensible framework. Use for "user interview",
  "problem validation", "validate this problem", "research synthesis",
  "prioritization", "RICE/ICE/Kano", "wawancara pengguna", or "validasi
  masalah". Not for a fundable business brief or pricing (use product-brief),
  UX flow and usability research (use ux-design), or choosing between named
  options (use decide).
---

# Product discovery

Turns opinions about a problem into evidence a team can act on: who has the
problem, how painful it is, what they do today, what they would change, and
which opportunity deserves attention first. It ends with a discovery memo and a
recommended next test, not a finished product or a business brief.

## Boundaries

- `product-brief` owns the fundable brief, pricing hypothesis, market wedge and
  go-to-market. Hand it the validated problem and evidence.
- `ux-design` owns flow, information architecture, wireframes and usability
  testing. Discovery is about the problem and its priority; it does not design
  the interface.
- `grilling` owns a branching decision interview; `decide` compares named
  options. Discovery supplies the evidence they use.
- Do not invent interviews, quotes, usage numbers or willingness to pay. If
  evidence is missing, mark it as an assumption and name the cheapest study.

## 1. Bound the question

Discovery starts with one uncertainty, not "research the market".

- Name the decision the evidence will support and who makes it. A question
  about whether to build something needs different evidence from pricing it.
- Name the role precisely: "freelance illustrators who invoice clients monthly"
  beats "users" or "SMBs".
- State the outcome you are trying to move with a number, direction and
  timeframe where possible. "Reduce invoice follow-up time" is incomplete;
  "cut monthly invoicing from 90 to 30 minutes within one cycle" can be tested.
- Check the framing: are you smuggling a solution into the question, missing a
  success metric, or bundling three features into one programme?
- Write assumptions as assumptions. Do not let a feature request become a
  validated problem by being repeated in a planning meeting.

## 2. Interview users

The goal is evidence about real behaviour, not permission or praise.

- **Recruit 5–8 participants** who match the target and have done the task in
  the last 30 days. Include edge users if that is where the risk lives. Record
  how they were recruited and what incentive they received.
- **Consent first.** Ask before recording or quoting; keep identity separate
  from findings; use pseudonymous ids; redact sensitive details. Never put
  participant data in a public repository.
- **Ask about the last real time:** "Walk me through the last time you did X."
  "What happened just before that?" "What did you try?" "What broke?" "What did
  it cost you in time or money?" "What did you do next?" Then ask what they
  needed.
- **Never ask hypothetical or leading questions:** "Would you use this?",
  "Would you pay for this?", "Don't you think this would help?", "Imagine
  you...". Fix the question by returning to the last real occurrence.
- **Look for advancement, not enthusiasm.** A participant who already spends
  time, money or a workaround is signal. Compliments are not evidence.
- **Do not pitch during the interview.** Show a solution only after the problem
  is understood, and label reactions to a mock as opinions, not validation.
- **Synthetic participants** and role-play can generate hypotheses only. Label
  them and never count them as interviews.
- **Write notes within 24 hours.** Keep the participant's words, the context
  and your inference in separate columns.

## 3. Validate the problem

A problem is worth prioritising when it is frequent, intense and costly
enough that people already work around it.

- **Evidence hierarchy:** observed behaviour in context > money spent > time
  spent > direct quotes > support tickets > survey opinions. A stated
  willingness to pay is weak until someone actually pays or commits.
- **Score it:** rate frequency, intensity, existing workarounds and ability to
  pay 1–5. A low workaround or low frequency score weakens the case; strong
  problems usually show both high frequency and a costly workaround.
- **Triangulate:** support each material claim with at least two independent
  sources or evidence types. Name contradictions instead of smoothing them
  over.
- **Record an evidence ledger:** claim, type (fact, observation, assumption,
  decision), source and date, confidence, what would change it.
- **No workaround test:** if nobody does anything about the problem today, ask
  whether it is painful enough to solve. Sometimes the answer is that the
  problem is tolerated or not important yet.
- **Limits:** say what sample, method and time window cannot tell you.

## 4. Synthesize

Turn raw notes into a short chain of reasoning that the team can challenge.

1. **Nuggets:** one observation or quote per participant, with a pseudonymous
   id.
2. **Patterns:** the same behaviour in at least three data points. Note
   counterexamples and contradictions.
3. **Insights:** why the pattern happens, in one sentence. Explain the cause,
   not just restate the pattern.
4. **Recommendations:** the smallest change or test that follows. Mark
   evidence strength—strong (five or more supporting points), moderate (three
   or four), emerging (two), weak (one). Do not make a recommendation on weak
   or emerging evidence.
5. **Method justification:** record why two or more alternative methods or
   frameworks were rejected; a method choice with no rejected alternative is a
   guess.

Synthetic participants, surveys with leading options and unverified anecdotes
stay in a separate "hypotheses" section.

## 5. Prioritize opportunities

Choose the framework from the data available and the decision type; do not
default to one scoring table for everything.

- **ICE** (impact, confidence, ease) is the fallback when data is thin; make
  the assumptions explicit and lower confidence when the basis is opinion.
- **RICE** (reach, impact, confidence, effort) needs reachable market and
  effort estimates; show the numbers behind the score.
- **MoSCoW** is for scoping a settled release; it is not evidence of value.
- **Weighted scoring** works when the team agrees criteria and weights before
  scoring. Show the weights and test whether a different weighting changes the
  order.
- **Kano** requires customer research and a sufficient sample; do not run it
  on invented responses.
- When two frameworks disagree, that divergence is a finding. Report it
  instead of averaging it away. Never fabricate a score to fill a matrix.
- Tag evidence as surveyed or inferred, and mark sample adequacy (small
  samples are directional, not decisive). Rank opportunities, not a feature
  wish list; tie each to the outcome metric, effort, risk and the next test.
- If the data cannot support a numeric score, say so and rank by the explicit
  evidence, or run the cheapest study first.

## 6. Output

Write a discovery memo that a busy teammate can challenge:

- the question, decision, role, outcome metric and scope;
- method and participants, including limitations and consent handling;
- evidence ledger with sources, dates, types and confidence;
- patterns and insights with strength labels, contradictions and what remains
  unknown;
- prioritised opportunities with framework, assumptions, evidence tier and
  sensitivity;
- the recommended next test, its metric and threshold, and what would overturn
  the recommendation.

Hand the validated problem to `product-brief` for a fundable brief, to
`grilling` for an open decision, or to `decide` for named alternatives. Do not
price, launch or build from this skill alone.

## References

Load [the methods reference](references/methods.md) when planning interviews,
scoring problem evidence, running synthesis or choosing a prioritization
framework. It contains compact templates and score tables; do not load it for a
quick answer already covered here.

## Gotchas

- Enthusiasm from friends or colleagues is not demand. Ask what they spent or
  did, not whether they liked the idea.
- A survey question with a leading option manufactures its own evidence.
- A quoted sentence without context can support two opposite conclusions. Keep
  the question and the behaviour around the quote.
- Never average a critical failure into a score; one participant blocked by a
  flow matters more than ten mild positives.
- A prioritization matrix with invented reach or confidence numbers is
  decoration. Show the basis or refuse the score.
- Do not let the loudest stakeholder rewrite a pattern; report the evidence
  and the disagreement.
- A discovery memo is not a product brief and not a design spec. Stop at the
  recommendation unless the user asks for the next artifact.
