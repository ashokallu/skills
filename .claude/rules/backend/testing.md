---
description: Go testing conventions — behavior-first design, table tests, assertions, mocks, HTTP, databases, concurrency, integration gates, and verification.
paths:
  - "**/*_test.go"
  - "**/testutil/**/*.go"
  - "**/.mockery.y*ml"
---

<!-- markdownlint-disable MD013 MD060 -->

# Go testing instructions

## Purpose

Use this guide to write deterministic Go tests that protect behavior. Follow the
repository's existing framework and helpers. Examples use Testify and mockery
because they are common; standard-library tests and other tools are equally valid
when they are the local convention.

See [architecture.md](architecture.md) for production code boundaries.

## Discover the test setup

```bash
git ls-files '*_test.go' | head -50
git grep -nE 'stretchr/testify|go-cmp|gomock|testcontainers|func TestMain|go:build' -- '*_test.go' 'go.mod'
git grep -nE 'mockery|go test|gotestsum|ENABLE_|INTEGRATION' -- '.mockery.y*ml' '*Makefile' '*.toml' '.github/workflows/*'
```

Establish:

- Package and file naming in nearby tests.
- Assertion, comparison, and mock libraries.
- Existing HTTP, database, clock, and context helpers.
- How integration tests are enabled in CI.
- Focused and CI-equivalent commands.

---

## 1. What to test

| Target | Useful tests |
| --- | --- |
| Pure function | Normal, boundary, invalid, and round-trip values |
| Controller | Business branches, dependency failure, and authorization |
| HTTP handler | Binding, middleware, status, body, and headers |
| Datasource | Real query semantics, nulls, constraints, and transactions |
| Client | Request, timeout, malformed response, and retries |
| Consumer | Success, retry, duplicate, shutdown, and poison message |
| Bug fix | The smallest case that failed before the fix |

Do not test only that a constructor is non-nil or mirror the implementation
line by line. A useful test should fail for a realistic defect.

---

## 2. Packages and files

Prefer an external test package for public behavior:

```go
package item_test
```

Use the source package when access to an important unexported invariant is
necessary. Follow an existing local convention, and do not export production
code only for a test.

Name test files after the behavior or source file, such as
`controller_test.go`. Split a file when scenarios have distinct owners or setup.

---

## 3. Table tests and subtests

```go
func TestNormalizeTitle(t *testing.T) {
    t.Parallel()

    tests := []struct {
        name  string
        input string
        want  string
    }{
        {name: "trims outer whitespace", input: "  Example  ", want: "Example"},
        {name: "preserves internal spacing", input: "Two words", want: "Two words"},
        {name: "returns empty input", input: "", want: ""},
    }

    for _, tt := range tests {
        t.Run(tt.name, func(t *testing.T) {
            t.Parallel()
            if got := item.NormalizeTitle(tt.input); got != tt.want {
                t.Errorf("NormalizeTitle(%q) = %q, want %q", tt.input, got, tt.want)
            }
        })
    }
}
```

- Use a table when cases share the same setup and assertion shape.
- Split cases when the table needs callbacks or many optional fields to express
  different scenarios.
- Before Go 1.22 semantics, copy the loop variable with `tt := tt` before a
  parallel subtest. The module's Go directive controls this behavior.
- Name a case for its condition and result.

### Parallel tests

Use `t.Parallel()` only for isolated tests. Avoid it when a test uses `t.Setenv`,
changes the working directory, mutates a package variable, or shares an external
resource without isolation. A parallel parent can also finish its synchronous
body before parallel subtests run, so use `t.Cleanup` rather than `defer` for
resources those subtests share. Place `t.Skip()` before `t.Parallel()` so skipped
tests do not schedule parallel execution first.

---

## 4. Assertions

With Testify:

| Situation | Use |
| --- | --- |
| Later checks require success | `require` |
| Several independent result checks | `assert` |
| Stable error identity | `require.ErrorIs` |
| Typed error details | `require.ErrorAs` |
| Deep structured comparison | `assert.Equal` or `cmp.Diff`, as used locally |

