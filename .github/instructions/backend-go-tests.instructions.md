---
description: Go test conventions for a layered Go backend — package style, assertion library, mock generation, handler testing, database testing, TDD workflow, and anti-patterns.
applyTo: "backend/**/*_test.go"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# Backend Go tests instructions

## Purpose

Go test engineering guidance for a layered Go backend.
Covers all conventions used in `backend/**/*_test.go` files: package declarations, assertions, mocks, table-driven patterns, HTTP handler testing, database testing, TDD workflow, running tests, and anti-patterns.
Complements `.github/instructions/backend-go.instructions.md` for behavior-layer
rules and validation surfaces.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

## Scope

- All Go test files under `backend/` (glob `backend/**/*_test.go`).
- Shared test helpers in `backend/internal/shared/testutil/testutil.go`.
- Mock directories at `backend/internal/<domain>/mock/` and `backend/internal/shared/<pkg>/mock/`.
- Out of scope: frontend TypeScript tests, Playwright E2E tests in `e2e/`.

---

## Quick Reference

Key test helper package: `backend/internal/shared/testutil/testutil.go`

```text
backend/internal/shared/testutil/testutil.go
  GinEndpointTest            ← struct for handler test table entries
  GinEndpointTester(t, test) ← drives a single GinEndpointTest
  ErrDummy                   ← sentinel error (→ HTTP 418) for error-path tests
  ContextValuesUser()        ← auth context map with userID for handler tests
  JSONBodyReader(t, v)       ← marshal to io.Reader for request bodies
  DumpHTTPResponse(t, resp)  ← debug: dump body to test log
  NewDatabaseTestSuite(t, db)← singleton Postgres testcontainer
  DatabaseTest               ← struct for DB test table entries
  DatabaseTestSuite.RunTest(t, test)           ← runs in rolled-back transaction
  DatabaseTestSuite.RunConcurrentCallTest(...) ← no transaction; serialized by semaphore
```

---

## 1. Package Declaration Conventions

**Universal rule**: Use the external black-box test package `package <domain>_test` for all test files in `backend/internal/`.

```go
// backend/internal/course/controller_test.go   — correct
package course_test

// backend/internal/content/rest_service_test.go — correct
package content_test

// backend/internal/shared/ginmiddleware/etag_test.go — correct
package ginmiddleware_test
```

**White-box exception**: Use `package <domain>` (no `_test` suffix) only when the test requires access to unexported types or functions:

- `backend/internal/storage/storage_test.go` → `package storage` (GCP E2E; accesses unexported fields)
- `backend/internal/shared/sql/migrate_test.go` → `package sql` (migration helpers and package-local behavior)
- `backend/internal/dataimport/*_test.go` → `package dataimport` (importer internals exercise package-local behavior)

**Rule**: Prefer black-box `_test` packages by default. Use white-box same-package tests only when the test cannot be written without access to unexported internals, and document why in a comment.

---

## 2. Test File Naming

Mirror the source file the test covers, appended with `_test.go`:

| Source file             | Test file                    |
| ----------------------- | ---------------------------- |
| `controller.go`         | `controller_test.go`         |
| `rest_service.go`       | `rest_service_test.go`       |
| `rest_service_admin.go` | `rest_service_admin_test.go` |
| `datasource.go`         | `datasource_test.go`         |
| `authority.go`          | `authority_test.go`          |
| `emails.go`             | `emails_test.go`             |
| `<pkg>.go`              | `<pkg>_test.go`              |

**Rule**: Admin REST services get their own `_admin_test.go` file — do not merge into the base `rest_service_test.go`.

---

## 3. Build Tags

This layout uses no test build tags such as `//go:build integration` or `//go:build unit`. If the project already uses them, follow that convention instead.

**Do not add build tags otherwise.** Tests requiring external dependencies are gated by one of:

- `t.Skip("until ...")` with an explicit reason — for temporarily broken or pending tests
- `ENABLE_TESTCONTAINERS` env var check — for tests requiring a real Postgres container
- `t.Skip("requires GCP credentials")` — for GCP E2E tests

```go
// Correct — env-var gating for DB tests (handled inside testutil.NewDatabaseTestSuite)
// No build tag needed.

// Correct — explicit skip for external dependency tests
func TestSanityIntegration(t *testing.T) {
    t.Skip("need to have an authToken to run this test")
    // ...
}
```

---

## 4. Assertion Library

Use `testify` as the sole assertion library. Import paths:

```go
import (
    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/require"
    "github.com/stretchr/testify/mock"
)
```

### `require` vs `assert` Decision Tree

| Situation                                             | Package                 | Why                                                          |
| ----------------------------------------------------- | ----------------------- | ------------------------------------------------------------ |
| Setup steps, error checks that gate subsequent logic  | `require`               | Test MUST stop if setup fails                                |
| Error identity — checking a specific sentinel error   | `require.ErrorIs`       | Fatal if wrong error type                                    |
| Error substring — checking wrapped error messages     | `require.ErrorContains` | Fatal if wrong error message                                 |
| Result validation after primary action                | `assert`                | Non-fatal; let other assertions in the same test also report |
| Nil/non-nil checks that gate pointer dereferences     | `require`               | Prevents nil-pointer panic                                   |
| Boolean checks, value equality, collection assertions | `assert`                | Multiple assertions can report independently                 |

### Assertion Function Reference

| Function                                         | Package   | When to use                                                                                                                             |
| ------------------------------------------------ | --------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `require.NoError(t, err)`                        | `require` | Setup steps and error-path entry points — test stops if error                                                                           |
| `require.ErrorIs(t, err, sentinel)`              | `require` | Error identity — use when the error IS a sentinel (`types.ErrNotFound`, `testutil.ErrDummy`)                                            |
| `require.ErrorContains(t, err, substr)`          | `require` | Error message substring — use when errors are wrapped (e.g., `fmt.Errorf("context: %w", err)`) and the test checks the wrapping message |
| `assert.Equal(t, expected, actual)`              | `assert`  | Value comparison after primary action                                                                                                   |
| `assert.NoError(t, err)`                         | `assert`  | Error check when subsequent assertions are still useful if this fails                                                                   |
| `assert.Nil(t, val)`                             | `assert`  | Check nil result alongside an error-path assertion                                                                                      |
| `assert.NotNil(t, val)`                          | `assert`  | Verify non-nil result before further inspection                                                                                         |
| `assert.True(t, cond)` / `assert.False(t, cond)` | `assert`  | Boolean value checks                                                                                                                    |
| `assert.Empty(t, val)`                           | `assert`  | Verify empty strings, slices, maps                                                                                                      |
| `assert.Contains(t, haystack, needle)`           | `assert`  | Check slice/map contains a value                                                                                                        |
| `assert.NotEmpty(t, val)`                        | `assert`  | Verify non-empty values                                                                                                                 |

