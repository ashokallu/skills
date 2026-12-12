# Worked pass: repair one lesson excerpt

This example shows the diagnosis and repair stages of `SKILL.md`.
The exchanges and retry policy are synthetic. RFC 9110 (*HTTP Semantics*,
June 2022), §§9.2.2, 10.2.3 and 15.6.4 supplies the method semantics,
header grammar and status code. RFC 6585 (April 2012), §4 covers `429`.

## Fix the job

- **Outcome.** Compute the wait duration from either `Retry-After` format
  on a `503` response and decide whether the client may replay the request
  automatically after waiting.
- **Prerequisites and scope boundary.** The reader can read an HTTP/1.1
  request and response (method, path, status code, headers) and subtract
  UTC timestamps. Redirects (`3xx`), rate-limit policies (`429`), proxy
  header rewriting, and client-side exponential backoff belong to sibling
  lessons. Allow an estimated four minutes including the exercise.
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
| "`Retry-After` tells the client when to retry." | Knows HTTP response basics; no header syntax or response shown. | Prose-only claim without the primary artifact or value formats. | 3 | Observed fact | A synthetic `503` response with `Retry-After` and the RFC 9110 §10.2.3 grammar appear on the page. |
| "Clients must not retry non-idempotent requests, and must handle 429, 503, and 301 responses." | No normal case seen yet; `non-idempotent` is undefined; `429` and `301` never reappear. | Undefined term, caveats before canonical trace, orphaned `429`/`301` setups, and RFC overclaim (RFC 9110 §9.2.2 says `SHOULD NOT` with stated exceptions, not `must not`). | 1, 2, 3, 4 | Observed fact | `idempotent` first appears in its defining sentence; a clean trace completes before variants/caveats; `429` and `301` resolve or move to a boundary note; prose preserves `SHOULD NOT`. |
| "For example, a client that receives `Retry-After: 120` should wait." | A fragment arrives after the prohibitions, with no request or end-to-end retry loop. | Incomplete canonical case, no organizing model, and no near-miss contrast. | 2, 5, 8 | Observed fact | One request/response example runs through every step of the policy before secondary formats or contrasts, followed by a look-alike with a named flipping variable. |
| "What happens if the server sends a date instead of seconds? The client parses the date." | Knows a date format exists, not how a timestamp becomes a wait duration. | Question answered by a mechanism-free assertion (`parses the date`) with no `input -> rule -> wait seconds` derivation. | 4, 6 | Observed fact | An explicit `wait = ...` subtraction rule is taught in the body and exercised in a prediction-first check. |
| "Note that some proxies strip the header." | Main retry mechanism just ended; proxies add a new system boundary. | Off-scope detour introduced without a boundary note (under the four-minute scope). | 7 | Teaching judgment | Proxies appear only inside a brief scope-boundary note naming the owning lesson, and prose stays within the estimated four-minute budget. |
<!-- markdownlint-enable MD013 -->

Rows 1–4 are observed facts verifiable directly against `Before` line
order and RFC 9110 §§9.2.2, 10.2.3; routing proxy behavior to a sibling
lesson under a four-minute budget (Row 5) is a teaching judgment.

## After

When an origin server is temporarily overloaded, it can return `503
Service Unavailable` with a `Retry-After` header stating how long the
client ought to wait before following up (RFC 9110 §§15.6.4, 10.2.3).
Our example client considers one automatic retry of the original request.

1. **Derive the wait** from the header.
2. **Check repeat-safety.** Could another attempt duplicate the requested
   effect?
3. **Act.** If safe, wait and retry once. Otherwise report the failure.

Trace this synthetic exchange (relevant lines only).

```http
GET /orders/42 HTTP/1.1
Host: api.example.test

HTTP/1.1 503 Service Unavailable
Date: Fri, 31 Dec 1999 23:58:00 GMT
Retry-After: 120
```

