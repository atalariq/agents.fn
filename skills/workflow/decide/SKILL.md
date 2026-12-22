---
name: decide
description: >-
  Compares named alternatives and picks one with a trade-off analysis. Use when
  the user has two or more concrete options and needs a choice. Trigger on
  "help me decide", "which should I pick", "X vs Y", "compare these options",
  or when a decision blocks the plan.
argument-hint: "What are you deciding between?"
---

# Decide

Pick one option and record why. This skill does not generate new options; use
`propose` for that.

1. **List the real options.** Use the options the user named. If an option is
   vague, name what it would mean in practice before comparing it. Drop any
   option that cannot be built or used in this context.
2. **Ask what matters.** Use the user's criteria. If they have none, use the
   defaults: fit with the current setup, cost, effort, risk, and how easy it is
   to undo. Keep the list short.
3. **Test the leading option.** Make the strongest good-faith case against it
   (the steelman). Name the evidence that would change the choice. If the case
   wins, switch. Do not keep a weak option to look balanced. When the comparison
   rests on facts you do not have, send one read-only subagent per option rather
   than reasoning from memory; a comparison built on guessed prices is a guess
   with a table around it.
4. **Recommend.** One line per option against the criteria, then one choice.
   State the cost you accept and the option you reject. If the evidence is
   missing, say which fact would settle it and who can supply it.
5. **Record the decision.** Write the choice, the criteria, the rejected
   options and why, and the date. Put it in the plan or the project's decision
   record. A decision without a rejected alternative is not a decision yet.
   Without a way to write a file, say the record is unsaved and return it in
   chat; never say a record was written when there is nowhere to write it.

Stop at the recommendation. Do not start implementation or chain into another
skill. For a decision with open dependencies, hand the remaining questions to
`grilling`.

## Gotchas

- A comparison built on guessed prices, versions, or capabilities is a guess
  with a table around it; verify the facts or name them as missing.
- Do not add options the user did not name; `propose` owns generating new ones.
- A recommendation without a rejected alternative is not a decision yet.
