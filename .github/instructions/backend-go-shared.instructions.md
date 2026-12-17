---
applyTo: "backend/internal/shared/**"
description: "Conventions and patterns for the backend/internal/shared package."
---

<!-- markdownlint-disable MD013 MD060 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Backend internal/shared instructions

## Purpose

`backend/internal/shared` is the cross-domain infrastructure layer. It owns every piece of code that two or more domain packages (`content`, `course`, `user`, `org`, `entitlement`, `navigation`) share: config loading, DB access, auth, caching, middleware, email/queue, feature flags, observability, and test helpers.

Anything placed here becomes a dependency of the whole backend. Add to it only when the abstraction genuinely serves multiple domains. Single-domain helpers belong in `backend/internal/<domain>/`.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

## Scope

- Applies to all files under `backend/internal/shared/`.
- Covers the sub-packages listed in the map below. Complements (does not repeat) `backend-go.instructions.md`.
- Read `backend-go-tests.instructions.md` alongside this file when the change
  touches `shared/` tests or `testutil`.
- Out of scope: frontend TypeScript, Playwright E2E, domain-level packages (`backend/internal/content/`, etc.).

---

## Sub-Package Map

| Package         | Import suffix                   | Responsibility                                                                 | Key exports                                                                                                                                |
| --------------- | ------------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `shared` (root) | `internal/shared`               | HTTP server, error-to-HTTP mapping, DB error normalization, GCP slog handler   | `NewHTTPServer`, `ErrorToHTTPStatusCode`, `NormalizeSQLError`, `NormalizeMongoError`, `WithCORS`, `WithAuth`, `WithTracing`                |
| `auth`          | `internal/shared/auth`          | Identity-provider JWT parsing, gin auth middleware, bitmask permissions       | `ParseAuth`, `MustBeAuthenticated`, `OptionallyAuthenticated`, `PermissionVerifier`, `GetContextUser`, `OIDCProvider`, `StaticProvider` |
| `cache`         | `internal/shared/cache`         | Cache abstraction, in-memory (otter) and Redis implementations, cache-bust     | `Cache`, `NewMemoryCache`, `NewRedisCache`, `BustCacheContext`, `BustCache`                                                                |
| `cmd`           | `internal/shared/cmd`           | App bootstrap: env config, DB connections, graceful shutdown, logger           | `LoadConfig`, `EnvConfig`, `Connect`, `ConnectResult`, `NewLogger`, `RunAndWaitForTermination`                                             |
| `badgeprovider`        | `internal/shared/badgeprovider`        | BadgeProvider badge API client                                                        | `Client`, `HTTPAPIClient`, `IssueBadge`, `GetTemplates`                                                                                    |
| `delayedqueue`  | `internal/shared/delayedqueue`  | SQL-backed durable async message queue                                         | `DelayedQueue`, `Message`, `NewSQLDelayedQueue`                                                                                            |
| `email`         | `internal/shared/email`         | Async email via Firestore PubSub; template constants                           | `Service`, `NewPubSubEmailService`, `TemplateCourseEnroll`, `TemplateCourseStart`, `TemplateCourseCompleted`, `TemplateCourseClosure`      |
| `featureflag`   | `internal/shared/featureflag`   | Feature flag manager (Redis or Amplitude)                                      | `Manager`, `NewRedisManager`, `NewAmplitudeManager`, `ForAll`                                                                              |
| `ginmiddleware` | `internal/shared/ginmiddleware` | Custom Gin middleware: timeout, cache-bust, request logging, ETag              | `ContextWithTimeout`, `CacheBustable`, `LogRequest`, `NewETagHandler`, `ETagHandler.WithETag`                                              |
| `pubsub`        | `internal/shared/pubsub`        | PubSub abstraction over Firestore; message publish/subscribe                   | `PubSub`, `Message`, `NewFirestorePubSub`, `AttributeNameType`                                                                             |
| `sanity`        | `internal/shared/sanity`        | Sanity CMS GROQ client, cache layer, webhook signature validator               | `Client`, `NewHTTPAPIClient`, `NewClientCache`, `Validator`, `CleanupSanityID`                                                             |
| `sql`           | `internal/shared/sql`           | sqlc-generated Postgres layer, DBTX abstraction, migrations                    | `DBTX`, `Querier`, `New`, `Queries.WithTx`, `MigrateSQL`                                                                                   |
| `testutil`      | `internal/shared/testutil`      | Gin endpoint test harness, Postgres testcontainer suite                        | `GinEndpointTest`, `GinEndpointTester`, `ErrDummy`, `ContextValuesUser`, `NewDatabaseTestSuite`, `DatabaseTestSuite.RunTest`               |
| `traced`        | `internal/shared/traced`        | Sentry tracing decorators for all shared interfaces                            | `NewCache`, `NewSQL`, `NewEmail`, `NewSanity`, `NewDelayedQueue`, `NewAuthProvider`, `NewMediaHost`, `NewMongoMonitor`                     |
| `types`         | `internal/shared/types`         | Sentinel errors, constants, Clock, UUIDGenerator, pgtype helpers, legacy types | `ConstError`, `ErrNotFound`, `ErrDuplicateKey`, `ErrNothingThere`, `Clock`, `UUIDGenerator`, `KeyErr`, `LogKeyUserID`                      |
| `types/to`      | `internal/shared/types/to`      | Generic converters                                                             | `Ptr[T]`, `TimestamptzToTimePtr`                                                                                                           |
| `mediahost`     | `internal/shared/mediahost`     | Media-host project API client with cache layer                           | `MediaHost`, `HTTPAPIClient`, `ClientCache`                                                                                                |
| `util`          | `internal/shared/util`          | Small generic utilities                                                        | `Varchar`, `Jsonify`, `NonZero[T]`                                                                                                         |

---

## Critical Gotchas

