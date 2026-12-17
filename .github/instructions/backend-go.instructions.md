---
description: Go implementation rules for layered backend architecture, data access, error handling, tooling, and verification.
applyTo: "backend/**/*.go, backend/go.mod, backend/internal/shared/sql/**/*.sql, backend/internal/shared/sql/sqlc.yaml, backend/services/**/*.go"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# Go backend instructions

## Purpose

Go engineering guidance for a layered Go backend.
Covers architecture, error handling, data access, observability, testing, and code generation.
Read this with `backend-conventions.instructions.md` for naming and file placement,
and `backend-go-tests.instructions.md` when you touch `*_test.go`.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

## Scope

- All Go source under `backend/`.
- Domain modules usually follow `backend/internal/<domain>/`, with explicit
  deviations for `email/` and `storage/`.
- Service entry points: `backend/services/api/main.go` and `backend/services/consumers/main.go`.
- Out of scope: frontend TypeScript/Next.js code.

---

## Quick Start (Get Up to Speed Fast)

When dropped into a task on this codebase, do this first:

1. **Identify the domain** — find the relevant `backend/internal/<domain>/` directory.
2. **Follow the dominant shape** — most HTTP domains read as `datasource.go`
   (DB) → `controller.go` (logic) → `rest_service.go` (HTTP).
3. **Check deviations before assuming uniformity** — `email/` is consumer-only,
   `storage/` uses `gcp_storage.go`, `dataimport/` is importer/job logic rather
   than an HTTP domain, and `content/` and `course/` carry extra files beyond
   the basic triad.
4. **Check `services/api/main.go :: main`** — all constructor wiring lives there; it shows how dependencies compose.
5. **Check `internal/shared/types/errors.go`** — sentinel errors; understand these before writing any error-handling code.
6. **Never edit generated files** — `internal/shared/sql/*.go` (sqlc) and `*/mock/*.go` (mockery) are immutable.
7. **Choose the right validation surface** — for PR or push readiness, run
   the commands from the project's backend CI workflow (or a local parity script
   such as `scripts/dev/run-backend-ci-checks.sh` when present) on a clean
   checkout of the candidate revision. Direct `golangci-lint`, `go test`,
   `go generate`, and `go build` commands are focused development aids, not
   backend CI parity proof.

**Constructor wiring chain** (example from `services/api/main.go`):

```go
ds      := content.NewDataSource(logger, sqlPool, mongoClient, ...)
dsCache := content.NewDataSourceCache(ds, cache, logger, ttl, clock)
ctrl    := content.NewController(logger, dsCache, cms, flags, ...)
svc     := content.NewRESTService(logger, ctrl, permVerifier, etagHandler)
server.RegisterService(svc)
```

**Reference domain**: `backend/internal/org/` in this guide. In another codebase, pick the smallest complete domain and read it first.

**Import order** (3 groups, blank-line-separated):

1. Stdlib
2. Third-party
3. Internal (`github.com/example-org/example-app/backend/...`)

Package aliases for collision avoidance: `cachepkg`, `appsql`, `sharedemail`, `pubsubpkg`, `coursepkg`, `userpkg`.

## Validation Surfaces

- Find the backend workflow in `.github/workflows/` and treat it as the source of
  truth for CI (or run a local parity script such as
  `scripts/dev/run-backend-ci-checks.sh` when present). A typical backend job runs:
  - `go mod tidy && git diff --exit-code`
  - `go test -shuffle=on -race ./...`, with `ENABLE_TESTCONTAINERS=1` for database tests
  - the migration check, for example `./migrations-check.sh internal/shared/sql/migrations`
  - `go generate ./... && git diff --exit-code`
  - `go build -v ./...`
- A local lint task may not be a pure check. Read it first: tasks often run
  `golangci-lint` with `--fix`, plus `go mod tidy`, `go fmt`, and `go vet`.
- The local toolchain pin can be newer than `backend/go.mod`. Match CI semantics
  to `backend/go.mod` and the workflow, not to the local tool manager.

## Fast Task Playbooks

### Add or change an HTTP endpoint

1. Update `<domain>/rest_service.go` route registration and handler.
2. Keep auth middleware explicit per route: `auth.MustBeAuthenticated`, `auth.OptionallyAuthenticated(...)`, and/or `permissionVerifier.MustHavePermission(...)`.
3. Add/adjust controller interface in `rest_service.go` (private lowercase interface).
4. Implement controller logic in `<domain>/controller.go` and datasource call in `<domain>/datasource.go`.
5. Map domain errors via `shared.ErrorToHTTPStatusCode(err)` (do not hardcode domain error status codes).
6. Add table-driven endpoint tests with `testutil.GinEndpointTester` in `<domain>/rest_service*_test.go`.

### Add or change SQL

1. Edit `backend/internal/shared/sql/queries/*.sql`.
2. Keep sqlc query annotation format: `-- name: QueryName :one|:many|:exec`.
3. Regenerate via `go generate -C ./backend/ -x ./...` (repo root) or `go generate -x ./...` (from `backend/`).
4. Use generated methods from `internal/shared/sql/*.sql.go`; do not patch generated files.

Why this matters: `backend/internal/shared/traced/sql.go` extracts span names from sqlc query headers. Missing `-- name:` annotations can break tracing query-name extraction.