```go
result, err := controller.GetItem(t.Context(), 42)
require.NoError(t, err)
require.NotNil(t, result)
assert.Equal(t, int64(42), result.ID)
```

- `t.Context()` requires Go 1.24. Use `context.Background()` on earlier versions.
- Do not compare `err.Error()`. Use a substring only when the text is the
  user-facing contract or no stable error exists.
- Do not compare a whole object when only one field matters, but do compare the
  complete response when its shape is the contract.
- Make failure messages show input, actual value, and expected value.

---

## 5. Mocks and fakes

Prefer a small fake for stateful behavior and a generated mock for an important
interaction. Do not mock the code under test.

```go
func TestController_GetItem(t *testing.T) {
    t.Parallel()

    errUnavailable := errors.New("store unavailable")
    store := itemmock.NewMockStore(t)
    store.EXPECT().
        GetItem(mock.Anything, int64(42)).
        Return(nil, errUnavailable)

    _, err := item.NewController(store).GetItem(t.Context(), 42)
    require.ErrorIs(t, err, errUnavailable)
}
```

- Generate mocks from the owning config and never edit them by hand.
- Constructors that accept `t` commonly register `AssertExpectations`; check the
  generated implementation before adding it again.
- Use `.Once()` when one call is part of the contract or return values are
  sequential. Testify does not limit an expectation to one call by default.
- Match meaningful arguments. `mock.Anything` is reasonable for a context but can
  hide an incorrect ID or limit.
- Create fresh mocks in each parallel subtest.
- Avoid asserting incidental call order.

### Time and identifiers

Inject a clock or generator for deterministic behavior:

```go
now := time.Date(2024, time.January, 2, 3, 4, 5, 0, time.UTC)
clock := fakeClock{now: now}
```

Do not test time logic with a real sleep. Use a fake clock, channel, or bounded
synchronization helper.

---

## 6. HTTP tests

Test a handler directly for its contract:

```go
func TestRESTService_GetItem(t *testing.T) {
    t.Parallel()

    controller := itemmock.NewMockController(t)
    controller.EXPECT().
        GetItem(mock.Anything, int64(42)).
        Return(&item.Item{ID: 42, Title: "Example"}, nil)

    router := gin.New()
    router.GET("/items/:id", item.NewRESTService(controller).GetItem)

    request := httptest.NewRequest(http.MethodGet, "/items/42", nil)
    response := httptest.NewRecorder()
    router.ServeHTTP(response, request)

    require.Equal(t, http.StatusOK, response.Code)
    assert.JSONEq(t, `{"id":42,"title":"Example"}`, response.Body.String())
}
```

- Reuse a repository endpoint helper when available.
- Register real routes and middleware in tests for authentication, permissions,
  path matching, and middleware order.
- Cover anonymous, forbidden, invalid, missing, and dependency-failure cases that
  apply.
- Use `httptest.NewServer` for an outbound client or transport behavior; a recorder
  is usually enough for an inbound handler.
- Set framework test mode once. `TestMain` can return after `m.Run()` in modern Go;
  use `os.Exit` only when cleanup and version behavior call for it.

---

## 7. Database tests

Use a real compatible database when query syntax, constraints, locking,
transactions, or type mapping matter. A mocked query cannot prove SQL behavior.

```go
func TestDataSource_GetItem(t *testing.T) {
    db := testutil.OpenDatabase(t)
    testutil.Exec(t, db, `INSERT INTO items (id, title) VALUES (42, 'Example')`)

    got, err := item.NewDataSource(db).GetItem(t.Context(), 42)
    require.NoError(t, err)
    assert.Equal(t, "Example", got.Title)
}
```

- Apply the real migrations or current schema source.
- Match the production engine's major version.
- Isolate each test with a transaction, schema, or database.
- Do not use one rolled-back transaction to test concurrent transactions. Use
  separate committed connections and explicit cleanup.
