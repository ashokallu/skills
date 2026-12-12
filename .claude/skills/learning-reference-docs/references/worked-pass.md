# Worked pass: repair one lesson excerpt

This file runs the method in `SKILL.md` end to end on one short lesson
excerpt. The before and after excerpts are **Illustrative / synthetic**;
the protocol grammar and semantics are **Documented source** (RFC 9110,
*HTTP Semantics*, June 2022, §9.2.2 and §10.2.3; RFC 6585, April 2012,
§4).

## Fix the job

- **Outcome.** Compute the wait duration from either `Retry-After` format
  on a `503` response and decide whether the client may replay the request
  automatically after waiting.
- **Prerequisites and scope boundary.** The reader can read an HTTP/1.1
  request and response (method, path, status code, headers) and subtract
  UTC timestamps. Redirects (`3xx`), rate-limit policies (`429`), proxy
  header rewriting, and client-side exponential backoff belong to sibling
  lessons; target study time is ~3 minutes.
- **Page shape.** Lesson / primer.
- **Source mode.** Public source — RFC 9110 (June 2022), §10.2.3
  (`Retry-After`) and §9.2.2 (Idempotent Methods).
- **Page action.** Revise in place.

## Before

> `Retry-After` tells the client when to retry. Clients must not retry
> non-idempotent requests, and must handle 429, 503, and 301 responses.
> For example, a client that receives `Retry-After: 120` should wait.
> What happens if the server sends a date instead of seconds? The client
> parses the date. Note that some proxies strip the header.

## Line-by-line read

<!-- markdownlint-disable MD013 -->
| Line in `Before` | Reader state | Violation | Rule | Kind | Closes when |
| --- | --- | --- | --- | --- | --- |
| "`Retry-After` tells the client when to retry." | Knows HTTP response basics; no header syntax or response shown. | Prose-only claim without the primary artifact or value formats. | 3 | Observed fact | A real `503` response with `Retry-After` and the RFC 9110 §10.2.3 ABNF grammar appear on the page. |
| "Clients must not retry non-idempotent requests, and must handle 429, 503, and 301 responses." | No normal case seen yet; `non-idempotent` is undefined; `429` and `301` never reappear. | Undefined term, caveats before canonical trace, orphaned `429`/`301` setups, and RFC overclaim (RFC 9110 §9.2.2 says `SHOULD NOT` with stated exceptions, not `must not`). | 1, 2, 3, 4 | Observed fact | `idempotent` first appears in its defining sentence; a clean trace completes before variants/caveats; `429` and `301` resolve or move to a boundary note; prose preserves `SHOULD NOT`. |
| "For example, a client that receives `Retry-After: 120` should wait." | A fragment arrives after the prohibitions, with no request or end-to-end retry loop. | Incomplete canonical case, no organizing model, and no near-miss contrast. | 2, 5, 8 | Observed fact | One full request/response exchange runs through every step of a stated loop before secondary formats or contrasts, followed by a look-alike with a named flipping variable. |
| "What happens if the server sends a date instead of seconds? The client parses the date." | Knows a date format exists, not how a timestamp becomes a wait duration. | Question answered by a mechanism-free assertion (`parses the date`) with no `input -> rule -> wait seconds` derivation. | 4, 6 | Observed fact | An explicit `wait = ...` subtraction rule is taught in the body and exercised in a prediction-first check. |
| "Note that some proxies strip the header." | Main retry mechanism just ended; proxies add a new system boundary. | Off-scope detour introduced without a boundary note (under the ~3-minute single-mechanism scope). | 7 | Teaching judgment | Proxies appear only inside a brief scope-boundary note naming the owning lesson, and prose stays within the ~3-minute load. |
<!-- markdownlint-enable MD013 -->

Rows 1–4 are observed facts verifiable directly against `Before` line
order and RFC 9110 §§9.2.2, 10.2.3; routing proxy behavior to a sibling
lesson under a ~3-minute envelope (Row 5) is a teaching judgment.

## After

When an origin server is temporarily overloaded, it can return `503
Service Unavailable` with a `Retry-After` header stating how long the
client ought to wait before following up (RFC 9110, §10.2.3). Every
automatic retry decision runs one three-step loop:

1. **Derive the wait** in seconds from `Retry-After`.
2. **Check repeat-safety** so replaying cannot duplicate a side effect.
3. **Wait, then replay** (if safe) or surface the failure to the caller.

Trace one normal read request (`GET /orders/42`, synthetic) end to end:

```http
GET /orders/42 HTTP/1.1
Host: api.example.test

HTTP/1.1 503 Service Unavailable
Date: Fri, 31 Dec 1999 23:58:00 GMT
Retry-After: 120
```

In step 1, `120` means wait 120 seconds after the response arrives. In
step 2, a request is **idempotent** when repeating it leaves server state
identical to applying it once (RFC 9110, §9.2.2); `GET /orders/42` only
reads order state, so it is idempotent. In step 3, the client waits 120
seconds — giving the overloaded server the pause it asked for — and
replays `GET /orders/42`.

**Second header format (`HTTP-date`).** RFC 9110 §10.2.3 allows two value
forms in `Retry-After`:

```abnf
Retry-After   = HTTP-date / delay-seconds
delay-seconds = 1*DIGIT
```

`delay-seconds` is a non-negative integer counting seconds after reception
(`120` above). `HTTP-date` is a UTC timestamp naming when to resume; in
step 1, the client derives the wait by subtracting the current UTC time:
`wait = max(0, target_date - current_utc_time)`.

**Near-miss boundary (`GET` read vs unkeyed `POST` write).** Suppose
`POST /payments` (charging a card with no deduplication token) receives
the exact same `503` and `Retry-After: 120`. Waiting 120 seconds obeys
server pacing, yet `Retry-After` says nothing about whether the server
charged the card before failing. The deciding variable is **repeat-safety
of the state change**: `GET /orders/42` replays automatically after 120
seconds, whereas for an unkeyed `POST /payments` the client `SHOULD NOT`
retry automatically (RFC 9110, §9.2.2) and instead surfaces the uncertain
outcome. What flips the decision is that clause's own exception — "some
means to know that the request semantics are actually idempotent": a
client-generated idempotency key that the server deduplicates before
charging makes replaying `POST /payments` after the 120-second wait safe.

*Scope boundary:* `Retry-After` also sets the minimum wait before
following a `3xx` redirect (RFC 9110, §10.2.3) and paces `429 Too Many
Requests` rate limits (RFC 6585, §4); fallback backoff when the header is
absent and intermediary proxy behavior belong in the client-resilience and
HTTP-caching lessons.

**Check.** A client sends an unkeyed `POST /refunds` and receives this
response at `Fri, 31 Dec 1999 23:59:00 GMT`:

```http
HTTP/1.1 503 Service Unavailable
Retry-After: Fri, 31 Dec 1999 23:59:59 GMT
```

Predict (1) the derived wait in seconds and (2) whether the client should
automatically replay `POST /refunds` once that time elapses (naming the
rule that decides), plus what single API addition would flip (2). Commit
to both answers before expanding.

<!-- markdownlint-disable MD033 -->
<details>
<summary>Answer</summary>

1. **59 seconds.** `Retry-After` carries an `HTTP-date`, so step 1
   computes `23:59:59 GMT - 23:59:00 GMT = 59` seconds.
2. **Do not replay automatically (repeat-safety rule, RFC 9110 §9.2.2).**
   Without deduplication, `POST /refunds` is not idempotent: the server
   may have already executed the refund before returning `503`, so
   §9.2.2's `SHOULD NOT` applies even after waiting 59 seconds. Adding a
   server-enforced idempotency key on the refund request flips step 2 so
   the client can wait 59 seconds and replay safely.

</details>
<!-- markdownlint-enable MD033 -->

## What the pass changed

<!-- markdownlint-disable MD013 -->
| Repair | Rule |
| --- | --- |
| State one 3-step loop and run a complete `GET /orders/42` -> `503 + Retry-After: 120` canonical trace to replay *before* introducing the second ABNF value form (`HTTP-date`) or write caveats. | 2, 3, 7, 8 |
| Define *idempotent* inline at step 2 of the canonical trace where repeat-safety first does work. | 1 |
| Introduce the RFC 9110 §10.2.3 ABNF grammar and `wait = max(0, target_date - current_utc_time)` in the body before testing date subtraction in the check. | 1, 3, 4, 6 |
| Contrast look-alike `503 + Retry-After: 120` responses on `GET /orders/42` vs unkeyed `POST /payments` at RFC 9110 §9.2.2's exact `SHOULD NOT` strength, naming repeat-safety as the structural variable and an idempotency key as the flip. | 3, 5 |
| Compress `3xx`, `429`, missing-header backoff, and proxy detours into one scope-boundary note. | 4, 7 |
| Test both `HTTP-date` subtraction and the §9.2.2 repeat-safety rule in a prediction-first `<details>` check that names which rule blocked replay. | 6 |
<!-- markdownlint-enable MD013 -->