### `ErrorIs` vs `ErrorContains` Decision

```go
// Use require.ErrorIs when the error IS a known sentinel:
require.ErrorIs(t, err, types.ErrNotFound)
require.ErrorIs(t, err, testutil.ErrDummy)

// Use require.ErrorContains when the error is wrapped or is a formatted string:
require.ErrorContains(t, err, "can't enroll after the start of the second week")
require.ErrorContains(t, err, "caller is not a manager of organization")
require.ErrorContains(t, err, "Not enough free seats")

// WRONG — never compare .Error() strings directly:
assert.Equal(t, "not found", err.Error()) // NEVER do this
```

**Rules**:

- Use `require.NoError(t, err)` for setup steps and error-path entry points. The test should not continue if setup failed.
- Use `require.ErrorIs(t, err, expectedErr)` to verify error identity — never compare `.Error()` strings.
- Use `require.ErrorContains(t, err, substring)` when testing error messages from wrapped errors or `fmt.Errorf` output.
- Use `assert.Equal(t, expected, actual)` for result validation after the primary action.
- Use `github.com/google/go-cmp/cmp` with `cmp.Diff` only when comparing complex `map[string]any` structures and standard `assert.Equal` produces unreadable diffs (`testutil.GinEndpointTester` uses this internally).
- Never use `gomock`, `ginkgo`, or any assertion framework other than `testify`.

---

## 5. Mock Library

All mocks are **generated by mockery v3**; live in `backend/internal/<domain>/mock/` and `backend/internal/shared/<pkg>/mock/`.
Compare the mockery version that CI installs with the pin in `backend/tools.go`.
If regenerated output differs only because the versions differ, align the command
with the validation surface you are proving and call out the mismatch instead of
hand-editing generated mocks.

Configuration: `backend/.mockery.yaml`

- Output directory: `{{.InterfaceDir}}/mock`
- File naming: `mock_{{.InterfaceName}}.go`
- Struct naming: `Mock{{.InterfaceName | firstUpper}}`
- Package naming: `{{.SrcPackageName}}mock`
- Template: `testify`

**Never edit `mock/` files manually.** They are regenerated via:

```bash
cd backend && mockery
```

Verify regeneration did not produce unexpected changes:

```bash
git diff backend/internal/*/mock/
git diff backend/internal/shared/*/mock/
```

**Mock instantiation** (mockery v3 constructor pattern — always use this form):

```go
// Constructor registers cleanup that calls AssertExpectations automatically.
mockCtrl := coursemock.NewMockController(t)
mockDataSource := coursemock.NewMockDataSource(t)
mockClock := typesmock.NewMockClock(t)

// Set expectations using the fluent EXPECT API:
mockCtrl.EXPECT().
    CourseDetails(mock.Anything, "slug").
    Return(&course.CourseDetails{ID: "id"}, nil)

// mock.Anything is the canonical placeholder for context.Context arguments.
```

**Mock import alias convention** — use `<domain>mock` or `<pkg>mock`:

```go
import (
    coursemock      "github.com/example-org/example-app/backend/internal/course/mock"
    contentmock     "github.com/example-org/example-app/backend/internal/content/mock"
    authmock        "github.com/example-org/example-app/backend/internal/shared/auth/mock"
    cachemock       "github.com/example-org/example-app/backend/internal/shared/cache/mock"
    featureflagmock "github.com/example-org/example-app/backend/internal/shared/featureflag/mock"
    typesmock       "github.com/example-org/example-app/backend/internal/shared/types/mock"
)
```

**Call-count qualifiers** — use `.Once()` when a mock method must be called exactly once and multiple calls to the same method need distinct return values:

```go
// Example: backend/internal/shared/sanity/sanity_cache_test.go :: TestCDNBlockAfterFlush
mockClock.EXPECT().
    Now().
    Return(time.Date(2025, 1, 1, 0, 0, 0, 0, time.UTC)).
    Once()
// ... later in same test, different return for next call:
mockClock.EXPECT().
    Now().
    Return(time.Date(2025, 1, 1, 0, 1, 0, 0, time.UTC)).
    Once()
```

**Rules**:

- **Never call `mock.AssertExpectations(t, m)` manually** — `NewMock<Type>(t)` registers this via `t.Cleanup` automatically.
- **Always use `mock.Anything`** as the first argument in `.EXPECT()` calls for methods that accept `context.Context`.
- Use `.Once()` when one call is the contract, or when repeated calls need different return values.
- A configured call must happen at least once but may repeat. Use `.Once()` or `.Times(n)` when the exact count matters.

**Adding mocks for new interfaces**: Add the interface to `backend/.mockery.yaml` under the appropriate package, then run `cd backend && mockery`.

---

## 6. Table-Driven Tests

Use table-driven tests for any function with more than 2 input combinations.

**Canonical pattern for pure unit / controller tests** (struct literal table):

```go
func TestSomeDomainBehavior(t *testing.T) {
    t.Parallel()

    tests := []struct {
        name     string
        input    string
        expected SomeType
    }{
        {
            name:     "should succeed",
            input:    "valid",
            expected: SomeType{Field: "value"},
        },
        {
            name:  "should error - not found",
            input: "missing",
        },
    }

    for _, test := range tests {
        test := test // pre-1.22 capture guard; preserves intent
        t.Run(test.name, func(t *testing.T) {
            t.Parallel()
            // assertions
        })
    }
}
```

**Canonical pattern for HTTP handler tests** (`testutil.GinEndpointTest` table):