### Add or change cache bust behavior

1. Route must include `ginmiddleware.CacheBustable(permissionVerifier)`.
2. Caller sends `BustCache` header.
3. Requester must have `auth.PermissionBustCache`.
4. Middleware sets `cache` response header to `busted` and context via `cache.BustCacheContext(...)`.

### Add or change async queue behavior

1. Use `delayedqueue.DelayedQueue` (`Push`, `Pop`, `Ack`, `Close`) in `backend/internal/shared/delayedqueue/`.
2. Treat empty queue as `types.ErrNothingThere` from `Pop`.
3. Always `Ack` only after successful processing.
4. Remember queue has a timeout requeuer goroutine; keep shutdown via `Close` in cleanup flows.

### Add or change auth/context behavior

1. `auth.ParseAuth(...)` sets `auth.ContextKeyUser` on Gin context.
2. Login session (`session` cookie) is attached to request context via `auth.ContextWithLoginSession(...)`.
3. Controllers must consume request context (`c.Request.Context()`), not Gin context.

---

## Critical Gotchas

| #   | Gotcha                                                                       | Correct Pattern                                                            |
| --- | ---------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| 1   | Never use `*string` for nullable Postgres columns                            | `pgtype.Text`, `pgtype.Timestamptz`                                        |
| 2   | Never hand-write SQL that sqlc could generate                                | Add to `queries/*.sql`, run `go generate`                                  |
| 3   | Never edit `internal/shared/sql/` (except `queries/` and `migrations/`)      | sqlc-generated; immutable                                                  |
| 4   | Never edit `mock/` directories                                               | mockery-generated; immutable                                               |
| 5   | Use `ConstError` for sentinel errors, not `errors.New`                       | `const ErrFoo = ConstError("foo")`                                         |
| 6   | Gin handlers must NOT return errors                                          | Write to `c.JSON`/`c.String` then `return`                                 |
| 7   | `context.WithValue` keys must be typed, never raw strings                    | Private `contextKey` type; Gin keys are plain strings (API design)         |
| 8   | A project can have more than one Redis client                                | Connect to the correct one per use case                                    |
| 9   | MongoDB uses `bson` tags for reads, not `json`                               | `bson:"fieldName"` for decoding                                            |
| 10  | `metadata.OnGCE()` gates GCP behavior                                        | Check before adding cloud-only code                                        |
| 11  | Interfaces are private (lowercase) in domain packages                        | `type controller interface` (exception: `org.DataSource`)                  |
| 12  | Time/UUID must use `types.Clock` / `types.UUIDGenerator`                     | Never call `time.Now()` or `uuid.New()` directly                           |
| 13  | Cache errors are **logged, never returned**                                  | App must work if cache is fully down                                       |
| 14  | Context user is on Gin context; login session on request context             | `c.Get(ContextKeyUser)` vs `context.WithValue(...)`                        |
| 15  | A `go.mod` `replace` directive can pin a driver version                      | Find the reason before changing or removing it                             |
| 16  | Postgres has two pools: read-write (`SQLPool`) and read-only (`SQLReadPool`) | Use read pool for SELECT queries                                           |
| 17  | Test DB requires `ENABLE_TESTCONTAINERS` to be non-empty                     | Tests silently skip otherwise                                              |
| 18  | **Lint command is `golangci-lint run`**                                      | Confirm flags in the project's task and hook config                        |
| 19  | Raw SQL through traced DB wrappers must include sqlc query headers           | `traced/sql.go` expects `-- name: ... :...` for span naming                |
| 20  | Never log a JWT, even for a local static verifier                            | Print only that the static verifier is enabled                             |
| 21  | `BustCache` header alone does nothing                                        | Route must include `ginmiddleware.CacheBustable(permissionVerifier)`       |

---

## Module Structure

**Module**: `github.com/example-org/example-app/backend` (example path; read `backend/go.mod` for the real module path and Go version)

```
backend/
├── go.mod, generate.go, tools.go      # Module root + codegen/tool directives
├── services/
│   ├── api/main.go                    # PRIMARY entry point — HTTP API server
│   ├── consumers/main.go              # Async queue consumers (email, completion)
│   └── video-upload/main.go           # Standalone video upload service
├── jobs/                              # One-off batch jobs
│   ├── course-emails/main.go
│   └── document-export/main.go
├── cmd/                               # CLI tools (data migration, import)
│   └── courses-loader/
├── internal/                          # ALL business logic
│   ├── content/                       # Content domain (largest)
│   ├── course/                        # Course management
│   ├── user/                          # User management
│   ├── org/                           # Organization management
│   ├── entitlement/                   # License/entitlement
│   ├── navigation/                    # Navigation structures
│   ├── email/                         # Email consumer handlers (no REST)
│   ├── storage/                       # GCP Storage operations
│   ├── dataimport/                    # Importer internals for a data migration
│   └── shared/                        # Cross-domain shared code
│       ├── auth/                      # JWT, middleware, permission verifier
│       ├── cache/                     # Cache interface + Redis/Memory impls
│       ├── cmd/                       # Config loading, connections, lifecycle
│       ├── badgeprovider/             # BadgeProvider badge API client
│       ├── delayedqueue/              # SQL-backed delayed queue
│       ├── email/                     # Email via PubSub
│       ├── featureflag/               # Feature flag manager (Redis or vendor)
│       ├── ginmiddleware/             # Custom Gin middleware
│       ├── pubsub/                    # PubSub abstraction (Firestore)
│       ├── sanity/                    # Sanity CMS client + cache
│       ├── sql/                       # sqlc-generated code, queries, migrations
│       ├── testutil/                  # Test helpers (GinEndpointTester, DB suite)
│       ├── traced/                    # Sentry tracing decorators
│       ├── types/                     # Sentinel errors, constants, Clock, UUID
│       │   └── to/                    # Generic converters (Ptr, Timestamptz)
│       ├── mediahost/                 # Media-host API client
│       └── util/                      # Small utilities (Varchar, NonZero)
```

