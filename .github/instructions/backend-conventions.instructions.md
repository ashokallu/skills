---
description: Comprehensive naming conventions, file placement rules, package organisation, interface patterns, struct patterns, and code structure standards for agents working in backend/. Complements backend-go.instructions.md (which covers architecture, error handling, data access, and runtime behaviour) without repeating it.
applyTo: "backend/**/*.go, backend/go.mod, backend/generate.go, backend/tools.go, backend/internal/**/*.go, backend/services/**/*.go, backend/jobs/**/*.go, backend/cmd/**/*.go"
---

<!-- markdownlint-disable MD013 MD060 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# Backend Go conventions

## Purpose

Conventions reference for agents working under `backend/`. Covers **where code goes**, **how files are named**, **how packages are declared**, **how interfaces and structs are defined**, and **how code is organized** — so new code matches the surrounding packages.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

For runtime behaviour (error handling, data access, auth flow, caching, async, feature flags, tracing, DI wiring, and the critical gotchas table), see `backend-go.instructions.md`. For test-shape rules, read `backend-go-tests.instructions.md`. When rules feel inconsistent, prefer the immediate neighboring package first, because naming can differ between older and newer domains.

## Scope

- **In scope**: file naming, package naming, directory placement, interface placement, struct layout, const/variable naming, constructor/receiver/handler naming, import ordering, SQL query conventions, Redis key naming, code generation workflow, test file placement, and anti-patterns.
- **Out of scope**: error wrapping semantics, DB driver usage, caching hit/miss logic, auth middleware chain, async queue behaviour, feature flags, context threading, tracing — all covered by `backend-go.instructions.md`.
- **Relationship**: this file answers "where does it go and what is it called?"; `backend-go.instructions.md` answers "how does it behave?". Agents in `backend/` should also read `backend-go-tests.instructions.md` when changing tests.

---

## 1. Directory Structure and File Placement

### Annotated `backend/` tree

```
backend/
├── go.mod                          # Module + Go version (read the live file)
├── go.sum                          # Dependency checksums — never edit manually
├── generate.go                     # go:generate directives (sqlc + mockery) — single entry point
├── tools.go                        # build-tag "tools"; pins ALL tool versions via go:generate install
├── migrations-check.sh             # DB migration verification script
├── .mockery.yaml                   # Mockery config: interface scope, output path, naming template
├── .golangci.yml                   # Lint config — never disable rules without review
├── .air.toml / .air.docker.toml    # Hot-reload config (local dev)
│
├── services/                       # Runnable entry points (package main) — NO business logic
│   ├── api/main.go                 # PRIMARY: HTTP API server — all domain wiring lives here
│   ├── consumers/main.go           # Async queue consumers (email, completions)
│   └── video-upload/main.go        # Standalone video-upload service
│
├── jobs/                           # One-off batch / scheduled entry points (package main)
│   ├── course-emails/
│   └── document-export/
│
├── cmd/                            # CLI tools for data migration and import (package main)
│   └── courses-loader/
│
└── internal/                       # ALL business logic — never import from outside this module
    ├── content/                    # Content domain — largest; CMS, search, completion, export
    ├── course/                     # Course management, enrollments, progress
    ├── user/                       # User management and profile
    ├── org/                        # Organization management — REFERENCE domain in this example
    ├── entitlement/                # License / entitlement; exposes Authority type cross-domain
    ├── navigation/                 # Navigation structures — simplest triad; no deviations
    ├── email/                      # Email consumer handlers; NO REST service
    ├── storage/                    # GCP Storage operations; uses gcp_storage.go not datasource.go
    ├── dataimport/                 # Importer internals for a data migration; no REST triad
    └── shared/                     # Cross-domain support library — never a business domain
        ├── auth/                   # JWT parsing, middleware, GinPermissionVerifier, role/perm constants
        ├── cache/                  # Cache interface + Redis/Memory implementations
        ├── cmd/                    # Config loading (EnvConfig), connections (ConnectResult), lifecycle
        ├── badgeprovider/          # BadgeProvider badge API client
        ├── database.go             # *time.Time ↔ pgtype.Timestamptz converters; NormalizeSQLError
        ├── delayedqueue/           # SQL-backed delayed queue (Push/Pop/Ack/Close)
        ├── email/                  # Email dispatch via Firestore PubSub
        ├── featureflag/            # Feature flag manager (Redis or vendor backends)
        ├── ginmiddleware/          # Custom Gin middleware (ETag, CacheBustable, auth wrappers)
        ├── http.go                 # ErrorToHTTPStatusCode — single status-mapping function
        ├── pubsub/                 # PubSub abstraction (Firestore)
        ├── sanity/                 # Sanity CMS client + cache decorator
        ├── server.go               # NewHTTPServer — registers /health-check; exposes routable interface
        ├── slog_handler_gcp.go     # GCP structured log handler
        ├── sql/                    # sqlc-generated Go code + SQL queries + migrations — NEVER edit generated files
        ├── testutil/               # GinEndpointTester, DatabaseTestSuite, ErrDummy, ContextValuesUser
        ├── traced/                 # Sentry tracing decorators (sql, cache, http)
        ├── types/                  # Sentinel errors (ConstError), constants (KeyErr), Clock, UUIDGenerator
        │   └── to/                 # Generic converters: to.Ptr[T], to.TimestamptzToTimePtr
        ├── mediahost/              # Media-host API client + cache
        └── util/                   # Small utilities: Varchar, NonZero
```

### Where new code goes — placement rules

