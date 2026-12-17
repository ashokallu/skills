<!-- markdownlint-disable MD013 -->
<!-- Last verified: 2026-12-17 -->

# Sanity Schema Lane

## Scope

Use this lane when the checkout queries, caches, or reacts to content from Sanity CMS. Schema definitions and Sanity Studio may live in another repository, so first find which side of that boundary the task touches. This lane covers the consumer side. Schema authoring follows the Studio repository's own instructions.

Three surfaces usually touch Sanity:

1. Backend - a shared client package plus the content datasource and query definitions
2. Frontend - query fragments, a CMS requester, and image or rendering helpers
3. Webhook flow - Sanity notifies the backend on a content change and the backend flushes CMS and HTTP caches

Map each surface before editing:

```bash
rg -n -i "sanity|groq" --glob '!node_modules' -l
```

## The client

Find the shared client and read its interface. Check for query, create, replace, patch, delete, cache flush, and CDN selection methods.

Questions to answer from source:

- What does a query return when Sanity answers with an empty string or `null`? Many wrappers map that to a not-found error.
- Do mutations, queries, and CDN reads use separate rate-limited HTTP clients?
- Is there a slow-query threshold that logs a warning?

## Cache-through behavior

Read the wiring at the service entry point. A common order is:

```text
L1 in-memory
  -> L2 Redis + HTTP
```

Rules to check:

- Cache keys cover the query, the sorted parameter keys, and the parameter values
- CDN reads can return stale content after a flush. Find out whether the client bypasses the CDN for a window after each flush, and how long that window lasts
- Find out whether cache errors are logged and swallowed, or returned to the caller

## Legacy ID translation

When content moved from another store into Sanity, requests may still arrive with legacy IDs while Sanity needs its own document IDs.

- Find the existing translator and its callers before adding an endpoint that identifies content by legacy ID
- Route through that translator. Do not rebuild the translation inline

## GROQ query conventions

Before adding or changing a GROQ query, verify the fields, types, reference
targets, and expected result shape from repo-owned consumers, generated types,
checked-in query fragments, or a live read-only dataset query. If the deployed
schema or dataset cannot be verified, say `Pending Verification` and base the
change only on inspected repo evidence.

Query shape rules:

- Use explicit projections. Do not use `{...}` in production-facing queries
  without a specific justification.
- Bound list queries with slice operators or pagination. Do not add unbounded
  high-cardinality result sets.
- Filter drafts out of public-facing reads unless the caller is explicitly a
  preview/editor workflow.
- Resolve references intentionally with `->` only for fields the consumer
  needs; avoid pulling full referenced documents by default.
- Return and type the smallest shape that satisfies the consumer. Include
  `_id` and `_type` when they are needed for evidence, cache keys, or result
  discrimination.
- For every changed query, write or record the expected result shape. Keep the
  TypeScript, Zod, Go DTO, or consumer contract aligned with the projection.
- If user input influences a GROQ query, validate the parameter before it
  reaches the query and pass it as a parameter, never through string
  interpolation.

### Backend

Keep query strings in the module that already owns them.

- Project only the fields you need
- Use Sanity parameters like `$paramName`
- Do not string-interpolate user input into the query
- Validate or normalize user-controlled parameters before they reach GROQ

### Frontend

- Put new fragments beside the existing fragments for that content type
- Type response shapes with Zod, or the validator the project uses, where the data flows into rendering
- Use the existing image URL builder for image assets

## Live Dataset Queries

Use live GROQ queries when a review or migration decision depends on whether a
document exists in a specific Sanity dataset. Do not infer target document IDs
from a legacy store alone.

Find the project and dataset for the target environment from its current
configuration or infrastructure source. Record them for the task as:

```bash
SANITY_PROJECT_ID=<project-id>
SANITY_DATASET=<dataset>
```

Prefer the repository's configured Sanity client when writing application code.
For one-off read-only verification from an agent shell, call the Sanity query
API with a bearer token from the environment or a secret manager without printing
the token. Keep tokens out of command arguments, logs, PR comments, and docs;
use stdin, environment variables scoped to the process, or a short script that
sets the Authorization header internally.

When checking legacy-to-Sanity mappings, query the target document type by its
legacy ID field and project only the fields needed for evidence:

```groq
*[_type == "category" && legacyID in $legacyIDs]{
  _id,
  _type,
  title,
  legacyID
}
```

Treat unmatched source IDs as data findings, not automatic schema or
mapping bugs. They need a real target document in the queried dataset before
code should map them to a Sanity ID.

## Mutations and Dataset Safety

Prefer read-only Sanity checks. Any mutation, bulk patch,
delete, restore, or schema/data migration needs explicit scope, environment,
and rollback evidence before apply:

1. Confirm project and dataset from configuration or the client before the
   mutation. Production datasets require explicit user confirmation.
2. Run a dry-run or equivalent preview first when the API supports it, then
   compare the affected document count and sample IDs against the request.
3. Confirm backup/export or rollback steps before applying changes.
4. Apply only after explicit user approval of the dry-run scope.
5. Verify results with a read-only query and keep tokens, full document
   payloads, and PII out of logs, command arguments, PR comments, and docs.
6. For production datasets, require the dataset name to be explicitly confirmed
   after the dry-run scope is reviewed.

## Webhook flow

Read the webhook handler before changing a cached endpoint. Check that it:

1. Verifies the signature over the raw payload before acting on it
2. Flushes the CMS cache
3. Deletes the HTTP or ETag cache entries derived from CMS content
4. Reports a failure when either flush fails, because a partial flush leaves stale content

Do not add a CMS-cached endpoint whose cache key prefix falls outside the pattern the webhook invalidates.

## Adding a CMS-backed endpoint

1. Add the GROQ fragment where the existing backend queries live
2. Add orchestration in the controller and translate legacy IDs if needed
3. Register the route through the existing route registration
4. Add an endpoint test
5. Confirm webhook invalidation still covers the new cache key

## Anti-patterns

- Calling the Sanity HTTP API directly from a controller or handler
- Interpolating user input into a GROQ string
- Using `{...}` or unbounded list queries in production-facing GROQ
- Exposing drafts through public-facing queries
- Adding a cache key prefix that the webhook does not invalidate
- Fetching CMS content inside a DB transaction
- Using the CDN client immediately after a mutation or flush
- Running Sanity mutations without dataset confirmation, dry-run or preview,
  rollback evidence, and explicit approval

## References

The roles below show a common layout. Locate the matching files in the current
checkout before editing; do not reconstruct paths from memory.

- shared Sanity client, cache, and validator package
- content datasource, query definitions, and controller
- route registration and REST service
- frontend CMS requester, query fragments, and image URL builder
- webhook handler that flushes CMS and HTTP caches