**Domain module canonical files** — every domain under `internal/<domain>/`:

| File                    | Role                                          |
| ----------------------- | --------------------------------------------- |
| `model.go`              | Pure domain types; no DB or HTTP imports      |
| `datasource.go`         | Raw DB access via sqlc (Postgres) and MongoDB |
| `datasource_cache.go`   | Cache decorator embedding `*DataSource`       |
| `controller.go`         | Orchestration and business logic              |
| `rest_service.go`       | Gin routes and HTTP handlers                  |
| `rest_service_admin.go` | Admin-only routes (some domains)              |
| `mock/mock_*.go`        | Generated mocks — never edit manually         |

**Domain deviations from the standard triad:**

| Domain         | Key deviations                                                                             |
| -------------- | ------------------------------------------------------------------------------------------ |
| `content/`     | Largest; adds `cms_sanity.go`, `export.go`, `completion_checker.go`; extra `cms` interface |
| `course/`      | `datasource_cache.go`, `rest_service_admin.go`; sentinel `ErrNoLateJoins`                  |
| `user/`        | `rest_service_admin.go`, `cms_sanity.go`; extra `cms` interface                            |
| `org/`         | `rest_service_admin.go`; **exported** `DataSource` interface (exception to private rule)   |
| `entitlement/` | `authority.go` — `Authority` type consumed by `course`                                     |
| `navigation/`  | Simplest triad — no deviations                                                             |
| `storage/`     | `gcp_storage.go` instead of `datasource.go`; interface named `storage`                     |
| `email/`       | Consumer-only (no REST service); `NewCompletionEmailHandler(...).StartHandling(ctx)`       |
| `dataimport/`  | Importer/job package; no REST triad; keep import logic out of HTTP domains                 |

---

## Naming Conventions

| Concern             | Convention                               | Example                                                         |
| ------------------- | ---------------------------------------- | --------------------------------------------------------------- |
| Domain packages     | short, lowercase, singular               | `course`, `content`, `user`                                     |
| Domain files        | fixed canonical names                    | `datasource.go`, `controller.go`, `rest_service.go`, `model.go` |
| Constructors        | `New<Type>(...)` returning concrete type | `NewController`, `NewRESTService`                               |
| Internal interfaces | lowercase, in the consuming file         | `type controller interface` in `rest_service.go`                |
| Public types        | PascalCase                               | `DataSource`, `DataSourceCache`, `RESTService`                  |
| Cache keys          | `"domain.%v:qualifier"`                  | `"course.%d:week-contents"`                                     |
| Log key constants   | `Key` / `LogKey` prefix in `types`       | `types.KeyErr`, `types.LogKeyUserID`                            |
| Test packages       | external black-box `_test` suffix        | `package course_test`                                           |

**Package declarations:** each `.go` file has exactly one `package` line. Preserve the existing declaration when editing; use the same package name as neighbouring files when creating.

---

## Error Handling

### Shared Sentinel Errors — `internal/shared/types/errors.go`

```go
const (
    ErrNotFound         = ConstError("not found")
    ErrDuplicateKey     = ConstError("duplicate key")
    ErrNotAuthorized    = ConstError("not authorized")
    ErrNoUpdates        = ConstError("nothing was updated")
    ErrNothingThere     = ConstError("nothing there")
    ErrOrganizationFull = ConstError("organization is full")
    ErrInvalidOption    = ConstError("invalid option")
)
```

### Domain-Specific Sentinels

| Error                            | Location                      | Uses                       |
| -------------------------------- | ----------------------------- | -------------------------- |
| `ErrUnsupportedSanityOperation`  | `content/controller.go`       | `types.ConstError(...)`    |
| `ErrNoLateJoins`                 | `course/controller.go`        | `types.ConstError(...)`    |
| `ErrNoContextUser`               | `shared/auth/middleware.go`   | `errors.New(...)`          |
| `ErrLoginSessionNotSetInContext` | `shared/auth/middleware.go`   | `errors.New(...)`          |
| `ErrDummy`                       | `shared/testutil/testutil.go` | Test sentinel → 418 Teapot |

### Error Normalization Chain

```
Datasource (raw DB error)
  → NormalizeSQLError / NormalizeMongoError → domain sentinel
    → Controller (business logic; may return sentinels directly)
      → REST handler → ErrorToHTTPStatusCode → c.String(status, err.Error())
```