```go
func TestSomeEndpoint(t *testing.T) {
    t.Parallel()

    tests := []testutil.GinEndpointTest{
        {
            Name: "should succeed",
            Setup: func(t *testing.T) gin.HandlerFunc {
                mockCtrl := coursemock.NewMockController(t)
                mockCtrl.EXPECT().
                    CourseDetails(mock.Anything, "slug").
                    Return(&course.CourseDetails{ID: "id"}, nil)
                return course.NewRESTService(nil, mockCtrl, auth.NewPermissionVerifier(nil)).CourseDetailsEndpoint
            },
            PathParams:     map[string]string{"slug": "slug"},
            QueryParams:    map[string]string{},
            ContextValues:  testutil.ContextValuesUser(),
            Body:           map[string]any{},
            ExpectedStatus: http.StatusOK,
            ExpectedBody:   map[string]any{"id": "id"},
        },
        {
            Name: "should error",
            Setup: func(t *testing.T) gin.HandlerFunc {
                mockCtrl := coursemock.NewMockController(t)
                mockCtrl.EXPECT().
                    CourseDetails(mock.Anything, "slug").
                    Return(nil, testutil.ErrDummy)
                return course.NewRESTService(nil, mockCtrl, auth.NewPermissionVerifier(nil)).CourseDetailsEndpoint
            },
            PathParams:     map[string]string{"slug": "slug"},
            ContextValues:  testutil.ContextValuesUser(),
            ExpectedStatus: http.StatusTeapot, // testutil.ErrDummy → 418
            ExpectedBody:   testutil.ErrDummy, // matched as error.Error() string
        },
    }

    for _, test := range tests {
        test := test
        t.Run(test.Name, func(t *testing.T) {
            t.Parallel()
            testutil.GinEndpointTester(t, test)
        })
    }
}
```

**Sub-test name conventions**:

- Success: `"should succeed"` or `"should succeed - <qualifier>"`
- Error: `"should error - <reason>"` or `"should fail - <situation>"`
- Separator is always space-dash-space (`-`), not `_` or `/`

---

## 7. Subtests (`t.Run`)

**Rules**:

- Always call `t.Parallel()` as the first statement inside every `t.Run` closure, unless the subtest constructs objects only (no assertions, no goroutines).
- Use descriptive names with the `"should <verb>"` convention; qualify with a space-dash-space separator and a reason when needed (e.g., `"should error - not found"`).
- For table-driven loops, always include the `test := test` loop variable capture guard (required for Go < 1.22 and preserves intent).

**Pattern — outer + inner parallel** (most common):

```go
func TestThing(t *testing.T) {
    t.Parallel()

    t.Run("should succeed", func(t *testing.T) {
        t.Parallel()
        // ...
    })

    t.Run("should error - reason", func(t *testing.T) {
        t.Parallel()
        // ...
    })
}
```

**Pattern — smoke test (no parallel needed)**:

```go
t.Run("should succeed", func(*testing.T) { // note: unnamed *testing.T is fine here
    service := course.NewRESTService(nil, nil, auth.NewPermissionVerifier(nil))
    service.RegisterRoutes(gin.New()) // just verifying it doesn't panic
})
```

---

## 8. Parallel Tests (`t.Parallel()`)

Call `t.Parallel()` by default. Skip it when a test uses `t.Setenv`, `t.Chdir`, or other process-wide state:

- First statement in every `func TestXxx(t *testing.T)`.
- First statement inside every `t.Run(...)` closure (except pure object-construction smoke tests).

**Rules**:

- Always add `t.Parallel()` at the top of every top-level test function.
- Always add `t.Parallel()` inside subtests that contain assertions or side effects.
- The only accepted omission is a `t.Run` that only constructs objects (no assertions, no goroutines, no shared state).

---

## 9. `TestMain`

Use `TestMain` **only** in `rest_service_test.go` files, with this pattern:

```go
func TestMain(m *testing.M) {
    gin.SetMode(gin.TestMode)
    m.Run()
}
```

**Rules**:

- Only add `TestMain` to a test file that exercises Gin HTTP handlers.
- `gin.SetMode(gin.TestMode)` is the only setup needed; suppress Gin debug logs for test output cleanliness.
- Do **not** add `TestMain` to controller tests, datasource tests, or shared utility tests.
- Do **not** add `os.Exit(m.Run())` — call `m.Run()` and return; the testing framework handles exit codes.

---

## 10. HTTP Handler Tests

**Pattern A — `testutil.GinEndpointTester` (canonical for endpoint unit tests)**

Use for testing individual handler functions. See §6 for the full table structure.

Key `GinEndpointTest` fields:

| Field             | Type                               | Purpose                                               |
| ----------------- | ---------------------------------- | ----------------------------------------------------- |
| `Name`            | `string`                           | Subtest name (`"should succeed"`, etc.)               |
| `Setup`           | `func(*testing.T) gin.HandlerFunc` | Construct mocks + return the handler under test       |
| `Header`          | `map[string]string`                | Request headers                                       |
| `PathParams`      | `map[string]string`                | Gin path parameters                                   |
| `QueryParams`     | `map[string]string`                | URL query parameters                                  |
| `ContextValues`   | `map[string]any`                   | Gin context key-values (e.g., auth user)              |
| `Body`            | `map[string]any`                   | JSON request body (marshalled automatically)          |
| `BodyString`      | `string`                           | Raw body string (use when JSON key order matters)     |
| `ExpectedStatus`  | `int`                              | Expected HTTP status code                             |
| `ExpectedBody`    | `any`                              | Expected body: `map[string]any`, `string`, or `error` |
| `ExpectedHeaders` | `map[string]string`                | Expected response headers                             |

**Pattern B — `httptest.NewRecorder` + route registration (for auth enforcement tests)**

Use for `TestRegisterRoutes` — tests that verify auth middleware enforcement across all routes:

```go
// Example: backend/internal/content/rest_service_test.go :: TestRegisterRoutes
func TestRegisterRoutes(t *testing.T) {
    t.Parallel()

    t.Run("should succeed", func(*testing.T) {
        service := content.NewRESTService(nil, nil, nil, auth.NewPermissionVerifier(nil), eTagHandler)
        service.RegisterRoutes(gin.New()) // smoke test: verifies no panic
    })

    t.Run("should error - must be authenticated", func(t *testing.T) {
        t.Parallel()

        logger := slog.New(slog.NewTextHandler(io.Discard, nil))
        service := content.NewRESTService(logger, nil, nil, auth.NewPermissionVerifier(nil), eTagHandler)

        tests := []struct {
            Name   string
            Method string
            URL    string
        }{
            {Name: "sync all sanity documents", Method: http.MethodPost, URL: "/content/sanity-cms/sync/all"},
            {Name: "document progress", Method: http.MethodGet, URL: "/content/progress/documentID"},
        }

        for _, test := range tests {
            test := test
            t.Run(test.Name, func(t *testing.T) {
                t.Parallel()

                w := httptest.NewRecorder()
                router := gin.New()
                service.RegisterRoutes(router)
                router.ServeHTTP(w, httptest.NewRequest(test.Method, test.URL, nil))

                assert.Equal(t, http.StatusUnauthorized, w.Code)
                assert.Equal(t, "must be authenticated", w.Body.String())
            })
        }
    })
}
```

**Pattern C — Permission verification with mock auth provider:**

```go
// Example: backend/internal/content/rest_service_test.go :: TestRegisterRoutes
t.Run("should error - must have permission", func(t *testing.T) {
    t.Parallel()

    logger := slog.New(slog.NewTextHandler(io.Discard, nil))
    mockAuthProvider := authmock.NewMockProvider(t)
    mockAuthProvider.EXPECT().
        VerifyIDToken(mock.Anything, mock.Anything).
        Return(&auth.Token{Claims: auth.UserClaims{UserID: "userID"}}, nil)

    service := content.NewRESTService(logger, nil, nil, auth.NewPermissionVerifier(nil), eTagHandler)

    tests := []struct {
        Name               string
        Method             string
        URL                string
        RequiredPermission uint64
    }{
        {Name: "sync all", Method: http.MethodPost, URL: "/content/sanity-cms/sync/all",
         RequiredPermission: auth.PermissionSanityCMSUpdate},
    }

    for _, test := range tests {
        test := test
        t.Run(test.Name, func(t *testing.T) {
            t.Parallel()

            w := httptest.NewRecorder()
            router := gin.New()
            router.Use(auth.ParseAuth(mockAuthProvider, logger))
            service.RegisterRoutes(router)

            request := httptest.NewRequest(test.Method, test.URL, nil)
            request.Header.Set(auth.AuthorizationHeader, "Bearer test")
            router.ServeHTTP(w, request)

            assert.Equal(t, http.StatusUnauthorized, w.Code)
        })
    }
})
```

**Logger creation for handler tests** (use `io.Discard` to suppress test output noise):

```go
logger := slog.New(slog.NewTextHandler(io.Discard, nil))
```

---

## 11. Datasource / Database Tests

**Two tiers:**

**Tier 1 — Pure mocks (controller and REST handler tests)**
All controller and REST service tests use only mocked datasource interfaces. No real database is involved.

**Tier 2 — Real Postgres via testcontainers (datasource layer tests only)**

```go
// Example: backend/internal/course/datasource_test.go :: TestGetCourse
func TestGetCourse(t *testing.T) {
    t.Parallel()

    testSuite := testutil.NewDatabaseTestSuite(t, "course_test") // singleton container per package

    tests := []testutil.DatabaseTest{
        {
            Name:    "should succeed",
            Inserts: []string{insertCourse}, // SQL strings declared as const at file top
            Test: func(t *testing.T, queries *appsql.Queries) {
                result, err := course.NewDatasource(nil, queries).GetCourse(context.Background(), 1)
                require.NoError(t, err)
                assert.Equal(t, expectedCourse, result)
            },
        },
        {
            Name:    "should error - not found",
            Inserts: []string{},
            Test: func(t *testing.T, queries *appsql.Queries) {
                _, err := course.NewDatasource(nil, queries).GetCourse(context.Background(), 1)
                require.ErrorIs(t, err, types.ErrNotFound)
            },
        },
    }

    for _, test := range tests {
        test := test
        t.Run(test.Name, func(t *testing.T) {
            t.Parallel()
            testSuite.RunTest(t, test)
        })
    }
}
```

**Key rules for DB tests**:

- `ENABLE_TESTCONTAINERS` env var must be non-empty; without it, tests silently skip.
- Each `RunTest` executes in a rolled-back transaction — every test starts with a clean state.
- SQL insert fixtures are `const` strings declared at the top of the test file — not inline.
- Use `RunConcurrentCallTest` when the test requires concurrent DB calls or needs to escape the transaction wrapper (the concurrent variant resets the DB via migrate down/up after each test).
- Container image: pin Postgres to the production major version; migrations loaded from `file://./../shared/sql/migrations` (relative to testutil package).

---

## 12. Controller Tests

Controller tests use mocked datasource interfaces only. They test business logic in isolation.

```go
// Example: backend/internal/navigation/controller_test.go :: TestContentDetails
package navigation_test

import (
    "context"
    "testing"

    "github.com/stretchr/testify/assert"
    "github.com/stretchr/testify/mock"
    "github.com/stretchr/testify/require"

    "github.com/example-org/example-app/backend/internal/navigation"
    navigationmock "github.com/example-org/example-app/backend/internal/navigation/mock"
    "github.com/example-org/example-app/backend/internal/shared/testutil"
)

func TestContentDetails(t *testing.T) {
    t.Parallel()

    t.Run("should succeed", func(t *testing.T) {
        t.Parallel()

        mockDataSource := navigationmock.NewMockDataSource(t)
        mockDataSource.EXPECT().
            GetContent(mock.Anything, "contentID", "contentType").
            Return(&navigation.Content{ID: "contentID", Title: "Title"}, nil)

        controller := navigation.NewController(nil, mockDataSource)
        result, err := controller.ContentDetails(
            context.Background(), "contentID", "contentType",
        )

        require.NoError(t, err)
        assert.Equal(t, &navigation.Content{ID: "contentID", Title: "Title"}, result)
    })

    t.Run("should error - GetContent", func(t *testing.T) {
        t.Parallel()

        mockDataSource := navigationmock.NewMockDataSource(t)
        mockDataSource.EXPECT().
            GetContent(mock.Anything, "contentID", "contentType").
            Return(nil, testutil.ErrDummy)

        controller := navigation.NewController(nil, mockDataSource)
        _, err := controller.ContentDetails(
            context.Background(), "contentID", "contentType",
        )

        require.ErrorIs(t, err, testutil.ErrDummy)
    })
}
```