| What you are creating                  | Where it goes                                            |
| -------------------------------------- | -------------------------------------------------------- |
| New business domain                    | `backend/internal/<domain>/` — add canonical triad files |
| New DB query                           | `backend/internal/shared/sql/queries/<domain>.sql`       |
| New domain datasource method           | `backend/internal/<domain>/datasource.go`                |
| New business logic / orchestration     | `backend/internal/<domain>/controller.go`                |
| New HTTP endpoint                      | `backend/internal/<domain>/rest_service.go`              |
| New admin HTTP endpoint                | `backend/internal/<domain>/rest_service_admin.go`        |
| New domain type                        | `backend/internal/<domain>/model.go`                     |
| New cross-cutting utility              | `backend/internal/shared/<concern>/`                     |
| New config field                       | `backend/internal/shared/cmd/config.go :: EnvConfig`     |
| New sentinel error (domain-specific)   | `backend/internal/<domain>/controller.go` (const block)  |
| New sentinel error (shared)            | `backend/internal/shared/types/errors.go`                |
| New log/feature-flag string constant   | `backend/internal/shared/types/const.go`                 |
| New role constant (domain)             | `backend/internal/<domain>/model.go`                     |
| New role constant (cross-cutting auth) | `backend/internal/shared/auth/model.go`                  |
| New batch job                          | `backend/jobs/<job-name>/main.go`                        |
| New CLI migration/import tool          | `backend/cmd/<tool-name>/main.go`                        |
| New service entry point                | `backend/services/<name>/main.go`                        |
| New importer internals for a migration | `backend/internal/dataimport/`                           |

---

## 2. Domain Layer Pattern

Each business domain follows a three-layer architecture. This guide uses `backend/internal/org/` as its example.

### The canonical triad

```go
// Layer 1 — datasource.go: raw DB access only
type Datasource struct { ... }          // exported struct; private fields
func NewDataSource(...) *Datasource     // constructor returns concrete pointer

// Layer 2 — controller.go: business logic orchestration
type DataSource interface { ... }
type Controller struct { ... }          // exported struct; holds DataSource interface
func NewController(...) *Controller

// Layer 3 — rest_service.go: HTTP binding only
type controller interface { ... }       // interface for layer 2, in THIS file (the consumer)
type RESTService struct { ... }         // exported struct; holds controller interface
func NewRESTService(...) *RESTService
func (s *RESTService) RegisterRoutes(engine *gin.Engine)
```

> **Note**: `org.DataSource` is exported because it is consumed cross-domain. In all other domains the equivalent interface is lowercase (`dataSource`). See §5 for the full interface naming rule.

### Datasource naming can differ by domain

A codebase may use more than one datasource spelling. Extend the
surrounding domain instead of normalizing it during unrelated work.

| Domain family               | Struct / constructor pairing   |
| --------------------------- | ------------------------------ |
| Older domains               | `Datasource` + `NewDatasource` |
| Newer domains               | `DataSource` + `NewDataSource` |
| Mixed (`org` in this guide) | `Datasource` + `NewDataSource` |

Rule: when adding a new method or file inside an existing domain, copy that
domain's current spelling exactly.

Example: `backend/internal/org/datasource.go :: Datasource`, `backend/internal/org/controller.go :: Controller`, `backend/internal/org/rest_service.go :: RESTService`, `backend/internal/org/rest_service.go :: (*RESTService).RegisterRoutes`

### Layer ownership: what each layer MUST and MUST NOT contain

| Layer             | MUST contain                                                                   | MUST NOT contain                                            |
| ----------------- | ------------------------------------------------------------------------------ | ----------------------------------------------------------- |
| `datasource.go`   | DB calls (sqlc queries, MongoDB ops); scan-target structs; error normalization | Business logic; `gin` or `net/http` types; `log/slog` calls |
| `controller.go`   | Business logic; DataSource interface definition; sentinel error consts         | `*gin.Context`; direct DB calls; `net/http` types           |
| `rest_service.go` | Gin route registration; HTTP handler methods; controller interface definition  | Direct DB calls; business logic; sqlc calls                 |
| `model.go`        | Pure domain types (no tags); role constants                                    | `bson:`, `json:`, or `db:` struct tags; DB/HTTP imports     |

### The cache decorator sub-layer

When caching is warranted, a `datasource_cache.go` embeds the concrete datasource:

```go
// datasource_cache.go
type DataSourceCache struct {
    *DataSource                   // embedded — all uncached methods pass through automatically
    cache  cachepkg.Cache
    logger *slog.Logger
}
func NewDataSourceCache(ds *DataSource, cache cachepkg.Cache, logger *slog.Logger, ...) *DataSourceCache
```

Example: `backend/internal/course/datasource_cache.go :: DataSourceCache`

`DataSourceCache` MUST satisfy the same `DataSource` interface as `*DataSource`. The compile-time check MUST be present. Cache errors are logged and swallowed — never returned to callers. See `backend-go.instructions.md §Caching` for hit/miss logic.

### Example domain deviations (accept existing ones; do not replicate)

> **Note**: This table is co-maintained with the "Domain deviations" table in `backend-go.instructions.md`. Any change to a domain's triad structure must be reflected in both files.

| Domain         | Deviation from standard triad                                                                                                 |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `content/`     | Adds `cms_sanity.go`, `cms_sanity_queries.go`, `sanity.go`, `model_cms.go`, `completion_checker.go`, `export.go`, `legacy.go` |
| `course/`      | Adds `datasource_cache.go`, `rest_service_admin.go`, `progress_notifier.go`                                                   |
| `user/`        | Adds `rest_service_admin.go`, `cms_sanity.go`                                                                                 |
| `org/`         | Adds `rest_service_admin.go`; **exported** `DataSource` interface (exception to private rule)                                 |
| `entitlement/` | Adds `authority.go` — `Authority` type consumed cross-domain by `course`                                                      |
| `navigation/`  | No deviations — plain triad                                                                                                   |
| `storage/`     | Uses `gcp_storage.go` instead of `datasource.go`; interface named `storage`                                                   |
| `email/`       | Consumer-only — no REST service layer                                                                                         |
| `dataimport/`  | Importer/job package — no REST triad; keep migration orchestration behind job/CLI entry points                                |

---

## 3. File Naming Conventions

### Canonical domain file names