- `NormalizeSQLError(err)`: `pgx.ErrNoRows` → `ErrNotFound`; duplicate-key substrings → `ErrDuplicateKey`
- `NormalizeMongoError(err)`: `mongo.ErrNoDocuments` → `ErrNotFound`
- `cache/redis.go`: normalizes `redis.Nil` → `types.ErrNotFound` internally

**Wrapping:** `fmt.Errorf("controller failed to ...: %w", err)` at each layer.
Always use `errors.Is()` — never compare `.Error()` strings.
Never return HTTP status codes from datasource or controller layers.

**HTTP status mapping** (`shared/http.go :: ErrorToHTTPStatusCode`):
`ErrNotFound` → 404 · `ErrNotAuthorized` → 401 · `ErrNoUpdates` → 304 · `ErrOrganizationFull` → 409 · `ErrDummy` → 418 · default → 500.

---

## Type Patterns

| Type                          | Location                        | Purpose                                                                           |
| ----------------------------- | ------------------------------- | --------------------------------------------------------------------------------- |
| `ConstError`                  | `shared/types/errors.go`        | `type ConstError string`; sentinel errors (const-capable, `errors.Is` compatible) |
| `Clock`                       | `shared/types/time.go`          | `interface { Now() time.Time }`; prod: `TimeClock`; mock in tests                 |
| `UUIDGenerator`               | `shared/types/uuid.go`          | `interface { New() string }`; prod: `GoUUIDGenerator`; mock in tests              |
| `to.Ptr[T]`                   | `shared/types/to/converters.go` | Generic pointer helper                                                            |
| `to.TimestamptzToTimePtr`     | `shared/types/to/converters.go` | `pgtype.Timestamptz` → `*time.Time`                                               |
| `shared.TimePtrToTimestamptz` | `shared/database.go`            | `*time.Time` → `pgtype.Timestamptz`                                               |
| `Varchar`                     | `shared/util/`                  | JSON-serializable string type with `Bytes()`, `String()`, `MarshalJSON()`         |
| `NonZero[T comparable]`       | `shared/util/`                  | Returns first non-zero value from variadic args                                   |

**Permission bitmasks** (`shared/auth/model.go`): `const PermissionEntitlementRead uint64 = 1 << iota`.
Roles map to permission masks; enforce via `permissionVerifier.MustHavePermission(permission)` as route middleware. Supports up to 64 permissions.

---

## Config Loading

Config is a single flat struct loaded once at startup via `backend/internal/shared/cmd/config.go :: LoadConfig`.
`metadata.OnGCE()` gates GCE-vs-local behavior (logger, auth provider, `.env` loading).
Pass `*EnvConfig` through constructors — never call `os.Getenv` in domain code.
`EnvConfig` uses `env` struct tags parsed by `caarlos0/env v11` — no Viper, no YAML.

Typical field groups: database DSNs, cache addresses and TTLs, auth settings, CMS settings, external URLs, storage, CORS, and integration credentials. Read `EnvConfig` and `.env.dist` for the real names, and never log the loaded struct.

---

## Database Patterns

### Postgres / sqlc

- Write SQL in `backend/internal/shared/sql/queries/*.sql` — one file per domain.
- Regenerate: `go generate -C ./backend/ -x ./...` (repo root) or `go generate -x ./...` (from `backend/`, via `backend/generate.go`).
- Generated files (`querier.go`, `models.go`, `*.sql.go`) are tagged `// Code generated by sqlc. DO NOT EDIT.` — never patch them.
- Nullable fields: `pgtype.Timestamptz`, `pgtype.Text`; helpers `shared.TimePtrToTimestamptz()` and `to.TimestamptzToTimePtr()`.
- Write pool: `connections.SQLPool`; read pool: `connections.SQLReadPool`.
- Migrations: embedded via `//go:embed`, run at startup by `backend/internal/shared/sql/migrate.go :: RunMigrations`.
- Pool size (`maxPostgresConnections`) and connection timeout are set in `cmd/connect.go`. Check total connections across instances before raising them.

**Transactions:**

```go
tx, err := pool.BeginTx(ctx, pgx.TxOptions{})
if err != nil { return err }
defer tx.Rollback(ctx)
q := queries.WithTx(tx)
// ... operations with q ...
return tx.Commit(ctx)
```

**Batch inserts:** `pgx.Batch` + `connection.SendBatch()`.

**SQL query naming** (required format for span extraction by `traced/sql.go`):

```sql
-- name: GetCourseByID :one
SELECT * FROM courses WHERE id = $1;
```

### MongoDB

- Driver: `go.mongodb.org/mongo-driver`; read `go.mod` for the version and any `replace` directive.
- In this example it serves legacy data that has not moved to Postgres.
- Struct tags: `bson:"fieldName"` for reads; `json:"fieldName"` for JSON encode.
- Pattern: `bson.D{{Key: "_id", Value: objectID}}`.
- Monitor: `traced.NewMongoMonitor()` for Sentry tracing.

### Redis

- Driver: `github.com/redis/go-redis/v9`.
- Example with two clients: `redisCache` (primary `config.RedisAddress`), `legacyRedisCache` (legacy `config.LegacyRedisAddress`).
- Key namespaces: general cache (`"domain.%v:qualifier"`), ETags (`"etag.{type}:{id}"`), feature flags (`"feature-flag:{flagName}"`).

