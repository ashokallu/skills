---
description: Frontend application conventions — source discovery, architecture, API clients, state, auth, i18n, configuration, instrumentation, testing, and delivery checks.
paths:
    - "**/*.tsx"
    - "**/*.jsx"
    - "**/app/**/*.ts"
    - "**/app/**/*.js"
    - "**/src/**/*.ts"
    - "**/src/**/*.js"
    - "**/pages/**/*.ts"
    - "**/pages/**/*.js"
    - "**/components/**/*.ts"
    - "**/components/**/*.js"
    - "**/next-i18next.config.*"
    - "**/instrumentation*.*"
---

<!-- markdownlint-disable MD013 MD060 -->

# Frontend application instructions

## Purpose and scope

Use this guide to place code, preserve application boundaries, and connect UI
work to data, auth, localization, observability, and tests. It applies to frontend
TypeScript; server and backend TypeScript can ignore the UI sections.

Related guides:

- [React](react.md): components, hooks, forms, and accessibility
- [Next.js](nextjs.md): routing, server rendering, and framework configuration
- [Styling](styling.md): tokens, CSS, responsive design, and theming

Examples use fictional modules. Match their intent to the project's real
equivalents instead of creating a parallel API client, context, or folder tree.

---

## 1. Discover before editing

```bash
git ls-files | grep -E '(^|/)(package\.json|tsconfig[^/]*\.json|next\.config\.|vite\.config\.|jest\.config\.|vitest\.config\.|eslint\.config\.)'
git grep -nE '"(dev|build|lint|type-?check|test|storybook)[^"]*":' -- '*package.json'
git grep -nE 'class .*(Client|Requester)|createApiClient|QueryClient|createContext' -- '*.ts' '*.tsx' | head -40
git grep -nE '"paths"|baseUrl|moduleNameMapper' -- '*tsconfig*.json' '*jest.config.*'
```

Build a short source map for the task:

| Concern | Find |
| --- | --- |
| Entry and routing | Route file, layout, server helper, middleware |
| Data | API client, response type, validation, cache |
| State | URL, server data, context, local state |
| Auth | Session reader, refresh owner, server authorization |
| UI | Component layer, design system, existing variants |
| Text | Locale files, fallback, extraction or parity tool |
| Configuration | Typed environment schema, templates, deployment source |
| Observability | Logger, error capture, analytics wrapper |
| Verification | Nearest tests, stories, package scripts, CI job |

Use the package manager named by the lockfile and manifest. When a dependency or
tool version differs by branch, read it from the active branch.

---

## 2. Task playbooks

### Add or change an API call

1. Find the backend route and its auth, error, pagination, and null contracts.
2. Extend the existing typed client method.
3. Keep headers, timeout, retries, and error normalization in the transport layer.
4. Validate data at the boundary if the project uses runtime schemas.
5. Update cache keys and invalidation.
6. Handle loading, empty, partial, unauthorized, and failure states in the UI.
7. Test request construction and the relevant error path.

### Add a component

1. Search the design system and sibling features for an existing component.
2. Choose the layer from ownership and dependencies, not visual size.
3. Define a small typed API and all meaningful states.
4. Co-locate tests, styles, and stories if neighboring components do.
5. Check keyboard use, accessible name, narrow layout, long text, and themes.

### Add a page

1. Confirm the active router and route owner.
2. Reuse the shared layout and request helper.
3. Validate parameters and define not-found, forbidden, and redirect behavior.
4. Add metadata, localization, analytics, and navigation only where required.
5. Test direct loading, client navigation, and refresh.

### Restart a containerized frontend

```bash
docker compose -f <compose-file> up -d --build --no-deps <frontend-service>
docker compose -f <compose-file> logs -f --tail=200 <frontend-service>
```

Restart only the affected service. Do not take down a shared stack.

---

## 3. Architecture and placement

A common layout is:

```text
src/
├── api/            # Typed clients and transport
├── app/ or pages/  # Route entrypoints
├── components/     # Shared UI and design system
├── features/       # Feature-owned UI, hooks, and data mapping
├── hooks/          # Genuinely shared hooks
├── server/         # Server-only code
├── config/         # Validated environment access
├── types/          # Shared domain types
└── test/           # Test utilities and setup
```

| New code | Place it |
| --- | --- |
| Used by one feature | In that feature |
| Used by several features with one meaning | In the shared layer |
| Uses a secret or private service | In a server-only module |
| Framework entrypoint | In the configured route tree |
| Generated type | At its generator output; change the source instead |