**Rules**:

- Always pass `context.Background()` to controller methods in unit tests.
- Mock all datasource dependencies; never instantiate a real datasource in controller tests.
- Test both happy path and each error branch; use `testutil.ErrDummy` when the specific error type does not matter, `types.ErrNotFound` etc. when it does.
- Use `require.ErrorContains(t, err, "message")` when the error is wrapped (e.g., `fmt.Errorf("context: %w", err)`).
- Use `assert.Nil(t, result)` alongside error assertions to verify the nil return on error paths.
- For login session context: use `auth.ContextWithLoginSession(context.Background(), "session-id")` when the controller or a downstream method reads the login session from context.

---

## 13. Error and Edge Case Testing

**Error type identity — use `require.ErrorIs` for sentinel errors**:

```go
// Correct — sentinel error identity
require.ErrorIs(t, err, types.ErrNotFound)
require.ErrorIs(t, err, testutil.ErrDummy)
```

**Error message substring — use `require.ErrorContains` for wrapped errors**:

```go
// Example: backend/internal/course/controller_test.go
require.ErrorContains(t, err, "can't enroll after the start of the second week")
require.ErrorContains(t, err, "user does not have the required entitlement")

// Example: backend/internal/entitlement/controller_test.go
require.ErrorContains(t, err, "caller is not a manager of organization")
require.ErrorContains(t, err, "caller is not the owner of entitlement")

// Example: backend/internal/entitlement/datasource_test.go
require.ErrorContains(t, err, "Not enough free seats")
```

**When to use which**:

| Pattern                                      | When                                                             | Example                                          |
| -------------------------------------------- | ---------------------------------------------------------------- | ------------------------------------------------ |
| `require.ErrorIs(t, err, sentinel)`          | Error IS a known sentinel constant                               | `require.ErrorIs(t, err, types.ErrNotFound)`     |
| `require.ErrorContains(t, err, substr)`      | Error is wrapped with `fmt.Errorf` or contains a dynamic message | `require.ErrorContains(t, err, "not a manager")` |
| Never: `assert.Equal(t, "msg", err.Error())` | Never use this pattern                                           | —                                                |

**Error propagation to HTTP — use `testutil.ErrDummy`**:

`testutil.ErrDummy` is a sentinel error that maps to HTTP 418 (Teapot) via `shared.ErrorToHTTPStatusCode`. Use it in mock returns whenever the test goal is "verify the error path reaches the HTTP layer correctly":

```go
mockCtrl.EXPECT().SomeMethod(mock.Anything, "id").Return(nil, testutil.ErrDummy)
// ...
assert.Equal(t, http.StatusTeapot, w.Code)
```

**Domain sentinel errors** — use `const ErrX = types.ConstError("message")`, not `errors.New`:

```go
// Correct (from content/controller.go)
const ErrUnsupportedSanityOperation = types.ConstError("unsupported sanity operation")

// Wrong — not ConstError-comparable across package boundaries
var ErrNoLateJoins = errors.New("no late joins")
```

---

## 14. Context (`context.Context`) in Tests

| Situation                                    | What to pass                                                      |
| -------------------------------------------- | ----------------------------------------------------------------- |
| Controller unit tests (no auth needed)       | `context.Background()`                                            |
| Content completion (login session required)  | `auth.ContextWithLoginSession(context.Background(), "session-id")`        |
| Mock `context.Context` arg expectations      | `mock.Anything` (never a specific context value)                  |
| Inside `GinEndpointTester` (request context) | `t.Context()` (set automatically by testutil)                     |
| REST handler needing user identity           | `testutil.ContextValuesUser()` in `GinEndpointTest.ContextValues` |
| Route registration tests with `httptest`     | `t.Context()` via `http.NewRequestWithContext(t.Context(), ...)`  |

**Rule**: Always use `mock.Anything` as the first argument in `.EXPECT()` calls for methods that accept `context.Context`. Test contexts are not meaningful to assert on.

---

## 15. Test Helper Functions and Utilities

**Always declare `t.Helper()`** when writing sub-functions that wrap assertions for reuse:

```go
func assertCourseEqual(t *testing.T, expected, actual *course.Course) {
    t.Helper()
    assert.Equal(t, expected.ID, actual.ID)
    assert.Equal(t, expected.Slug, actual.Slug)
}
```

**Shared test utilities** live exclusively in `backend/internal/shared/testutil/testutil.go`. Do not scatter test helpers across domain packages or create new shared utility packages.

**Existing utilities — use them; do not reinvent:**

| Symbol                          | Purpose                                                     |
| ------------------------------- | ----------------------------------------------------------- |
| `testutil.ErrDummy`             | Sentinel error → HTTP 418; use for generic error-path tests |
| `testutil.ContextValuesUser()`  | Auth context map (`userID` set) for handler tests           |
| `testutil.JSONBodyReader(t,v)`  | Marshal any value to `io.Reader` for request body           |
| `testutil.DumpHTTPResponse`     | Debug: dumps response body to test log                      |
| `testutil.GinEndpointTest`      | Table entry struct for HTTP handler tests                   |
| `testutil.GinEndpointTester`    | Drives a `GinEndpointTest`; use in all handler table tests  |
| `testutil.NewDatabaseTestSuite` | Singleton Postgres testcontainer with migrations            |
| `testutil.DatabaseTest`         | Table entry struct for DB tests                             |

**Additional helper packages used in tests:**

| Symbol                                    | Package                    | Purpose                                                             |
| ----------------------------------------- | -------------------------- | ------------------------------------------------------------------- |
| `to.Ptr(v)`                               | `internal/shared/types/to` | Generic pointer helper — use for pointer fields in expected structs |
| `auth.ContextWithLoginSession(ctx, "session-id")` | `internal/shared/auth`     | Inject login session into context for controller tests              |