---

## HTTP / REST Layer

**Server setup** — `backend/internal/shared/server.go :: NewHTTPServer` with functional options:

```go
shared.NewHTTPServer(address, logger, []shared.HTTPServerOption{
    shared.WithTracing(...),
    shared.WithCORS(origins),
    shared.WithAuth(authProvider, logger),
}...)
```

**Middleware stack order** (insertion order matters):

1. `gin.Recovery()` — panic recovery
2. `gzip.Gzip(gzip.BestSpeed)` — response compression
3. `ginmiddleware.LogRequest(logger)` — structured request logging
4. `ginmiddleware.ContextWithTimeout(100s)` — request deadline
5. Sentry tracing (via `WithTracing`)
6. CORS (via `WithCORS`)
7. `auth.ParseAuth(provider, logger)` — JWT from `Authorization` header or `auth` cookie

**Route registration:**

```go
func (s *RESTService) RegisterRoutes(engine *gin.Engine) {
    g := engine.Group("/courses")
    g.GET("",       auth.OptionallyAuthenticated(s.Authenticated, s.Unauthenticated))
    g.PUT("/join",  auth.MustBeAuthenticated, s.JoinCourseEndpoint)
}
```

**Handler signature pattern:**

```go
func (s *RESTService) SomeEndpoint(c *gin.Context) {
    id, err := strconv.Atoi(c.Param("id"))
    if err != nil {
        c.String(http.StatusBadRequest, err.Error())
        return
    }
    user, err := auth.GetContextUser(c)
    if err != nil {
        c.String(http.StatusUnauthorized, err.Error())
        return
    }
    result, err := s.controller.SomeMethod(c.Request.Context(), id, user.ID)
    if err != nil {
        c.String(shared.ErrorToHTTPStatusCode(err), err.Error())
        return
    }
    c.JSON(http.StatusOK, result)
}
```

**Auth middleware chain:**

1. `auth.ParseAuth(provider, logger)` — global; extracts JWT, sets `ContextUser` in Gin context
2. `auth.MustBeAuthenticated` — per-route; aborts 401 if no context user
3. `auth.OptionallyAuthenticated(authedHandler, unauthHandler)` — dispatches to different handlers
4. `permissionVerifier.MustHavePermission(permission)` — per-route; checks bitmask

**Context keys:**

| Key                      | Storage                               | Access                                                             |
| ------------------------ | ------------------------------------- | ------------------------------------------------------------------ |
| `ContextKeyUser`         | Gin context (`c.Set`/`c.Get`)         | `auth.GetContextUser(c)` → `*ContextUser{ID, Roles, Entitlements}` |
| `ContextKeyLoginSession` | Request context (`context.WithValue`) | `auth.GetContextLoginSession(ctx)`                                 |
| `ContextKeyCacheBust`    | Request context                       | `cache.BustCache(ctx)`                                             |

Controllers receive `context.Context`, not `*gin.Context`. Login sessions use `context.WithValue` because controllers have no Gin access.
Never store `*http.Request` as a struct field on long-lived HTTP client types.

---

## Logging

- Library: `log/slog` (stdlib) — no third-party logger.
- Pass `*slog.Logger` via constructor to every struct — no package-level global logger.
- GCP severity wrapper on GCE: `backend/internal/shared/slog_handler_gcp.go :: NewGCPHandler` adds `severity` field for Cloud Logging.
- Canonical key constants in `backend/internal/shared/types/const.go`: `types.KeyErr = "err"`, `types.LogKeyUserID = "userID"`.
- Standard call: `logger.Error("msg", slog.String(types.KeyErr, err.Error()))`.
- Structured middleware logging: `logger.LogAttrs(ctx, level, "gin", attrs...)`.
- Client IP: last octet masked to `XXX` in request logs.
- Log level: `LOG_LEVEL` env var.

---

## Caching

**`Cache` interface** — `backend/internal/shared/cache/cache.go`:

```go
type Cache interface {
    Get(ctx context.Context, key string) (string, error)          // miss → types.ErrNotFound
    Set(ctx context.Context, key string, value any, expiration time.Duration) error
    Delete(ctx context.Context, key string) error
    DeleteMatching(ctx context.Context, pattern string) error
    Flush(ctx context.Context) error
}
```

Implementations: `RedisCache` (go-redis v9); `MemoryCache` (maypok86/otter/v2).

**Multi-tier chain** (Sanity client pattern in `services/api/main.go`):

```go
sanity.NewClientCache(
    cachepkg.NewMemoryCache(maxCacheSize),                          // L1: in-memory
    sanity.NewClientCache(redisCache, httpClient, ...),             // L2: Redis + HTTP
    logger, ttl, clock,
)
```

**`DataSourceCache` pattern:** Embeds `*DataSource` for pass-through. Cache errors are **logged, never returned**.

Cache lookup pattern:

```go
value, err := d.cache.Get(ctx, key)
switch {
case errors.Is(err, types.ErrNotFound):
    // Cache miss — fetch live, then cache.Set(...)
case err != nil:
    d.logger.Error("cache get failed", slog.String(types.KeyErr, err.Error()))
    // Fall through to live fetch
default:
    return parseValue(value) // Cache hit
}
```