- Keep dependencies directional. Shared components do not import features.
- If atomic layers are present, atoms do not import molecules or organisms.
- Avoid circular barrel exports. Use direct imports if a barrel pulls server-only
  or heavy code into a client bundle.
- Do not place a module in a global `utils` folder only because ownership is
  unclear.

### Naming and exports

Match the closest maintained siblings. Common conventions are `PascalCase.tsx`
for components, `useThing.ts` for hooks, `camelCase.ts` for utilities, and
`Thing.spec.tsx` or `Thing.test.tsx` for tests. Named exports improve
discoverability; framework files may require default exports.

### Imports

Use configured aliases across directories and relative paths within one feature.
When adding an alias, update TypeScript, the bundler, tests, linting, and Storybook
where applicable. Let the formatter control order.

---

## 4. Data access

### Typed client

```ts
export type ApiResult<T> =
    | { ok: true; data: T; status: number }
    | { ok: false; error: ApiError; status?: number };

export class CatalogClient {
    constructor(private readonly request: RequestFunction) {}

    getItem(id: string, signal?: AbortSignal): Promise<ApiResult<CatalogItem>> {
        return this.request<CatalogItem>({
            method: "GET",
            path: `/v1/items/${encodeURIComponent(id)}`,
            signal,
        });
    }
}
```

```ts
const result = await client.getItem(itemId, signal);
if (!result.ok) {
    return renderApiError(result.error);
}
return renderItem(result.data);
```

- Follow the existing client contract, whether it throws or returns a result. Do
  not mix both for one operation.
- Check the error branch before reading data. A type assertion does not validate
  an unexpected response.
- Encode path and query values.
- Set timeouts and support cancellation for superseded searches or navigation.
- Retry only idempotent or explicitly deduplicated operations, with bounded
  backoff.
- Never retry a validation, authorization, or not-found response blindly.
- Keep internal service URLs and credentials on the server.

### Cache and conditional requests

- Trace the cache owner before adding another layer.
- Include every response-changing input in the key: user, tenant, locale, preview
  state, filters, and pagination as applicable.
- An ETag cache used in a server process can be shared by users. Never key a
  personalized response by URL alone.
- Define invalidation for each mutation and roll back optimistic state on failure.
- Bound in-memory caches by entry count or size.

### Server or client fetch

Fetch initial route data through the framework's server path when it helps with
first render, privacy, or metadata. Use the project's client data library for
interactive refresh, mutation, polling, or infinite loading. Avoid fetching the
same data twice during hydration.

---

## 5. State

| State | Preferred owner |
| --- | --- |
| Remote data | Server-rendered data or query cache |
| Filters, sorting, and pages worth sharing | URL |
| Form input | Form library or local component |
| Dialog, hover, or temporary selection | Local component |
| Shared feature workflow | Feature context or store |
| Locale and public session summary | Request-seeded application context |

- Keep request-seeded context small and read-only.
- Do not put tokens, raw sessions, or private fields in browser context.
- Put feature providers near the feature, not in the application root by default.
- Avoid copying server data into several mutable stores.
- Give each optimistic update a clear pending, success, and rollback path.

---

## 6. Authentication and authorization

- Keep token refresh in one owner. Parallel refreshes can invalidate rotating
  refresh tokens.
- Use secure, HTTP-only cookies where the architecture supports them. Do not move
  a token to local storage to simplify client code.
- Use server cookie APIs on the server and browser libraries only in the browser.
- Treat the UI as guidance. The backend must authorize the action and resource.
- Preserve the intended destination through login, but accept only safe redirect
  targets.
- Clear user-specific caches and context on sign-out or account change.
- Test anonymous, expired, wrong-role, wrong-resource, and authorized users.

Cookies are scoped by host and path, not port. Local services on one hostname can
therefore share them. Check `Secure`, `SameSite`, domain, and expiration before
assuming the login handler is wrong.

---

## 7. Internationalization

- Put user-visible text in the existing translation system.
- Add keys for every supported locale or follow the documented translation
  handoff. Do not present an English placeholder as a completed translation.
- Preserve interpolation names, plurals, and markup across locales.
- Run the project's parity check when available.
- Avoid concatenated sentences and text embedded in images.
- Use locale-aware date, number, and list formatting.
- Test long strings and right-to-left layout where supported.

---

## 8. Environment configuration

