// Minimalist workflow pitch deck for a small team.
// Compile locally with: typst compile docs/workflow-deck.typ
// Tooling is intentionally not pinned or packaged in this repository.

// Wana Sietch Light (palette/wana-light.json in atalariq/wana): canonical tokens only.
#let ink = rgb("#1f1915") // text
#let paper = rgb("#f4f0e7") // bg
#let card = rgb("#e6e1d7") // surface
#let accent = rgb("#9b540e") // orange, the accent
#let accent-soft = rgb("#dcd7cd") // overlay
#let muted = rgb("#625d56") // muted
#let rule = rgb("#ccc6bd") // border
#let warm = rgb("#ece7de") // bgDim
#let mono = "Fira Code"

#set page(
  width: 24cm,
  height: 13.5cm,
  margin: (x: 1.45cm, top: 1.15cm, bottom: 1.1cm),
  fill: paper,
  footer: context [
    #set text(size: 8pt, fill: muted)
    #h(1fr)#text(font: mono)[agents.fn · workflow deck]#h(10pt)#counter(page).display("1 / 1", both: true)
  ],
)
#set text(font: "Inter", size: 11.5pt, fill: ink, lang: "en")
#set par(leading: 0.55em, spacing: 0.7em)

#let slide-head(kicker, title) = {
  text(size: 8pt, weight: "bold", fill: accent, tracking: 0.1em)[#kicker]
  v(3pt)
  text(size: 22pt, weight: "bold", fill: ink)[#title]
  v(7pt)
  line(length: 100%, stroke: 0.8pt + rule)
  v(9pt)
}

#let point(no, title, body) = block(
  width: 100%,
  fill: card,
  stroke: 0.5pt + rule,
  inset: 10pt,
  radius: 3pt,
)[
  #text(size: 8.5pt, weight: "bold", fill: accent, font: mono)[#no]
  #v(2pt)
  #text(size: 11.5pt, weight: "bold")[#title]
  #v(4pt)
  #text(size: 9.8pt, fill: muted)[#body]
]

#let stage(question, skill, body) = block(
  width: 100%,
  fill: card,
  stroke: 0.5pt + rule,
  inset: 8pt,
  radius: 3pt,
)[
  #text(size: 8.2pt, fill: muted, style: "italic")[#question]
  #v(3pt)
  #text(size: 9.8pt, fill: accent, font: mono, weight: "bold")[#skill]
  #v(2pt)
  #text(size: 8.7pt)[#body]
]

#let note(title, body) = block(
  width: 100%,
  fill: card,
  stroke: 0.5pt + rule,
  inset: 9pt,
  radius: 3pt,
)[
  #text(size: 9.5pt, weight: "bold", fill: accent)[#title]
  #v(3pt)
  #text(size: 9pt)[#body]
]

// ---------------------------------------------------------------- 1. Cover
#v(1.6cm)
#text(size: 9pt, weight: "bold", fill: accent, tracking: 0.12em)[A WORKING NOTE]
#v(12pt)
#text(size: 34pt, weight: "bold", fill: ink)[
  Work that survives \
  the conversation
]
#v(14pt)
#text(size: 15pt, fill: muted)[
  A portable agent workflow for small teams, with a solo mode.
]
#v(1fr)
#text(size: 10pt, fill: muted)[
  One loop · one record · evidence over status
]
#pagebreak()

// ---------------------------------------------------------------- 2. Problem
#slide-head[THE PROBLEM][The work is scattered]
#grid(
  columns: (1fr, 1fr, 1fr),
  column-gutter: 11pt,
  point("01", "Decisions live in chat", "Why it changed and what was agreed sit in threads and screenshots."),
  point("02", "Three tools, three memories", "One queue, one doc, one pull request. Nobody knows which is current."),
  point("03", "Done is a claim", "Review and status lean on memory. Proof is missing."),
)
#v(14pt)
#block(width: 100%, fill: accent-soft, inset: 11pt, radius: 3pt)[
  #text(size: 11.5pt, weight: "bold", fill: accent)[
    One shared record. One path from request to proof.
  ]
]
#pagebreak()