In step 1, `120` means wait 120 seconds after the response arrives. In
step 2, a method is **idempotent** if repeating an identical request
has the same intended effect on the server as making it once (RFC 9110
§9.2.2). `GET` is idempotent. Reading the order twice still just asks
to read it, even if the server logs each attempt. In step 3, the client
waits 120 seconds and replays `GET /orders/42` once.

**Second header format (`HTTP-date`).** RFC 9110 §10.2.3 allows two value
forms in `Retry-After`:

```abnf
Retry-After   = HTTP-date / delay-seconds
delay-seconds = 1*DIGIT
```

`delay-seconds` is a non-negative integer counting seconds after reception
(`120` above). In this grammar `/` separates alternatives and `1*DIGIT`
means one or more decimal digits. For an `HTTP-date` timestamp, our
client uses whole-second UTC times and treats a past date as zero wait.
Its rule is `wait = max(0, target_date - current_utc_time)` in seconds.

**Same wait, different decision.** Suppose `POST /payments` names an
order but charges the card on every application. The same `503` and
`Retry-After: 120` leave the first charge uncertain. Waiting cannot
prevent a second charge.

For a non-idempotent method, RFC 9110 §9.2.2 says a client `SHOULD NOT`
retry automatically unless it knows the request semantics are idempotent
or can establish that the first request was never applied. Here neither
condition holds. The client reports uncertainty.

Change just the service contract. Suppose the service guarantees one
charge at most for that same order across both attempts. With that
guarantee in force from the first attempt, repeating the payment has the
same intended effect. Our client can wait 120 seconds and retry.

*Scope boundary.* Redirects such as `301` and rate limits (`429`) belong
in separate lessons. See RFC 9110 §10.2.3 for redirect timing and RFC
6585 §4 for optional retry advice on `429`. Missing-header backoff and
proxy behavior belong in the resilience and caching lessons.

**Check.** Each application of `POST /refunds` issues another refund.
The client cannot tell whether the first attempt took effect. It receives
these lines at `Fri, 31 Dec 1999 23:59:00 GMT`.

```http
HTTP/1.1 503 Service Unavailable
Retry-After: Fri, 31 Dec 1999 23:59:59 GMT
```

Predict the wait and replay decision. Then change one fact. A reliable
record proves the first request was never applied. Predict both results
again and name the deciding condition before expanding.

<!-- markdownlint-disable MD033 -->
<details>
<summary>Answer</summary>

1. **59 seconds.** `Retry-After` carries an `HTTP-date`, so step 1
   computes `23:59:59 GMT - 23:59:00 GMT = 59` seconds.
2. **Unknown outcome.** Another refund is possible. Neither exception
   applies, so the client declines automatic replay (§9.2.2).
3. **Proven non-application.** The header still gives 59 seconds. The
   second exception applies, so our client waits and retries once.

</details>
<!-- markdownlint-enable MD033 -->

## What the pass changed

<!-- markdownlint-disable MD013 -->
| Repair | Rule |
| --- | --- |
| State a three-step policy and run a complete `GET /orders/42` -> `503 + Retry-After: 120` canonical trace to replay *before* introducing the second value form (`HTTP-date`) or write caveats. | 2, 3, 7, 8 |
| Define *idempotent* inline at step 2 of the canonical trace where repeat-safety first does work. | 1 |
| Introduce the RFC 9110 §10.2.3 grammar and `wait = max(0, target_date - current_utc_time)` in the body before testing date subtraction in the check. | 1, 3, 4, 6 |
| Contrast look-alike `503 + Retry-After: 120` responses on `GET /orders/42` vs `POST /payments`. Show how an enforceable one-charge guarantee changes the decision under §9.2.2. | 3, 5 |
| Compress `301`, `429`, missing-header backoff, and proxy detours into one scope-boundary note. | 4, 7 |
| Test both `HTTP-date` subtraction and the §9.2.2 repeat-safety rule in a prediction-first `<details>` check that varies proof of application while holding the wait fixed. | 6 |
<!-- markdownlint-enable MD013 -->
