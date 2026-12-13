---
name: ideation
description: Explore and validate ideas before committing to a project. Use when the user wants ideas for what to build, or wants to test whether an idea is worth pursuing. Trigger on "what should I build", "is this idea any good", "help me brainstorm a project", "validate this idea", or when the user has a raw direction but has not committed to it.
argument-hint: "What idea or direction do you want to explore?"
---

# Ideation

Help the user decide what to work on. This skill produces options; it does not
write the plan.

1. **Clarify intent.** Ask one question based on what the user said:
   "What do you want to achieve: earning money, learning, portfolio, or solving
   a personal problem?" or "What problem does this solve, and for whom?"
   **Stop.** Wait for the answer before exploring.
2. **Explore.** Use web search or the repository, not memory. For a software
   idea, check who already does it and whether the space is growing, saturated,
   or dead. For a personal tool, check what the user already has and what it
   costs to keep. Run at least one search before making a saturation or gap
   claim. When the space needs more than one look, fan it out: one read-only
   subagent per angle (who does it, what it costs, whether it is growing), each
   returning a link and a date. You still make the call.
3. **Recommend.** For an open question, suggest two or three concrete
   directions with effort estimates. For a specific idea, assess the problem,
   audience, alternatives, and risks, then give **build**, **pivot**, or
   **skip**. Name the evidence behind the call.
4. **Hand off.** If the user picks a direction, send the options and criteria
   to `decide`. If a decision still has open dependencies, send it to
   `grilling`. Do not start building and do not write the plan here.