**Cache bust:** `ginmiddleware.CacheBustable(permVerifier)` — requires `PermissionBustCache`; triggered by `BustCache` request header.
Never add cache-invalidation logic outside the established flow — reference: `backend/internal/content/controller.go :: (Controller).SanityCMSWebhook`.

---

## Async Processing

**`DelayedQueue`** — `backend/internal/shared/delayedqueue/delayed_queue.go`:

```go
type DelayedQueue interface {
    Push(ctx context.Context, message Message) error
    Pop(ctx context.Context) (id int, message *Message, err error)
    Ack(ctx context.Context, id int) error
    Close(ctx context.Context) error
}
```

`Message.Key` allows upsert dedup. SQL-backed (`delayed_messages` table); background goroutine handles timeout requeuing.

**Topics:** `email.DelayedQueueTopic` (course email notifications), `content.DelayedQueueCompletionCheck` (deferred completion check).

**Email via PubSub:** `shared/email/pubsub.go` → `shared/pubsub/` (Firestore PubSub). Templates: `TemplateCourseEnroll`, `TemplateCourseStart`, `TemplateCourseCompleted`, `TemplateCourseClosure`.

**Consumer binary** (`services/consumers/main.go`):

```go
go handler.StartHandling(ctx)          // email completion handler
go completionChecker.StartHandling(ctx) // content completion checker
```

---

## Feature Flags

**`Manager` interface** — `backend/internal/shared/featureflag/featureflag.go`:

```go
type Manager interface {
    IsFlagEnabled(ctx context.Context, feature string) (bool, error)
    IsFlagEnabledForUser(ctx context.Context, userID, feature string) (bool, error)
    SetFlagForUser(ctx context.Context, userID, feature string, enabled bool) error
}
```

`NewRedisManager`: Redis Sets per key `"feature-flag:<name>"` (members: user IDs or `"all"` for everyone). In-memory TTL cache (30s) via `sync.Mutex`-protected map avoids per-request Redis calls. `SetFlagForUser` uses `SADD`/`SREM`.

`NewAmplitudeManager`: alternative implementation with the same 30s cache pattern.

Flag constants in `shared/types/const.go`: `types.FeatureFlagBetaFeature = "app-feature-flag-beta-feature"`.

---

## Context and Concurrency

- Pass `c.Request.Context()` from Gin handlers all the way to datasource — never use `context.Background()` mid-request.
- 100s deadline via `ginmiddleware.ContextWithTimeout`; do not override in handlers.
- Goroutines: always know how they exit; use `sync.WaitGroup` or `errgroup.Group` for parallel operations.
- Test context: `t.Context()` (Go 1.24+).

**Graceful shutdown** — `shared/cmd/cmd.go :: RunAndWaitForTermination`:

```go
func RunAndWaitForTermination(runFn, cleanupFn func()) {
    defer cleanupFn()
    go runFn()
    quit := make(chan os.Signal, 1)
    signal.Notify(quit, os.Interrupt, syscall.SIGINT, syscall.SIGTERM)
    <-quit
}
```

Shutdown sequence: `SIGINT`/`SIGTERM` → 5s HTTP shutdown (`ShutdownTimeout`) → `sentry.Flush(2s)` → connection teardown.

---

## Tracing and Observability

Every infrastructure dependency is wrapped with a `traced.*` decorator wired in `main()`:

| File               | Wraps           | Span naming         |
| ------------------ | --------------- | ------------------- |
| `cache.go`         | `cache.Cache`   | `cache.{type}.{op}` |
| `sql.go`           | `DBTX` (pgx)    | `sql.{queryName}`   |
| `auth.go`          | `auth.Provider` | `auth.verify`       |
| `delayed_queue.go` | `DelayedQueue`  | `delayedqueue.{op}` |
| `email.go`         | `email.Service` | `email.send`        |
| `mongo.go`         | Mongo monitor   | `mongo.{op}`        |
| `sanity.go`        | `sanity.Client` | `sanity.{op}`       |
| `mediahost.go`     | `MediaHost`     | `mediahost.{op}`    |

Pattern: `traced.NewXxx(implementation)` returns the same interface with Sentry span tracing added.
All traced files use `//nolint:wrapcheck`. Health-check transactions are filter-listed in `BeforeSendTransaction`.

---

## Dependency Injection

Constructor injection only — no DI framework. All wiring in `backend/services/api/main.go :: main`.
Interfaces defined at point of use; compile-time checks required: `var _ controller = (*Controller)(nil)`.
Blank import `_ "go.uber.org/automaxprocs"` auto-sets `GOMAXPROCS`.

**Key compile-time checks (non-exhaustive):**

| Interface                 | Struct                        | File                                 |
| ------------------------- | ----------------------------- | ------------------------------------ |
| `controller` (per domain) | `*Controller`                 | `{domain}/rest_service.go`           |
| `dataSource` (per domain) | `*DataSource`                 | `{domain}/controller.go`             |
| `cache.Cache`             | `*MemoryCache`, `*RedisCache` | `shared/cache/memory.go`, `redis.go` |
| `DelayedQueue`            | `*SQLDelayedQueue`            | `shared/delayedqueue/sql.go`         |
| `featureflag.Manager`     | `*RedisManager`               | `shared/featureflag/redis.go`        |
| `auth.Provider`           | `*OIDCProvider`               | `shared/auth/`                       |
| `types.Clock`             | `*TimeClock`                  | `shared/types/time.go`               |
| `sql.Querier`             | `*Queries`                    | `shared/sql/querier.go`              |