// ---------------------------------------------------------------- 3. Loop
#slide-head[THE LOOP][One loop, any tool]
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  column-gutter: 8pt,
  row-gutter: 8pt,
  stage("What is the ask?", "triage", "Brief: scope, acceptance, actions."),
  stage("What are we solving?", "propose · grilling", "Batch independent decisions."),
  stage("Who writes what?", "writing-plans · to-spec", "One writer per path. Proof named."),
  stage("Build it", "implement · tdd", "Smallest change. Tests for risky logic."),
  stage("Does it work?", "verify", "Run the real entry point. Record it."),
  stage("Is it right?", "review-diff", "Fresh eyes. Concrete cases."),
  stage("Can it land?", "ship · handoff-write", "Stop at authority. Record next step."),
  note("Rule of the road", "Tracker holds state. Repo docs hold decisions. Chat is an inbox."),
)
#v(10pt)
#text(size: 9.5pt, fill: muted)[
  Use the project's own tracker, forge, and harness.
]
#pagebreak()

// ---------------------------------------------------------------- 4. Mapping I
#slide-head[CONNECTING THE DOTS][Start from the question, not the app]
#{
  set text(size: 9.4pt)
  table(
    columns: (1.2fr, 0.78fr, 1.55fr, 0.95fr),
    inset: (x: 6pt, y: 6pt),
    align: (left + top, left + top, left + top, left + top),
    stroke: (x, y) => (bottom: 0.45pt + rule),
    fill: (x, y) => if y == 0 { warm } else { none },
    table.header(
      [*The question*], [*Skill / flow*], [*What happens*], [*Lands in*],
    ),
    [*What are we solving?*], [`propose` · `grilling`], [Challenge the idea. Batch independent decisions.], [Issue or note],
    [*Is this ready to start?*], [`triage`], [Brief: scope, acceptance, actions.], [Tracker],
    [*Who writes what?*], [`to-spec` · `writing-plans` · `orchestrate`], [One writer per path. Disjoint lanes.], [Tracker + repo docs],
    [*Build it*], [`implement` · `tdd`], [Smallest complete change. Test risky logic.], [Branch + worktree],
  )
}
#v(10pt)
#text(size: 9.2pt, fill: muted)[
  These skills adapt to the project's workflow.
]
#pagebreak()

// ---------------------------------------------------------------- 5. Mapping II
#slide-head[CONNECTING THE DOTS][From “done” to evidence]
#{
  set text(size: 9.4pt)
  table(
    columns: (1.2fr, 0.78fr, 1.55fr, 0.95fr),
    inset: (x: 6pt, y: 6pt),
    align: (left + top, left + top, left + top, left + top),
    stroke: (x, y) => (bottom: 0.45pt + rule),
    fill: (x, y) => if y == 0 { warm } else { none },
    table.header(
      [*The question*], [*Skill / flow*], [*What happens*], [*Lands in*],
    ),
    [*Does it work?*], [`verify`], [Run the real check. Record revision and result.], [PR / CI],
    [*Is it right?*], [`review-diff`], [Severity-ranked findings, each with a concrete case.], [PR review],
    [*Can a stranger review it?*], [`make-pr-easy-to-review`], [Diff map, commits, what was not checked.], [PR description],
    [*What happens next?*], [`handoff-write` · `handoff-read` · `ship`], [State, evidence, next action. Release at authority.], [Handoff / tracker],
  )
}
#v(10pt)
#text(size: 9.2pt, fill: muted)[
  No “done” without proof. Unrun checks are named.
]
#pagebreak()

// ---------------------------------------------------------------- 6. Team tools
#slide-head[TEAM TOOLS][Pick one home for the truth]
#{
  set text(size: 9pt)
  table(
    columns: (1.1fr, 0.68fr, 1.5fr, 1.25fr),
    inset: (x: 5pt, y: 5.5pt),
    align: (left + top, left + top, left + top, left + top),
    stroke: (x, y) => (bottom: 0.45pt + rule),
    fill: (x, y) => if y == 0 { warm } else { none },
    table.header(
      [*Tool family*], [*Use it as*], [*Where it helps*], [*Watch out*],
    ),
    [*GitHub Projects + Issues + PRs* \ (or GitLab equivalents)], [System of record], [One trail for task, branch, diff, review, decision.], [Link issue and PR. Keep docs in the repo.],
    [*Linear / Jira*], [Tracker], [Team already plans and filters work there.], [No second status board. Reference the issue ID.],
    [*Notion / HackMD / CollabMD*], [Docs], [Notes, drafts, specs. CollabMD edits markdown folders live.], [Not the queue or approval record.],
    [*WhatsApp / Slack / Discord*], [Inbox], [Fast questions and alerts.], [Copy decisions to the issue or doc. Paste the link.],
  )
}
#v(8pt)
#block(width: 100%, fill: accent-soft, inset: 9pt, radius: 3pt)[
  #text(size: 9pt)[
    #strong[Supporting pieces:] `git worktrees` isolate lanes · CI runs the proof · MCP connectors expose the tracker and doc access you configure.
  ]
]
#pagebreak()

