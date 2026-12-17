---
description: Go backend conventions — source discovery, layering, HTTP, errors, SQL, caching, queues, configuration, observability, concurrency, and code generation.
paths:
  - "**/*.go"
  - "**/go.mod"
  - "**/sqlc.y*ml"
  - "**/migrations/**/*.sql"
  - "**/queries/**/*.sql"
---

<!-- markdownlint-disable MD013 MD060 -->

# Go backend instructions

## Purpose and scope

Use this guide for Go services, jobs, shared packages, and persistence. The
repository's current structure and conventions take precedence. Examples use Gin,
pgx, sqlc, and Redis to make boundaries concrete; do not add those libraries to a
project that uses alternatives.

Read [testing.md](testing.md) for test design. Names such as `item` and
`orders` are fictional.

---

## 1. Discover the service

```bash
git ls-files | grep -E '(^|/)(go\.(mod|work)|main\.go|sqlc\.ya?ml|\.mockery\.ya?ml|\.golangci\.ya?ml)$'
git grep -nE 'go:generate|Code generated .* DO NOT EDIT' -- '*.go' | head -40
git grep -nE 'RegisterRoutes|HandleFunc|errors\.New|ConstError|BeginTx' -- '*.go' | head -60
```

For a focused change:

1. Find the owning package and service entrypoint.
2. Trace one similar request from route to storage and back.
3. Read constructor wiring in `main` before adding a dependency.
4. Read error definitions and transport mapping.
5. Identify generated files and their source inputs.
6. Read tests for the owner and direct callers.
7. Find CI commands and distinguish them from local tasks that rewrite files.

Choose a maintained reference package, but record legitimate deviations.
Consumer-only, storage, and import packages may not need an HTTP layer.

---

## 2. Boundaries

A common request flow is:

```text
HTTP handler -> controller or use case -> datasource or client
                     |                          |
               business rules            storage/provider details
```

| Layer | Owns | Does not own |
| --- | --- | --- |
| Transport | Binding, validation, auth middleware, status, encoding | Business orchestration or SQL |
| Controller | Business rules, authorization decisions, orchestration | HTTP types or raw driver errors |
| Datasource | Queries, scan mapping, storage error normalization | HTTP status or product workflow |
| Client | Provider protocol, timeouts, response validation | Unrelated domain policy |
| Main | Configuration, construction, lifecycle | Domain behavior |

```text
internal/item/
├── model.go
├── controller.go
├── datasource.go
├── datasource_cache.go     # Optional decorator
├── rest_service.go
└── mock/                   # Generated
```

Follow nearby file names. A small package does not need every layer.

### Constructor wiring

```go
store := item.NewDataSource(readPool, writePool)
cachedStore := item.NewDataSourceCache(store, cache, logger, cfg.ItemCacheTTL)
controller := item.NewController(cachedStore, clock)
service := item.NewRESTService(controller, permissions)
server.RegisterService(service)
```

- Inject dependencies explicitly and construct them in the entrypoint.
- Return concrete types from constructors and accept small interfaces.
- Define an interface where it is consumed when that fits local convention.
- Add compile-time checks where they document an important adapter:

  ```go
  var _ store = (*DataSource)(nil)
  ```

- Inject clocks and ID generators when their values affect behavior.
- Avoid package-level mutable state and service locators.

---

## 3. Naming and imports

- Use short, lowercase package names with one clear responsibility.
- Use one receiver name per type and initialisms such as `ID`, `URL`, and `HTTP`.
- Name constructors `NewThing`.
- Document exported identifiers, starting with the identifier.
- Keep import groups as the formatter configures them: standard library,
  third-party, then internal is common.
- Alias imports only for a collision or established clarity.
- Avoid a `common`, `helpers`, or `utils` package without a defined owner.

---

## 4. HTTP handlers

```go
func (s *RESTService) GetItem(c *gin.Context) {
    id, err := strconv.ParseInt(c.Param("id"), 10, 64)
    if err != nil {
        writeError(c, http.StatusBadRequest, "invalid item ID")
        return
    }

    user, err := auth.UserFromContext(c.Request.Context())
    if err != nil {
        writeError(c, http.StatusUnauthorized, "authentication required")
        return
    }

    result, err := s.controller.GetItem(c.Request.Context(), id, user.ID)
    if err != nil {
        s.writeDomainError(c, err)
        return
    }

    c.JSON(http.StatusOK, result)
}
```