New domains **must** add `var _ interface = (*struct)(nil)` for every interface implementation.

---

## Testing

- Table-driven tests with `t.Parallel()` at both function and sub-test level.
- Black-box test packages: `package course_test`.
- Assertions: `require.NoError` (fatal), `assert.Equal` (non-fatal) from `testify`.
- Deep comparisons: `google/go-cmp/cmp`.
- Loop variable capture (needed before Go 1.22; keep it where the surrounding tests use it): `test := test` before `t.Run`.

**REST handler tests** — `backend/internal/shared/testutil/testutil.go :: GinEndpointTester`:

```go
tests := []testutil.GinEndpointTest{
    {
        Name: "should return 200",
        Setup: func(t *testing.T) gin.HandlerFunc {
            m := contentmock.NewMockController(t)
            m.EXPECT().SomeMethod(mock.Anything, 1).Return(result, nil)
            return content.NewRESTService(nil, m, ...).SomeEndpoint
        },
        PathParams:     map[string]string{"id": "1"},
        QueryParams:    map[string]string{"q": "test"},
        ContextValues:  testutil.ContextValuesUser(),
        Body:           map[string]any{"field": "value"},
        ExpectedStatus: http.StatusOK,
        ExpectedBody:   map[string]any{"result": "ok"},
    },
}
for _, test := range tests {
    test := test
    t.Run(test.Name, func(t *testing.T) {
        t.Parallel()
        testutil.GinEndpointTester(t, test)
    })
}
```

Use `testutil.ErrDummy` → `http.StatusTeapot` to verify `ErrorToHTTPStatusCode` is exercised.

`ExpectedBody` supports: `nil` (empty body), `string`, `error`, `map[string]any`, `[]map[string]any`.

**Test helpers:**

- `testutil.ContextValuesUser()` — `map[string]any{auth.ContextKeyUser: auth.ContextUser{ID: "userID"}}`.
- `testutil.ErrDummy` — test sentinel → 418.
- `testutil.JSONBodyReader(t, v)` — marshals to JSON `io.Reader`.

**DB integration tests** — `backend/internal/shared/testutil/testutil.go :: DatabaseTestSuite`:
Gated by non-empty `ENABLE_TESTCONTAINERS`; spins up one Postgres container, pinned to the production major version. Each test runs in a **rolled-back transaction** for clean state. Uses real migrations.

```go
suite := testutil.NewDatabaseTestSuite(t, "postgres")
suite.RunTest(t, testutil.DatabaseTest{
    Name:    "creates a record",
    Inserts: []string{"INSERT INTO ..."},
    Test:    func(t *testing.T, q *sql.Queries) { ... },
})
```

**Mock generation** — local tool pins come from `backend/tools.go`. Prefer installing
tools via `go generate -tags tools -x tools.go` so local and CI pins match
`backend/tools.go`. If generated output differs between local and CI, compare
both surfaces before changing codegen inputs.

---

## Code Generation

`backend/generate.go`:

```go
//go:generate sqlc generate -f ./internal/shared/sql/sqlc.yaml
//go:generate mockery --log-level=debug
```

Tool install (from repo root): `go generate -tags tools -x backend/tools.go`.
Tool install (from `backend/`): `go generate -tags tools -x tools.go`.
Codegen (from repo root): `go generate -C ./backend/ -x ./...`.
Codegen (from `backend/`): `go generate -x ./...`.

`mockery` package/interface selection is configured in `backend/.mockery.yaml`.

Read the tool versions from `backend/tools.go` on the active branch before installing. Branches may pin different versions.

**Installed tools** (`backend/tools.go` with `//go:build tools`):

| Tool            | Purpose                                  |
| --------------- | ---------------------------------------- |
| `sqlc`          | SQL → type-safe Go                       |
| `mockery`       | Interface → mock                         |
| `golangci-lint` | Linter (config format differs in v1, v2) |
| `gofumpt`       | Formatter                                |
| `gci`           | Import sorter                            |
| `air`           | Hot reload                               |
| `migrate`       | DB migrations                            |
| `dlv`           | Debugger                                 |
| `gopls`         | Language server                          |

**Development workflow:**

```bash
# From backend/
go generate -tags tools -x tools.go  # Install tools
go generate -x ./...                 # Generate sqlc + mockery code
air                       # Hot-reload dev server
# or
go run ./services/api     # Direct run
```

---

## Required Conventions

### Do

1. Keep domain module layering explicit: `datasource.go` → `controller.go` → `rest_service.go`.
   Transport interfaces in REST layer; persistence interfaces in controller layer.
   Primary reference: `backend/internal/org/`.

2. Keep HTTP concerns in REST services only — bind/validate in the handler; map domain errors via `shared.ErrorToHTTPStatusCode`.

3. Normalize DB errors at datasource boundaries: `NormalizeSQLError` for Postgres, `NormalizeMongoError` for MongoDB.

4. Wrap errors with actionable context using `%w` at every layer.

5. Load config through `EnvConfig` only — pass `*EnvConfig` through constructors.