Every domain directory uses these file names. Inventing alternatives (`handler.go`, `service.go`, `repository.go`, `store.go`) is prohibited.

| File name               | Purpose                                                   | Presence           |
| ----------------------- | --------------------------------------------------------- | ------------------ |
| `model.go`              | Pure domain types; role constants; no tags                | Required           |
| `datasource.go`         | Raw DB access (sqlc Postgres + MongoDB)                   | Required           |
| `datasource_cache.go`   | Cache decorator embedding `*DataSource`                   | When caching       |
| `controller.go`         | Business logic; DataSource interface def; sentinel errors | Required           |
| `rest_service.go`       | Gin routes and HTTP handlers; controller interface def    | Required (if HTTP) |
| `rest_service_admin.go` | Admin-only routes (private method `registerAdminRoutes`)  | When needed        |

Example: `backend/internal/org/` directory listing — `model.go`, `datasource.go`, `controller.go`, `rest_service.go`, `rest_service_admin.go`

### Pattern for non-CMS domain extensions

When a domain grows beyond the standard triad, name new files by **concern** (what the file integrates or handles):

```
cms_sanity.go           # Sanity CMS integration types and wiring
cms_sanity_queries.go   # Sanity GROQ query strings
completion_checker.go   # Completion-check business logic
progress_notifier.go    # Progress notification logic
export.go               # Data export pipelines
legacy.go               # Legacy API compatibility shim
```

Example: `backend/internal/content/` directory listing, `backend/internal/course/` directory listing

### Test file naming

Every source file that has tests MUST have a corresponding `_test.go` file with the same base name:

| Source file             | Test file                    |
| ----------------------- | ---------------------------- |
| `rest_service.go`       | `rest_service_test.go`       |
| `rest_service_admin.go` | `rest_service_admin_test.go` |
| `controller.go`         | `controller_test.go`         |
| `datasource.go`         | `datasource_test.go`         |

Example: `backend/internal/org/rest_service_test.go`, `backend/internal/org/rest_service_admin_test.go`, `backend/internal/org/controller_test.go`, `backend/internal/course/datasource_test.go`

### Mock file naming

Mock files are machine-generated by mockery. Their names are determined by `.mockery.yaml`:

- **File**: `mock_<InterfaceName>.go` (lowercase interface name)
- **Directory**: `<domain>/mock/`
- **Type name**: `Mock<InterfaceName>` (first letter uppercased)

Example: `backend/.mockery.yaml` — `filename: "mock_{{.InterfaceName}}.go"`, `structname: "Mock{{.InterfaceName | firstUpper}}"`, `dir: "{{.InterfaceDir}}/mock"`

MUST NOT create mock files by hand. Always regenerate with `cd backend && mockery`, or the project's task for it.

### Shared `internal/shared/` file naming

Files at the `shared/` root (not in a subdirectory) are named by their cross-cutting concern:

| File                  | Purpose                                     |
| --------------------- | ------------------------------------------- |
| `server.go`           | `NewHTTPServer`; `routable` interface       |
| `database.go`         | `NormalizeSQLError`; time/pgtype converters |
| `http.go`             | `ErrorToHTTPStatusCode`                     |
| `slog_handler_gcp.go` | GCP structured log handler                  |

Example: `backend/internal/shared/` directory listing

---

## 4. Package Naming Conventions

### Domain package names

```go
// backend/internal/org/model.go
package org

// backend/internal/course/model.go
package course

// backend/internal/content/model.go
package content
```

Rule: **package name = directory name = short, lowercase, singular noun**. No abbreviations except where the abbreviation is the conventional name (`org` not `organization`). No `_` separators, no camelCase.

Example: `backend/internal/org/model.go`, `backend/internal/course/model.go`, `backend/internal/content/model.go`

### Service and job entry points

All `services/`, `jobs/`, and `cmd/` entry points MUST be `package main`. No business logic lives in these packages.

Example: `backend/services/api/main.go`

### Mock package naming

```go
// backend/internal/org/mock/ — package declaration
package orgmock

// import alias in test files
import orgmock "github.com/example-org/example-app/backend/internal/org/mock"
```

Rule: mock package name = `{sourcepackage}mock` (no separator). Import alias = `{sourcepackage}mock`.

Example: `backend/.mockery.yaml` — `pkgname: "{{.SrcPackageName}}mock"`, `backend/internal/org/rest_service_test.go`

### Required import aliases for shared packages

Use one alias per shared package to prevent naming collisions:

| Package path                        | Alias         | Reason                                 |
| ----------------------------------- | ------------- | -------------------------------------- |
| `backend/internal/shared/cache`     | `cachepkg`    | Avoids conflict with local `cache` var |
| `backend/internal/shared/sql`       | `appsql`      | Avoids conflict with stdlib `sql`      |
| `backend/internal/shared/email`     | `sharedemail` | Avoids conflict with domain `email`    |
| `backend/internal/shared/pubsub`    | `pubsubpkg`   | Avoids conflict with GCP `pubsub`      |
| `backend/internal/course` (in main) | `coursepkg`   | Used only when conflict arises         |
| `backend/internal/user` (in main)   | `userpkg`     | Used only when conflict arises         |
| `<domain>/mock` in tests            | `<pkg>mock`   | Always aliased; e.g. `orgmock`         |

Example: `backend/services/api/main.go` — `cachepkg`, `appsql`, `sharedemail`, `pubsubpkg`; `backend/internal/org/rest_service_test.go` — `orgmock`, `authmock`

---

## 5. Interface Conventions

### Interfaces live in the consuming file (not the implementing file)

Interfaces are always defined in the file that **uses** them, not in the file that implements them:

```go
// rest_service.go — consumes the controller:
type controller interface {
    CreateOrganizationWithOwner(ctx context.Context, name, iconURL, ownerID string) (*Organization, error)
    FetchOrganization(ctx context.Context, orgID string) (*OrganizationWithMembers, error)
}

// controller.go — consumes the datasource:
type DataSource interface {
    InsertOrganization(ctx context.Context, name, iconURL, createdByUserID string) (*Organization, error)
    GetOrganization(ctx context.Context, orgID string) (*Organization, error)
}
```