- Return immediately after writing a response.
- Bind into a typed request with size limits and explicit required fields.
- Pass `context.Context`, not a framework context, below transport.
- Centralize domain-error-to-status mapping.
- Do not return raw internal errors to clients. Log context on the server and send
  a stable public message or code.
- Define pagination limits and deterministic ordering.
- Give public response shapes and null behavior the same care as function APIs.

### Routes and middleware

```go
func (s *RESTService) RegisterRoutes(router gin.IRouter) {
    items := router.Group("/items")
    items.GET("/:id", auth.Required, s.GetItem)
    items.POST("", auth.Required, s.permissions.Require("items:create"), s.CreateItem)
}
```

Middleware order is behavior. A typical order is recovery, request identity,
logging, timeout, tracing, CORS, authentication, then route authorization. Trace
the actual order before changing it.

- Make protected routes explicit and test anonymous access.
- Check resource ownership in domain logic; a role check alone may not be enough.
- Keep CORS origins explicit when credentials are allowed.
- Verify webhook signatures over the raw bytes before decoding.

---

## 5. Errors

Use stable sentinels or typed errors for behavior callers must distinguish:

```go
var (
    ErrNotFound     = errors.New("not found")
    ErrConflict     = errors.New("conflict")
    ErrUnauthorized = errors.New("unauthorized")
)
```

Some repositories use a constant error type. Reuse it rather than mixing styles.

```go
if err := row.Scan(&item.ID, &item.Title); err != nil {
    if errors.Is(err, pgx.ErrNoRows) {
        return nil, ErrNotFound
    }
    return nil, fmt.Errorf("scan item: %w", err)
}
```

- Normalize driver and provider errors at their boundary.
- Wrap with useful operation context and `%w`.
- Use `errors.Is` and `errors.As`, never string comparison.
- Inspect a structured driver code such as `pgconn.PgError.Code` instead of
  matching a localized message.
- Do not log and return the same error at every layer.
- Keep authentication (`401`) distinct from authorization (`403`), unless the API
  deliberately conceals the resource with `404`.

---

## 6. SQL and transactions

### Queries

```sql
-- name: ListItemsByOwner :many
SELECT id, title, created_at
FROM items
WHERE owner_id = sqlc.arg(owner_id)
  AND (created_at, id) < (sqlc.arg(before_time), sqlc.arg(before_id))
ORDER BY created_at DESC, id DESC
LIMIT sqlc.arg(page_size);
```

- Edit query and migration sources, then regenerate. Never patch generated code.
- Select required columns explicitly and parameterize every value.
- Match indexes to filters, joins, and deterministic order.
- Preserve required query annotations; tracing may use the query name.
- Model SQL NULL explicitly with the driver's null type or an existing scan
  type; do not substitute a bare pointer or a zero value where a null-aware
  type exists.
- For optional/patch updates in `sqlc`, use `COALESCE(sqlc.narg('field'), field)`
  so omitted fields preserve existing column values without dynamic SQL.
- Use a read replica only when stale reads are acceptable. Reads that depend on a
  recent write belong on the primary or in the same transaction.
- When the service exposes separate read and write pools, send writes through the
  write pool and use the read pool only for reads that tolerate replication lag.

### Transactions

```go
tx, err := pool.BeginTx(ctx, pgx.TxOptions{})
if err != nil {
    return fmt.Errorf("begin transaction: %w", err)
}
defer func() { _ = tx.Rollback(ctx) }()

if err := updateItem(ctx, queries.WithTx(tx), input); err != nil {
    return fmt.Errorf("update item: %w", err)
}
if err := tx.Commit(ctx); err != nil {
    return fmt.Errorf("commit transaction: %w", err)
}
return nil
```

- Keep external calls out of transactions.
- Use constraints and atomic statements to enforce invariants. A preliminary read
  is not protection against concurrent writes.
- Retry serialization failures or deadlocks only around the full idempotent
  transaction.
- Use a transactional outbox when a committed change must reliably emit an event.

### Migrations

- Keep old and new application versions compatible during rollout.
- Separate expand, backfill, switch, and contract work when needed.
- Batch large changes with checkpoints and observable progress.
- Check lock level, table rewrite, index creation, timeouts, replicas, and backup.
- Know whether migrations run at startup; several replicas or a short startup
  timeout can make a long migration unsafe.