6. Use sqlc as the SQL source of truth — author SQL in `queries/*.sql`; regenerate; treat generated files as immutable.

7. Wrap all infra dependencies in a `traced.*` decorator before passing to constructors (wiring in `main()` only).

8. Use structured `log/slog`; pass `*slog.Logger` via constructor.

9. Define compile-time interface checks: `var _ MyInterface = (*MyType)(nil)`.

10. Keep the happy path left-aligned: return early on error before the success path.

11. Accept interfaces, return concrete types — define small interfaces (1–3 methods) at point of use.

12. Use `any` over `interface{}`; document exported symbols starting with the symbol name.

13. Use `defer` for cleanup (files, connections, spans).

### Don't

- Don't return HTTP status codes from datasource or controller layers.
- Don't bypass `shared.ErrorToHTTPStatusCode` in handlers for domain errors.
- Don't manually edit sqlc-generated or mockery-generated files.
- Don't read raw env vars in domain code when `EnvConfig` already owns the setting.
- Don't add cache-invalidation logic outside the established flow.
- Don't use non-structured logging for new backend paths.
- Don't create goroutines without a clear exit and cleanup path.
- Don't store `*http.Request` state as struct fields on long-lived types.
- Don't duplicate `package` declarations.
- Don't use `*string`/`*int` for nullable Postgres columns — use `pgtype.*` types.
- Don't call `time.Now()` or `uuid.New()` directly — use `types.Clock` / `types.UUIDGenerator`.
- Don't use global variables — pass dependencies through constructors.
- Don't run ad-hoc raw SQL through traced DB wrappers without sqlc query headers (`-- name: ...`).

---

## Stack-Specific Examples

### Example A: add a new domain endpoint

1. Add route + transport binding in `<domain>/rest_service.go`.
2. Add orchestration/business logic in `<domain>/controller.go`.
3. Add persistence call in `<domain>/datasource.go`.
4. Ensure handler maps domain errors via `shared.ErrorToHTTPStatusCode`.
5. Ensure datasource normalizes DB errors before returning.

Reference module: `backend/internal/org/`.

### Example B: add a new SQL query

1. Add the query (with `-- name: FunctionName :one/:many/:exec` comment) to `backend/internal/shared/sql/queries/*.sql`.
2. Regenerate: `go generate -C ./backend/ -x ./...` (repo root) or `go generate -x ./...` (from `backend/`).
3. Use the regenerated typed method in the datasource; never patch generated files.

### Example C: add a new config value

1. Add field with `env:"VAR_NAME"` tag to `backend/internal/shared/cmd/config.go :: EnvConfig`.
2. Load via `LoadConfig` in the service entry point; pass explicitly through constructors.

### Example D: add a new feature flag

1. Add a string constant to `backend/internal/shared/types/const.go`.
2. Inject `featureflag.Manager` interface into the controller that needs it.
3. Call `manager.IsFlagEnabledForUser(ctx, userID, types.MyNewFlag)` in controller logic.

### Example E: add caching to a datasource method

1. Create `datasource_cache.go`; embed `*DataSource`.
2. `cache.Get` → on `ErrNotFound` call datasource → `cache.Set`. Fail-open: log cache errors, return live result.
3. Use key format matching domain conventions: `"domain.%v:qualifier"`.

---

## Verification Checklist

- [ ] `go generate -C ./backend/ -x ./...` succeeds after SQL/mock changes.
- [ ] `go mod tidy && git diff --exit-code` passes in `backend/`.
- [ ] `go test -shuffle=on -race ./...` passes in `backend/`.
- [ ] Lint: `golangci-lint run` from `backend/`.
- [ ] `./migrations-check.sh internal/shared/sql/migrations` passes when migrations are touched.
- [ ] `go build -v ./...` passes in `backend/`.
- [ ] Before PR or push readiness claims, run the project's backend CI commands
  (or a local parity script such as `scripts/dev/run-backend-ci-checks.sh` when
  present) from a clean checkout of the candidate revision; focused commands above do not prove
  backend CI parity by themselves.
- [ ] No manual edits to generated sqlc or mockery files.
- [ ] New/updated handlers use `shared.ErrorToHTTPStatusCode` — not hardcoded status codes.
- [ ] New types have compile-time interface checks: `var _ SomeInterface = (*NewType)(nil)`.
- [ ] New infra dependencies wrapped with a `traced.*` decorator before wiring.
- [ ] New domain error sentinels use `types.ConstError`, not `errors.New`.
- [ ] Context threaded from `c.Request.Context()` through all layers — no `context.Background()` mid-request.

---

## Change and Maintenance Metadata

- Update `<!-- Last verified: ... -->` on every substantive edit.
- Re-verify when any of the following change:
    - Domain module layering in `backend/internal/<domain>/`
    - sqlc workflow: `backend/generate.go`, `backend/internal/shared/sql/sqlc.yaml`
    - tool pins or codegen validation workflow: `backend/tools.go` and the backend CI workflow
    - Server bootstrap and tracing: `backend/services/api/main.go :: main`, `backend/internal/shared/server.go`
    - Auth patterns: `backend/internal/shared/auth/middleware.go`
    - Cache interface: `backend/internal/shared/cache/cache.go :: Cache`