Example: `backend/internal/org/rest_service.go :: controller`, `backend/internal/org/controller.go :: DataSource`

### Private vs exported interface names

- Interfaces that are **used only within** the same domain MUST be private (lowercase): `controller`, `dataSource`, `entitlementAuthority`.
- Interfaces that **must be named by another package** MAY be exported: `org.DataSource` is the example here.

Example: `backend/.mockery.yaml` lists both `DataSource` (exported, `org`) and `controller`/`dataSource` (lowercase, other domains)

### Compile-time interface assertions (mandatory)

Every implementation file that satisfies an interface MUST include a blank assignment assertion at package scope:

```go
// In controller.go — asserts that *Datasource satisfies the DataSource interface
var _ DataSource = (*Datasource)(nil)

// In rest_service.go (controller implements controller interface)
var _ controller = (*Controller)(nil)
```

Example: `backend/internal/org/controller.go :: DataSource` (compile-time check present), `backend/internal/org/rest_service.go :: controller`

This assertion MUST be present for every new interface/implementation pair. It catches mismatches at compile time rather than at test time.

### Anonymous vs named request/response structs

**Request bodies** are always anonymous structs inline in the handler — never exported named types:

```go
func (s *RESTService) CreateOrganizationEndpoint(c *gin.Context) {
    var request struct {
        Name    string `json:"name" binding:"required"`
        IconURL string `json:"iconURL" binding:"required"`
    }
    if err := c.ShouldBindJSON(&request); err != nil { ... }
}
```

**Response types** that are used by multiple handlers in the same file MAY be a private named struct at file scope:

```go
// At file scope in rest_service.go:
type organizationResult struct {
    ID      string `json:"id"`
    Name    string `json:"name"`
    IconURL string `json:"iconURL"`
}
```

If used by only one handler, use an anonymous struct. MUST NOT put request/response structs in `model.go`.

Example: `backend/internal/org/rest_service.go :: (*RESTService).CreateOrganizationEndpoint`

---

## 6. Struct Conventions

### Domain model structs (`model.go`)

```go
// backend/internal/org/model.go :: Organization
type Organization struct {
    ID        string
    Name      string
    IconURL   string
    CreatedAt time.Time
    UpdatedAt time.Time
}
```

Rules:

- **No struct tags** (`json:`, `bson:`, `db:`) in `model.go` — pure Go types only.
- Use standard stdlib types: `string`, `time.Time`, `bool`, `int`, etc.
- `pgtype.*` types MUST NOT appear in model structs — conversion happens at the datasource boundary.
- Composition structs (e.g. `OrganizationWithMembers`) also live in `model.go`.

Example: `backend/internal/org/model.go :: Organization`, `backend/internal/org/model.go :: OrganizationWithMembers`

### DB scan target structs (`datasource.go`)

Private scan-target structs carrying `bson:` or `json:` tags are defined **only** in `datasource.go`:

```go
// backend/internal/org/datasource.go :: mongoUser
type mongoUser struct {
    ID       string `bson:"_id,omitempty"`
    FullName string `bson:"fullName"`
    Email    string `bson:"email"`
}
```

Rules:

- Always private (lowercase type name).
- Conversion from scan-target → domain model happens **inside** the datasource method — callers never see the scan-target struct.
- `bson:` tags for MongoDB; `json:` tags only for external JSON decoding in datasources.

Example: `backend/internal/org/datasource.go :: mongoUser`

### Datasource, Controller, and RESTService struct layout

```go
// datasource.go — all fields private, struct exported
type Datasource struct {
    mongoClient     *mongo.Client
    mongoCollection *mongo.Collection
    querier         *sql.Queries
    conn            *pgxpool.Pool
}

// controller.go — holds DataSource interface (not concrete type)
type Controller struct {
    logger     *slog.Logger
    dataSource DataSource
}

// rest_service.go — holds controller interface, always has logger
type RESTService struct {
    logger             *slog.Logger
    controller         controller
    permissionVerifier auth.GinPermissionVerifier
}
```

Example: `backend/internal/org/datasource.go :: Datasource`, `backend/internal/org/controller.go :: Controller`, `backend/internal/org/rest_service.go :: RESTService`

Rules:

- `Datasource` struct fields are always private.
- `Controller` holds the datasource as the **interface type**, not the concrete pointer — this is mandatory for mock injection in tests.
- `RESTService` always has `logger *slog.Logger` as the first field, `controller` interface as the second.

---

## 7. Variable and Constant Conventions

### Private infrastructure constants

```go
// backend/internal/org/datasource.go
const (
    mongoDatabase   = "app"
    mongoCollection = "users"
    mongoIDKey      = "_id"
)
```

DB/infrastructure names (collection name, database name, field key) MUST be constants, never magic inline strings. Group in a single `const()` block.

Example: `backend/internal/org/datasource.go`

### Cache key constants

```go
// backend/internal/course/datasource_cache.go
const (
    cacheKeyCourseWeekContents   = "course.%d:week-contents"
    cacheKeyArticlesCompetencies = "articles.%v:competencies"
)
```

Rules:

- Format: `"<domain>.<primaryKey>:<qualifier>"` — period separates domain from key, colon separates key from qualifier.
- Use `%d` for integer IDs, `%v` for string/other.
- Constant names MUST use `cacheKey<Entity>` prefix.
- MUST be defined in the `datasource_cache.go` file that uses them — never in `model.go` or `controller.go`.

Example: `backend/internal/course/datasource_cache.go :: cacheKeyCourseWeekContents`

### Sentinel error constants

For shared sentinels, see `backend-go.instructions.md §Error Handling`. Supplementary naming rules:

- All sentinel error constants start with `Err` (e.g. `ErrNotFound`, `ErrNoLateJoins`).
- Domain-specific sentinels are defined in a `const()` block in `controller.go`.
- MUST use `types.ConstError(...)`, not `errors.New(...)`. Example:

    ```go
    const ErrNoLateJoins = types.ConstError("cannot join after course ended")
    ```

- Shared sentinels live in `backend/internal/shared/types/errors.go`.

Example: `backend/internal/shared/types/errors.go`, `backend/internal/course/controller.go :: ErrNoLateJoins`

### Log key and feature flag constants

```go
// backend/internal/shared/types/const.go
const (
    KeyErr                  = "err"
    LogKeyUserID            = "userID"
    FeatureFlagBetaFeature  = "app-feature-flag-beta-feature"
    NoOp                    = "noop"
)
```

Rules:

- Short log attribute keys: `Key` prefix (e.g. `KeyErr`).
- Structured/descriptive log keys: `LogKey` prefix (e.g. `LogKeyUserID`).
- Feature flag strings: `"app-feature-flag-<name>"` literals, with a constant in `types/const.go`.
- All cross-domain constants MUST live in `shared/types/const.go` or `shared/types/errors.go`, never inlined as magic strings.

Example: `backend/internal/shared/types/const.go :: KeyErr`, `backend/internal/shared/types/const.go :: LogKeyUserID`

### Role and permission constants

```go
// backend/internal/org/model.go — domain roles
const (
    RoleOwner   = "owner"
    RoleManager = "manager"
    RoleMember  = "member"
)

// backend/internal/shared/auth/model.go — permission bitmask
const (
    PermissionEntitlementRead uint64 = 1 << iota
    PermissionEntitlementCreate
)
```

Rules:

- Domain-local role strings: `Role<Name>` prefix, in `model.go`.
- Cross-cutting auth roles/permissions: in `shared/auth/model.go`.
- Permission constants MUST use `iota` in a dedicated `const()` block (so `iota` resets), typed `uint64`.
- Max 64 permission bits before requiring a redesign.

Example: `backend/internal/org/model.go :: RoleOwner`, `backend/internal/shared/auth/model.go :: PermissionEntitlementRead`

---

## 8. Function and Method Conventions

### Constructor naming

All constructors MUST be `New<TypeName>` returning the concrete pointer:

```go
func NewDataSource(...)      *Datasource
func NewDataSourceCache(...) *DataSourceCache
func NewController(...)      *Controller
func NewRESTService(...)     *RESTService
```

Example: `backend/internal/org/datasource.go :: NewDataSource`, `backend/internal/org/controller.go :: NewController`, `backend/internal/org/rest_service.go :: NewRESTService`

MUST NOT use: `Build()`, `Create()`, `Make()`, or unnamed factory functions.

### Method receiver naming

| Type          | Receiver | Example                                                                           |
| ------------- | -------- | --------------------------------------------------------------------------------- |
| `Datasource`  | `s`      | `backend/internal/org/datasource.go :: (*Datasource).GetOrganization`             |
| `Controller`  | `c`      | `backend/internal/org/controller.go :: (*Controller).CreateOrganizationWithOwner` |
| `RESTService` | `s`      | `backend/internal/org/rest_service.go :: (*RESTService).RegisterRoutes`           |

MUST follow these established receiver names. Do not use the full type name, a random letter, or `self`/`this`.

### Handler method naming

HTTP handler methods MUST end with `Endpoint`:

```
Create<Entity>Endpoint
Fetch<Entity>Endpoint
List<Entity>Endpoint
Update<Entity>Endpoint
Remove<Entity>Endpoint
Set<Entity>Endpoint
```

Example: `backend/internal/org/rest_service.go :: (*RESTService).CreateOrganizationEndpoint`, `(*RESTService).FetchOrganizationEndpoint`, `(*RESTService).UpdateOrganizationEndpoint`, `(*RESTService).RemoveOrganizationEndpoint`

Admin handlers in `rest_service_admin.go` follow the same convention.

### Handler structural pattern (early-return)

```go
func (s *RESTService) CreateOrganizationEndpoint(c *gin.Context) {
    // 1. Extract authenticated user
    contextUser, err := auth.GetContextUser(c)
    if err != nil { c.String(http.StatusInternalServerError, err.Error()); return }

    // 2. Bind and validate request body
    var request struct { Name string `json:"name" binding:"required"` }
    if err := c.ShouldBindJSON(&request); err != nil { c.String(http.StatusBadRequest, err.Error()); return }

    // 3. Call controller with request context
    result, err := s.controller.CreateOrganizationWithOwner(c.Request.Context(), request.Name, ...)
    if err != nil { c.String(shared.ErrorToHTTPStatusCode(err), err.Error()); return }

    // 4. Return success response
    c.JSON(http.StatusCreated, organizationResult{ID: result.ID, ...})
}
```

Rules:

- Always pass `c.Request.Context()` to the controller — not `c` itself.
- Always map errors via `shared.ErrorToHTTPStatusCode(err)` — never hardcode status integers for domain errors.
- Return immediately after each error (`return` after `c.String`/`c.JSON`) — never fall through.
- Gin handlers MUST NOT return errors (no `error` return type).

Example: `backend/internal/org/rest_service.go :: (*RESTService).CreateOrganizationEndpoint`

### Functional-options pattern (for shared infrastructure constructors)

When a constructor must be configurable, use functional options:

```go
type ConnectToOption func(*connectConfig)
func ConnectToRedis() ConnectToOption { return func(c *connectConfig) { c.redis = true } }
func ConnectToPostgres() ConnectToOption { ... }
```

Example: `backend/internal/shared/cmd/connect.go :: ConnectToOption`, `backend/internal/shared/cmd/connect.go :: ConnectToRedis`

This pattern is used for `cmd.Connect` and `shared.NewHTTPServer`. Domain constructors do NOT use functional options — they take explicit positional arguments.

---

## 9. Import Conventions

