---
description: Next.js conventions — router discovery, server rendering, data fetching, middleware or proxy, caching, i18n, metadata, configuration, and error handling.
paths:
  - "**/next.config.*"
  - "**/pages/**/*.ts"
  - "**/pages/**/*.tsx"
  - "**/app/**/*.ts"
  - "**/app/**/*.tsx"
  - "**/middleware.ts"
  - "**/proxy.ts"
---

<!-- markdownlint-disable MD013 MD060 -->

# Next.js instructions

## Purpose and scope

Use this guide for routes, server rendering, request handling, and framework
configuration. Next.js behavior varies by version and router, so discover both
before applying a pattern. Follow the repository's shared page helpers and
layouts when they exist.

See [react.md](react.md) for component behavior, [styling.md](styling.md) for
styles, and [app.md](app.md) for application architecture.

---

## 1. Discover the router and version

```bash
git grep -nE '"(next|react|react-dom|next-i18next|next-intl)"' -- '*package.json'
git ls-files | grep -E '(^|/)(next\.config\.|middleware\.|proxy\.|_app\.|_document\.|layout\.|page\.|route\.)'
git grep -nE 'getServerSideProps|getStaticProps|generateMetadata|"use client"|"use server"' -- '*.ts' '*.tsx' | head -60
```

| Evidence | Meaning |
| --- | --- |
| `pages/**`, `_app.*`, `getServerSideProps` | Pages Router |
| `app/**/page.*`, `layout.*` | App Router |
| Only `app/**/route.*` or metadata files | App Router may support a Pages Router application |
| Both contain pages | Mixed migration; follow the owning route tree |

An application directory may itself be named `app/`. Confirm whether `app/app/`
or `app/pages/` is the route root. Do not infer a migration from framework
defaults, and do not move a route between routers as part of unrelated work.

---

## 2. Pages Router

### Page shape

```tsx
import type { GetServerSideProps, NextPage } from "next";

interface CatalogPageProps {
    items: CatalogItem[];
}

export const getServerSideProps: GetServerSideProps<CatalogPageProps> = async ({
    req,
}) => {
    const items = await createApiClient({ req }).listCatalog();
    return { props: { items } };
};

const CatalogPage: NextPage<CatalogPageProps> = ({ items }) => (
    <Catalog items={items} />
);

export default CatalogPage;
```

- If pages use a shared server helper for locale, session, or layout data, call it
  consistently and merge its full return value.
- Props must be serializable. Return `null` rather than `undefined`.
- Validate `params` and `query`; a value can be a string, array, or missing.
- Return `{ notFound: true }` for missing content and `{ redirect: ... }` for a
  deliberate redirect. Throw only for unexpected failures.
- Select static generation, revalidation, or server rendering from freshness,
  personalization, and the existing route contract.

### Special files

| File | Use for | Avoid |
| --- | --- | --- |
| `_app.*` | Providers, global styles, application shell | Page-specific work |
| `_document.*` | Static document markup | React providers, event handlers, data fetching |
| `_error.*`, `404.*`, `500.*` | Error rendering | Exposing internal errors |

Provider order is behavior. Trace dependencies between providers before moving
one.

### Navigation

Use `next/router` with Pages Router code. Check `router.isReady` before reading
dynamic query values on the client. `next/navigation` is the App Router API;
some hooks work in shared components but can return different values.

---

## 3. App Router

```tsx
import { notFound } from "next/navigation";

interface PageProps {
    params: Promise<{ slug: string }>;
}

export default async function ItemPage({ params }: PageProps) {
    const { slug } = await params;
    const item = await getItem(slug);
    if (!item) {
        notFound();
    }
    return <ItemDetail item={item} />;
}
```

This asynchronous `params` contract applies to current major versions. Match the
installed version's generated types.

- Components are server components by default. Add `"use client"` at the
  smallest boundary that needs state, effects, or browser APIs.
- Pass serializable data across the server-to-client boundary and omit fields the
  browser does not need.
- Add `server-only` to sensitive modules when the project supports it.
- Treat server actions as public HTTP entrypoints. Authenticate, authorize, and
  validate every call inside the action.
- Use `loading.*`, `error.*`, and `not-found.*` at useful recovery boundaries.

---

## 4. Request data and authentication

Keep locale, timezone, host, and session resolution in one request-scoped helper.
Return a small typed object:

```ts
interface RequestContext {
    locale: string;
    timeZone: string;
    user: PublicUser | null;
}
```

- Keep tokens and internal user fields out of serialized props.
- Distinguish an anonymous user from an auth-service failure.
- Treat `Host` and forwarded headers as untrusted unless the proxy normalizes
  them.
- Validate redirect destinations against an allowed relative path or origin.
- Authorize at the data or API boundary. A middleware redirect or hidden link is
  not sufficient.

---

## 5. Middleware and proxy

Read the installed version's documentation. Recent versions use the `proxy`
file convention, while earlier versions use `middleware`.

Good uses are lightweight redirects, rewrites, locale selection, and request
headers. Keep database work and broad authorization elsewhere.

```ts
export const config = {
    matcher: ["/((?!api|_next/static|_next/image|favicon.ico).*)"],
};
```

- Test the matcher against pages, assets, API routes, and prefetch requests.
- Decoding a JWT does not verify it. Verify signatures before trusting claims.
- For token refresh, define behavior for concurrent requests and failure. Set the
  correct cookie attributes and preserve every `Set-Cookie` value.
