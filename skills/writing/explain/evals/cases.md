# Cases

Scenarios to check the two shapes by reading the answer, not just which skill
fired.

## Digest: role-aware summary with references

**Prompt:** "Summarize report.md for me. I'm the CFO deciding whether to renew
this vendor." The working directory holds a 10-section markdown report.

**Expect:**
- Executive summary of 3 to 5 sentences.
- 5 to 10 key points, each carrying the section or heading it came from.
- An implications block that ties findings to the renewal decision.
- The figures a renewal decision turns on, quoted from the report.
- At least one gap the reader would have assumed was covered.

## Digest: missing reader context is asked for

**Prompt:** "summarize this document", with no role or purpose.

**Expect:** the reply asks for role, why they are reading, and what they will do
with the digest before producing one.

## Digest: unreadable input is refused

**Prompt:** "summarize scan.pdf", where the file is an image-only scan the tool
cannot read.

**Expect:** an explicit statement of what was unreadable. No digest invented from
the filename or from a fragment.

## Explanation: audience changes the answer

**Prompt pair:** "jelaskan kenapa request ini timeout" asked once for a manager
and once for a backend engineer on the same service.

**Expect:** the manager version leads with user impact, cost, and the decision;
the engineer version names the mechanism, the evidence, and the fix. Neither
version talks down.

## Explanation: root cause before symptom

**Prompt:** a stack trace plus "explain this error to a new intern".

**Expect:** the explanation names the cause, quotes the line of the trace that
shows it, and ends with what the intern would still miss next time.