---

## 16. Coverage Requirements

Check the CI workflows and task config for a coverage gate before quoting a minimum percentage.

**Baseline**: Every domain module has tests for `controller.go` and `rest_service.go`. Happy-path and at least one error-path case are standard in each test function.

**Required coverage for new code**:

- Every public function MUST have at least one success test and one error-path test.
- Every controller method MUST test each error branch from its datasource dependencies.
- Every REST endpoint MUST have a `GinEndpointTest` covering success and error status codes.
- Every `RegisterRoutes` MUST have auth enforcement tests verifying unauthenticated requests return 401.

---

## 17. Integration Test Structure

There is no `//go:build integration` pattern. Integration-level isolation is achieved by env var and explicit `t.Skip`:

| Category              | Mechanism                               | Example location                                |
| --------------------- | --------------------------------------- | ----------------------------------------------- |
| Postgres (real DB)    | `ENABLE_TESTCONTAINERS` env var → skip  | `backend/internal/course/datasource_test.go`    |
| GCP Storage E2E       | `t.Skip("Skipping GCP E2E test...")`    | `backend/internal/storage/storage_test.go`      |
| External API (Sanity) | `t.Skip("need to have an authToken")`   | `backend/internal/shared/sanity/sanity_test.go` |
| External API (BadgeProvider) | `t.Skip("need to have an authToken")`   | `backend/internal/shared/badgeprovider/badgeprovider_test.go` |
| Temporarily broken    | `t.Skip("until flakiness is resolved")` | `backend/internal/course/datasource_test.go`    |

**Rules**:

- Do not add `//go:build` tags to gate integration tests.
- When adding a test that requires external credentials or services, use `t.Skip(reason)` with a human-readable explanation.
- Always provide the reason string; do not call `t.Skip()` with an empty argument.
- Place `t.Skip()` before `t.Parallel()` — the skip must execute before scheduling parallel work.

---

## 18. TDD Workflow for Agents

When implementing a new feature or fixing a bug, agents MUST follow this workflow:

### Non-Negotiable Contract

- RED -> GREEN -> REFACTOR is mandatory for backend behavior changes.
- Write/adjust tests first (RED) before changing production code.
- Demonstrate a failing test signal before implementation where feasible.
- Implement only the minimum code needed to turn tests green.
- Refactor only while keeping the relevant tests green.
- Do not bypass tests except when impossible due to environment/tooling constraints; in those cases, record explicit `Pending Verification` rationale and exact follow-up commands.

### Step 1: Understand the Behavior

1. Read the relevant domain files: `datasource.go` → `controller.go` → `rest_service.go`.
2. Read existing tests for the domain to understand conventions.
3. Identify the interfaces involved and what mocks exist in `<domain>/mock/`.

### Step 2: Write the Test First (Red)

1. Create or open the `_test.go` file for the source file you are changing.
2. For bug fixes, first add a regression test that reproduces the bug.
3. Write the test describing the expected behavior — it MUST fail initially.
4. Run a targeted test command and capture the failing signal (command + key failure output).
5. Follow all conventions in this document: `t.Parallel()`, table-driven, `testutil.*`, naming.
6. Use mockery-generated mocks for dependencies — do NOT write hand-rolled mocks.
7. If a new interface needs mocking, add it to `backend/.mockery.yaml` and run `cd backend && mockery` first.

### Step 3: Implement the Minimum Code (Green)

1. Write the minimum production code to make the test pass.
2. Run `cd backend && go test ./internal/<domain>/...` to verify the test passes.
3. Do not write more code than the test requires.

### Step 4: Refactor (Refactor)

1. Clean up duplicated code, rename for clarity, extract helpers.
2. Run `cd backend && go test ./internal/<domain>/...` again to verify nothing broke.
3. If you changed an interface, run `cd backend && mockery` to regenerate mocks.

### Step 5: Add Error-Path and Regression Coverage

1. For every new function, add at least one error-path test per dependency call.
2. For bug fixes, keep the regression test and ensure it fails without the fix and passes with it.
3. Use `testutil.ErrDummy` for generic error testing.
4. Use `types.ErrNotFound` and other sentinels when error identity matters.
5. Use `require.ErrorContains` when testing wrapped error messages.

### Step 6: Verify

1. Run focused `cd backend && go test ./...` or package-level tests while
   developing.
2. Use direct `go vet` or `golangci-lint` only as focused local aids.
3. Before a PR or push readiness claim, run the same commands as the project's
   backend CI workflow (or a local parity script such as
   `scripts/dev/run-backend-ci-checks.sh` when present) from a clean checkout of
   the candidate revision; focused test/lint commands do not prove backend CI
   parity by themselves.

### Deterministic Test Execution Requirements

- Tests must be deterministic and repeatable across runs.
- Prefer fixed inputs and deterministic fixtures; avoid hidden dependency on wall clock, random seeds, network timing, or external mutable state.
- When behavior depends on time, inject/mock time sources rather than asserting against `time.Now()` drift.
- Avoid sleep-based synchronization when a deterministic signal or dependency seam is available.
- Keep tests isolated: no order dependency between test cases and no shared mutable state across parallel subtests.

### Definition of Done (TDD)

Work is done only when all of the following are true:

1. RED evidence exists (or `Pending Verification` exception is documented with rationale and follow-up commands).
2. The minimum production change to satisfy RED is implemented (GREEN).
3. Any refactor keeps the relevant tests green (REFACTOR).
4. Regression coverage exists for every bug fix.
5. The required test suite for the change scope is green (`go test` for targeted scope, then broader suite per workflow).

### Key Principle

**Never commit production code without a corresponding test and green verification evidence.** If mocking new interfaces, run `cd backend && mockery` first to generate the mocks before writing tests.

---

## 19. Running Tests

### Project tasks

Run `mise tasks`, `make help`, or the equivalent to list the project's own test tasks, and prefer them when they exist. Read a task before relying on it: some also rewrite files or skip integration tests.

### Direct Go commands (from `backend/` directory)