// ---------------------------------------------------------------- 7. Solo practice
#slide-head[WORKING SOLO][My practice: one change, one record, one proof]
#grid(
  columns: (1.25fr, 0.95fr),
  column-gutter: 16pt,
  [
    #text(size: 10pt, weight: "bold", fill: accent)[The loop I run]
    #v(4pt)
    #set text(size: 9.8pt)
    #set par(leading: 0.6em)
    + Size the ceremony. Clear fix: `implement`. Unclear: `grilling`. Several writers: `to-spec`.
    + Brief before code. Write path, proof, one writer.
    + Smallest complete change. Reuse first. Keep validation, security, accessibility.
    + Prove at the real entry point. Command, revision, result.
    + Fresh-context review. Fix or answer every finding.
    + Handoff is part of done. State, evidence, next action. `ship` stops at approval.
  ],
  [
    #text(size: 10pt, weight: "bold", fill: accent)[What I use where]
    #v(4pt)
    #block(width: 100%, fill: card, stroke: 0.5pt + rule, inset: 9pt, radius: 3pt)[
      #set text(size: 9.3pt)
      #set par(leading: 0.55em)
      - Queue: Aven, locally. \
      #v(5pt)
      - Record: repo docs (`docs/`, optional `changes/<id>/`). \
      #v(5pt)
      - Harness: Pi daily. Same skills in Codex, OpenCode, Claude Code. \
      #v(5pt)
      - Lanes: git worktrees. One writer per path. Cheap model implements; separate model reviews.
    ]
  ],
)
#v(8pt)
#text(size: 8.8pt, fill: muted)[
  Personal practice. Keep what fits.
]
#pagebreak()

// ---------------------------------------------------------------- 8. Alternatives
#slide-head[ALTERNATIVES][Other ways to run the loop]
#{
  set text(size: 8.8pt)
  table(
    columns: (0.74fr, 1.7fr, 1.36fr),
    inset: (x: 5pt, y: 5pt),
    align: (left + top, left + top, left + top),
    stroke: (x, y) => (bottom: 0.45pt + rule),
    fill: (x, y) => if y == 0 { warm } else { none },
    table.header(
      [*Workflow*], [*Best at*], [*Cost / watch out*],
    ),
    [*This repo* \ agents.fn], [Small portable skills. Adapts to the project's tracker. Brief, proof, review, approval stop.], [Skills and pinned harness setup. Use only what fits the team; the tracker stays yours.],
    [*mattpocock/skills*], [Modular engineering and productivity skills: grilling, domain modeling, triage, tickets.], [Per-repo setup and label conventions. Many skills.],
    [*OpenSpec*], [Spec folders (`proposal`, `specs`, `design`, `tasks`), CLI, archive. Brownfield changes.], [Spec-first. `openspec/` layout. CLI.],
    [*Superpowers*], [Full method: brainstorm, plan, worktrees, TDD, review, finish.], [More ceremony and its full skill set. Runs inline or with subagents and worktrees.],
    [*Spec Kit* \ (GitHub)], [Linear phases: constitution, specify, plan, tasks, implement.], [Ceremony. Python tooling.],
  )
}
#v(7pt)
#text(size: 8.3pt, fill: muted)[
  Sources: github.com/mattpocock/skills · github.com/Fission-AI/OpenSpec · github.com/obra/superpowers · github.com/github/spec-kit (all MIT). CollabMD: github.com/andes90/collabmd (MIT).
]
#pagebreak()

// ---------------------------------------------------------------- 9. Pilot
#slide-head[THE PILOT][Decide in a day or two; feel it in a week]
#grid(
  columns: (1fr, 1fr),
  column-gutter: 12pt,
  note("Quick decision: 1–2 days", [
    One real task, end to end. Day 1: brief, plan, build, prove. Day 2: review, handoff, decision. Can someone else continue from the record?
  ]),
  note("Team pilot: 3–7 days", [
    One project, one maintainer, one tracker or doc home. Each item: brief, proof, review. Is context easier to find?
  ]),
)
#v(10pt)
#text(size: 9.7pt, weight: "bold", fill: accent)[What success looks like]
#v(2pt)
#set text(size: 9.6pt)
- Someone else continues from the record.
- Decisions live in the tracker or doc, with links from chat.
- Every “done” carries evidence. Reviews are independent and findings resolved.
#v(10pt)
#block(width: 100%, fill: accent-soft, inset: 10pt, radius: 3pt)[
  #text(size: 10pt)[
    #strong[Today:] pick one project, name a maintainer, choose 1–2 or 3–7 days, set the review date.
  ]
]
