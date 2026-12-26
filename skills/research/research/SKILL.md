---
name: research
description: >-
  Researches a question from primary sources and writes a short, cited note.
  Use for “research this,” “find upstream evidence,” or when a report or
  decision needs several sources synthesized. For a repository or a link to a
  software project, audit the internals — entrypoints, manifests, CI, tests,
  licence, platform limits — and close with a disposition. Use source-audit for
  a verdict on a particular source.
---

# Research

1. **Bound the question.** State what the note needs to answer and which
   version, platform, date range, or language matters. For repository behavior,
   start with the installed or locked version and the relevant source or tests.
   Report **repository version** and **latest stable** separately. Do not update
   a dependency to match a snippet. For a repository or software-project link,
   follow **Repository and link audits** below.
2. **Collect evidence.** Read primary sources first: upstream source,
   versioned docs, standards, release notes, or original studies and data. Use
   secondary sources to find leads or fill a named gap. For each consequential
   claim, capture the URL (a permalink when available), publication or revision
   date, and a short passage or precise locator. Use Context7 to find a relevant
   public library/version section, then check the official docs or upstream
   tag/source for claims that change the implementation. Do not send private
   paths, source, task text, or credentials as search queries. If offline, use
   locally pinned source or mark the claim unknown. Mark undated sources and
   record when you accessed them. A search snippet is a lead, not a citation.

   **Fan out when the question spans sources.** Send one read-only subagent per
   source, angle, or version, each returning a claim with its link, date, and
   quotable passage. They collect; you still weigh, and you still write the note.
   Parallel collection is faster, not wiser: two subagents reading the same
   vendor page agree with each other, not with reality.
3. **Weigh sources.** Check who can speak to the claim, how they know, and
   whether their evidence fits the target version or context. Look for
   independent corroboration when a claim is disputed or would change the
   decision. Explain material conflicts and name unavailable evidence.
4. **Write the note.** Lead with the answer. Separate **Findings** (observed
   facts with citations), **Inference** (what follows and under which
   assumptions), and **Open questions** (what evidence would resolve them).
   Put citations beside the claims they support. Save Markdown at the
   requested or documented research path; otherwise return the note in chat.

Before handing off, reread each material finding against its cited passage.
Narrow unsupported claims or move them to **Open questions**, with the
evidence needed to resolve them.

## Academic papers

When the evidence is a research paper (computer science or any empirical field),
read it in passes instead of front to back, following S. Keshav, "How to Read a
Paper" (ACM SIGCOMM CCR, 2007):

1. **First pass, about ten minutes.** Title, abstract, introduction, section and
   subsection headings, conclusion, and a glance at the references. Answer the
   five Cs: category, context, correctness of the assumptions, contributions,
   and clarity. Stop here if the paper does not bear on the question.
2. **Second pass, about an hour.** Read the body and the figures closely, but
   skip proofs. Check axes, error bars, and baselines. List the unread
   references the argument depends on.
3. **Third pass, when the claim carries the note.** Re-derive the work under the
   paper's own assumptions and note every hidden assumption and missing
   comparison.

Before a paper's result supports a finding, record:

- **Threats to validity.** Internal (confounds, measurement, tuning on the test
  set), external (benchmarks, datasets, or populations that may not transfer),
  construct (does the metric measure the claim?), and conclusion (sample size,
  statistics, multiple comparisons).
- **Reproducibility.** Are artifacts, code, data, and versions published? Can
  the setup be rerun, and has anyone independent reproduced it? Prefer the
  venue's artifact-evaluation badge or an independent replication over the
  authors' word.
- **Standing.** Venue and year, peer-reviewed or preprint, later errata,
  retractions, or rebuttals. A preprint, a workshop paper, and a journal
  article are different strengths of evidence; say which one you cite.

Cite the paper's version (DOI or arXiv version number), and quote the sentence or
table that carries the claim.

## Repository and link audits

When the request names a repository, or a link that points at a software
project (“research this repo”, “audit this tool”, “check this library”), the
note is an internal audit, not a README summary. For a link without code — an
article, paper, or docs page — keep the normal research flow and use
`source-audit` for a credibility question.

1. **Get the code.** Use a matching local source when you have one. Otherwise
   clone shallow with `git clone --depth 1`; for a large tree add
   `--filter=blob:none --sparse` and check out only the paths you need. Fetch
   the target tag or commit rather than assuming the default branch, check out
   that revision (detached if needed) or read its files directly at that ref,
   and verify the audited commit matches the request. Record the commit and
   say so when the requested revision is unavailable. A README or search
   snippet is a lead, not evidence of behavior.
2. **Map the inside.** Read entrypoints, manifests, lockfiles, install and
   postinstall scripts, CI config, tests, and licence files. Trace the actual
   render, edit, or request path from entrypoint to output and name the files
   it crosses.
3. **Compare claims with code.** Check each README claim against imports and
   runtime behavior. Flag unpinned `npx` or `curl | sh` installs, cloud calls,
   telemetry, shell execution, and any API key the tool asks for or reads.
4. **Record constraints.** Name the licence (file and SPDX id), supported
   platforms, and Linux/NixOS limits such as glibc vs musl, systemd, closed
   binaries, or sandbox requirements.
5. **Run only safe checks.** Run tests or a build only when the tree is trusted
   and the command stays local and read-only. Never run an untrusted install
   script. Label the result a **static audit** whenever tests were not run,
   and list what you did not run; report a successful build separately with
   the reason tests were skipped.
6. **Close with a disposition.** Pick Adopt, Trial, Reference, Watch, or Reject,
   and name the event that would change it.

Put file-level evidence (path and line or symbol) beside each finding, and keep
the Findings / Inference / Open questions split. The disposition sits under
Inference because it follows from the evidence and the assumptions stated with
it.

## Gotchas

- A green CI badge or README feature table is a claim, not proof of the render
  path; cite the file that implements it.
- An unpinned `npx tool` does not guarantee a reproducible version; anchor the
  audit to a commit or a released version.
