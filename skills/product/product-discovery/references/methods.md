# Product discovery methods

Use these templates when the discovery question needs a concrete study,
scoring method or synthesis sheet. Keep the memo short; the decision and the
evidence matter more than the number of fields.

## Study brief

- **Decision and owner:** what decision will change, and who makes it?
- **Question:** one sentence with no solution smuggled in.
- **Role and context:** specific role, workflow, frequency and tooling.
- **Outcome metric:** number, direction and timeframe where possible.
- **Current evidence:** what is known, what is assumed and what is missing.
- **Method:** interviews, observation, diary, survey, log analysis or a mix.
  State why at least two alternatives were rejected.
- **Sample and limits:** how participants will be recruited, sample size,
  window and known bias.
- **Consent and data:** recording, quotes, pseudonyms, storage and retention.
- **Stop rule:** what result would make the team stop or change direction.

## Interview guide

Start with context, then ask for the last real occurrence.

1. "Tell me a little about your work and how you handle X today."
2. "Walk me through the last time you had to do X."
3. "What did you try first? What happened?"
4. "Where did it break or slow down? What did that cost you?"
5. "What did you do instead? Who else was involved?"
6. "What would have made that last occurrence easier?" (after the facts)
7. "Is there anything I should have asked about X?"

Follow-up prompts: "Can you show me?", "What happened next?", "How often does
that happen?", "What did you do about it?". Do not ask "Would you use...?",
"Would you pay...?" or "Don't you think...?"; do not present the proposed
solution before the problem is understood. Keep the participant's words
separate from your interpretation. For a demo reaction, label it an opinion,
not a validation result.

Recruit 5–8 participants who did the task in the last 30 days. If only friends
or synthetic participants are available, label the result as hypothesis
generation and do not treat it as evidence.

## Evidence ledger

| Claim | Type | Source | Date | Confidence | What would change it |
| --- | --- | --- | --- | --- | --- |
| People already pay for a workaround | Fact | P2 invoice, P5 receipt | 2026-11-04 | High | A larger sample showing no spend |
| A reminder card reduces follow-up | Assumption | Team hypothesis | 2026-11-04 | Low | First-click or prototype test |
| People check status on mobile | Observation | P1, P4 | 2026-11-05 | Medium | Log data showing desktop dominance |

Type is fact, observation, assumption or decision. Use pseudonymous ids; keep
the consent record separate from findings.

## Problem validation score

Rate each dimension 1–5 and record the basis for every score. The score starts
a conversation; it does not replace evidence.

| Dimension | 1 | 3 | 5 |
| --- | --- | --- | --- |
| Frequency | Once a year or never | Monthly | Daily or every task |
| Intensity | Annoyance | Costs an hour or a repeat step | Blocks work or loses money |
| Workaround | None; people tolerate it | Manual fix or spreadsheet | Paid tool, hired help or dedicated time |
| Ability to pay | No budget or no decision power | Small discretionary budget | Existing spend or approved budget |

A high total with a low workaround score is a warning: a painful problem
usually produces a workaround. A low frequency with high intensity may matter
for a rare but costly event; report the profile rather than only the total.

Evidence hierarchy for claims: observed behaviour in context > money spent >
time spent > direct quotes > support tickets > survey opinions. A stated
willingness to pay is weak until a payment, deposit or signed commitment
exists.

## Synthesis sheet

1. **Nuggets:** one row per participant and observation. Quote exactly or
   paraphrase; never invent a quote.
2. **Patterns:** group nuggets that describe the same behaviour. Require at
   least three independent data points; name counterexamples.
3. **Insights:** one sentence explaining why the pattern happens. Split a
   compound insight into two.
4. **Strength:** strong (5+ points), moderate (3–4), emerging (2), weak (1).
   Recommendations need moderate or strong evidence; emerging evidence leads
   to a test, not a build decision.
5. **Contradictions and gaps:** list evidence against the pattern and what is
   still unknown.
6. **Recommendation:** smallest next action, owner, metric, threshold and
   expiry date.

Method justification: for a material study, write why at least two other
methods were rejected. Example: "Diary study rejected because the behaviour
happens monthly and we cannot wait a cycle; survey rejected because it would
measure stated preference, not observed workaround." Keep confidence labels on
each finding.

## Prioritization frameworks

Choose the framework that fits the data available; show the basis for each
number. When two frameworks disagree, record the disagreement as a finding.

| Framework | Use when | Required inputs | Watch out for |
| --- | --- | --- | --- |
| ICE | Data is thin and speed matters | Impact, confidence, ease | Confidence becomes a hidden guess if not justified |
| RICE | Reachable market and effort can be estimated | Reach, impact, confidence, effort | False precision; show the arithmetic |
| MoSCoW | Scoping a settled release | Must/Should/Could/Won't with a reason | Not a measure of user value |
| Weighted scoring | Team can agree criteria before scoring | Criteria, weights, evidence | Weights chosen after seeing the winner |
| Kano | Customer research is available | Survey or interviews with adequate sample | Do not invent responses or run on a tiny sample |

Record for every opportunity: evidence tier (`surveyed` or `inferred`), sample
adequacy (small samples are directional, not decisive), assumptions, effort,
risk, outcome metric and the next test. If the data cannot support a score,
return "not enough evidence" rather than a fabricated number. Run a
sensitivity check when stakes are high: change one assumption and see whether
the order changes.

## Discovery memo template

- **Question and decision:** what will be decided, by whom, by when.
- **Scope:** role, workflow, geography and time window.
- **Method and participants:** how recruited, sample size, limitations,
  consent handling.
- **Evidence ledger:** claims with type, source, date and confidence.
- **Patterns and insights:** strength labels, contradictions, gaps.
- **Prioritized opportunities:** framework, scores with basis, evidence tier,
  sensitivity and next test.
- **Recommendation:** one next action, metric, threshold and what would
  overturn it.
- **Out of scope:** pricing, launch, UI design and build decisions handed to
  the owning skills.

## Sources and credit

The method wording here is original synthesis. Concept sources whose rules
informed this skill are credited in `THIRD_PARTY_NOTICES.md` and `README.md`.
Do not paste upstream skill text into this file when extending it.
