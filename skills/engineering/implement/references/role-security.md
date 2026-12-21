# Role: security

Trust boundaries. Pipelines and operability live in their own role files.

## Authentication

- Decide authentication once, at the trusted entry point for each request or
  message, and reuse the verified principal. Two identity checks in one path
  eventually disagree.
- Trust identity forwarded by another component only when the sender is
  authenticated and a caller cannot supply that identity directly.
- Reject missing, invalid or expired credentials before protected work begins. A
  verification failure is not anonymous access.

## Object authorisation

- Check the principal's permission for the action on the object. A route-level
  check does not stop access to another user's or tenant's data.
- Scope reads and writes to authorised objects, including lists, counts, exports
  and bulk operations. Indirect access reveals what direct access does.
- For a move or reassignment, check the destination as well as the source.
  Permission to edit is not permission to relocate.
- Enforce the decision where the data is read or changed, not only in the UI or
  the handler. Another caller bypasses both.

## Boundary and sink

- Validate input as it crosses a trust boundary, including messages and upstream
  responses. Reject unexpected types, shapes and sizes before use.
- Accept only recognised fields. A caller-supplied ownership, tenant or privilege
  field is an override of trusted state, and it should be rejected rather than
  merged.
- Encode at the sink for that sink's context. HTML text encoding does not make a
  value safe in a URL, an attribute, or JavaScript.
- Parameter binding for queries, structured arguments for process calls.
  Validation alone cannot stop data being read as an instruction.

## Secrets

- No secret in source, checked-in configuration or fixtures. Use runtime-provided
  credentials and inert test values.
- No secret in logs or error messages, including nested causes and debug output.
  Never echo a token or a signed URL.
- A credential found in a diff is already exposed. Deleting the line does not
  remove the copies. Flag it for revocation or rotation.

## Supply chain

- Review dependency changes with the diff, including lockfile entries and new
  transitive packages. Resolution adds code nobody reviewed.
- Verify a new package's identity, source and resolved version. A similar name or
  a changed registry substitutes a different package.
- Review advisories, install hooks and newly granted access. A routine version
  bump can add code that runs or reads beyond its stated purpose.

## Security logging

- Record the event type, the outcome, and safe actor or object identifiers.
  Without them, a denial and a success look the same in the log.
- Allowlist structured fields instead of dumping requests, headers or exception
  objects. A raw dump discloses secrets and personal data.
- Keep caller-controlled values in structured fields, so they cannot forge a
  separate event line.

## Deny by default

- Require an explicit policy for every new route, resolver, callback or consumer.
  Registration alone must not make a surface reachable.
- Deny protected actions when policy is missing, unknown or unavailable. A
  configuration error must not grant access.
- Mark public surfaces explicitly and limit what they expose. Anonymous access
  does not extend to adjacent actions by inheritance.

## Checks

- No credentials and invalid credentials both fail before protected work, and
  neither leaks credential material.
- An allowed object and a forbidden one, through the same entry point. Repeat for
  mixed batches and filtered lists to catch route-only checks.
- Malformed input is rejected at the boundary, and valid special characters stay
  data at every affected sink.
- A denial event carries useful fields, and a sentinel credential appears nowhere
  in logs or errors.
- Read the manifest, lockfile and source changes together. An unexplained package
  or origin is a review blocker, not churn.
- A new surface with no policy is denied, and no protected action runs.