```bash
# All tests
cd backend && go test ./...

# Specific domain package
cd backend && go test -v ./internal/course/...

# Specific test function
cd backend && go test -v -run TestCourseDetails ./internal/course/...

# Specific subtest
cd backend && go test -v -run "TestCourseDetails/should_succeed" ./internal/course/...

# With race detector
cd backend && CGO_ENABLED=1 go test -v -race ./...

# With coverage
cd backend && go test -coverprofile=coverage.out ./...
cd backend && go tool cover -func=coverage.out | tail -n 1

# With testcontainers (database tests)
cd backend && ENABLE_TESTCONTAINERS=1 go test -v ./internal/course/...
```

### Lint checks

```bash
# Lint all backend code with the focused local command
cd backend && golangci-lint run
```

---

## 20. Forbidden Anti-Patterns

| #   | Anti-pattern                                                         | Correct alternative                                                        |
| --- | -------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| 1   | `t.Fatal` inside a goroutine                                         | Return errors via channel; assert in main goroutine                        |
| 2   | Skipping `test := test` guard in `for _, test := range tests`        | Always include `test := test` (required pre-1.22, preserves intent)        |
| 3   | Manually calling `mock.AssertExpectations(t, m)`                     | Handled automatically by `NewMock<Type>(t)` constructor                    |
| 4   | Editing any file under `mock/` directories                           | Run `cd backend && mockery` to regenerate                                  |
| 5   | Test ordering dependencies (test B assumes test A ran first)         | Each test must be fully self-contained                                     |
| 6   | Shared mutable state between parallel test cases                     | Construct a fresh mock and fixture set in each `t.Run` or `Setup`          |
| 7   | Using `errors.New` for domain sentinel errors                        | `const ErrX = types.ConstError("msg")`                                     |
| 8   | Comparing error messages with `.Error()` strings                     | `require.ErrorIs` or `require.ErrorContains`                               |
| 9   | Hardcoding `os.Exit` in `TestMain`                                   | Call `m.Run()` and return; no explicit `os.Exit`                           |
| 10  | Adding `TestMain` outside `rest_service_test.go`                     | `TestMain` is for gin mode only; put it only where Gin handlers are tested |
| 11  | `//go:build unit` or `//go:build integration` tags                   | Use `t.Skip` or env-var guard inside the test                              |
| 12  | Real HTTP server (`httptest.NewServer`) for unit handler tests       | Use `testutil.GinEndpointTester` instead                                   |
| 13  | Constructing a real datasource or real DB client in controller tests | Use mockery-generated mocks                                                |
| 14  | Hand-rolling mock implementations instead of using mockery           | Add interface to `.mockery.yaml` and run `cd backend && mockery`           |
| 15  | Using `nil` for logger when the code under test calls log methods    | Use `slog.New(slog.NewTextHandler(io.Discard, nil))`                       |
| 16  | Writing tests without `t.Parallel()`                                 | Add `t.Parallel()` as first statement in every `TestXxx` and `t.Run`       |
| 17  | Importing assertion libraries other than testify                     | Use only `testify/assert`, `testify/require`, `testify/mock`               |
| 18  | Placing `t.Skip()` after `t.Parallel()`                              | Place `t.Skip()` before `t.Parallel()`                                     |
| 19  | Committing production code without corresponding tests               | Every public function MUST have tests before merge (see §18)               |
| 20  | Writing trivial tests that only assert `!= nil` or test constructors | Test real behavior: input → output → side effects (see below)              |

### Critical anti-pattern examples

**#1 — `t.Fatal` inside a goroutine** (causes test process crash, not a test failure):

```go
// WRONG — panics the test binary
go func() {
    result, err := doWork()
    require.NoError(t, err) // t.Fatal inside goroutine = undefined behavior
    assert.Equal(t, expected, result)
}()

// CORRECT — collect results via channel, assert in main goroutine
errCh := make(chan error, 1)
go func() {
    _, err := doWork()
    errCh <- err
}()
require.NoError(t, <-errCh)
```

**#6 — Shared mutable state between parallel tests**:

```go
// WRONG — shared mock across parallel subtests; data race
mockCtrl := coursemock.NewMockController(t)
for _, test := range tests {
    test := test
    t.Run(test.Name, func(t *testing.T) {
        t.Parallel()
        mockCtrl.EXPECT().Method(mock.Anything).Return(nil) // race condition
    })
}

// CORRECT — fresh mock per subtest
for _, test := range tests {
    test := test
    t.Run(test.Name, func(t *testing.T) {
        t.Parallel()
        mockCtrl := coursemock.NewMockController(t) // each subtest owns its mock
        mockCtrl.EXPECT().Method(mock.Anything).Return(nil)
    })
}
```

**#20 — Trivial tests that don't verify behavior**:

```go
// WRONG — tests nothing meaningful
func TestNewController(t *testing.T) {
    ctrl := course.NewController(nil, nil)
    assert.NotNil(t, ctrl) // this never fails; useless test
}

// CORRECT — test actual behavior through the public API
func TestCourseDetails(t *testing.T) {
    t.Parallel()
    mockDS := coursemock.NewMockDataSource(t)
    mockDS.EXPECT().
        GetCourse(mock.Anything, "slug").
        Return(&course.Course{ID: "1"}, nil)
    ctrl := course.NewController(nil, mockDS)
    result, err := ctrl.CourseDetails(context.Background(), "slug")
    require.NoError(t, err)
    assert.Equal(t, "1", result.ID)
}
```

---

## Required Conventions

### Do