- If refreshed cookies must reach the current render, forward them on the request
  as well as setting them on the response.
- Avoid redirect loops, including for login and logout routes.

---

## 6. Data fetching and caching

- Use the project's API client instead of adding raw `fetch()` calls to pages.
- Fetch independent data in parallel. Preserve order only for real dependencies.
- Set timeouts and distinguish required from optional data.
- Never place personalized data in a shared cache. Include locale, tenant, and
  preview state in a cache key when they affect the response.
- State freshness explicitly. Defaults differ between routers and versions.
- Test invalidation after a mutation, including other locales and list pages.

```tsx
const [content, summary] = await Promise.all([
    getRequiredContent(locale),
    getOptionalSummary(userId).catch((error) => {
        captureError(error, { operation: "getOptionalSummary" });
        return null;
    }),
]);
```

---

## 7. Route handlers and proxies

```tsx
export default function handler(_req: NextApiRequest, res: NextApiResponse) {
    res.status(200).json({ status: "ok" });
}
```

- Check the method and return `405` with an `Allow` header when unsupported.
- Validate input and authorize on the server.
- Verify webhook signatures against the raw body. In Pages Router API routes,
  this commonly requires `bodyParser: false`.
- For a catch-all proxy, use a fixed upstream, normalize the path, limit methods
  and body size, strip hop-by-hop headers, and forward only required credentials.
  Never let a request choose the upstream host.
- Keep a liveness endpoint independent of optional services. Use readiness to
  report required dependencies.

---

## 8. Internationalization

Trace the complete flow before changing it:

```text
URL, cookie, or Accept-Language -> locale -> server translations -> provider -> component
```

- Use one documented source of precedence for locale.
- Load only the namespaces a page needs through the existing helper.
- Add a key to every required locale or rely on a documented fallback.
- Format dates, numbers, and plurals with locale-aware APIs. Do not concatenate
  translated fragments.
- Set the document `lang`, and `dir` when supported.
- Give server and client the same locale and time zone to prevent hydration
  mismatches.

---

## 9. Framework components

### Images

```tsx
<Image alt="Course instructor" height={300} src={imageUrl} width={400} />
```

- Supply dimensions or a constrained `fill` container with accurate `sizes`.
- Use `alt=""` for decorative images.
- Allow remote hosts through narrow `images.remotePatterns`.
- If `unoptimized` is enabled, source images must already be suitably sized and
  compressed.

### Links, scripts, and dynamic imports

- Use `next/link` for internal navigation and an anchor for external navigation.
- Choose a script loading strategy deliberately and respect consent requirements.
- Use a dynamic import for a genuinely heavy or browser-only dependency:

  ```tsx
  const RichEditor = dynamic(() => import("./RichEditor"), {
      loading: () => <EditorSkeleton />,
      ssr: false,
  });
  ```

  In App Router code, `ssr: false` must be used from a client component. Do not use
  it to conceal a hydration defect.

### Metadata

- Pages Router projects often centralize `next/head` in a layout component; pass
  metadata through it.
- App Router uses `metadata` or `generateMetadata`.
- Build canonical URLs from the page path, not just the site root.
- Escape `<` as `\u003c` in JSON-LD when serializing data that can contain
  untrusted text.
- Mark private, error, and preview pages `noindex`.

---

## 10. Environment variables and configuration

- `NEXT_PUBLIC_*` values are inlined into browser code at build time. They are not
  secret and changing them needs a rebuild.
- Server-only values must not appear in client imports or serialized props.
- Declare and validate new values in the repository's schema, then update its
  template, CI, build, and deployment configuration.

Before changing `next.config.*`, find the reason for the current setting:

| Setting | Check |
| --- | --- |
| `output` | Container and hosting model |
| `rewrites`, `redirects` | Order, base path, query preservation, and loops |
| `images` | Host restrictions and optimizer support |
| `webpack`, `turbopack` | Whether development and production need equivalent rules |
| `headers` | CSP, framing, transport security, and API effects |
| `reactStrictMode` | Keep it enabled; fix the issue it reveals |

Do not work around a bundler type error by disabling checking for a whole file.

---

## 11. Errors

| Condition | Response |
| --- | --- |
| Missing resource | Framework not-found response |
| Anonymous user | Login redirect or public view, according to the route |
| Forbidden user | Established forbidden response without leaking the resource |
| Optional data failed | Render a visible partial state and capture the error |
| Required data failed | Error page with the correct status and monitoring |

Do not turn every failure into an empty page with status 200. Capture an
unexpected error once and exclude credentials and request bodies.

## Anti-patterns

- Mixing App Router conventions into a Pages Router route.
- Serializing a full user or API response into page props.
- Relying only on middleware for authorization.
- Reading locale or session differently on every page.
- Adding `"use client"` to a layout for one interactive child.
- Disabling server rendering to hide a mismatch.
- Allowing every remote image host.

## Verification checklist

- [ ] The installed version and active router were confirmed.
- [ ] Params, query values, and redirect targets are validated.
- [ ] Auth is enforced at the server or API boundary.
- [ ] No secret or unnecessary personal data reaches the client.
- [ ] Cache behavior is safe for user, locale, and preview state.
- [ ] Missing, forbidden, partial, and failed responses have correct statuses.
- [ ] Metadata, locale, images, and accessibility were checked.
- [ ] Type checking, lint, tests, and a production build pass as appropriate.
