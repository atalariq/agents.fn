---
description: Research a question from primary sources and record the evidence
argument-hint: "<question>"
---
Investigate ${@:-the question}.

Scope check first: if the question is about an external system (API, library, spec, product) and the repository has no file that mentions it, say so once and go straight to official docs with `web_search` and `fetch_content`; do not spend calls mapping the repository.

Use local evidence first: `rg`, `ctx search`, and repository files. When external facts are needed, use `pi-web-access` and OpenResearch (`orx discover keyword`, `orx paper`) if available. Prefer primary sources: official docs, source code, specs, and papers. For every claim that matters, record a URL or `file:line`. Separate verified facts from inference. Do not edit code.

Budget: aim for six tool calls. If the primary sources have not answered by then, stop, report what is verified so far, and name the single cheapest next check instead of continuing to dig.

Write the result to the path the user asks for; otherwise answer in chat. End with open questions and the cheapest next check.