| #   | Gotcha                                                                           | Correct Pattern                                                                             |
| --- | -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| 1   | **Never edit `sql/*.sql.go`, `sql/querier.go`, `sql/models.go`**                 | sqlc-generated; edit `.sql` files and run `go generate`                                     |
| 2   | **Never edit any `mock/` file**                                                  | mockery-generated; run `cd backend && mockery` to regenerate                               |
| 3   | **Never use `errors.New(...)` for new sentinel errors in `shared/`**             | `const ErrFoo = types.ConstError("foo")`                                                    |
| 4   | **Never call `time.Now()` or `uuid.New()` directly**                             | Inject `types.Clock` / `types.UUIDGenerator`; mock in tests                                 |
| 5   | **Never return a cache error to the caller**                                     | Log it with `slog.String(types.KeyErr, err.Error())`; treat as cache miss                   |
| 6   | **Never use a raw string as a `context.WithValue` key in `shared/`**             | Private `type contextKey string`; Gin context keys are plain strings by API design          |
| 7   | **`DelayedQueue.Pop` returns `types.ErrNothingThere`, not `types.ErrNotFound`**  | Check `errors.Is(err, types.ErrNothingThere)` in consumers                                  |
| 8   | **`DelayedQueue.Ack` must be called only after successful processing**           | On error: do NOT call `Ack`; the requeuer picks it up after the 1-minute timeout            |
| 9   | **`MemoryCache.Set` requires `value.([]byte)`**                                  | `cache/memory.go :: MemoryCache.Set` — cast before passing                                  |
| 10  | **`featureflag.AmplitudeManager.SetFlagForUser` panics**                         | Use `RedisManager` for `SetFlagForUser`; Amplitude is read-only                             |
| 11  | **`sanity.Client.Query` returns `ErrNotFound` when result is `""` or `"null"`**  | Always guard with `errors.Is(err, types.ErrNotFound)` before unmarshaling                   |
| 12  | **ETag middleware is a no-op when `cacheTTL == 0`**                              | `ginmiddleware/etag.go :: ETagHandler.WithETag` — ensure TTL is non-zero for ETag routes    |
| 13  | **`ginmiddleware.CacheBustable` requires `PermissionBustCache` on the caller**   | The `BustCache` header alone does nothing without the middleware and permission             |
| 14  | **The `session` cookie (login session) is on `c.Request.Context()`, not Gin context** | `auth.GetContextLoginSession(ctx)` where `ctx = c.Request.Context()`                        |
| 15  | **Traced wrappers use `//nolint:wrapcheck` intentionally**                       | Do not remove the annotation; tracing wrappers deliberately skip re-wrapping                |
| 16  | **`NewSQLDelayedQueue` spawns a background goroutine immediately**               | Always call `queue.Close(ctx)` in cleanup/shutdown flows                                    |
| 17  | **Migrations path is hardcoded in `testutil.go`**                                | `file://./../shared/sql/migrations` — tests must be run from their package directory        |
| 18  | **Postgres pool capped at 4 connections**                                        | `cmd/connect.go :: maxPostgresConnections`; do not add pools without understanding this cap |

---

## Package-by-Package Conventions

### `package shared` (root)

**Files**: `database.go`, `http.go`, `server.go`, `slog_handler_gcp.go`.

**`NewHTTPServer`** (`shared/server.go :: NewHTTPServer`): accepts `address string`, `logger *slog.Logger`, variadic `...HTTPServerOption`.

**Middleware insertion order** (hardcoded in `server.go :: NewHTTPServer`; do not reorder):

1. `gin.Recovery()`
2. `gzip.Gzip(gzip.BestSpeed)`
3. `ginmiddleware.LogRequest(logger)`
4. `ginmiddleware.ContextWithTimeout(100s)` — `contextTimeout` constant
5. Sentry tracing (via `WithTracing`)
6. CORS (via `WithCORS`)
7. `auth.ParseAuth(provider, logger)`

**Server constants** (`server.go`): `readHeaderTimeout = 3s`, `contextTimeout = 100s`, `corsMaxAge = 12h`, `sentryTimeout = 2s`.

**Health endpoint** baked at `/health-check` returning 200 (`server.go :: NewHTTPServer`).

**`HTTPServerOption`** (`server.go`): `type HTTPServerOption func(engine *gin.Engine) error`. Pass multiple options to `NewHTTPServer`; each mutates the engine.

**Error-to-HTTP mapping** (`shared/http.go :: ErrorToHTTPStatusCode`):

| Sentinel                    | HTTP |
| --------------------------- | ---- |
| `types.ErrNotFound`         | 404  |
| `types.ErrNotAuthorized`    | 401  |
| `types.ErrNoUpdates`        | 304  |
| `types.ErrOrganizationFull` | 409  |
| `testutil.ErrDummy`         | 418  |
| all others                  | 500  |

**DB error normalization** (`shared/database.go`):

- `NormalizeSQLError(err)` — maps `pgx.ErrNoRows` → `types.ErrNotFound`; duplicate-key substrings → `types.ErrDuplicateKey`.
- `NormalizeMongoError(err)` — maps `mongo.ErrNoDocuments` → `types.ErrNotFound`.
- Call these at the datasource boundary before returning errors to the controller layer.

**Postgres type helpers** (`shared/database.go :: TimePtrToTimestamptz`): converts `*time.Time` → `pgtype.Timestamptz`. The inverse is `types/to :: TimestamptzToTimePtr`.

**GCP logging** (`slog_handler_gcp.go :: NewGCPHandler`): wraps any `slog.Handler` and adds a `severity` field (`DEBUG`/`INFO`/`WARNING`/`ERROR`) for GCP Cloud Logging. Used only when `metadata.OnGCE()` is true.

---

### `package auth`

**Files**: `model.go`, `oidc_provider.go`, `static_provider.go`, `middleware.go`.

**`Provider` interface** (`auth/model.go`): `VerifyIDToken(ctx context.Context, token string) (*Token, error)`.

**`UserClaims` / `ContextUser`** (`auth/model.go`): `UserClaims{UserID, Roles, Entitlements}` from JWT; `ContextUser{ID, Roles, Entitlements}` stored in Gin context.

**Middleware functions** (`auth/middleware.go`):

