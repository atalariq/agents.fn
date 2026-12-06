---
name: to-spec
description: >-
  Turns a conversation or idea into a buildable spec with decisions and
  observable acceptance criteria.
---

# Turn an idea into a spec

1. **Ground.** Extract the desired outcome and decisions already made. Point to the task, conversation, and authoritative repo files rather than reprinting them. Separate requirements from assumptions. If an unresolved choice would change behavior, scope, or acceptance, present the decision needed and a recommendation; mark the spec as a draft until resolved.
2. **Design.** Use the repository's decision-record format if available. Cover **Problem** (who needs what and why), **Constraints** (scope, exclusions, compatibility and owner gates), **Alternatives** (viable options and trade-offs), **Decision** (chosen behavior and why, or a labeled proposal), **Consequences** (costs, operational changes and rollback when relevant), and **Acceptance**. For each criterion, give a repository-supported command and working directory or a repeatable manual procedure, plus the expected result. Label checks that still need to be built.
3. **Review.** Read the draft in a separate pass as an implementer who did not hear the conversation. Check whether the decision, boundaries and acceptance cases can be followed from the artifact alone. Fix gaps or name the remaining decision and its owner.

Done when the spec is buildable without re-deciding scope or intended behavior, or is explicitly a draft with its blockers. Return it in chat or at the requested Markdown path.
