---
description: How to add a new backend content API endpoint with correct route wiring, contracts, data flow, cache/ETag behavior, tests, and rollback safety.
applyTo: "backend/internal/content/rest_service.go, backend/internal/content/controller.go, backend/internal/content/datasource.go, backend/internal/shared/ginmiddleware/etag.go, backend/services/api/main.go, backend/internal/content/*_test.go"
---

<!-- Last verified: 2026-12-17 for internal consistency; confirm paths and symbols in the adopting checkout -->

# Backend content endpoint implementation instructions

## Purpose

Add new content API endpoints in a way that preserves route/middleware
conventions, transport-to-domain boundaries, Sanity/Mongo ID semantics, and
cache/ETag coherence.
Audience: Backend engineers adding or modifying content API endpoints in a Go
service that serves CMS-backed content. The paths and symbols below are a worked
example; find the equivalent route, controller, datasource, and cache code in
the checkout before editing. If the service has a catch-all query endpoint, such
as `ContentQueryEndpoint` here, default to explicit routes unless the task is to
extend that query contract.

## Scope

- Applies to endpoint additions in `backend/internal/content/rest_service.go` and related controller/datasource layers.
- Includes cache and invalidation behavior that touches webhook flow and ETag middleware.
- Out of scope: frontend requester changes and production runtime config policy.
- Out of scope: data import and migration jobs; keep those flows out of content
  HTTP endpoints unless the endpoint itself changes.

## Required conventions

### Do

1. Register routes under the existing `/content` group and keep middleware placement consistent.
    - Base group + cache-bust middleware:
        - `backend/internal/content/rest_service.go :: (*RESTService).RegisterRoutes`
        - Anchor token: `engine.Group("/content", ginmiddleware.CacheBustable(...))`
    - Existing ETag-wrapped endpoint pattern:
        - `backend/internal/content/rest_service.go :: (*RESTService).RegisterRoutes`
        - Anchor tokens: `s.etagHandler.WithETag("contentTopics")`, `s.etagHandler.WithETag("contentQuery")`

2. Keep handler contracts transport-focused.
    - Bind and validate URI/query/body in handler using Gin binders.
    - Return HTTP-level errors via `shared.ErrorToHTTPStatusCode(err)` from the handler.
    - Content query pattern to mirror:
        - `backend/internal/content/rest_service.go :: (*RESTService).ContentQueryEndpoint`
        - Anchor tokens: `ShouldBindUri`, `ShouldBindQuery`, `shared.ErrorToHTTPStatusCode(err)`, `c.Data(http.StatusOK, gin.MIMEJSON, queryResult)`

3. Preserve service boundaries (`RESTService -> Controller -> DataSource/CMS`).
    - Keep request parsing and response encoding in `RESTService`.
    - Keep orchestration and business branching in `Controller`.
    - Keep persistence lookups in `DataSource`.
    - Prefer an explicit route or subgroup (`/sanity-cms`, `/progress/:documentID`, `/submission/:submissionID`) when the behavior has a stable resource shape. Extend `/:query` only when you are intentionally adding to the existing content-query contract.
    - Query parameter contract lives in model, not in Gin layer:
        - `backend/internal/content/model.go :: type QueryParams`
    - Existing controller query branch examples:
        - `backend/internal/content/controller.go :: (Controller).ContentQuery`
        - Anchor tokens: `case "articleByMongoID"`, `case "guideByMongoID"`, `c.dataSource.SanityIDByMongoID(...)`

4. Maintain Sanity <-> Mongo ID translation semantics.
    - Use `SanityIDByMongoID` when request identity arrives as Mongo ID and CMS calls need Sanity IDs.
    - Translation source:
        - `backend/internal/content/datasource.go :: (DataSource).SanityIDByMongoID`
        - `backend/internal/content/controller.go :: (Controller).ContentQuery` (Mongo-ID branches call `c.dataSource.SanityIDByMongoID(...)`)

5. Keep cache and ETag behavior coherent with webhook invalidation.
    - Webhook path must flush CMS cache and delete ETag keys:
        - `backend/internal/content/controller.go :: (Controller).SanityCMSWebhook`
        - Anchor tokens: `c.cms.FlushCache(...)`, `c.cache.DeleteMatching(..., "etag.*")`
    - ETag middleware behavior to respect:
        - `backend/internal/shared/ginmiddleware/etag.go :: (*ETagHandler).WithETag`
        - Anchor tokens:
            - `if e.cacheTTL == 0`
            - `headerIfNoneMatch` + `http.StatusNotModified`
            - `fnv.New64a()`
            - `e.cache.Set(..., e.cacheTTL)`
            - `c.Header(headerETag, newETag)` and `c.Header(headerExpires, ...)`

6. Ensure service wiring keeps cache+ETag dependencies intact.
    - Content datasource cache wrapping and ETag handler construction:
        - `backend/services/api/main.go :: main`
        - Anchor tokens: `content.NewDataSourceCache(...)`, `ginmiddleware.NewETagHandler(...)`, `content.NewRESTService(...)`

### Don’t