| Function                                                    | Effect                                                                                                                                                  |
| ----------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ParseAuth(provider, logger)`                               | Global; extracts JWT from `Authorization: Bearer` or `auth` cookie; sets `ContextKeyUser` in Gin context. Permissive — does not abort on missing token. |
| `MustBeAuthenticated`                                       | Per-route; aborts 401 if no context user present.                                                                                                       |
| `OptionallyAuthenticated(authed, unauthed gin.HandlerFunc)` | Per-route; dispatches to `authed` or `unauthed` based on context user presence.                                                                         |
| `PermissionVerifier.MustHavePermission(permission uint64)`  | Per-route; aborts 403 if user's roles don't carry the required bitmask.                                                                                 |

**Context key rules** (`auth/middleware.go`):

- `ContextKeyUser = "user"` (plain string) — stored on Gin context via `c.Set`/`c.Get`.
- `ContextKeyLoginSession` = typed `contextKey("loginSession")` — stored on `c.Request.Context()` via `context.WithValue`.
- Controllers must use `c.Request.Context()` (not `c.Context()`) to access the login session.

**Helpers**:

- `GetContextUser(c *gin.Context) (*ContextUser, error)` — retrieves user from Gin context.
- `GetContextLoginSession(ctx context.Context) (string, error)` — retrieves the `session` cookie from request context.
- `ContextWithLoginSession(ctx context.Context, session string) context.Context` — injects the session value.

**Permissions bitmask** (`auth/model.go`): `const PermissionEntitlementRead uint64 = 1 << iota`. Roles map to masks via `RolePermissions()`. Supports up to 64 permissions. Grant the highest role an explicit mask so a new permission is never added silently.

**`OIDCProvider`** (`auth/oidc_provider.go`): verifies JWTs via `golang-jwt`. This example uses HS256 with `config.JWTSecret`; an OIDC provider usually signs with RS256 or ES256 and publishes a JWKS. Pin the accepted algorithm, issuer, and audience.

**`StaticProvider`** (`auth/static_provider.go`): Fixed user for local dev only; configured when `config.StaticVerifier` is non-empty. It must be impossible to enable in a deployed environment.

---

### `package cache`

**Files**: `cache.go`, `memory.go`, `redis.go`.

**`Cache` interface** (`cache/cache.go :: Cache`):

```go
type Cache interface {
    Get(ctx context.Context, key string) (string, error)  // miss → types.ErrNotFound
    Set(ctx context.Context, key string, value any, expiration time.Duration) error
    Delete(ctx context.Context, key string) error
    DeleteMatching(ctx context.Context, pattern string) error
    Flush(ctx context.Context) error
}
```

**`NewMemoryCache(maximumSize int) *MemoryCache`** (`cache/memory.go :: NewMemoryCache`): otter v2 in-process LRU+TTL. `Set` requires value to be `[]byte`; type-asserts internally.

**`NewRedisCache(client *redis.Client) *RedisCache`** (`cache/redis.go :: NewRedisCache`): go-redis v9 backed. `DeleteMatching` uses `SCAN` + `UNLINK` (non-blocking delete). Both implementations normalize Redis `Nil` → `types.ErrNotFound` internally.

**Cache-bust helpers** (`cache/cache.go`):

- `BustCacheContext(ctx context.Context) context.Context` — injects cache-bust flag (typed `contextKey("cache_bust")`).
- `BustCache(ctx context.Context) bool` — checks for the flag.
- Used by `ginmiddleware.CacheBustable`; consumers (datasource caches) check `cache.BustCache(ctx)` to skip the cache layer.

**Cache key conventions**: `"domain.%v:qualifier"` — example: `"course.%d:week-contents"`. Do not invent new key formats.

**Standard cache-read switch**:

```go
value, err := d.cache.Get(ctx, key)
switch {
case errors.Is(err, types.ErrNotFound):
    // Cache miss — fetch live, then d.cache.Set(ctx, key, value, ttl)
case err != nil:
    d.logger.Error("cache get failed", slog.String(types.KeyErr, err.Error()))
    // Fall through to live fetch — never return cache errors
default:
    return parseValue(value)
}
```

---

### `package cmd`

**Files**: `cmd.go`, `config.go`, `connect.go`.

**`LoadConfig()`** (`cmd/config.go :: LoadConfig`): loads `.env` file locally (not on GCE via `metadata.OnGCE()`), parses env vars into `EnvConfig` using `caarlos0/env v11` struct tags (`env:"NAME" envDefault:"value"`), sets `RUNNING_LOCALLY=true` locally.

**Never call `os.Getenv` in domain code.** Pass `*EnvConfig` through constructors.

**`EnvConfig`** key fields (`cmd/config.go :: EnvConfig`):

| Group         | Fields                                                                       |
| ------------- | ---------------------------------------------------------------------------- |
| Postgres      | `PostgresDSN`, `PostgresReadDSN`                                             |
| MongoDB       | `MongoURI`                                                                   |
| Redis         | `RedisAddress`, `LegacyRedisAddress`                                         |
| Auth          | `JWTSecret`, `StaticVerifier`                                                |
| Sanity        | `SanityProjectID`, `SanityDataset`, `SanityAuthToken`, `SanityWebhookSecret` |
| Cache TTLs    | `CacheTTLContent`, `CacheTTLETag`                                            |
| External URLs | `LegacyAPIURL`, `PublicAppURL`                                             |
| GCP           | `StorageBucket`                                                              |
| CORS          | `CORSAllowOrigin`                                                            |
| Integrations  | `AmplitudeDeploymentKey`, `BadgeProviderAuthToken`, `BadgeProviderOrganizationID`          |

**To add a new config field**: (1) add to `EnvConfig` using the neighboring
env-tag style already present in `config.go`; (2) document it in `.env.dist`;
(3) wire it through `Connect` or pass it to the constructor that needs it; (4)
never read via `os.Getenv` inside a domain package.

When extending `EnvConfig`, follow the immediate neighboring tags and do not
rename existing variables as part of a narrow feature change.

**`Connect(...ConnectToOption) (*ConnectResult, error)`** (`cmd/connect.go :: Connect`): functional-option pattern; all infrastructure connections live here. Postgres pool capped at `maxPostgresConnections = 4`, connection timeout `dbConnectionTimeout = 1s`.

**`NewLogger(logLevel slog.Level) *slog.Logger`** (`cmd/cmd.go :: NewLogger`): JSON output with `NewGCPHandler` on GCE.

**`RunAndWaitForTermination(runFn, cleanupFn func())`** (`cmd/cmd.go :: RunAndWaitForTermination`): runs `runFn` in a goroutine, blocks on `SIGINT`/`SIGTERM`, calls `cleanupFn`. Shutdown timeout constant: `ShutdownTimeout = 5s`.

---

### `package types`

**Files**: `errors.go`, `const.go`, `time.go`, `uuid.go`, `legacy.go`, `to/converters.go`.

**Sentinel errors** (`types/errors.go :: ConstError`). **Always use `types.ConstError`, never `errors.New`, for new sentinels in shared.**

```go
const (
    ErrNotFound         = ConstError("not found")
    ErrDuplicateKey     = ConstError("duplicate key")
    ErrNotAuthorized    = ConstError("not authorized")
    ErrNoUpdates        = ConstError("nothing was updated")
    ErrNothingThere     = ConstError("nothing there")   // empty queue — NOT "entity not found"
    ErrOrganizationFull = ConstError("organization is full")
    ErrInvalidOption    = ConstError("invalid option")
)
```

`ConstError` is `type ConstError string` with an `Error() string` method. It is const-block-safe and works with `errors.Is()` without wrapping.

**Log key constants** (`types/const.go`):

- `KeyErr = "err"` — slog attribute key for error strings.
- `LogKeyUserID = "userID"` — slog attribute key for user ID.
- `FeatureFlagBetaFeature = "app-feature-flag-beta-feature"` — canonical beta flag name.
- `NoOp = "noop"` — marker for no-operation actions.

**`Clock` interface** (`types/time.go :: Clock`): `Now() time.Time`. Production: `TimeClock`. **Never call `time.Now()` directly in domain code.**

**`UUIDGenerator` interface** (`types/uuid.go :: UUIDGenerator`): `New() string`. Production: `GoUUIDGenerator`. **Never call `uuid.New()` directly in domain code.**

**Generic converters** (`types/to/converters.go`):

- `Ptr[T any](n T) *T` — one-line pointer wrapping.
- `TimestamptzToTimePtr(pgtype.Timestamptz) *time.Time` — for reading nullable Postgres timestamps.

---

### `package ginmiddleware`

**Files**: `middlewares.go`, `etag.go`.

**`ContextWithTimeout(d time.Duration) gin.HandlerFunc`** (`ginmiddleware/middlewares.go :: ContextWithTimeout`): injects a deadline on `c.Request.Context()`. Server wires this at `100s` (`contextTimeout`). Do not override per-handler.

**`CacheBustable(permissionVerifier auth.GinPermissionVerifier) gin.HandlerFunc`** (`ginmiddleware/middlewares.go :: CacheBustable`): checks `BustCache` request header, verifies caller has `auth.PermissionBustCache`, sets `cache` response header to `"busted"`, injects cache-bust into context via `cache.BustCacheContext`. All three (header + permission + middleware on route) are required.

**`LogRequest(logger *slog.Logger) gin.HandlerFunc`** (`ginmiddleware/middlewares.go :: LogRequest`): structured request logging. Last IP octet masked to `XXX`. For status >= 400 the response body is buffered and logged. Log level: `Info` for < 500, `Error` for >= 500.

**`ETagHandler.WithETag(key string) gin.HandlerFunc`** (`ginmiddleware/etag.go :: ETagHandler.WithETag`): computes FNV-64a ETag over the response body; serves 304 on match; caches in the shared `Cache`. Key template: `ETagCacheTemplate = "etag.%s:%s"`. When `cacheTTL == 0`, the middleware is a no-op — ensure TTL is non-zero at construction.

---

### `package email`

**Files**: `email.go`, `message.go`, `pubsub.go`.

**`Service` interface** (`email/email.go :: Service`): `SendEmail(ctx context.Context, msg Message) error`.

**`NewPubSubEmailService(pubSub pubsub.PubSub) Service`** (`email/pubsub.go :: NewPubSubEmailService`): publishes to Firestore collection `"mail"` with attribute `type=email`. The Firebase email-sender extension reads from this collection.

**Email types** (`email/message.go :: Message`): `{To, Cc, Bcc []string; Text *MessageText; Template *MessageTemplate}`. Use `MessageTemplate{Name: TemplateName, Data: map[string]any{...}}` for template emails.

**Template name constants** (`email/email.go`):

- `TemplateCourseEnroll`
- `TemplateCourseStart`
- `TemplateCourseCompleted`
- `TemplateCourseClosure`

Email is asynchronous by design. The email service publishes a message; the Firebase extension handles delivery. Do not call external email providers directly.

---

### `package featureflag`

**Files**: `featureflag.go`, `redis.go`, `amplitude.go`.

**`Manager` interface** (`featureflag/featureflag.go :: Manager`):

```go
type Manager interface {
    IsFlagEnabled(ctx context.Context, feature string) (bool, error)
    IsFlagEnabledForUser(ctx context.Context, userID, feature string) (bool, error)
    SetFlagForUser(ctx context.Context, userID, feature string, enabled bool) error
}
```

**`NewRedisManager(client *redis.Client) *RedisManager`** (`featureflag/redis.go :: NewRedisManager`): Redis-set backend. Each flag is a Redis set at key `"feature-flag:<flag>"`. Members are user IDs or `ForAll = "all"` for global enable. 30-second in-process cache via `sync.Mutex`-protected map.

- `IsFlagEnabled(ctx, flag)` = `IsFlagEnabledForUser(ctx, ForAll, flag)`.
- `SetFlagForUser(ctx, userID, flag, true)` → `SADD`; `false` → `SREM`.

**`NewAmplitudeManager(apiKey string) *AmplitudeManager`** (`featureflag/amplitude.go :: NewAmplitudeManager`): Amplitude experiment SDK, same 30s in-process TTL. `fetchTTL = 30s` defined in `amplitude.go`. **`SetFlagForUser` panics** — Amplitude is read-only.

**Flag naming convention**: kebab-case with the project prefix, e.g., `"app-feature-flag-beta-feature"`. The canonical main beta flag constant is `types.FeatureFlagBetaFeature`.

**Usage pattern in a controller**:

```go
enabled, err := s.flags.IsFlagEnabledForUser(ctx, userID, types.FeatureFlagBetaFeature)
if err != nil {
    s.logger.Error("feature flag check failed", slog.String(types.KeyErr, err.Error()))
    // Treat as disabled on error — never block the request
}
if enabled {
    // beta path
}
```

---

### `package delayedqueue`

**Files**: `delayed_queue.go`, `sql.go`.

**`DelayedQueue` interface** (`delayedqueue/delayed_queue.go :: DelayedQueue`):

```go
type DelayedQueue interface {
    Push(ctx context.Context, message Message) error
    Pop(ctx context.Context) (id int, message *Message, err error)
    Ack(ctx context.Context, id int) error
    Close(ctx context.Context) error
}
```

**`Message`** (`delayedqueue/delayed_queue.go :: Message`): `{Key string; Data string; ProcessAfter time.Time}`. `Key = ""` → a random UUID is assigned to avoid deduplication collisions (`delayedqueue/sql.go`).

**`NewSQLDelayedQueue(sqlQuerier sql.Querier, topic string, logger *slog.Logger) *SQLDelayedQueue`** (`delayedqueue/sql.go :: NewSQLDelayedQueue`): spawns a background requeuer goroutine immediately. Requeuer ticks every second; resets messages in-process > 1 minute back to pending (max 3 retries).

**Consumer protocol**:

1. Loop calling `Pop(ctx)` — returns `(id int, *Message, error)`.
2. On `errors.Is(err, types.ErrNothingThere)`: queue empty; sleep/wait.
3. On other errors: log; continue.
4. Process the message.
5. On success: call `Ack(ctx, id)`.
6. On processing failure: do NOT call `Ack`; the requeuer will retry.
7. Always call `Close(ctx)` in cleanup (`defer` at startup).

**`Ack` = hard DELETE from `delayed_messages` table** (`delayedqueue/sql.go`).

---

### `package pubsub`

**Files**: `pubsub.go`, `firestore.go`.

**`PubSub` interface** (`pubsub/pubsub.go :: PubSub`): `Publish(ctx, topic string, msg Message) error`, `Subscribe(ctx, topic string) (<-chan Message, error)`, `NewMessage(data []byte, attributes map[string]string) Message`, `Close() error`.

**`NewFirestorePubSub(ctx, logger, firestoreClient) *FirestorePubSub`** (`pubsub/firestore.go :: NewFirestorePubSub`): publishes by adding a JSON document to the Firestore collection named by `topic`. Subscribe is **not implemented** for Firestore. `Message.Ack()` is a no-op.

**Standard attribute key** (`pubsub/firestore.go :: AttributeNameType = "type"`). Email messages use this attribute with value `"email"`.

---

### `package sanity`

**Files**: `sanity.go`, `sanity_cache.go`, `model.go`, `validator.go`.

**`Client` interface** (`sanity/sanity.go :: Client`): `Query`, `Create`, `CreateOrReplace`, `Update`, `Unset`, `DeleteByID`, `DeleteByQuery`, `RestoreToDate`, `UseCDN(ctx) Client`, `FlushCache(ctx) error`, `Close(ctx)`.

**`NewHTTPAPIClient(logger, projectID, dataset, authToken string) *HTTPAPIClient`** (`sanity/sanity.go :: NewHTTPAPIClient`): rate-limited HTTP clients inside — separate limits for mutations and queries. Take the values from the provider's current documented limits.

**`Query` returns `types.ErrNotFound`** when the Sanity result is `""` or `"null"` — always guard:

```go
err := client.Query(ctx, query, params, &result)
if errors.Is(err, types.ErrNotFound) {
    return nil, types.ErrNotFound
}
```

Slow query logs a `Warn` when query >`1s` (`sanity/sanity.go`).

**`NewClientCache(cache, client, logger, ttl, clock) *ClientCache`** (`sanity/sanity_cache.go :: NewClientCache`): cache-through wrapper. Cache key: FNV-64a hash of `query + sorted(param keys) + param values` (`sanity/sanity_cache.go`). CDN is blocked for `cdnBlockTime = 5min` after the last CDN-hit to avoid stale content.

**`Validator`** (`sanity/validator.go :: NewValidator`): HMAC-SHA256 webhook signature verification, 5-minute time window. Header name: `sanity-webhook-signature` (`validator.go :: WebhookSignatureHeaderName`).

**Document ID helpers**: `DocumentIDSeparator = ":"`, `DocumentIDTemplate = "%s:%s"`, `CleanupSanityID(documentID string) (containerID, keyID string)`.

---

### `package sql`

**Files**: `db.go`, `querier.go`, `models.go`, `*.sql.go`, `migrate.go`, `batch.go`, `sqlc.yaml`, `queries/*.sql`, `migrations/`.

**NEVER edit `querier.go`, `models.go`, `*.sql.go`, or `batch.go`.** All are tagged `// Code generated by sqlc. DO NOT EDIT.`

**`DBTX` interface** (`sql/db.go :: DBTX`): `Exec`, `Query`, `QueryRow`, `SendBatch` — implemented by `pgxpool.Pool`, `pgx.Tx`, and `traced.SQL`.

**`Queries.WithTx(tx pgx.Tx) *Queries`** (`sql/db.go :: Queries.WithTx`): returns `*Queries` scoped to the transaction; use for atomic multi-query operations.

**`Querier` interface** (`sql/querier.go :: Querier`): generated interface — one method per `.sql` query file entry.

**`MigrateSQL(logger *slog.Logger, dsn string) error`** (`sql/migrate.go :: MigrateSQL`): runs embedded migrations at startup.

**SQL query files** live at `backend/internal/shared/sql/queries/`, one file per domain (for example `courses.sql` and `organizations.sql`).

**Query annotation format** (required — `traced/sql.go` parses this for span names):

```sql
-- name: GetCourseByID :one
SELECT * FROM courses WHERE id = $1;
```

**Transaction pattern**:

```go
tx, err := pool.BeginTx(ctx, pgx.TxOptions{})
if err != nil {
    return fmt.Errorf("begin tx: %w", err)
}
defer tx.Rollback(ctx)
q := queries.WithTx(tx)
// ... q.SomeQuery(ctx, params) ...
return tx.Commit(ctx)
```

**sqlc config** (`sql/sqlc.yaml`): `emit_interface: true`, `emit_pointers_for_null_types: true`, UUID overridden to `github.com/google/uuid.UUID`.

---

### `package testutil`

**File**: `testutil/testutil.go`.

**`ErrDummy = errors.New("dummy error")`** (`testutil/testutil.go :: ErrDummy`): maps to HTTP 418 via `ErrorToHTTPStatusCode`; use to verify error-mapping is wired correctly.

**`ContextValuesUser() map[string]any`** (`testutil/testutil.go :: ContextValuesUser`): returns `map[string]any{auth.ContextKeyUser: auth.ContextUser{ID: "userID"}}` — the minimum auth context for handler tests.

**`GinEndpointTest` struct** (`testutil/testutil.go :: GinEndpointTest`): fields `Name`, `Setup func(*testing.T) gin.HandlerFunc`, `Header`, `PathParams`, `QueryParams`, `ContextValues`, `Body`, `BodyString`, `ExpectedStatus`, `ExpectedBody`, `ExpectedHeaders`.

**`GinEndpointTester(t *testing.T, test GinEndpointTest)`** (`testutil/testutil.go :: GinEndpointTester`): drives a single table entry. `ExpectedBody` comparison: `nil` → empty; `string` → direct; `error` → `.Error()`; `map[string]any` / `[]map[string]any` → `cmp.Diff`.

**`NewDatabaseTestSuite(t *testing.T, dbType string) *DatabaseTestSuite`** (`testutil/testutil.go :: NewDatabaseTestSuite`): singleton Postgres testcontainer; pin the image to the production major version. **Skips silently unless `ENABLE_TESTCONTAINERS` env var is non-empty.** Uses `sync.Mutex` to prevent duplicate containers.

**`DatabaseTestSuite.RunTest(t *testing.T, test DatabaseTest)`** (`testutil/testutil.go :: DatabaseTestSuite.RunTest`): runs each test inside an auto-rolled-back transaction for clean state.

**`DatabaseTestSuite.RunConcurrentCallTest(...)`** (`testutil/testutil.go :: DatabaseTestSuite.RunConcurrentCallTest`): for tests using concurrent goroutines — no transaction wrapping; must call `migrator.Down()` + `Up()` after each test to reset state.

---

### `package traced`

**Files**: `auth.go`, `cache.go`, `sql.go`, `email.go`, `sanity.go`, `delayed_queue.go`, `mediahost.go`, `mongo.go`.

All traced wrappers follow one pattern: **decorator with Sentry spans, zero business logic**.

```go
var _ cache.Cache = (*Cache)(nil)   // compile-time interface check

func (c *Cache) Get(ctx context.Context, key string) (string, error) {
    span := sentry.StartSpan(ctx, "cache.redis.get")
    defer span.Finish()
    return c.cache.Get(span.Context(), key)
}
```

Every `traced/*.go` file has `//nolint:wrapcheck` at the package level — do not remove.

**Wrappers and what they wrap**:

| Constructor                                           | Wraps                           | Span prefix                                    |
| ----------------------------------------------------- | ------------------------------- | ---------------------------------------------- |
| `traced.NewAuthProvider(p auth.Provider)`             | `auth.Provider`                 | `authProvider.VerifyIDToken`                   |
| `traced.NewCache(c cache.Cache)`                      | `cache.Cache`                   | `cache.<type>.{get,set,delete,...}`            |
| `traced.NewSQL(db DBTX)`                              | `sql.DBTX` (pgxpool)            | `sql.<queryName>` (from `-- name:` annotation) |
| `traced.NewEmail(s email.Service)`                    | `email.Service`                 | `email.send`                                   |
| `traced.NewSanity(c sanity.Client)`                   | `sanity.Client`                 | `sanity.{op}`                                  |
| `traced.NewDelayedQueue(q delayedqueue.DelayedQueue)` | `delayedqueue.DelayedQueue`     | `delayedQueue.{Push,Pop,Ack,Close}`            |
| `traced.NewMediaHost(u mediahost.MediaHost)`          | `mediahost.MediaHost`           | `mediahost.getProject`                         |
| `traced.NewMongoMonitor()`                            | returns `*event.CommandMonitor` | `mongo.<commandName>`                          |

Wire all traced wrappers in `services/api/main.go` — never inside domain constructors.

**SQL span naming** requires sqlc `-- name: QueryName :directive` annotation exactly (`traced/sql.go`). Missing annotations produce unnamed spans.

---

### `package mediahost`

**Files**: `mediahost.go`, `mediahost_cache.go`, `model.go`.

**`MediaHost` interface**: `GetProject(ctx context.Context, projectID string) (*Project, error)`.

**`ClientCache`** (`mediahost/mediahost_cache.go`): cache-through wrapper, same pattern as sanity `ClientCache`. Cache key: `"mediahost.project:%s"` (project ID).

---

### `package badgeprovider`

**Files**: `badgeprovider.go`, `model.go`.

**`Client` interface**: `IssueBadge(ctx, IssueBadgeRequest) (*IssueBadgeResponse, error)`, `GetTemplates(ctx) ([]Template, error)`.

Auth: HTTP Basic with username only — `base64(authToken + ":")` (`badgeprovider/badgeprovider.go`).

---

### `package util`

**Files**: `jsonify.go`, `nonzero.go`.

- `Varchar` type — JSON-serializable string type; `Bytes()`, `String()`, `MarshalJSON()`.
- `Jsonify(s any) Varchar` — marshals to a JSON `Varchar`.
- `NonZero[T comparable](ts ...T) T` — returns first non-zero value from variadic args.

---

## Error Handling

### The Complete Chain

```
Datasource layer
  → raw DB error
  → NormalizeSQLError(err) or NormalizeMongoError(err)
  → domain sentinel (types.ErrNotFound, etc.) or wrapped error

Controller layer
  → sentinel or wrapped error (no HTTP)
  → fmt.Errorf("failed to get course: %w", err)

REST handler
  → shared.ErrorToHTTPStatusCode(err)
  → c.String(status, err.Error())
```

### Rules

- **New sentinels in `shared/`**: `const ErrFoo = types.ConstError("foo message")` — never `errors.New`.
- **New sentinels in domain packages**: `const ErrFoo = types.ConstError("foo message")` in the domain's closest file.
- **Wrapping**: `fmt.Errorf("layer context: %w", err)` at every layer crossing.
- **Never compare `.Error()` strings**: use `errors.Is(err, types.ErrFoo)`.
- **HTTP status codes belong only in REST handlers**: datasources and controllers never return HTTP constants.
- **Cache errors are non-fatal**: log them (`slog.String(types.KeyErr, err.Error())`) and proceed as a cache miss.

---

## Logging

- Library: `log/slog` (stdlib). No third-party logger anywhere in `backend/`.
- **Pass `*slog.Logger` via constructor** — never use a package-level global or `log.Print*`.
- **GCP severity field**: `NewGCPHandler` wraps any handler; used when `metadata.OnGCE()`. Wire in `cmd.NewLogger`.
- **Error attribute**: `slog.String(types.KeyErr, err.Error())` — key is `"err"` (`types/const.go :: KeyErr`).
- **User ID attribute**: `slog.String(types.LogKeyUserID, userID)` — key is `"userID"` (`types/const.go :: LogKeyUserID`).
- **Log level**: reads `LOG_LEVEL` env var.
- **Forbidden**: `fmt.Println`, `log.Print`, `log.Fatal`, `os.Exit` in domain code.

---

## Config Loading

1. `cmd.LoadConfig()` reads `.env` file (local only), then parses all env vars into `*EnvConfig`.
2. `EnvConfig` uses explicit `env:"..."` struct tags that match current repo
   naming — no Viper, no YAML, no `os.Getenv` in domain packages.
3. `Connect(ctx, logger, config, ...ConnectToOption)` wires all DB/service connections; returns `*ConnectResult`.
4. Pass just the fields a constructor needs — do not pass the whole `*EnvConfig` to every package.
5. Adding a new field: (1) add to `EnvConfig` with an `env:"..."` tag that
   matches neighboring naming, (2) add to `.env.dist`, (3) pass to constructors
   through `main()`.

---

## Caching Patterns

### DataSourceCache Constructor Chain

```go
ds      := content.NewDataSource(logger, sqlPool, sqlReadPool, mongo, ...)
dsCache := content.NewDataSourceCache(ds, cache, logger, ttl, clock)
```

`DataSourceCache` embeds `*DataSource` (pass-through for non-cached methods). Cache TTL is from `EnvConfig.CacheTTLContent` or domain-specific constant.

### Multi-Tier Client Cache (Sanity / MediaHost)

```go
// L1 memory → L2 Redis → L3 HTTP origin
sanity.NewClientCache(
    cache.NewMemoryCache(maxSize),       // L1
    sanity.NewClientCache(              // L2+L3
        redisCache,
        sanity.NewHTTPAPIClient(...),
        logger, ttl, clock,
    ),
    logger, ttl, clock,
)
```

### Cache Key Conventions

- Domain datasource caches: `"domain.%v:qualifier"` — example: `"course.%d:week-contents"`.
- ETag cache: `"etag.{type}:{id}"`.
- Feature flags: `"feature-flag:{flagName}"`.
- Sanity: FNV-64a hash of the GROQ query + parameters.
- MediaHost: `"mediahost.project:{projectID}"`.

### Cache Invalidation

- Triggered by `BustCache` HTTP header, checked by `ginmiddleware.CacheBustable`.
- Full flush via `cache.Cache.Flush(ctx)` or `DeleteMatching(ctx, pattern)`.
- Do not add ad-hoc invalidation — follow the established flow in `backend/internal/content/controller.go :: (Controller).SanityCMSWebhook`.

### Forbidden

- Direct `redis.Client` calls for caching — always use the `cache.Cache` interface.
- Returning cache errors to callers — log and proceed as miss.

---

## SQL / Database Patterns

### Adding a New Query (Full Steps)

1. Edit the appropriate `.sql` file in `backend/internal/shared/sql/queries/`.
2. Add the required header: `-- name: MyQueryName :one` (or `:many`, `:exec`).
3. Regenerate: `go generate -C ./backend/ -x ./...` (from repo root) or `go generate -x ./...` (from `backend/`).
4. Use the generated method from `sql.Querier` — never call the DB directly with raw strings in Go.

### Transaction Pattern

```go
tx, err := pool.BeginTx(ctx, pgx.TxOptions{})
if err != nil {
    return fmt.Errorf("begin tx: %w", err)
}
defer tx.Rollback(ctx)
q := appsql.New(tx)
// ... q.SomeQuery(ctx, params) ...
return tx.Commit(ctx)
```

### Nullable Timestamp Columns

- **Write**: `shared.TimePtrToTimestamptz(timePtr *time.Time) pgtype.Timestamptz`.
- **Read**: `types/to.TimestamptzToTimePtr(pgtype.Timestamptz) *time.Time`.
- Never use `*string` or `*time.Time` directly with pgx for nullable columns.

### Read vs Write Pool

- Write operations: `connections.SQLPool`.
- Read (SELECT) operations: `connections.SQLReadPool`.

### Forbidden

- Raw SQL strings in Go (`db.Exec("SELECT ...")`) — use sqlc-generated methods.
- Editing any file tagged `// Code generated by sqlc. DO NOT EDIT.`.

---

## Middleware Usage

### Registration Order

Middleware is inserted in `server.go :: NewHTTPServer` in this exact order (do not reorder):
`gin.Recovery` → gzip → `LogRequest` → `ContextWithTimeout(100s)` → Sentry → CORS → `ParseAuth`.

### Adding Per-Route Middleware

```go
func (s *RESTService) RegisterRoutes(engine *gin.Engine) {
    g := engine.Group("/resource")
    // Public route — no auth required
    g.GET("", s.ListItems)
    // Auth required
    g.POST("", auth.MustBeAuthenticated, s.CreateItem)
    // Permission required
    g.DELETE("/:id", auth.MustBeAuthenticated,
        s.permVerifier.MustHavePermission(auth.PermissionEntitlementRead),
        s.DeleteItem)
    // Cache-bustable route
    g.GET("/cached", ginmiddleware.CacheBustable(s.permVerifier), s.GetCachedItem)
}
```

### Extracting the Authenticated User

```go
user, err := auth.GetContextUser(c)
if err != nil {
    c.String(http.StatusUnauthorized, err.Error())
    return
}
// user.ID, user.Roles, user.Entitlements available
```

### Context Key Safety

- Typed keys only: `type contextKey string` — private to the package.
- Exception: Gin context keys (`c.Set`/`c.Get`) use plain strings by Gin API design. Existing keys: `auth.ContextKeyUser = "user"`.

---

## Async / Queue Patterns

### `delayedqueue` (SQL-backed)

Use for durable, retry-safe processing with deduplication:

```go
// Enqueue (from controller)
err := queue.Push(ctx, delayedqueue.Message{
    Key:          "unique-key-for-dedup",
    Data:         `{"courseID": 1}`,
    ProcessAfter: time.Now(),
})

// Consume (in services/consumers/main.go - StartHandling loop)
id, msg, err := queue.Pop(ctx)
if errors.Is(err, types.ErrNothingThere) {
    time.Sleep(pollInterval)
    continue
}
// ... process msg ...
queue.Ack(ctx, id)  // only on success
```

### `email` (Firestore PubSub, async)

```go
err := emailSvc.SendEmail(ctx, email.Message{
    To: []string{"user@example.com"},
    Template: &email.MessageTemplate{
        Name: email.TemplateCourseEnroll,
        Data: map[string]any{"courseName": "Introduction to Databases"},
    },
})
```

### `pubsub` (raw Firestore events)

Direct `pubsub.PubSub.Publish` is a lower-level API used by `email.NewPubSubEmailService`. Prefer the typed `email.Service` for email. Use `pubsub` directly only for non-email Firestore events.

### Forbidden

- Calling external services (Sanity, BadgeProvider, email SMTP) synchronously inside a DB transaction.
- Not calling `queue.Close(ctx)` in shutdown flows.

---

## Feature Flags

### Import and Init

Example bootstrap wiring in `backend/services/api/main.go :: main`:

```go
featureFlagManager := featureflag.NewRedisManager(connections.RedisClient)
```

A second implementation can exist without being wired in the API bootstrap.
Check `main()` for the active one before relying on its behavior.

### Checking a Flag in a Handler/Controller

```go
enabled, err := s.flags.IsFlagEnabledForUser(ctx, userID, types.FeatureFlagBetaFeature)
if err != nil {
    s.logger.Error("feature flag check failed", slog.String(types.KeyErr, err.Error()))
    enabled = false  // fail closed
}
if enabled {
    // beta behavior
}
```

### Flag Naming

- Kebab-case with the project prefix, stored in Redis key `"feature-flag:<name>"`.
- Constant defined in `types/const.go` when reused across packages (e.g., `types.FeatureFlagBetaFeature`).
- `ForAll = "all"` member in the Redis set enables for everyone.

---

## Testing Conventions for `shared/`

### What `testutil` Provides

- `GinEndpointTester` for HTTP handler tests — no need to spin up a real server.
- `NewDatabaseTestSuite` for Postgres integration tests — requires `ENABLE_TESTCONTAINERS`.
- `ErrDummy` → HTTP 418 — for verifying error-mapping wiring.
- `ContextValuesUser()` — standard auth context for handler tests.

### Mock Generation

Mocks live at `backend/internal/shared/<pkg>/mock/mock_<InterfaceName>.go`. **Never edit manually.** Regenerate with:

```bash
cd backend && mockery
```

Package naming: `<srcpkgname>mock` (e.g., `cachemock`, `emailmock`).

Usage:

```go
m := cachemock.NewMockCache(t)
m.EXPECT().Get(mock.Anything, "mykey").Return("value", nil)
```

### Handler Unit Tests

```go
tests := []testutil.GinEndpointTest{
    {
        Name: "returns 200 with valid input",
        Setup: func(t *testing.T) gin.HandlerFunc {
            m := emailmock.NewMockService(t)
            m.EXPECT().SendEmail(mock.Anything, mock.AnythingOfType("email.Message")).Return(nil)
            svc := email.NewSomeRESTService(nil, m)
            return svc.SomeEndpoint
        },
        ContextValues:  testutil.ContextValuesUser(),
        ExpectedStatus: http.StatusOK,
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

### Database Integration Tests

```go
suite := testutil.NewDatabaseTestSuite(t, "postgres")
suite.RunTest(t, testutil.DatabaseTest{
    Name:    "inserts a record",
    Inserts: []string{"INSERT INTO courses(title) VALUES ('Test')"},
    Test: func(t *testing.T, q *appsql.Queries) {
        c, err := q.GetCourseByID(context.Background(), 1)
        require.NoError(t, err)
        assert.Equal(t, "Test", c.Title)
    },
})
```

### Unit vs Integration

- Unit tests with mocks: no external dependencies — always runnable in CI.
- Integration tests with `DatabaseTestSuite`: require `ENABLE_TESTCONTAINERS`; reserved for datasource-layer tests that must validate SQL queries.
- Traced wrappers: tested implicitly via the packages they wrap; no dedicated traced tests needed.

---

## Required conventions

### Do

- Use `const ErrFoo = types.ConstError("foo")` for sentinel errors.
- Use `errors.Is(err, types.ErrNotFound)` for error comparison.
- Use `fmt.Errorf("context: %w", err)` to wrap errors across layers.
- Use `slog.String(types.KeyErr, err.Error())` for error logging.
- Call `NormalizeSQLError(err)` at the datasource boundary.
- Inject `types.Clock.Now()` via constructor.
- Inject `types.UUIDGenerator.New()` via constructor.
- Run `go generate -x ./...` from `backend/` to regenerate SQL types.
- Wire `traced.NewXxx(impl)` in `main.go`.
- Use `errors.Is(err, types.ErrNothingThere)` for empty queue detection.
- Use `cache.BustCache(ctx)` to check the bust flag.
- Use `auth.GetContextUser(c)` to retrieve the user from the Gin context.
- Use `auth.GetContextLoginSession(c.Request.Context())` to retrieve the login session.
- Call `queue.Ack(ctx, id)` only after successful processing.
- Add `var _ Interface = (*Impl)(nil)` compile-time check in each file.

### Don't

- Don't use `var ErrFoo = errors.New("foo")` for sentinel errors.
- Don't compare errors by string: `err.Error() == "not found"`.
- Don't return bare unwrapped errors across layers.
- Don't use `fmt.Println(err)` or `log.Print(err)` for error logging.
- Don't return raw `pgx` errors from the datasource.
- Don't call `time.Now()` directly in domain code.
- Don't call `uuid.New()` directly.
- Don't manually edit `sql/*.sql.go` or `mock/` files.
- Don't wrap with `traced` inside domain constructors.
- Don't use `errors.Is(err, types.ErrNotFound)` for empty queue (use `ErrNothingThere`).
- Don't read the `BustCache` header in a handler directly.
- Don't use `c.Get(auth.ContextKeyUser)` (type-unsafe).
- Don't use `c.Get("loginSession")` or read cookies manually.
- Don't Ack on error; the message will be retried by the requeuer.
- Don't skip interface satisfaction checks in `shared/`.

---

## Stack-Specific Examples

### Adding a New Config Field

```go
// 1. backend/internal/shared/cmd/config.go :: EnvConfig
type EnvConfig struct {
    // ... existing fields ...
    MyNewSetting string `env:"MY_NEW_SETTING" envDefault:"default-value"`
}

// 2. Add to backend/.env.dist
// MY_NEW_SETTING=default-value

// 3. Wire in backend/services/api/main.go :: main
myPkg.NewSomething(logger, config.MyNewSetting)
```

### Adding a New SQL Query and Generating Types

```sql
-- backend/internal/shared/sql/queries/courses.sql
-- name: GetCourseBySlug :one
SELECT * FROM courses WHERE slug = $1;
```

```bash
# From repo root
go generate -C ./backend/ -x ./...
# Or from backend/
go generate -x ./...
```

```go
// Use the generated method
course, err := queries.GetCourseBySlug(ctx, slug)
if err != nil {
    return nil, shared.NormalizeSQLError(err)
}
```

### Multi-Tier Cache in a New Datasource

```go
type DataSourceCache struct {
    *DataSource   // embed for pass-through
    cache  cache.Cache
    logger *slog.Logger
    ttl    time.Duration
    clock  types.Clock
}

func (d *DataSourceCache) GetItemByID(ctx context.Context, id int) (*Item, error) {
    key := fmt.Sprintf("mypackage.item:%d", id)
    if !cache.BustCache(ctx) {
        value, err := d.cache.Get(ctx, key)
        switch {
        case errors.Is(err, types.ErrNotFound):
            // miss — fall through
        case err != nil:
            d.logger.Error("cache get failed", slog.String(types.KeyErr, err.Error()))
            // fall through to live fetch
        default:
            var item Item
            if err := json.Unmarshal([]byte(value), &item); err == nil {
                return &item, nil
            }
        }
    }
    item, err := d.DataSource.GetItemByID(ctx, id)
    if err != nil {
        return nil, err
    }
    if data, err := json.Marshal(item); err == nil {
        _ = d.cache.Set(ctx, key, string(data), d.ttl)
    }
    return item, nil
}
```

### Checking a Feature Flag in a Handler

```go
func (s *RESTService) GetBetaFeature(c *gin.Context) {
    user, err := auth.GetContextUser(c)
    if err != nil {
        c.String(http.StatusUnauthorized, err.Error())
        return
    }
    enabled, err := s.controller.CheckFeatureFlag(c.Request.Context(), user.ID)
    if err != nil {
        c.String(shared.ErrorToHTTPStatusCode(err), err.Error())
        return
    }
    if !enabled {
        c.String(http.StatusForbidden, "feature not enabled")
        return
    }
    c.JSON(http.StatusOK, gin.H{"beta": true})
}

// In controller:
func (c *Controller) CheckFeatureFlag(ctx context.Context, userID string) (bool, error) {
    enabled, err := c.flags.IsFlagEnabledForUser(ctx, userID, types.FeatureFlagBetaFeature)
    if err != nil {
        c.logger.Error("feature flag check failed", slog.String(types.KeyErr, err.Error()))
        return false, nil  // fail closed, not an error for the caller
    }
    return enabled, nil
}
```

### Sending an Async Email

```go
// In controller
err := c.emailSvc.SendEmail(ctx, email.Message{
    To: []string{userEmail},
    Template: &email.MessageTemplate{
        Name: email.TemplateCourseEnroll,
        Data: map[string]any{
            "courseName":    courseName,
            "courseURL":     courseURL,
        },
    },
})
if err != nil {
    c.logger.Error("failed to enqueue enroll email",
        slog.String(types.KeyErr, err.Error()),
        slog.String(types.LogKeyUserID, userID),
    )
    // Email failure is non-fatal — do not return error to caller
}
```

### Table-Driven Test for a Shared Utility

```go
func TestNonZero(t *testing.T) {
    t.Parallel()
    tests := []struct {
        name     string
        input    []string
        expected string
    }{
        {name: "returns first non-zero", input: []string{"", "b", "c"}, expected: "b"},
        {name: "returns zero when all zero", input: []string{"", ""}, expected: ""},
    }
    for _, tc := range tests {
        tc := tc
        t.Run(tc.name, func(t *testing.T) {
            t.Parallel()
            assert.Equal(t, tc.expected, util.NonZero(tc.input...))
        })
    }
}
```

---

## Verification Checklist

Run this before submitting any PR that touches `backend/internal/shared/`:

- [ ] **New queries**: SQL in `queries/*.sql` with `-- name: X :directive` header; `go generate` run; `Querier` interface updated automatically; no manual edits to `*.sql.go`.
- [ ] **New errors**: defined as `const` `ConstError` in `types/errors.go` (shared) or the domain package; new sentinels mapped in `shared/http.go :: ErrorToHTTPStatusCode` if they need a non-500 response.
- [ ] **New config**: env var added to `EnvConfig` using the neighboring naming style; documented in `.env.dist`; wired through `cmd/connect.go` or `main.go` constructors.
- [ ] **Tests**: table-driven with `t.Parallel()`; handler tests use `testutil.GinEndpointTester`; `require` for setup/fatal, `assert` for result validation; no `require.*` inside goroutines.
- [ ] **Cache**: TTL constant defined (not magic number); cache key documented with format; invalidation follows established `CacheBustable` flow.
- [ ] **Logging**: no `fmt.Println`, `log.Print*`; structured `slog` with `types.KeyErr` and `types.LogKeyUserID` constants.
- [ ] **Mocks regenerated** if interfaces changed: `cd backend && mockery`; `git diff backend/internal/*/mock/` shows only expected changes.
- [ ] **Compile-time checks**: `var _ Interface = (*Impl)(nil)` present for every new interface implementation.
- [ ] **Traced**: new `shared/` interfaces wrapped with `traced.NewXxx` in `services/api/main.go`, not inside domain constructors.
- [ ] **Backend CI parity**: before PR or push readiness, run
  `scripts/dev/run-backend-ci-checks.sh <repo-root>/tmp/worktrees/<slug> --all`
  from the clean push-candidate worktree. Direct generation, lint, build, and
  test commands are focused development aids, not PR-readiness proof.

---

## Change and maintenance metadata

- Update `Last verified` on every substantive edit to this file.