- Do not assume a down migration safely restores deleted or transformed data.

Use the `database-reviewer` skill for an independent review.

---

## 7. Other stores and identity mapping

- Keep storage-specific tags and types out of public contracts.
- Distinguish provider IDs, legacy IDs, public slugs, and internal IDs with clear
  names or types. Translate them at one boundary.
- During a migration, define the source of truth, backfill rule, reconciliation,
  duplicate handling, and cutover condition.
- Do not query a legacy store as an invisible fallback. Make the behavior
  measurable and give it a removal condition.
- If a dependency is pinned with `replace`, find the reason before upgrading it.

---

## 8. Caching

```go
func (d *DataSourceCache) GetItem(ctx context.Context, id int64) (*Item, error) {
    key := fmt.Sprintf("item:v1:%d", id)
    if !cache.Bypass(ctx) {
        value, err := d.cache.Get(ctx, key)
        switch {
        case err == nil:
            var item Item
            if err := json.Unmarshal([]byte(value), &item); err == nil {
                return &item, nil
            }
            d.logger.WarnContext(ctx, "invalid cached item", "itemID", id)
        case !errors.Is(err, cache.ErrMiss):
            d.logger.WarnContext(ctx, "item cache read failed", "err", err)
        }
    }

    item, err := d.DataSource.GetItem(ctx, id)
    if err != nil {
        return nil, err
    }
    data, err := json.Marshal(item)
    if err != nil {
        return nil, fmt.Errorf("encode item cache value: %w", err)
    }
    if err := d.cache.Set(ctx, key, string(data), d.ttl); err != nil {
        d.logger.WarnContext(ctx, "item cache write failed", "err", err)
    }
    return item, nil
}
```

- Log and absorb cache read/write failures unless the cache holds locks,
  sessions, or other authoritative state; make any fail-closed choice explicit
  and justified.
- Include identity, locale, tenant, permission, and schema version in keys when
  they affect the result.
- Keep invalidation with the mutation or established webhook flow.
- Protect cache-bypass controls with authorization and confirm that the route uses
  the required middleware.
- Use jitter or request coalescing for hot entries.
- Avoid scanning or flushing a shared store during ordinary requests.
- For ETags, hash the exact representation, handle `If-None-Match`, and set the
  correct cache scope. A personalized response is not publicly cacheable.

---

## 9. Queues and scheduled work

```go
message, err := queue.Pop(ctx)
if errors.Is(err, queuepkg.ErrEmpty) {
    return nil
}
if err != nil {
    return fmt.Errorf("pop message: %w", err)
}
if err := handle(ctx, message); err != nil {
    return fmt.Errorf("handle message: %w", err)
}
if err := queue.Ack(ctx, message.ID); err != nil {
    return fmt.Errorf("acknowledge message: %w", err)
}
```

- Assume at-least-once delivery unless the system proves otherwise. Make handlers
  idempotent with a stable key and durable result.
- Acknowledge only after successful durable processing.
- Know the visibility timeout, maximum attempts, and destination for poison
  messages. A silent retry limit can lose work.
- Preserve order only where the queue and partition key guarantee it.
- Bound concurrency and backoff. Wait using a timer plus context, not an
  uncancellable sleep.
- Give jobs an overlap policy, checkpoint, timeout, and alert.

---

## 10. Configuration and feature flags

- Parse configuration once at startup into a typed structure.
- Validate required values and cross-field rules before accepting traffic.
- Pass only needed values to constructors; do not call `os.Getenv` in domain code.
- Never log a full config, DSN, token, or authorization header.
- Keep cloud-environment detection at startup, not throughout domain code.

For flags:

- Define owner, default, targeting key, failure behavior, and removal condition.
- Fail closed for access or risky writes. Choose the safer product behavior for
  other cases and log evaluation failure.
- Keep old and new paths compatible while targeting is mixed.
- Do not use a client-side flag as authorization.

---

## 11. Context, concurrency, and lifecycle

- Pass request context through every call. Do not replace it with
  `context.Background()`.
- Use private typed context keys for request-scoped metadata, not optional
  dependencies.
- Give every goroutine an owner and stop condition.
- Use `errgroup.WithContext` for related work and set a limit for large fan-out.
- Do not write to maps or shared slices concurrently without synchronization.
- Detach work from a request only through a durable queue or a deliberately
  managed lifecycle.