Import groups MUST be separated by blank lines in this order. The `gci` linter enforces this.

```go
import (
    // Group 1: stdlib only
    "context"
    "fmt"
    "log/slog"
    "net/http"

    // Group 2: third-party (external modules)
    "github.com/gin-gonic/gin"
    "github.com/redis/go-redis/v9"

    // Group 3: internal module (github.com/example-org/example-app/backend/...)
    "github.com/example-org/example-app/backend/internal/org"
    cachepkg "github.com/example-org/example-app/backend/internal/shared/cache"
    appsql "github.com/example-org/example-app/backend/internal/shared/sql"
)
```

Example: `backend/services/api/main.go` — three-group import structure with aliases

Rules:

- Do NOT mix groups or omit blank-line separators.
- Aliases MUST use the established names from the table in §4 — never invent new aliases.
- Blank (side-effect) imports (`_ "..."`) go in group 2 with an inline comment:

    ```go
    _ "go.uber.org/automaxprocs"   // set GOMAXPROCS to match container CPU quota
    _ "github.com/golang-migrate/migrate/v4/source/file"  // register file source driver
    ```

Example: `backend/services/api/main.go :: main` (automaxprocs blank import), `backend/internal/shared/testutil/testutil.go` (migrate driver blank import)

---

## 10. Configuration Pattern

See `backend-go.instructions.md §Config Loading` for full details.

Supplementary naming/placement rules:

- Config struct is `EnvConfig` in `backend/internal/shared/cmd/config.go :: EnvConfig`.
- All env var names MUST use the `env:"VAR_NAME"` struct tag — call `os.Getenv` in domain code is prohibited.
- Local defaults go in `envDefault:"value"` — never hardcode defaults in `main.go`.
- `RUNNING_LOCALLY` is set programmatically by `LoadConfig` when not on GCE — never set it manually.
- `cmd.Connect` returns a `ConnectResult` with all infrastructure clients. Defer `.Close()`/`.Disconnect()` immediately after receiving it.

Example: `backend/internal/shared/cmd/config.go :: EnvConfig`, `backend/internal/shared/cmd/config.go :: LoadConfig`, `backend/internal/shared/cmd/connect.go :: ConnectResult`

---

## 11. Dependency Injection and Wiring

See `backend-go.instructions.md §Dependency Injection` for full rules. Supplementary wiring sequence:

**All wiring lives exclusively in `backend/services/api/main.go :: main`** — in this order:

```
1. LoadConfig
2. cmd.Connect (infrastructure clients)
3. Shared infrastructure: cache, feature-flag manager, clock, uuid generator
4. For each domain:
   a. NewDataSource (raw DB access)
   b. NewDataSourceCache (optional cache wrapper)
   c. NewController (business logic)
   d. NewRESTService (HTTP binding)
   e. server.RegisterService(svc)
```

Example: `backend/services/api/main.go :: main`

Rules:

- No domain package may import another domain package — all cross-domain composition happens in `main()`.
- No factory packages, no DI containers (no `wire`, no `fx`), no `sync.Once` singletons.
- All constructors take explicit typed arguments — no untyped `interface{}` bags.

---

## 12. SQL/sqlc Patterns

See `backend-go.instructions.md §Database Patterns` for driver usage and pool selection. Supplementary file/naming rules:

### SQL query files

One SQL file per domain, in `backend/internal/shared/sql/queries/`:

| Domain        | SQL file                                                      |
| ------------- | ------------------------------------------------------------- |
| `org`         | `organizations.sql`                                           |
| `course`      | `courses.sql`                                                 |
| `content`     | `content.sql`                                                 |
| `entitlement` | `entitlements.sql`                                            |
| `navigation`  | `navigation.sql`                                              |
| `user`        | `user_progress.sql`, `user_badges.sql`, `user_external_id.sql` |
| async queue   | `delayed_queue.sql`                                           |

Example: `backend/internal/shared/sql/queries/`

When adding a new domain, add a new `<domain>.sql` file in this directory.

### SQL query annotation format

Every query MUST have a `-- name:` annotation:

```sql
-- name: GetOrganization :one
SELECT * FROM organizations WHERE id = $1 LIMIT 1;

-- name: InsertOrganization :one
INSERT INTO organizations (name, icon_url, created_by_user_id)
VALUES ($1, $2, $3) RETURNING *;
```

Rules:

- Format: `-- name: <GoFunctionName> :one|:many|:exec`
- `GetXxx` for SELECT, `InsertXxx` for INSERT, `UpdateXxx` for UPDATE, `DeleteXxx`/`RemoveXxx` for DELETE.
- PascalCase function name matching the generated Go function.
- The `-- name:` annotation is also used by `backend/internal/shared/traced/sql.go` for span naming — missing annotations break tracing.

Example: `backend/internal/shared/sql/queries/organizations.sql`

### Nullable parameter updates

Use `sqlc.narg()` with `COALESCE` for patch semantics (optional updates):

```sql
UPDATE organizations SET
    name     = COALESCE(sqlc.narg('name'), name),
    icon_url = COALESCE(sqlc.narg('icon_url'), icon_url)
WHERE id = sqlc.arg('id')
RETURNING *;
```

Example: `backend/internal/shared/sql/queries/organizations.sql :: UpdateOrganization`

### Generated output locations

- sqlc-generated Go code: `backend/internal/shared/sql/*.go` (alongside `queries/` and `migrations/`)
- MUST NOT edit any file in `backend/internal/shared/sql/` except `queries/*.sql` and `migrations/`.

---

## 13. Redis and Caching Patterns

See `backend-go.instructions.md §Caching` for `Cache` interface, hit/miss logic, and cache-bust flow. Supplementary key-naming and file-placement rules:

### Cache key format

Cache key naming and constant conventions are defined in §7 above. Follow that format for all new cache keys.

### TTL sourcing