| Category | Rule |
| --- | --- |
| Browser-visible | Public, non-secret, and inlined or delivered deliberately |
| Server runtime | Validated at startup or first controlled use |
| Secret | Read from the approved secret source; never serialized |
| Feature flag | Safe default, owner, and removal condition |

When adding a variable:

1. Define its type, environment, owner, and missing-value behavior.
2. Add the name to the schema and checked-in template.
3. Update local, test, build, and deployed configuration.
4. Use a clearly fictional example value.
5. Verify both the intended value and a missing value.

Avoid hard-coded production fallbacks. They can send local or staging traffic to
production when configuration is missing.

---

## 9. Errors and observability

```ts
try {
    await saveDraft(input);
} catch (error) {
    captureError(error, {
        operation: "draft.save",
        draftId: input.id,
    });
    setFormError("We couldn't save your draft. Try again.");
}
```

- Give the user a useful recovery action and keep raw error detail in telemetry.
- Use a stable operation name and low-cardinality metric labels.
- Do not log tokens, cookies, request bodies, email addresses, or free text.
- Capture an error once at the layer with enough context.
- Preserve server, edge, and browser instrumentation when changing startup code.
- Do not turn required-data failures into empty success states.
- Track analytics through the existing typed wrapper, after consent if required,
  and avoid duplicate events from rerenders or retries.

---

## 10. Performance

- Measure before optimizing. Useful evidence includes Core Web Vitals, request
  timing, React profiles, and bundle analysis.
- Avoid sequential requests that do not depend on each other.
- Keep server-only code and large libraries out of the client bundle.
- Load heavy editors, charts, players, and syntax highlighters when needed.
- Reserve space for images, embeds, and asynchronous content.
- Virtualize genuinely large lists while preserving keyboard and screen-reader
  behavior.
- Check the effect of third-party scripts on consent, main-thread time, and error
  isolation.

---

## 11. Testing

Test behavior at the narrowest useful level:

| Target | Focus |
| --- | --- |
| Component | Visible states, accessible roles, and interaction |
| Hook | State transitions, cleanup, and changed inputs |
| API client | Request, auth, timeout, error mapping, and cache |
| Server route or page | Validation, status, redirect, and serialized data |
| Workflow | Cross-component behavior and recovery |
| Browser E2E | Critical integration and real navigation |

```tsx
it("submits the selected topic", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();

    render(<TopicForm topics={[{ id: "a", name: "Art" }]} onSubmit={onSubmit} />);

    await user.click(screen.getByRole("radio", { name: "Art" }));
    await user.click(screen.getByRole("button", { name: "Continue" }));

    expect(onSubmit).toHaveBeenCalledWith({ topicId: "a" });
});
```

Use `jest.fn()` in a Jest project. Match the installed test runner.

- Query by role, label, or visible text before test IDs.
- Mock the network boundary rather than internal component functions.
- Reuse shared render helpers for required providers.
- Assert errors and focus behavior, not only the successful render.
- Keep mocks reset and time controlled.
- Do not assert utility class strings unless the class itself is the contract.

---

## 12. Verification

Discover the exact scripts, then choose relevant checks:

```bash
<package-manager> run lint
<package-manager> run type-check
<package-manager> run test -- <target>
<package-manager> run build
```

Run the focused test while iterating. Add a full build when changing routing,
configuration, imports across server and client boundaries, or dependencies. Use
the browser for visual and interactive claims; type checking does not prove that
a page works.

## Common pitfalls

| Pitfall | Better approach |
| --- | --- |
| Raw requests in components | Extend the typed client |
| Trusting a response assertion | Validate the boundary or handle drift |
| Global state for local interaction | Keep state with its owner |
| Public variable containing a secret | Read it through server-only code |
| One locale updated | Update all locales or record the handoff |
| Type suppression across a file | Fix or isolate the incompatible boundary |
| New folder, alias, or library for one use | Follow the existing structure |
| Copying a pattern because it is common | Confirm it is current and maintained |

## Completion checklist

- [ ] The change uses the existing route, client, component, and state owners.
- [ ] Data, auth, locale, cache, and environment boundaries are preserved.
- [ ] Loading, empty, error, partial, and permission states are intentional.
- [ ] No secret or personal data reaches client state, logs, or analytics.
- [ ] Accessibility and responsive behavior were checked for UI changes.
- [ ] Focused tests, lint, types, and relevant build checks ran.
- [ ] Any skipped check or unresolved dependency is reported.