```go
group, groupCtx := errgroup.WithContext(ctx)
group.SetLimit(8)
for _, id := range ids {
    group.Go(func() error { return process(groupCtx, id) })
}
return group.Wait()
```

Before Go 1.22, copy the loop variable inside the loop.

For shutdown, stop accepting requests, drain in-flight work within a deadline,
stop consumers, flush telemetry, then close shared connections. Configure server
read-header, read, write, and idle timeouts according to the traffic type.

---

## 12. External clients

- Reuse an `http.Client` and set a total timeout or context deadline.
- Close response bodies and limit how much data is read.
- Check status before decoding the success shape.
- Retry only safe or deduplicated operations, honoring provider rate limits.
- Validate redirects and destination hosts when input controls a URL.
- Redact secrets from request errors and traces.
- Test timeouts, malformed responses, and partial success.

---

## 13. Logging and observability

```go
logger.ErrorContext(ctx, "load item failed",
    slog.Int64("itemID", id),
    slog.Any("err", err),
)
```

- Use the project's structured logger and stable field names.
- Log once where the error is handled, with operation and safe identifiers.
- Never log tokens, cookies, bodies, email addresses, or complete connection
  strings. Local development output needs the same care.
- Wrap infrastructure clients with the established tracing decorator in wiring.
- Use low-cardinality metric labels and span names. Do not use raw URLs or IDs.
- Measure request rate, errors, duration, pool use, queue age, retry count, and
  job outcome where relevant.

---

## 14. Generated code and dependencies

- Find the owning generator command before changing a generated type or mock.
- Use the repository's pinned generator. A local and CI version mismatch can
  produce unrelated output.
- Commit source and generated output together when outputs are tracked.
- Do not hide a generation problem by editing its output.
- Tidy modules only when dependencies change, and inspect `go.mod` and `go.sum`.
- Match the Go directive and CI behavior; a newer local toolchain can accept code
  the supported version cannot build.

---

## 15. Worked examples

### Add an endpoint

1. Define input, output, auth, status, and pagination contracts.
2. Add the route and typed transport binding.
3. Add focused controller behavior and any datasource method.
4. Map domain errors through the existing transport helper.
5. Define cache and invalidation behavior, or state that the response is uncached.
6. Test success, validation, unauthorized, forbidden, missing, and dependency
   failure cases that apply.

Prefer an explicit resource route over adding another mode to a broad query
endpoint.

### Add a SQL query

1. Confirm table ownership, expected size, and freshness.
2. Add an annotated query with deterministic order and a limit.
3. Regenerate and inspect all generated changes.
4. Add a datasource method that normalizes errors.
5. Test real database behavior when constraints, transactions, or plans matter.

### Add configuration

1. Add a typed field and validation.
2. Update the template and every deployment owner.
3. Pass the value through the constructor.
4. Test missing and invalid values.

---

## 16. Verification

Use commands from CI or the task runner. Typical focused checks are:

```bash
go test ./<package>/...
go test -race ./<package>/...
go vet ./<package>/...
golangci-lint run ./<package>/...
go generate ./...
go build ./...
```

Generation can rewrite many files. Review the tree before and after it. A local
lint task with `--fix` is a modifying command, not a read-only check.

## Anti-patterns

- SQL, orchestration, or ID translation in an HTTP handler.
- HTTP status codes in a datasource.
- Raw driver errors exposed to controllers or clients.
- Generated files edited by hand.
- Cache keys without invalidation ownership.
- A queue message acknowledged before work completes.
- `context.Background()` in request flow.
- A goroutine without shutdown.
- A new interface for one speculative implementation.
- Direct time, random, or environment access inside testable domain logic.

## Completion checklist

- [ ] The change sits in its owning layer and follows current package patterns.
- [ ] Auth, validation, error mapping, and public messages are explicit.
- [ ] SQL handles concurrency, limits, nulls, and rollout compatibility.
- [ ] Cache, queue, and retry behavior are bounded and idempotent.
- [ ] Context, resources, and goroutines have correct lifetimes.
- [ ] Logs and traces are useful and contain no secrets or personal data.
- [ ] Generated output came from its source with the pinned tool.
- [ ] Focused tests and applicable race, lint, generation, and build checks ran.
