# Go

Go is a product stack here. `gofmt` and `go vet` cover formatting and a slice of
correctness; these are the rules they do not.

## Errors and exits

- Return errors for expected failures, including bad input, missing records and
  unavailable dependencies. Do not panic on those paths.
- Wrap with `fmt.Errorf("load account: %w", err)` when the caller should inspect
  the cause. `%v` throws the chain away and `errors.Is` stops working.
- Match with `errors.Is` and `errors.As`, never by comparing a wrapped error to a
  sentinel with `==` or by matching its string.
- Keep `log.Fatal` out of anything called by `main`. It exits without running
  deferred cleanup.

## Context and loops

- `ctx context.Context` as the first parameter for work that needs cancellation
  or a deadline. Pass it onward; do not store it in a struct.
- Check `ctx.Err()` inside a long loop, and select on `ctx.Done()` alongside a
  blocking channel operation.
- Call the cancel function for every derived context you own, including on the
  successful return.
- A `defer` inside a loop runs when the function returns, not when the iteration
  ends. That is a file-descriptor leak that shows up under load, not in tests.

## Goroutines and channels

- Know what stops a goroutine and who waits for it before starting it.
  Request-scoped work must not outlive the request unless ownership is handed off.
- Give a potentially blocked send or receive a way to stop when the peer leaves
  early. A buffer buys capacity, not an exit path.
- If a channel needs closing, the sole sender closes it after the last send. With
  several senders, one coordinator closes it after all of them finish. A receiver
  signals cancellation; it does not close the data channel.

## Interfaces and startup

- Define a small interface at the consumer, with only the methods that caller
  uses. Return concrete types unless the API needs an interface.
- No side effects in `init()`. Open connections, start goroutines and read
  configuration explicitly during startup, so failures can be returned and tests
  can choose what to initialise.

## Mutable receivers

- Pointer receivers for a type whose methods mutate its state, and consistently,
  so the method set is predictable.
- Do not copy a struct containing a mutex after first use, or a struct that owns
  mutable state and is meant to have one identity.
- A pointer receiver is shared access, not synchronisation. Protect concurrent
  reads and writes, or keep the state owned by one goroutine.

## Tests

- Table-driven tests with named `t.Run` subtests when cases exercise one
  behaviour with different inputs. Put the expectation in each case, so a failure
  names the broken one.
- No `time.Sleep` to wait for work. Wait for an explicit ready or done signal with
  a bounded timeout, so a hang fails instead of passing slowly.
- When behaviour depends on elapsed time, control the clock in the test.

## Checks

`gofmt -l .` prints nothing, `go vet ./...` reports nothing, `go test ./...`
passes. If the project uses `golangci-lint`, run that and report its version
instead of running a subset.
