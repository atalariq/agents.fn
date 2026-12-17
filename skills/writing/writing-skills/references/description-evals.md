# Testing a skill description

A description is a trigger, and a trigger can be tested. This is the procedure;
adapt the runner to whichever harness is active.

## 1. Write about twenty queries

Store them as `evals/description.json` in the skill directory.

```json
[
  { "query": "rapikan tulisan laporan ini biar nggak kayak AI", "should_trigger": true },
  { "query": "translate this paragraph into formal Indonesian", "should_trigger": false }
]
```

Half should fire and half should not. Vary the positives:

- **Phrasing** — formal, casual, with a typo, abbreviated.
- **Explicitness** — some name the domain, some describe the need without naming it.
- **Detail** — a terse one-liner next to a long message with paths and backstory.
- **Buried use** — the task the skill addresses sits inside a bigger request.

The negatives decide whether the description is precise, so make them **near
misses**: they share vocabulary with the skill but need something else. "Write a
Python script that reads a CSV and uploads each row to Postgres" shares the word
CSV with a CSV-analysis skill and needs ETL instead. A negative with no keyword
overlap tests nothing.

## 2. Split, and freeze the split

Put roughly 60% in a train set and 40% in a validation set, each keeping the same
mix of positives and negatives. Tune against train only. Validation tells you
whether a change generalises, and it must stay untouched while you tune or it
stops being evidence.

## 3. Run each query three times

Model behaviour is not deterministic, so one run per query is a coin flip. Record
the **trigger rate**: how many of three runs loaded the skill.

A positive passes when its rate is above 0.5. A negative passes when its rate is
below 0.5.

To observe whether the skill fired, use the harness's own evidence: in Pi, the
skill list and the session's skill-activation record. Do not infer it from the
answer's style; a reply can look like the skill ran when it did not.

## 4. Iterate against train failures only

- Positives failing → the description is too narrow. Broaden the scope or add the
  context in which the skill helps.
- Negatives firing → the description is too broad. Say what the skill does **not**
  do, and name the adjacent capability in one clause.

Never paste in the keywords from a failed query. That fits the test, not the
problem. Address the category the query represents.

Five iterations is usually enough. If nothing improves, the queries are wrong —
too easy, too hard, or labelled by wishful thinking.

## 5. Choose by validation, not by recency

The best description is the one with the highest validation pass rate, which is
often not the last one you wrote. Keep the winner, put the queries in the skill
directory so the next edit can re-run them, and state the pass rate in the commit
message.