- Keep fixtures minimal and fictional.
- Test relevant constraint conflict, null, empty, pagination, and rollback paths.
- If a container requirement is disabled, report skipped tests. A passing package
  result does not prove database coverage.

---

## 8. Concurrency and asynchronous work

```go
errCh := make(chan error, 1)
go func() {
    errCh <- worker.Run(ctx)
}()

select {
case err := <-errCh:
    require.NoError(t, err)
case <-time.After(5 * time.Second):
    t.Fatal("worker did not stop")
}
```

- Do not call `t.Fatal`, `require`, or another `FailNow` helper from a goroutine
  other than the test goroutine. Send the error back.
- Synchronize on an event instead of an arbitrary sleep.
- Bound waits and cancel workers in cleanup.
- Run focused tests with the race detector after changing shared state.
- Exercise duplicates, cancellation, retry limits, and shutdown for consumers.

---

## 9. Helpers and fixtures

```go
func newTestItem(t *testing.T, title string) *item.Item {
    t.Helper()

    result, err := item.New(title)
    require.NoError(t, err)
    return result
}
```

- Mark assertion helpers with `t.Helper()`.
- Reuse the owning package's test utilities before adding shared ones.
- Keep a one-use helper beside its test.
- Use `t.TempDir`, `t.Setenv`, and `t.Cleanup`.
- Pass a discard logger (such as `slog.New(slog.NewTextHandler(io.Discard, nil))`
  or `slog.DiscardHandler` on Go 1.24+) rather than `nil` when code under test logs.
- Store large deterministic fixtures in `testdata/` and explain how golden files
  are updated.
- Use fictional names, IDs, and addresses. Never copy production payloads.

---

## 10. Integration gates

Follow the repository's existing mechanism:

| Mechanism | Example |
| --- | --- |
| Environment variable | `ENABLE_TESTCONTAINERS=1` |
| Short mode | `testing.Short()` |
| Build tag | `//go:build integration` |
| Separate package | `./integration/...` |

State a skip reason and make CI enable the required lane. Never let a unit test
contact a live provider because local credentials happen to exist. Avoid adding a
second gate convention for one test.

---

## 11. Test-first workflow

1. Read the owner, callers, and nearby tests.
2. For a bug or well-defined behavior, write a focused failing test.
3. Confirm that it fails for the intended reason. A compile or fixture error is
   not useful evidence of the defect.
4. Implement the smallest complete fix.
5. Run the focused test and relevant failure cases.
6. Refactor while checks remain green.
7. Run affected packages and CI-equivalent checks before handoff.

If test-first work is impractical, explain why and add the strongest feasible
regression evidence. Do not fabricate a failing result after the fact.

## Commands

```bash
go test ./<package>/...
go test ./<package> -run '^TestController_GetItem$/missing_item$' -count=1 -v
go test -race ./<package>/...
go test -shuffle=on -count=10 ./<package>/...
go test -coverprofile=coverage.out ./<package>/...
go tool cover -func=coverage.out
```

Subtest spaces become underscores in `-run` matching. Coverage identifies
unexecuted code; it does not establish assertion quality.

## Anti-patterns

- Tests that depend on execution order.
- Shared mutable mocks in parallel subtests, or calling `t.Skip()` after `t.Parallel()`.
- Broad `mock.Anything` arguments on consequential calls.
- Arbitrary sleeps and unlimited waits.
- Real credentials, production data, or uncontrolled network access.
- Hand-edited generated mocks.
- Retried or skipped tests presented as passing.
- Snapshot updates without reviewing the difference.
- Assertions that only repeat the implementation.

## Verification checklist

- [ ] The test fails for a realistic defect and asserts observable behavior.
- [ ] Success and relevant dependency or validation failures are covered.
- [ ] Fixtures, clocks, contexts, and mocks are isolated.
- [ ] Database claims use a compatible database.
- [ ] Parallel and asynchronous tests have safe synchronization and cleanup.
- [ ] Generated mocks came from the configured tool.
- [ ] Skips and unavailable integration checks are reported.
- [ ] Focused, race, and broader commands ran in proportion to the change.
