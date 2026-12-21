# Role: backend

The service contract. Deploy, threat modelling and observability live in their
own role files.

## Transaction boundaries

- Put each atomic state change in one transaction, including the reads that
  govern it. Use constraints, locks or isolation so concurrent writes cannot
  violate an invariant that passes in a single-request test.
- Keep network calls, queue publishes and retry sleeps outside transactions.
  A rollback cannot undo an external effect, and locks pile up behind a slow
  dependency.
- Record work that must follow a commit in the same transaction as the state
  change, then deliver it separately, so a crash does not lose it.

## Idempotency

- Require an idempotency key for any retried operation with a side effect. Scope
  it to the caller and the operation, so a retry is deduplicated but an unrelated
  request is not conflated with it.
- Enforce uniqueness and persist the outcome with the mutation. That prevents both
  concurrent duplicates and double execution after a lost response.
- Replay the recorded outcome for the same key and input; reject the same key with
  different input. Keep records at least as long as retries are supported.

## Migrations

- Specify the forward migration and its reverse before changing stored state.
  Name what the reverse restores, so a code revert is not mistaken for data
  recovery.
- Keep old and new readers and writers compatible through the transition.
- Separate destructive cleanup from the transition, so the rollback window stays
  open. If the change loses information, specify a tested recovery path instead of
  calling it reversible.

## Boundary validation

- Validate and normalise untrusted input at every ingress, including messages and
  imports, so malformed or oversized data does not enter the service.
- Pass validated values inward instead of re-parsing at every layer, which
  produces inconsistent acceptance rules.
- Check state-dependent invariants where the state changes, so stale validation
  cannot authorise a write.

## Timeouts and retries

- Give each operation an end-to-end deadline and cap each dependency attempt by
  the time remaining. Downstream work must not outlive the caller.
- Retry only transient failures, on retry-safe operations. Fit attempts, backoff
  and jitter inside the same budget, or the request spends its whole deadline
  waiting for one more try.
- One retry layer per dependency path. Nested policies multiply attempts.

## Query cost

- Inspect the queries the endpoint actually issues, including lazy loads and
  serialisation. N+1 is invisible in the handler.
- Batch or preload with a bounded result size, so N+1 becomes neither an unbounded
  join nor an unbounded fetch.
- Check query count and plan with realistic cardinality. Tiny fixtures hide scans,
  sorts and per-row lookups.

## Error surfaces

- Map expected failures to stable public codes and safe messages, so callers do
  not parse prose to tell invalid input from a conflict from a retryable failure.
- Return a generic message for unexpected failures. Stack traces, queries,
  credentials and raw dependency responses are not the client's business.

## Pagination and limits

- Every list endpoint gets a finite default and an enforced maximum, including
  filtered and nested lists.
- Define a deterministic order with a unique tiebreaker, and say what concurrent
  changes can do between pages. Otherwise the order promises something it cannot.
- Bound database work as well as response size. A small page hiding a full fetch
  followed by in-memory slicing is not pagination.

## Checks

- Force a mid-write failure and a lost response. Rollback leaves no partial state,
  and concurrent retries with one key apply the effect once.
- Rehearse the migration and its reverse on disposable data, and confirm both
  versions can read and write during the compatibility window.
- Send malformed input and force slow and failing dependencies. Errors stay stable
  and safe, and every attempt fits the caller's budget.
- Compare query counts and plans for a small page and a full one.