- Simple domain caches: hardcoded `time.Hour` or domain-appropriate duration constant.
- Content domain: config-injected `config.CacheTTLContent` passed to constructor.
- ETag cache: config-injected `config.CacheTTLETag`.
- TTL MUST NOT be magic-number literals in method bodies — use a named constant or constructor argument.

Example: `backend/internal/course/datasource_cache.go` (inline `time.Hour`); `backend/internal/shared/cmd/config.go :: EnvConfig` (`CacheTTLContent` field)

### Two Redis clients

This example uses two Redis clients. Connect to the correct one:

- `connections.RedisClient`: primary cache for domain data (wrapped in `traced.NewCache`).
- `connections.LegacyRedisClient`: legacy data owned by another service, read-only here. Omit it when the project has one Redis instance.

Example: `backend/services/api/main.go :: main`, `backend-go.instructions.md §Critical Gotchas` (rule 8)

---

## 14. HTTP Router and Handler Patterns

See `backend-go.instructions.md §HTTP / REST Layer` for middleware stack order, auth chain, and server setup. Supplementary wiring rules:

### The `routable` interface contract

Every REST service is registered via the `routable` interface:

```go
// backend/internal/shared/server.go :: routable
type routable interface {
    RegisterRoutes(router *gin.Engine)
}
```

MUST implement `RegisterRoutes(engine *gin.Engine)` — this is the only integration point between a domain service and the server. MUST NOT call server internals directly.

Example: `backend/internal/shared/server.go :: routable`

### Route group nesting

```go
func (s *RESTService) RegisterRoutes(engine *gin.Engine) {
    orgGroup    := engine.Group("/organizations", auth.MustBeAuthenticated)
    idGroup     := orgGroup.Group("/:orgID")
    membersGroup := idGroup.Group("/members")
    membersGroup.GET("", s.FetchMembersEndpoint)
    membersGroup.POST("/:userID", s.SetMemberEndpoint)
    idGroup.GET("", s.FetchOrganizationEndpoint)
    s.registerAdminRoutes(engine)  // delegate admin sub-routes to private method
}
```

Rules:

- Group variables are local — MUST NOT be stored on the struct.
- Path parameters: `/:paramName` (lowercase camelCase, no underscores).
- Admin route registration is delegated to a private method `registerAdminRoutes(engine)`.
- `/health-check` is registered by `shared/server.go` — domain services MUST NOT register it.

Example: `backend/internal/org/rest_service.go :: (*RESTService).RegisterRoutes`

### Route naming (URL path conventions)

- Resource collections: plural kebab-case (`/organizations`, `/course-weeks`).
- Resource identifiers: `/:entityID` where `entity` matches the domain noun (`:orgID`, `:courseID`, `:userID`).
- Sub-resources: `/:parentID/<sub-collection>` nesting.

---

## 15. Code Generation

See `backend-go.instructions.md §Code Generation` for the `go generate` command. Supplementary file and config rules:

### `generate.go` — the single generation entry point

```go
// backend/generate.go
package backend
//go:generate sqlc generate -f ./internal/shared/sql/sqlc.yaml
//go:generate mockery --log-level=debug
```

Run both with `go generate -x ./...` from `backend/`. Run mockery alone only when
you intentionally want to regenerate mocks without running sqlc.

Example: `backend/generate.go`

### `tools.go` — pinned tool versions

```go
//go:build tools
//go:generate go install github.com/daixiang0/gci@<pinned-version>
//go:generate go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@<pinned-version>
//go:generate go install github.com/vektra/mockery/v3/...@<pinned-version>
//go:generate go install github.com/sqlc-dev/sqlc/cmd/sqlc@<pinned-version>
```

MUST NOT install tools globally at different versions. `tools.go` is the
developer tool-install source; CI may install a narrower tool subset directly
in its workflow, so compare generated output against
the validation surface you are proving.

Example: `backend/tools.go`

### mockery scope: `all: false`

```yaml
# backend/.mockery.yaml
all: false
packages:
    github.com/example-org/example-app/backend/internal/org:
        interfaces:
            DataSource:
            controller:
```

Rules:

- `all: false` means only explicitly listed interfaces get mocks.
- When adding a new interface that needs a mock: **first** add it to the `packages:` block in `.mockery.yaml`, **then** regenerate.
- MUST NOT create mock files by hand — they will be overwritten on next regeneration.

Example: `backend/.mockery.yaml`

### Generated output locations (never deviate)

| Generator | Output directory                                   |
| --------- | -------------------------------------------------- |
| mockery   | `backend/internal/<domain>/mock/`                  |
| sqlc      | `backend/internal/shared/sql/` (alongside queries) |

---

## 16. Testing Conventions

See `backend-go.instructions.md §Testing` for `GinEndpointTester`, `DatabaseTestSuite`, testify usage, and loop capture. Supplementary naming/placement rules:

### Test package: default to black-box `_test`

```go
// backend/internal/org/rest_service_test.go
package org_test

// backend/internal/org/controller_test.go
package org_test

// backend/internal/course/datasource_test.go
package course_test
```

Write white-box tests only where the test needs unexported internals
or package-local migration helpers, for example:

- `backend/internal/storage/storage_test.go` → `package storage`
- `backend/internal/shared/sql/migrate_test.go` → `package sql`

Default to `_test`. Use same-package tests only when the test genuinely cannot
be written through exported behavior.

Example: `backend/internal/org/rest_service_test.go`, `backend/internal/org/controller_test.go`

### Mock import pattern in tests

```go
import (
    "github.com/example-org/example-app/backend/internal/org"
    orgmock  "github.com/example-org/example-app/backend/internal/org/mock"
    authmock "github.com/example-org/example-app/backend/internal/shared/auth/mock"
    "github.com/example-org/example-app/backend/internal/shared/testutil"
)
```

Rules:

- Domain under test: plain package name (no alias).
- All mock packages: `{pkg}mock` alias, always.
- `testutil` is always imported unaliased.

Example: `backend/internal/org/rest_service_test.go`