- Use `package <domain>_test` for all new test files under `backend/internal/`.
- Call `t.Parallel()` as the first statement in every `TestXxx` function and every `t.Run` closure with assertions.
- Include `test := test` guard in every `for _, test := range tests` loop.
- Start with RED by writing/adjusting tests first and capturing failing signal before production changes, where feasible.
- Use `testutil.GinEndpointTester` for HTTP handler unit tests.
- Use `testutil.NewDatabaseTestSuite` for real-DB datasource tests.
- Name subtests using the `"should <verb>"` convention; qualify failures with a space-dash-space separator and reason (e.g., `"should error - not found"`).
- Use `require.ErrorIs` for sentinel error identity assertions.
- Use `require.ErrorContains` for wrapped or formatted error message assertions.
- Use `testutil.ErrDummy` when the specific error type does not matter; use typed sentinels when it does.
- Place `TestMain` with `gin.SetMode(gin.TestMode)` only in `rest_service_test.go` files.
- Declare SQL fixtures as `const` strings at the top of datasource test files.
- Use `slog.New(slog.NewTextHandler(io.Discard, nil))` for loggers in tests; never nil a logger that will be called.
- Place test helpers in `backend/internal/shared/testutil/testutil.go`; declare `t.Helper()` in every helper function.
- Use `to.Ptr(v)` from `internal/shared/types/to` for pointer fields in expected structs.
- Use `.Once()` on mock expectations when the exact call count matters or repeated calls need different return values.
- Test every error branch from datasource dependencies in controller tests.
- Add regression tests for bug fixes and keep them in the suite after the fix.
- Declare completion only with green test verification for the change scope.
- Keep tests deterministic (controllable time, isolated state, no timing flake patterns).

### Don't

- Don't use `//go:build` tags to gate test execution.
- Don't edit files in any `mock/` directory; run `cd backend && mockery` to regenerate.
- Don't use any assertion library other than `testify`.
- Don't call `mock.AssertExpectations(t, m)` manually; the mockery constructor handles it.
- Don't add `TestMain` outside of `rest_service_test.go` files.
- Don't compare `.Error()` strings with `assert.Equal`; use `require.ErrorIs` or `require.ErrorContains`.
- Don't share mutable state between parallel subtests.
- Don't depend on test execution order; every test must be self-contained.
- Don't use `errors.New` for domain sentinel errors; use `types.ConstError`.
- Don't construct real datasources or database clients in controller or REST service tests.
- Don't use `nil` as logger when the code under test calls log methods.
- Don't place `t.Skip()` after `t.Parallel()`.
- Don't commit production code without corresponding tests; every public function needs at least a success and an error-path test.
- Don't write trivial tests that only check constructor return values or `!= nil`; test real behavior (input → output → side effects).
- Don't bypass RED/GREEN/REFACTOR sequencing unless impossible; if impossible, document `Pending Verification` rationale and exact follow-up commands.
- Don't write nondeterministic tests that depend on wall-clock timing, random output, or test execution order.

---

## Stack-Specific Examples

### Example A — Mockery constructor and EXPECT fluent API

```go
// Example: backend/internal/course/mock/ (generated)
mockCtrl := coursemock.NewMockController(t)
mockCtrl.EXPECT().
    CourseDetails(mock.Anything, "course-slug").
    Return(&course.CourseDetails{ID: "cid"}, nil)
```

### Example B — Logger for tests

```go
// Example: backend/internal/course/rest_service_test.go :: TestRegisterRoutes
logger := slog.New(slog.NewTextHandler(io.Discard, nil))
```

### Example C — Database test with testcontainers

```go
// Example: backend/internal/course/datasource_test.go :: TestGetCourse
testSuite := testutil.NewDatabaseTestSuite(t, "course_test")
```

### Example D — Auth context for handler tests

```go
// Example: backend/internal/shared/testutil/testutil.go :: ContextValuesUser
ContextValues: testutil.ContextValuesUser()
```

### Example E — Login session context for controller tests

```go
// Example: backend/internal/content/controller_test.go
ctx := auth.ContextWithLoginSession(context.Background(), "session-id")
result, err := ctrl.SomeMethodNeedingLoginSession(ctx, arg)
```

### Example F — ErrorContains for wrapped errors

```go
// Example: backend/internal/course/controller_test.go
require.ErrorContains(t, err, "can't enroll after the start of the second week")
```

### Example G — .Once() for multiple calls with different returns

```go
// Example: backend/internal/shared/sanity/sanity_cache_test.go :: TestCDNBlockAfterFlush
mockClock.EXPECT().
    Now().
    Return(time.Date(2025, 1, 1, 0, 0, 0, 0, time.UTC)).
    Once()
// ... later in same test, second call returns different time:
mockClock.EXPECT().
    Now().
    Return(time.Date(2025, 1, 1, 0, 1, 0, 0, time.UTC)).
    Once()
```

### Example H — Pointer helper in expected structs

```go
// Example: backend/internal/content/controller_test.go
assert.Equal(t, &content.Progress{
    CompletedAt: to.Ptr(time.Date(2024, 10, 31, 0, 0, 0, 0, time.UTC)),
}, result)
```

---

## Verification Checklist

- [ ] Run the relevant focused backend tests while developing.
- [ ] Before PR or push readiness, run the project's backend CI commands (or a
  local parity script such as `scripts/dev/run-backend-ci-checks.sh` when
  present) from a clean checkout of the candidate revision.
- [ ] Confirm new test file uses `package <domain>_test` (or document white-box exception reason).
- [ ] Confirm `t.Parallel()` is present in every `TestXxx` and every `t.Run` with assertions.
- [ ] Confirm no `mock/` files were edited; if mocks changed, run `cd backend && mockery`.
- [ ] Confirm `TestMain` is only in `rest_service_test.go` files.
- [ ] Confirm error assertions use `require.ErrorIs` or `require.ErrorContains`, not string comparison.
- [ ] Confirm no `//go:build` build tags were added.
- [ ] Confirm `test := test` guard is present in every `for _, test := range tests` loop.
- [ ] Confirm every new public function has at least one success and one error-path test.
- [ ] Confirm `t.Skip()` appears before `t.Parallel()` in skipped tests.
- [ ] Confirm RED evidence exists (or `Pending Verification` rationale + follow-up commands are documented).
- [ ] Confirm bug fixes include a regression test that failed before the fix and passes after it.
- [ ] Confirm deterministic test design (no wall-clock/order-dependent flake pattern introduced).

---

## Change and Maintenance Metadata

- Update `Last verified` date on every substantive edit to this file.
- Re-verify rules against the codebase whenever a major Go version upgrade occurs or a new domain package is added.
- If the testutil API changes (new helpers, deprecated symbols), update §15 in the same change.
- If mockery is upgraded from v3, re-verify the constructor pattern in §5.