- Don’t put domain logic (ID translation, branching, cache flush orchestration) in Gin handlers.
- Don’t return transport-specific error handling from controller/datasource.
- Don’t add endpoint-local cache behavior that bypasses webhook invalidation flow.
- Don’t add new content features to `GET /content/:query` just because it is already broad.
- Don’t introduce route-level middleware ordering that differs from existing `/content` group conventions.

## Stack-specific examples

### Example sequence for adding a new endpoint

1. **Route registration (`rest_service.go`)**
    - Add the route in `RegisterRoutes` under the correct group (`contentGroup`, `progressGroup`, or another existing subgroup).
    - If endpoint is cacheable and response-body-derived, wrap with `s.etagHandler.WithETag("<stable-key>")` following existing route pattern.

2. **Handler contract (`rest_service.go`)**
    - Define local bind structs for URI/query/body.
    - Validate with `ShouldBindUri`, `ShouldBindQuery`, and/or `ShouldBindJSON`.
    - Call controller with a typed parameter object (e.g., `QueryParams` style).
    - Map all returned errors with `shared.ErrorToHTTPStatusCode(err)`.

3. **Controller contract (`controller.go`)**
    - Add one focused method (or one query branch if extending `ContentQuery` intentionally).
    - Keep all cross-system choreography here: CMS calls, ID translation orchestration, cache invalidation calls.

4. **Datasource/CMS interactions (`datasource.go` + controller)**
    - Translate Mongo->Sanity where required before CMS lookup.
    - Keep SQL/Mongo operations inside datasource APIs.
    - Keep importer-only normalization or staging behavior in the import package
      and call content APIs only through established controller/datasource
      contracts.

5. **Cache and invalidation**
    - Confirm endpoint ETag key is flushable by existing webhook invalidation (`DeleteMatching("etag.*")`).
    - Avoid introducing ad hoc cache key prefixes that webhook invalidation cannot reach.

## Verification checklist

- [ ] Route is registered in the intended `/content` group and middleware ordering matches `backend/internal/content/rest_service.go :: (*RESTService).RegisterRoutes`.
- [ ] Handler uses Gin binding + HTTP error mapping in `backend/internal/content/rest_service.go :: (*RESTService).ContentQueryEndpoint`.
- [ ] Transport/domain contract split is preserved (`backend/internal/content/model.go :: type QueryParams`, `backend/internal/content/controller.go :: (Controller).ContentQuery`).
- [ ] New behavior uses an explicit `/content` route or subgroup unless it is intentionally extending the existing `ContentQueryEndpoint` contract.
- [ ] Sanity/Mongo ID translation path is correct (`backend/internal/content/datasource.go :: (DataSource).SanityIDByMongoID`, `backend/internal/content/controller.go :: (Controller).ContentQuery`).
- [ ] ETag behavior remains standards-compliant and cache-backed:
    - `backend/internal/shared/ginmiddleware/etag.go :: (*ETagHandler).WithETag` (`cacheTTL` bypass, `If-None-Match` 304, body hash, cache set, `ETag` + `Expires` headers)
- [ ] Webhook invalidation still clears both CMS cache and ETag keyspace in `backend/internal/content/controller.go :: (Controller).SanityCMSWebhook`.
- [ ] Service wiring remains intact in API bootstrap: `backend/services/api/main.go :: main` (`content.NewDataSourceCache`, `ginmiddleware.NewETagHandler`, `content.NewRESTService`).

### Test targets

- Route and auth/middleware registration tests: `backend/internal/content/rest_service_test.go :: TestRegisterRoutes`
- Endpoint signature and webhook handler behavior patterns: `backend/internal/content/rest_service_test.go :: TestContentQueryEndpoint`, `backend/internal/content/rest_service_test.go :: TestSanityCMSWebhookEndpoint`
- Cache invalidation orchestration tests: `backend/internal/content/controller_test.go :: TestSanityCMSWebhook`
- ETag middleware behavior tests (304/headers/TTL): `backend/internal/shared/ginmiddleware/etag_test.go :: TestWithETag`

## Common pitfalls

- Adding route under wrong group and unintentionally dropping auth/permission middleware.
- Returning controller/domain errors directly without HTTP status mapping.
- Treating Mongo IDs as Sanity IDs in CMS calls.
- Creating ETag keys that are not covered by `etag.*` invalidation.
- Extending handler payload shape without updating typed parameter contract.

## Rollback plan

1. Revert route registration and handler addition in `rest_service.go`.
2. Revert corresponding controller/datasource method or query-branch changes.
3. Flush caches to remove stale derived artifacts:
    - Ensure webhook-based invalidation path remains functional (`backend/internal/content/controller.go :: (Controller).SanityCMSWebhook`).
    - If operationally needed, run the existing flush-cache endpoint path under proper permissions.
4. Re-run targeted tests:
    - `rest_service_test.go`
    - `controller_test.go`
    - `etag_test.go`
5. Confirm no orphaned ETag key usage remains in route registration.

## Change and maintenance metadata

- Update this file’s `Last verified` date whenever route/middleware, controller contracts, or cache/ETag behavior changes.
- If the endpoint architecture is refactored (for example, split of `ContentQueryEndpoint`), update citations and verification checklist in the same change.