### Mock struct names

| Interface    | Generated mock struct |
| ------------ | --------------------- |
| `controller` | `MockController`      |
| `DataSource` | `MockDataSource`      |
| `dataSource` | `MockDataSource`      |

Pattern: `Mock<InterfaceName>` with first letter of `InterfaceName` uppercased.

Example: `backend/.mockery.yaml` — `structname: "Mock{{.InterfaceName | firstUpper}}"`

### Test helpers location

All shared test helpers live in `backend/internal/shared/testutil/`:

| Helper                       | Purpose                                      |
| ---------------------------- | -------------------------------------------- |
| `testutil.GinEndpointTester` | Single-request Gin handler exerciser         |
| `testutil.DatabaseTestSuite` | Custom Postgres helper with transaction and concurrent-call runners |
| `testutil.ErrDummy`          | Sentinel error → 418 for test assertions     |
| `testutil.ContextValuesUser` | Injects auth user into test context          |

Example: `backend/internal/shared/testutil/testutil.go :: ErrDummy`, `backend/internal/shared/testutil/testutil.go :: ContextValuesUser`

---

## 17. Anti-Patterns

> For behavioral anti-patterns (error wrapping, cache behavior, context threading, time/UUID usage), see `backend-go.instructions.md` § **Critical Gotchas**.

Avoid the following when the project follows this layout.

| #   | Anti-pattern                                                                              | Correct approach                                                                                                                      |
| --- | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Inventing file names like `handler.go`, `service.go`, `repository.go`, `store.go`         | Use canonical names: `datasource.go`, `controller.go`, `rest_service.go`, `model.go`                                                  |
| 2   | Defining interfaces in the implementing file                                              | Define interfaces in the **consuming** file (`controller.go` for `DataSource`; `rest_service.go` for `controller`)                    |
| 3   | Putting `json:` or `bson:` struct tags in `model.go`                                      | Tags belong only in `datasource.go` scan-target structs                                                                               |
| 4   | Using `errors.New` for sentinel errors                                                    | Use `const ErrXxx = types.ConstError("...")`                                                                                          |
| 5   | Naming handler methods without the `Endpoint` suffix                                      | All HTTP handler methods MUST end with `Endpoint`                                                                                     |
| 6   | Adding business logic to `rest_service.go`                                                | Business logic belongs exclusively in `controller.go`                                                                                 |
| 7   | Calling `os.Getenv` or accessing env vars in domain code                                  | Pass `*EnvConfig` via constructor; read only config struct fields                                                                     |
| 8   | Manually creating or editing files in `<domain>/mock/`                                    | Always regenerate via `cd backend && mockery`                                                                                         |
| 9   | Manually editing `backend/internal/shared/sql/*.go` (except `queries/` and `migrations/`) | sqlc-generated; MUST NOT be edited                                                                                                    |
| 10  | Adding same-package tests without a real access need                                      | Default to `package <domain>_test`; use white-box only for the documented exception shape                                             |
| 11  | Introducing new cross-domain imports casually                                             | Follow existing precedents only when the boundary is already shared in live code; otherwise keep composition in wiring               |
| 12  | Storing Gin route groups as struct fields                                                 | Route group variables are always local to `RegisterRoutes`                                                                            |
| 13  | Registering `/health-check` in a domain service                                           | `/health-check` is registered once by `shared/server.go :: NewHTTPServer`                                                             |
| 14  | Using `pgtype.*` types in `model.go` domain structs                                       | `pgtype.*` types only in `datasource.go`; always convert to stdlib types before returning                                             |
| 15  | Adding a new interface to mockery output without first updating `.mockery.yaml`           | Update `packages:` block in `.mockery.yaml` then regenerate                                                                           |
| 16  | Hardcoding inline magic strings for DB collection names, cache keys, or feature flags     | MUST be named `const` in the appropriate file                                                                                         |
| 17  | Using functional-options pattern in domain constructors                                   | Functional options only for shared infrastructure (`cmd.Connect`, `NewHTTPServer`); domain constructors take explicit positional args |

---

## Verification checklist

- [ ] Domain directory contains exactly the canonical files: `model.go`, `datasource.go`, `controller.go`, `rest_service.go` (inventing `handler.go`, `service.go`, etc. is a test-fail signal).
- [ ] New datasource files preserve the neighboring domain's existing `Datasource`/`DataSource` and `NewDatasource`/`NewDataSource` spellings.
- [ ] Compile-time interface assertions present: `var _ DataSource = (*Datasource)(nil)` in `controller.go`; `var _ controller = (*Controller)(nil)` in `rest_service.go`.
- [ ] No `json:` / `bson:` struct tags in `model.go`.
- [ ] Any new cross-domain import follows an existing repo precedent and is justified by the surrounding domain boundary.
- [ ] All sentinel errors use `types.ConstError`, not `errors.New`.
- [ ] Mock files not hand-written — regenerated via `cd backend && mockery`.
- [ ] `go generate -x ./...` (from `backend/`) passes after any SQL or interface change.
- [ ] New test files use `package <domain>_test` unless they match one of the documented white-box exception shapes.
- [ ] HTTP handler methods end in `Endpoint`; no non-`Endpoint`-suffixed methods on `RESTService`.

---

## Change and maintenance metadata

- Update `Last verified` on every substantive edit (new pattern adopted, deviation corrected, directory structure change).
- Re-verify the annotated directory tree in §1 against `backend/internal/` and `backend/internal/shared/` whenever a new domain or shared package is added.
- Re-verify §15 tool versions table against `backend/tools.go` when `tools.go` is updated.
- Re-verify cache key format examples in §7 and §13 when a new cache client is introduced.
- Domain deviations table in §2 must be updated when a domain adds a file that deviates from the standard triad.
- `applyTo` glob must include `backend/jobs/**/*.go` and `backend/cmd/**/*.go` — confirm these remain in frontmatter after any restructuring.
