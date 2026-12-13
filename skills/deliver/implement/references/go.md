# Go

Load this when the change touches Go. The toolchain enforces formatting and
unused imports; these are the rules it does not.

## Errors are values

- `if err != nil { return ... }` right after the call. The Go community reads
  code by scanning for those blocks.
- Wrap with context: `fmt.Errorf("load config: %w", err)`. `%w` keeps the chain
  for `errors.Is` and `errors.As`; `%v` throws it away.
- `panic` is for a broken invariant at startup, never for an expected failure. A
  library that panics takes the caller's process with it.
- Do not `log.Fatal` outside `main`. It exits, which no test expects.

## Concurrency

- Every goroutine has a way to stop. `context.Context` as the first parameter,
  and check it in the loop.
- `defer` inside a loop defers to the end of the function, not the iteration.
  That is a file-descriptor leak that only shows up under load.
- Close what you open, and say who owns a channel. A channel with two senders
  needs a `sync.WaitGroup` and one closer.

## Interfaces

- Define the interface where it is consumed, not where it is implemented. Small
  interfaces compose; a five-method interface is a struct in disguise.
- Accept interfaces, return structs.
- No `init()` for anything with a side effect. It runs before you can test it.

## Shape

- Table-driven tests, with `t.Run(name, ...)`. A test that asserts three things
  in one function reports the first failure and hides the rest.
- No `time.Sleep` in a test. Poll with a deadline or use a fake clock.
- `errors.Is` over `==` for sentinel errors.
- `go vet` is not optional. Run it with the tests.

## Checks

`gofmt -l .` must print nothing, `go vet ./...`, `go test ./...`. If the project
uses `golangci-lint`, run that instead of a subset and report its version.
