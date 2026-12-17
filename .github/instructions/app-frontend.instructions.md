---
description: Frontend rules for a Next.js codebase in app/, including architecture, routing, components, state management, data fetching, styling, authentication, testing, and instrumentation.
applyTo: "app/**/*.ts, app/**/*.tsx, app/**/*.js, app/**/*.jsx, app/**/*.scss, app/**/*.css, app/env/**, app/middleware.ts, app/next-i18next.config.js"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# App frontend instructions

## Purpose

Frontend engineering guidance for a Next.js codebase.
Covers architecture, routing, component organization, state management, data fetching, styling, authentication, testing, and instrumentation.
Complements (does not repeat) the high-level overview in `repo.md`.

Paths, symbols, scripts, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide.

## Scope

- All frontend source code under `app/`.
- Applies to Next.js pages (Pages Router at `app/pages/` and App Router at `app/app/`), React components, middleware, context, API requesters, styling, tests, and local dev workflows.
- Example tech stack: Next.js, React, Tailwind CSS, TypeScript, next-i18next, Jest, Storybook, React Hook Form, Zod, Sentry, Framer Motion, and pino. Read `app/package.json` on the active branch for the actual packages and versions.
- Out of scope: backend Go implementation (`backend/`), infrastructure/Terraform, E2E testing frameworks (`e2e/`).

---

## Quick Start (Get Up to Speed Fast)

When dropped into a frontend task, do this first:

1. **Identify the domain** — is this SSR/pages, routing/middleware, API/requesters, components/styling, or instrumentation/logging?
2. **Check `app/utils/pages/getAppPageProps.ts :: getAppPageProps`** — server-side context + translation seeding for every SSR page.
3. **Check `app/middleware.ts :: middleware`** — global auth (JWT refresh), cookie, and locale handling; runs on every non-excluded request.
4. **Check `app/utils/appContext/AppContext.ts :: AppContextValues`** and **`app/utils/context/progress/ProgressContextProvider.tsx`** — request-seeded immutable global state + client-side progress state.
5. **Check `app/api/apiRequester.ts :: ApiRequester`** — primary typed API request abstraction; all backend calls route through here.
6. **Check `app/components/`** — components live in `atoms/`, `molecules/`, `organisms/`, `templates/`, `pages/`, and `design-system/`; understand the layering before adding or editing.
7. **Check `app/tailwind.config.js :: module.exports`** and **`app/styles/globals.scss`** — design tokens and global styles live here only.
8. **Check `app/instrumentation.prod.ts :: register`** — production + staging logger and Sentry bootstrap; preserve intact.

Before editing shared frontend surfaces, verify the nearby source first:
`app/package.json` for versions and scripts, `app/tsconfig.json` for aliases,
`app/next.config.js` for router/image/build behavior, and
`app/tailwind.config.js` for styling tokens. These instructions are not a
replacement for the current code.

**Example source of truth anchors** (map each concern to its symbol in the checkout):

| Concern                    | Symbol reference                                                                                     |
| -------------------------- | ---------------------------------------------------------------------------------------------------- |
| SSR/context seeding        | `app/utils/pages/getAppPageProps.ts :: getAppPageProps`                                          |
| Global app bootstrap       | `app/pages/_app.tsx :: MyApp`                                                                        |
| Immutable global context   | `app/utils/appContext/AppContext.ts :: AppContextValues`                                       |
| Context hook               | `app/utils/appContext/useAppContext.ts :: useAppContext`                                       |
| Auth/routing middleware    | `app/middleware.ts :: middleware`, `app/middleware.ts :: config`                                     |
| API transport              | `app/api/requester.ts :: makeAPIRequest`                                                             |
| Primary API requester      | `app/api/apiRequester.ts :: ApiRequester`, `app/api/apiRequester.ts :: ErrorAuthTokenRequired` |
| Legacy API requester       | `app/api/legacyApiRequester.ts :: LegacyApiRequester`                                            |
| CMS requester              | `app/api/cmsRequester.ts :: CMSRequester`                                                            |
| Progress context           | `app/utils/context/progress/ProgressContextProvider.tsx :: ProgressContextProvider`                  |
| Progress hook              | `app/utils/context/progress/useProgress.ts :: useProgress`                                           |
| Login context              | `app/utils/context/progress/LoginContext.tsx :: LoginContext`                                        |
| Design tokens              | `app/tailwind.config.js :: module.exports`                                                           |
| Global styling             | `app/styles/globals.scss`                                                                            |
| i18n config                | `app/next-i18next.config.js`                                                                         |
| Env typings                | `app/env/env.d.ts :: EnvironmentVariables`                                                           |
| Production instrumentation | `app/instrumentation.prod.ts :: register`                                                            |
| Client instrumentation     | `app/instrumentation-client.prod.ts :: onRouterTransitionStart`                                      |
| Sentry server config       | `app/sentry.server.config.ts`                                                                        |
| Sentry edge config         | `app/sentry.edge.config.ts`                                                                          |

---

## Fast Task Playbooks

### Add or change a backend API call

1. Extend the typed method in `app/api/apiRequester.ts :: ApiRequester` or the relevant requester (`app/api/legacyApiRequester.ts`, `app/api/cmsRequester.ts`).
2. All transport logic stays centralized in `app/api/requester.ts :: makeAPIRequest` — never duplicate auth/ETag/timeout handling.
3. Return strongly typed responses; consume via `const result = await requester.methodName(...)` in pages/components.
4. Never create endpoint-specific ad-hoc `fetch` wrappers in pages or components.
5. Call `requester.setAuth(cookies, required)` before requests that need authentication; `ApiRequester.setAuth` refreshes JWT internally.

### Add or refactor a UI component

1. Decide layer: primitive visual → `atoms/`; composed interaction → `molecules/`; feature/page-level → `organisms/`; page layout → `templates/`; page-specific wiring → `pages/`.
2. Keep imports directional: `organisms` may import `molecules/atoms`; `atoms` **must never** import `molecules` or `organisms`.
3. Keep data fetching and business logic out of `atoms` and `molecules`; defer to parent `organisms` or page containers.
4. Type all props explicitly; use `FC<Props>` or function signature with typed parameter; avoid untyped `any`.
5. Use `clsx()` for conditional Tailwind class merging; never concatenate class strings manually.

### Add or change styling tokens or global styles

1. Extend design tokens in `app/tailwind.config.js :: module.exports` — colors, spacing, fonts, shadows, animations.
2. Consume tokenized class names in components; avoid arbitrary values (`bg-[#abc123]`).
3. Keep general cross-cutting global styles in `app/styles/globals.scss` only.
4. Use SCSS modules (`ComponentName.module.scss`) for component-scoped styles that cannot be expressed in Tailwind.
5. Rotate conditional classes with `clsx()`; combine with SCSS module class names when needed.

### Handle server-side hydration and SSR seeding

1. In page `getServerSideProps`, call `getAppPageProps({ req, translations: ["namespace1", ...] })`.
2. The return value already includes `serverSideTranslations` output merged with `initialState`; spread directly into `props`.
3. Wrap the page in `<AppContextProvider initialState={initialState}>` inside `MyApp` — do not re-seed per-page.
4. Client-side hooks (`useAppContext`, `useTranslation`) consume the pre-seeded state; no duplicate server calls.

### Add or change authentication/middleware behavior

1. Auth runs in `app/middleware.ts :: middleware`; it calls `refreshAuthToken` and `setUserLanguagePreferences`.
2. Token refresh: extracts `session` (login session) and `auth` cookies; if JWT is near expiry, calls `server/refreshUserSessionWithRequest :: refreshUserSession`.
3. On failed refresh: clears both cookies; redirects to `NEXT_PUBLIC_ID_URL` only for routes that require a session.
4. Path exclusions: `config.matcher` excludes `api`, `_next/static`, `_next/image`, `images`, and `favicon.ico`.
5. Never widen the matcher to include excluded platform/static paths without explicit security review.

### Add or change instrumentation/logging

1. Production logger bootstrap lives in `app/instrumentation.prod.ts :: register` — preserve exact contract.
2. Dev logger in `app/instrumentation.ts :: register` — allowed to be simpler, but must not break prod path.
3. Client-side route tracing: `app/instrumentation-client.prod.ts :: onRouterTransitionStart` — wires Sentry to Next.js router events.
4. Logger config: `app/next-logger.config.js` — pino + next-logger integration; do not change the export structure.
5. Sentry server/edge configs: `app/sentry.server.config.ts` and `app/sentry.edge.config.ts` — initialized by `instrumentation.prod.ts`.

### Manage environment variables properly

1. Add new vars to **all four** `app/env/.[env].env` files: `.development.env`, `.localdevelopment.env`, `.staging.env`, `.production.env`.
2. Browser-visible vars use the `NEXT_PUBLIC_` prefix; server-only vars do not (they will be `undefined` in browser).
3. Add TypeScript typings to `app/env/env.d.ts :: EnvironmentVariables` without the `NEXT_PUBLIC_` prefix — the interface represents the logical variable, the env files use the Next.js-required prefix at runtime.
4. Restart the Next.js container after env changes; hot-reload does not pick up new environment variable names.

### Keep translation namespaces aligned

1. Add namespace JSON for **every** supported locale under `app/public/locales/{lang}/`. Read the locale list from `app/next-i18next.config.js`.
2. Key sets must stay aligned across locales (English is the baseline).
3. Validate parity before merge: `yarn --cwd app test -- testing/translations.spec.ts`.
4. Never add keys in one locale only — causes test failures and runtime errors.

### Restart frontend in Docker without tearing down stack

```bash
# Rebuild + restart only nextjs container
docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs

# View logs
docker compose -f docker-compose.dev.yml logs -f --tail=200 nextjs

# Stop only nextjs (keep dependencies running)
docker compose -f docker-compose.dev.yml stop nextjs
```

---

## Critical Gotchas

| #   | Gotcha                                                               | Correct Pattern                                                                                                                               |
| --- | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Request logic duplicated across pages/components                     | Extend `app/api/apiRequester.ts :: ApiRequester`; reuse via `makeAPIRequest`                                                              |
| 2   | Atoms import molecules or organisms (dependency inversion)           | Keep layering directional: `organisms → molecules → atoms` (downward only)                                                                    |
| 3   | New colors/spacing hardcoded in component classes                    | Extend `app/tailwind.config.js` tokens first; use token class names in components                                                             |
| 4   | Global CSS scattered across component files                          | Centralize in `app/styles/globals.scss` only (resets, layers, shared keyframes)                                                               |
| 5   | Inline styles used for static properties                             | Use Tailwind classes or SCSS modules; inline only for dynamic JS calculations                                                                 |
| 6   | Custom token refresh implemented in pages/components                 | Rely on `app/middleware.ts :: middleware` and `ApiRequester.setAuth`                                                                        |
| 7   | Middleware matcher widened beyond safe exclusions                    | Preserve all exclusions in `app/middleware.ts :: config`                                                                                      |
| 8   | Browser cookie libraries used in server/middleware code              | Keep browser cookies (`js-cookie`, `cookies-next/client`) client-only; server-side access in `middleware.ts` and `getServerSideProps` only    |
| 9   | Sensitive values (tokens, secrets) stored in `AppContext`          | `AppContext` holds request-seeded read-only state (locale, user, timezone) only                                                             |
| 10  | Translation tests skip because keys mismatch across locales          | Run `yarn --cwd app test -- testing/translations.spec.ts` before merge                                                                        |
| 11  | Instrumentation removed when refactoring observability               | Preserve `next-logger` + Sentry integration in all `instrumentation*` files                                                                   |
| 12  | Env var added to only one environment file                           | Add to **all four** `app/env/.[env].env` files + type in `app/env/env.d.ts`                                                                   |
| 13  | Inventing a type-check command | Run the package script, `yarn --cwd app type-check`; read `app/package.json` for the compiler it uses |
| 14  | Reaching outside pages to raw component files in `components/pages/` | `components/pages/` components are page-specific; wire them via the matching page in `pages/`                                                 |
| 15  | Removing a `@ts-nocheck` suppression as cleanup | Leave it unless the task includes fixing the type errors it hides |
| 16  | Using `NEXT_PUBLIC_` prefix inconsistently in `env.d.ts`             | `EnvironmentVariables` interface uses the variable name without `NEXT_PUBLIC_`; runtime access uses the full `process.env.NEXT_PUBLIC_*` form |

---

## Module Structure & Architecture

```
app/
├── api/                    # Typed API requesters — single abstraction boundary
│   ├── apiRequester.ts     # Primary application API (auth, ETag)
│   ├── legacyApiRequester.ts
│   ├── cmsRequester.ts     # CMS API calls
│   ├── requester.ts        # Transport: auth, ETag cache, timeouts, normalization
│   └── __tests__/
├── middleware.ts           # Auth refresh and locale handling
├── pages/                  # Pages Router: SSR/SSG pages
│   ├── _app.tsx            # Global providers, analytics, i18n
│   ├── _document.tsx
│   ├── _error.tsx
│   ├── index.tsx
│   ├── api/                # Thin proxies and auth gates
│   └── [contentType]/      # Dynamic content routing
├── app/                    # App Router (limited use; sitemaps and route handlers)
├── components/             # Atomic Design + extras
│   ├── atoms/              # Primitive, stateless UI pieces
│   ├── molecules/          # Composed, interactive blocks
│   ├── organisms/          # Feature-level composites; data-aware
│   ├── templates/          # Page-level layout templates (structure only)
│   ├── pages/              # Page-specific components wired to pages/
│   └── design-system/      # Internal design-system component set
├── data/                   # Data fetchers and CMS queries
├── hooks/                  # Custom React hooks
├── utils/
│   ├── appContext/         # AppContextValues + useAppContext()
│   ├── auth/               # JWT utilities
│   ├── context/progress/   # Mutable client progress state
│   ├── pages/getAppPageProps.ts  # SSR context seeding + translations
│   └── url/                # URL construction
├── styles/                 # globals.scss and SCSS modules
├── env/                    # Typed environment configuration
├── const/                  # Shared constants (routes, locales, regex)
├── types/                  # Domain types
├── testing/                # Jest setup, test utilities, translation spec
├── public/locales/{lang}/  # i18n files per language and namespace
├── server/                 # Server-only utilities (not browser code)
├── instrumentation*.ts     # Logger and Sentry bootstrap
├── next.config.js          # Rewrites, Sentry, bundler settings
├── tailwind.config.js      # Token extensions
├── tsconfig.json           # Strict mode + path aliases
├── jest.config.js
└── package.json            # Scripts: lint, type-check, test, build
```

---

## Routing

### Pages Router (Primary)

This example uses the **Next.js Pages Router** at `app/pages/` for user-facing pages. Check which router the project uses before adding a route; do not mix conventions within one route tree.

**Route organization:**

```
pages/
├── index.tsx                        # Home: /
├── [contentType]/                   # Dynamic content listing
├── article/                         # Content detail + steps
├── member/                          # Authenticated pages
├── auth/                            # Auth callbacks
└── api/                             # API routes (server-side proxies/gates)
```

**Every page that needs auth context and translations must use `getAppPageProps`:**

```tsx
// app/pages/article/[slug].tsx
import { GetServerSideProps } from "next";
import { getAppPageProps } from "@/utils/pages/getAppPageProps";
import { ApiRequester } from "@/api/apiRequester";
import type { AppPageProps } from "@/types/AppPageProps";

type ArticlePageProps = AppPageProps & {
    articleSlug: string;
    // ...
};

const ArticlePage: FC<ArticlePageProps> = ({ articleSlug }) => {
    // ...
};

export const getServerSideProps: GetServerSideProps = async (context) => {
    const { params, req } = context;
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common", "article"],
    });

    const requester = new ApiRequester();
    await requester.setAuth(req.cookies, false);
    // ...

    return {
        props: {
            ...appPageProps,
            articleSlug: params?.slug ?? "",
        },
    };
};

export default ArticlePage;
```

### App Router (Limited — Sitemap Support Only)

In this example, `app/app/` hosts only sitemap generation (`sitemap.ts` files per content type) plus sitemap XML route handlers. Do not add user-facing pages, layouts, loading boundaries, or client/server component trees to App Router without architecture alignment; Pages Router remains the production page surface.

**Static rewrites** (`app/next.config.js :: rewrites`):

```
/legacy-app/:path* → /:path*
/article-v2/:path* → /article/:path*
```

These rewrites enable seamless routing from legacy URL structures. Verify query strings and locale prefixes when adding one.

### Dynamic Routes

- `[contentType]` — single bracket = dynamic segment
- `[...slug]` — catch-all route
- Route constants organized in `app/const/routes.ts` — use these, never hardcode paths.

---

## Component Architecture (Atomic Design + Extensions)

The component library is organized into five layers. Each layer has strict import rules:

```
Page / getServerSideProps
  └─ Templates (layout structure only)
     └─ Organisms (feature-level; data-aware)
        └─ Molecules (interaction blocks; local state)
           └─ Atoms (primitive; stateless)

Components/Pages (page-specific wiring → used directly by pages/, not nested in organisms)
Design system (design-system components; treat like atoms/molecules)
```

### Layer Definitions

| Layer         | Location                     | Purpose                                                   | Data Fetching         | Context                |
| ------------- | ---------------------------- | --------------------------------------------------------- | --------------------- | ---------------------- |
| `atoms/`      | `app/components/atoms/`      | Primitive visual primitives; no business logic            | Never                 | Theme/a11y only        |
| `molecules/`  | `app/components/molecules/`  | Composed interaction blocks                               | Scoped, not full-page | No feature context     |
| `organisms/`  | `app/components/organisms/`  | Feature-level composites; full page sections              | Yes                   | AppContext, Progress |
| `templates/`  | `app/components/templates/`  | Page layout structure; no data; only layout logic         | Never                 | Never                  |
| `pages/`      | `app/components/pages/`      | Page-specific visual components paired to `pages/` routes | Passed as props       | As needed              |
| `design-system/` | `app/components/design-system/` | Internal design-system; treat as atomic                   | Never                 | Never                  |

**Import direction is ALWAYS downward. Violations are bugs:**

```
✅ organisms   import molecules, atoms, design-system
✅ molecules   import atoms, design-system
✅ atoms       import nothing from components/
✅ templates   import atoms, molecules (no organisms)
✅ pages/Comp  import organisms, molecules, atoms
❌ atoms       import molecules  ← forbidden
❌ molecules   import organisms  ← forbidden
❌ atoms       import organisms  ← forbidden
```

---

## Component Conventions

### File Structure

Each component lives in its own folder inside the correct layer:

```
components/atoms/Button/
├── Button.tsx          # Component implementation
├── Button.types.ts     # Shared type definitions (optional)
├── Button.spec.tsx     # Co-located test (optional)
├── Button.module.scss  # Scoped styles (only if Tailwind can't express it)
└── index.ts            # Barrel re-export (optional — see note below)
```

**Barrel files (`index.ts`)** are NOT universal. In this example they exist in:

- `design-system/` components (default exports)
- Many `organisms/` and some `atoms/` and `templates/` (named re-exports)
- Rarely in `molecules/`

When in doubt, check if sibling components in the same layer use barrel files before adding one.

**Named exports are the dominant pattern** — used for atoms, molecules, organisms, and utility functions. Default exports are used for:

- Page components (Next.js requires `export default`)
- `design-system/` barrel files (`export default Button` from `index.ts`)
- Some hooks (`export default useMediaQuery`)

```tsx
// ✅ Correct — named export
export const Button: FC<ButtonProps> = ({ ... }) => { ... };

// ❌ Wrong — default export for component
export default function Button() { ... }
```

### Props Typing

```tsx
// DO: Explicit interface, extend HTML attributes when appropriate
interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  theme?: ButtonTheme;       // Custom enum for design variants
  isLoading?: boolean;
  className?: string;         // Always expose className for parent override
}

export const Button: FC<PropsWithChildren<ButtonProps>> = ({
  theme = ButtonTheme.Primary,
  isLoading = false,
  children,
  className,
  ...rest                     // Spread remaining HTML attrs
}) => { ... };
```

**Enum pattern for visual variants** (observed in `app/components/atoms/Button/Button.tsx`):

```tsx
// Define enums for multi-variant components
export enum ButtonTheme {
    Primary,
    Secondary,
    None,
}

// Map enum to class strings — keeps TSX clean
const buttonThemeMap: Record<ButtonTheme, string> = {
    [ButtonTheme.Primary]:
        "border-2 border-blue-700 bg-blue-700 text-white ...",
    [ButtonTheme.Secondary]:
        "bg-white border-2 border-blue-700 text-blue-700 ...",
    [ButtonTheme.None]: "",
};
```

### Conditional Class Merging

Always use `clsx()` for conditional Tailwind classes:

```tsx
import clsx from "clsx";
import styles from "./Component.module.scss";

<div
    className={clsx(
        "base-tailwind-classes",
        {
            "variant-classes": condition,
            "other-classes": otherCondition,
        },
        styles.scoped, // SCSS module classes
        className, // Parent override always last
    )}
/>;
```

---

## Data Fetching

### Typed Requesters Pattern

**All backend calls must route through a typed requester**. This example has three:

| Requester              | File                              | Purpose                                                          |
| ---------------------- | --------------------------------- | ---------------------------------------------------------------- |
| `ApiRequester`       | `app/api/apiRequester.ts`       | PRIMARY — Application API (courses, users, progress, content) |
| `LegacyApiRequester` | `app/api/legacyApiRequester.ts` | Legacy API (older endpoints, media upload)                 |
| `CMSRequester`         | `app/api/cmsRequester.ts`         | Sanity CMS API calls                                             |

**Constructor pattern:**

```typescript
// Server-side (in getServerSideProps) — pass cookies
const requester = new ApiRequester();
await requester.setAuth(req.cookies, true); // true = auth required

// Client-side — cookies handled by browser
const requester = new ApiRequester();
await requester.setAuth(getCookies(), false); // false = optional auth
```

**`setAuth` behavior** (from `app/api/apiRequester.ts :: ApiRequester`):

```typescript
// setAuth validates JWT freshness and refreshes if needed.
// Throws ErrorAuthTokenRequired if required=true and no valid auth token exists.
await requester.setAuth(cookies, (required = false));
```

**Transport layer** (`app/api/requester.ts :: makeAPIRequest`):

- LRU ETag cache (max 2000 entries) for GET requests — avoids redundant refetches
- Uses `If-None-Match` header; handles 304 Not Modified transparently
- Returns normalized `{ json, ok, status, statusText, hasError, blob?, error? }` shape — type and check `hasError` before consuming `json`
- Never call `makeAPIRequest` directly from pages/components; always use a requester method

### SSR vs Client Fetching

```tsx
// SSR: Fetch in getServerSideProps and pass as props
export const getServerSideProps: GetServerSideProps = async ({ req }) => {
    const requester = new ApiRequester();
    await requester.setAuth(req.cookies, false);
    const { json, hasError } = await requester.getHomepageContent();

    return {
        props: {
            content: hasError ? null : json,
        },
    };
};

// Client: Fetch inside useEffect or event handlers
const handleAction = async () => {
    const requester = new ApiRequester();
    await requester.setAuth(getCookies(), true);
    const result = await requester.someAction(params);
    if (result.hasError) {
        /* handle error */
    }
};
```

---

## State Management

### AppContext — Request-Seeded Immutable Global State

**File**: `app/utils/appContext/AppContext.ts :: AppContextValues`

Shape:

```typescript
interface AppContextValues {
    locale: string; // APP_LANG cookie value (e.g., 'en_us')
    language: string; // Mapped locale (e.g., 'en')
    location: string; // Current path
    host: string; // Request host
    user: User | null; // Authenticated user or null
    ianaTimezone: string; // APP_TIMEZONE cookie value
}
```

- **Seeded on server** by `getAppPageProps`; passed as `initialState` to `_app.tsx`.
- **Hydrated on client** inside `app/pages/_app.tsx :: MyApp` via `<AppContext.Provider value={initialState}>`.
- **Immutable**: never mutate directly; do not extend with mutable interactive state.
- **Consumed** via `app/utils/appContext/useAppContext.ts :: useAppContext()`.

### ProgressContextProvider — Client-Side Mutable Progress State

**File**: `app/utils/context/progress/ProgressContextProvider.tsx :: ProgressContextProvider`

- Tracks user content progress (completion, survey answers, children progress).
- Hydrated from `rootProgress` prop; builds a `ProgressMap` keyed by `documentID`.
- Provides `StoreProgressFunction` and `DeleteProgressFunction` typed setters via `ProgressContext`.
- Receives `apiRequester` as prop — dependency-injected to allow testing.

### LoginContext — Login Dialog State

**File**: `app/utils/context/progress/LoginContext.tsx :: LoginContext`

- Manages login/registration dialog open state.
- Used by `_app.tsx` via `useState` (login, isReg flags); passed down via `<LoginContext.Provider>`.

### Feature-Scoped Contexts

Keep state that only one feature needs in a feature-scoped context:

| Context              | File                                                                      | Scope               | Purpose                                                                                |
| -------------------- | ------------------------------------------------------------------------- | ------------------- | -------------------------------------------------------------------------------------- |
| `SubmissionContext`  | `app/components/templates/ArticleContent/contexts/SubmissionContext.tsx` | Article steps      | Submission save/publish state; provides `useSubmission()` hook                         |
| `FileUploadsContext` | `app/components/molecules/FileUploadInput/FileUploadsContext.tsx`         | File upload widgets | File upload progress tracking, XHR cancellation                                        |
| `ContentContext`     | `app/components/molecules/DraftViewer/contentContext.ts`                  | Draft.js viewer     | Content map for block rendering (videos, images, URLs); provides `useContentContext()` |
| `ChipGroupContext`   | `app/components/design-system/ChipGroup/useChipGroup.ts`                     | ChipGroup component | Chip selection state within a group; provides `useChipGroup()`                         |

These are **not** mounted in `_app.tsx` — they wrap only the subtree that needs them. Follow this pattern for new feature-scoped state.

### Nesting Pattern (from `app/pages/_app.tsx :: MyApp`)

```tsx
<AppContext.Provider value={initialState}>
    <LoginContext.Provider
        value={{
            openLoginDialog: login,
            setOpenLoginDialog: setLogin,
            isReg,
            setIsReg,
        }}
    >
        <ProgressContextProvider
            rootProgress={progress}
            apiRequester={requester}
        >
            <Component {...rest} />
        </ProgressContextProvider>
    </LoginContext.Provider>
</AppContext.Provider>
```

### When to Use What

| Need                                    | Solution                                                                                             |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------- |
| Locale, user info, timezone (read-only) | `useAppContext()`                                                                                  |
| Content progress (read + write)         | `useContext(ProgressContext)`                                                                        |
| Login/registration dialog state         | `useContext(LoginContext)`                                                                           |
| Local component state                   | `useState`, `useReducer`                                                                             |
| Server-shared state (new page-level)    | Add to `AppContextValues` + seed in `getAppPageProps`                                            |
| Feature-scoped mutable state            | Create a new `Context` + `Provider` wrapping only the relevant subtree (see Feature-Scoped Contexts) |

---

## Authentication & Authorization

### Middleware Flow (`app/middleware.ts :: middleware`)

**Runs on**: Every request matched by `config.matcher` (all paths except those excluded below).

**Responsibilities**:

1. **Language normalization**: `setUserLanguagePreferences` — reads `APP_LANG` cookie; if missing/invalid, derives from `Accept-Language` header; writes `APP_LANG` cookie on response.
2. **Auth token refresh**: `refreshAuthToken` — reads `session` and `auth` cookies; calls `server/refreshUserSessionWithRequest :: refreshUserSession` when JWT is near expiry; writes updated `Set-Cookie` headers.
3. **Failed refresh**: clears both cookies; redirects to `NEXT_PUBLIC_ID_URL` only for routes that require a session; public routes continue unauthenticated.

**Excluded paths** (from `app/middleware.ts :: config.matcher`):

```
api, _next/static, _next/image, images, favicon.ico
```

**`isJWTActive`** (`app/utils/auth/jwt.ts :: isJWTActive`) — checks if decoded JWT is still valid (not expired). Middleware skips refresh when JWT is still active.

### Auth in API Requesters

```typescript
// Required auth — throws ErrorAuthTokenRequired if no valid token
await requester.setAuth(cookies, true);

// Optional auth — proceeds without auth if no token (public endpoints)
await requester.setAuth(cookies, false);

// Catch auth failure in pages
try {
    await requester.setAuth(req.cookies, true);
} catch (error) {
    if (error === ErrorAuthTokenRequired) {
        return { redirect: { destination: "/auth/login" } };
    }
    throw error;
}
```

### Local Dev Auth Flow

1. Sign in through the login page the project documents for local development. It sets the session and `auth` cookies.
2. Cookies are scoped by hostname, not port, so applications on the same local hostname share them.
3. The middleware uses those cookies to refresh the JWT when it is close to expiry.

---

## API Integration

### Base URL Resolution

**File**: `app/utils/url/getApiUrl.ts :: getApiUrl`

Used by `ApiRequester` constructor:

```typescript
this.baseURL =
    getApiUrl() ??
    process.env.NEXT_PUBLIC_API_URL;
```

Set `NEXT_PUBLIC_API_URL` in every environment and fail clearly when it is missing. A hardcoded fallback can send one environment's traffic to another.

### Request/Response Shape

`makeAPIRequest` returns:

```typescript
{
  headers?: Headers;
  json: any;           // Parsed JSON body
  ok: boolean;         // HTTP ok (status 200-299)
  status: number;
  statusText: string;
  error?: string;      // Error message string
  hasError: boolean;   // True if any error occurred — check this first
  blob?: Blob;         // For file downloads
}
```

**Pattern for consuming requester responses:**

```typescript
const { json, hasError, status } = await requester.getContent(id);
if (hasError) {
    // Handle error; log status if needed
    return null;
}
return json as ContentDetail; // Type-assert after confirming !hasError
```

### API Routes (`app/pages/api/`)

Next.js API Routes here are **thin server-side proxies and auth gates**, not business logic. Keep them minimal; do not replicate backend logic.

---

## Styling Conventions

### Tailwind — Utility-First (Primary)

**File**: `app/tailwind.config.js :: module.exports`

Example design tokens (read the config for actual names and values; extend only — do not override base Tailwind):

| Token category    | Notable values                                                                          |
| ----------------- | --------------------------------------------------------------------------------------- |
| Colors            | `blue.*`, `grey.*` (note: grey with e), `primary.*`, `accent.*`, `error.*`, `success.*` |
| Font sizes        | `xxs` (0.625rem) through `9xl` (6rem); non-standard naming — memorize the scale         |
| Line heights      | Numeric keys (1-14) mapping to rem values — use `leading-{1-14}`                        |
| Screens           | `sm: 480px`, `md: 744px`, `lg: 1024px`, `xl: 1440px`                                    |
| Spacing           | Extended with `7.5` (1.875rem)                                                          |
| Background images | Named gradient tokens (`gradient-dark`, `gradient-confirmation-modal`, etc.)            |
| Animations        | `bounce-delay`, `float`, `wiggle`                                 |

**Safelist** (from `app/tailwind.config.js`): Typography class names like `headline`, `headingXXL` through `headingXXXS`, `bodyLg`, `bodyM`, `bodyS`, `buttons`, `eyebrow` are safelisted — these are applied as string variables from Sanity CMS content.

**Dark mode**: configured as `'class'` — toggled by adding `dark` class to a parent element.

**Plugins**: `tailwind-scrollbar`, `@tailwindcss/forms`.

**Unused styling dependencies**: A CSS-in-JS package in `package.json` does not mean it is in use. Check source imports before adopting it, and prefer the styling system the surrounding components use.

### SCSS Modules — Component-Scoped

Use when Tailwind cannot express the style (complex selectors, parent/sibling targeting, custom animations):

```tsx
// BrowseComponent.module.scss — co-located with component
import styles from "./BrowseComponent.module.scss";

<div className={clsx("relative flex", styles.complexLayout)}>{/* ... */}</div>;
```

### Global Styles

**File**: `app/styles/globals.scss`

Content: `@tailwind` directives, CSS reset layers, `@fontsource/inter` import (via `_app.tsx`), shared animation keyframes, utility overrides. Do not add component-specific styles here.

### Font

Inter is self-hosted via `@fontsource/inter` (imported in `app/pages/_app.tsx`). Use `font-inter` or `font-sans` Tailwind tokens — never link to external Google Fonts.

---

## TypeScript Conventions

### Path Aliases

Defined in `app/tsconfig.json :: paths` and mirrored in `app/jest.config.js :: moduleNameMapper`:

| Alias            | Resolves to                                |
| ---------------- | ------------------------------------------ |
| `@/components/*` | `app/components/*`                         |
| `@/utils/*`      | `app/utils/*`                              |
| `@/api/*`        | `app/api/*`                                |
| `@/hooks/*`      | `app/hooks/*`                              |
| `@/const/*`      | `app/const/*`                              |
| `@/types/*`      | `app/types/*`                              |
| `@/testing/*`    | `app/testing/*`                            |
| `@/public/*`     | `app/public/*`                             |
| `@/sanity/*`     | `app/sanity/*`                             |
| `@/sanity.types` | `app/sanity.types.ts`                      |
| `data/*`         | `app/data/*` (no `@/` prefix — bare alias) |

**Always use aliases** — never use relative paths from `components/` to `utils/` or vice versa.

**Note**: The `data/*` alias uses a bare path without `@/` prefix. Additional bare aliases exist for specific deep paths like `data/SidebarItems`, `data/sanity/content`, `server/refreshUserSessionWithRequest`, etc. (see `app/tsconfig.json :: paths` for the full list).

### Where Types Live

| Category                      | Location                                        |
| ----------------------------- | ----------------------------------------------- |
| Domain models (API responses) | `app/types/*.d.ts` — one file per domain entity |
| Component props               | Inline in component file, above component       |
| Constants with type unions    | `app/const/*.ts` (enums, literal unions)        |
| Context shapes                | Co-located with context file                    |
| Sanity schema types           | `app/sanity.types.ts` (generated; do not edit)  |
| Environment typings           | `app/env/env.d.ts :: EnvironmentVariables`      |

### Compiler Settings

From `app/tsconfig.json`:

| Setting              | Value     | Implication                           |
| -------------------- | --------- | ------------------------------------- |
| `strict`             | `true`    | All strict flags enabled              |
| `noUnusedLocals`     | `false`   | Unused locals allowed                 |
| `noUnusedParameters` | `true`    | Unused function parameters are errors |
| `module`             | `esnext`  | ESM                                   |
| `moduleResolution`   | `bundler` | Next.js bundler resolution            |
| `target`             | `ES2017`  | No older browser polyfills needed     |

**`any` is prohibited** for props and function signatures. Use `unknown` + type guard if the shape isn't known at call sites.

---

## Naming Conventions

| Concern            | Convention                                                          | Example                                            |
| ------------------ | ------------------------------------------------------------------- | -------------------------------------------------- |
| Component files    | `PascalCase.tsx`                                                    | `Button.tsx`, `Header.tsx`                         |
| Component folders  | `PascalCase/` (match component name)                                | `Button/`, `ContentOutline/`                       |
| Hook files         | `useCamelCase.ts`                                                   | `useMediaQuery.ts`                                 |
| Utility files      | `camelCase.ts`                                                      | `getAppPageProps.ts`, `getApiUrl.ts`             |
| Type files         | `PascalCase.d.ts` or `PascalCase.ts`                                | `ContentDetail.d.ts`, `ContentType.ts`             |
| Constant files     | `camelCase.ts`                                                      | `locales.ts`, `routes.ts`                          |
| Test files         | `*.spec.ts(x)` co-located alongside source (primary convention)     | `FeaturedCollections.spec.tsx`, `getAppUrl.spec.ts` |
| SCSS modules       | `ComponentName.module.scss`                                         | `Button.module.scss`                               |
| Interfaces         | `PascalCase` + descriptive noun                                     | `AppContextValues`, `ButtonProps`                |
| Enums              | `PascalCase`                                                        | `ButtonTheme`, `ContentType`                       |
| Constants (values) | `SCREAMING_SNAKE_CASE` for primitive constants                      | `ERROR_FETCHING_CONTENT_CONTAINER`                 |
| Map constants      | `SCREAMING_SNAKE_CASE`                                              | `LEGACY_LOCALE_MAP`, `LANGUAGE_LEGACY_LOCALE_MAP`  |
| SVG icons          | `kebab-case.svg` — imported as React components via `@svgr/webpack` | `icon-search.svg`                                  |
| Page components    | `PascalCasePage.tsx` or `PascalCaseComponent.tsx` (matching route)  | `HomepageComponent.tsx`                            |

---

## Custom Hooks

All custom hooks live in `app/hooks/` and follow the `use` prefix convention.

### Available Hooks

| Hook                            | File                                         | Purpose                                                                                            |
| ------------------------------- | -------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `useMediaQuery`                 | `app/hooks/useMediaQuery.ts`                 | Returns `true`/`false` for a CSS media query string; uses `window.matchMedia` with resize listener |
| `useTailwindTheme`              | `app/hooks/useTailwindTheme.ts`              | Accesses resolved Tailwind theme values at runtime (useful for dynamic CSS-in-JS)                  |

**Hooks from context providers** (frequently used):

| Hook                 | File                                                                      | Returns                                             |
| -------------------- | ------------------------------------------------------------------------- | --------------------------------------------------- |
| `useAppContext`    | `app/utils/appContext/useAppContext.ts`                               | `AppContextValues`                                |
| `useProgress`        | `app/utils/context/progress/useProgress.ts`                               | `ProgressContextValues` (progressMap, store/delete) |
| `useSubmission`      | `app/components/templates/ArticleContent/contexts/SubmissionContext.tsx` | `SubmissionContextValues` (save/publish)            |
| `useContentContext`  | `app/components/molecules/DraftViewer/contentContext.ts`                  | `DraftContentMap`                                   |
| `useChipGroup`       | `app/components/design-system/ChipGroup/useChipGroup.ts`                     | `ChipGroupContext`                                  |
| `useLocalFormatDate` | `app/utils/date/useLocalFormatDate.ts`                                    | Locale-aware date formatting                        |

### Hook Conventions

```typescript
// DO: Use prefix, explicit return type, JSDoc
const useMediaQuery = (query: string): boolean => {
    const [matches, setMatches] = useState(false);

    useEffect(() => {
        const media = window.matchMedia(query);
        setMatches(media.matches); // Set initial value
        const listener = () => setMatches(media.matches);
        window.addEventListener("resize", listener);
        return () => window.removeEventListener("resize", listener); // Always clean up
    }, [query]); // Include stable deps only

    return matches;
};

export default useMediaQuery;
```

**Rules**:

- Always clean up side effects in `useEffect` return.
- Never call hooks conditionally.
- Place hooks that access `window` (browser APIs) inside `useEffect` — avoid SSR crashes.
- Name hooks starting with `use`; name the file `useCamelCase.ts`.

---

## Error Handling

### API Error Pattern

```typescript
const { json, hasError, status, error } = await requester.getData(id);

if (hasError) {
    // Log for observability
    console.error("Failed to fetch data:", status, error);
    // Show user-facing fallback — never expose raw error messages to UI
    setErrorState(true);
    return;
}
// Safe to use json
```

### `ErrorAuthTokenRequired`

**File**: `app/api/apiRequester.ts :: ErrorAuthTokenRequired`

```typescript
export const ErrorAuthTokenRequired = new Error("Auth token is required");
```

Thrown by `setAuth(cookies, required: true)` when no valid auth token exists. Catch in `getServerSideProps` to redirect to login.

### Error Pages

- `app/pages/_error.tsx` — custom Next.js error page, shown for unhandled exceptions and 4xx/5xx responses.

### Sentry Error Capture

- Server-side: `app/sentry.server.config.ts` configured via `app/instrumentation.prod.ts :: register`.
- Edge: `app/sentry.edge.config.ts`.
- `onRequestError` exported from `app/instrumentation.prod.ts` and re-exported
  through `app/instrumentation.ts` — Next.js request error capture hook.
- Client-side: Sentry initializes in `app/instrumentation-client.prod.ts`; router transitions are traced via `onRouterTransitionStart`.
- Use `Sentry.captureException(error)` for manual capture in catch blocks.
- Never expose raw Sentry DSN in browser code; always use `NEXT_PUBLIC_SENTRY_DSN` from env.

---

## Internationalization (i18n)

### Configuration

**File**: `app/next-i18next.config.js`

```javascript
module.exports = {
    i18n: {
        defaultLocale: "en",
        localeDetection: false,
        locales: ["en", "zh-cn", "ko", "ja", "ru", "es", "fr", "de", "pt"],
    },
    fallbackLng: { default: ["en"] },
    returnNull: false,
};
```

- `localeDetection: false` — locale is driven by `APP_LANG` cookie (set by middleware), not browser detection.
- `returnNull: false` — missing keys fall back to key string rather than `null`.

### Translation File Structure

```
app/public/locales/
├── en/
│   ├── common.json       # Always required — header, footer, shared labels
│   ├── article.json     # Article-specific strings
│   ├── course.json
│   ├── collection.json
│   └── ...
├── zh-cn/                # Same namespace files must exist
│   ├── common.json
│   └── ...
└── ... (fr, de, es, ja, ko, ru, pt)
```

**The `common` namespace is always included** — `getAppPageProps` loads it automatically. All other namespaces are passed via the `translations` array argument.

List the available namespaces with `ls app/public/locales/en/`.

### SSR Hydration Pattern

```typescript
// In getServerSideProps — getAppPageProps handles serverSideTranslations internally
const appPageProps = await getAppPageProps({
  req,
  translations: ['article', 'course'],  // 'common' always auto-included
});

return { props: { ...appPageProps } };

// In React component — consume with useTranslation hook
import { useTranslation } from 'next-i18next';

const { t } = useTranslation('article');
<h1>{t('pageTitle')}</h1>
```

### Adding Translations

1. Add key-value pair to `app/public/locales/en/{namespace}.json`.
2. Add the **same key** to **all other language** files in `app/public/locales/{lang}/{namespace}.json` — values can be in English initially.
3. Run `yarn --cwd app test -- testing/translations.spec.ts` to confirm key parity.
4. If creating a new namespace, add the file in every language folder AND add to `app/next-i18next.config.js` if locales config needs updating.

### i18n Sync Tool

```bash
# Sync translation keys across locales (fills missing keys with English values)
yarn --cwd app i18n-sync
```

Configured in `app/localesSync.config.js`.

---

## Testing

### Framework Setup

- **Jest** with `next/jest` preset (`app/jest.config.js`).
- **Environment**: `jest-environment-jsdom`.
- **Setup file**: `app/testing/jest.setup.js` — includes `@testing-library/jest-dom` matchers.
- **Transform**: `transformIgnorePatterns` allows `@portabletext` and `@sanity` to be transformed.

### Path Alias Mapping

The `jest.config.js :: moduleNameMapper` mirrors all `tsconfig.json :: paths` aliases, plus SVG (`__mocks__/svg.tsx`), Next config (`__mocks__/next/config.js`), and heavy libraries (isomorphic-dompurify, react-syntax-highlighter).

### Test File Location

Tests are **co-located as `.spec.{ts,tsx}` files** directly alongside the source they test. API requester tests live in `app/api/__tests__/`.

```
app/components/organisms/FeaturedCollections/FeaturedCollections.spec.tsx    # Co-located with component
app/components/molecules/CollectionSummary/CollectionSummary.spec.tsx
app/utils/duration/formatDurationByContentType.spec.ts                # Co-located with utility
app/utils/url/getAppUrl.spec.ts
app/api/__tests__/legacyApiRequester.uploadMediaUrl.test.ts
app/testing/translations.spec.ts                                      # i18n parity test (always run before merge)
```

**Convention**: Use `.spec.{ts,tsx}` for new tests, placed in the same directory as the source file (not in a `__tests__/` subdirectory).

### Manual Mocks (`app/__mocks__/`)

Pre-configured mocks for Jest — these are auto-resolved by Jest's module mapper:

| Mock File                                            | What It Mocks                                                         |
| ---------------------------------------------------- | --------------------------------------------------------------------- |
| `next-i18next.ts`                                    | `useTranslation` returns key as-is; `withTranslation` passthrough HOC |
| `next/config.js`                                     | `getConfig()` / `setConfig()`                                         |
| `next/dynamic.ts`                                    | Wraps actual `next/dynamic` with preload support                      |
| `svg.tsx`                                            | SVGs → generic `<svg>` element via `React.forwardRef`            |
| `isomorphic-dompurify.js`                            | Pass-through `sanitize`                                               |
| `react-syntax-highlighter.js`                        | Empty mock                                                            |
| `@portabletext/react.js`, `@portabletext/toolkit.js` | Portable text mocks                                                   |
| `@sanity/image-url.js`                               | Sanity image URL mock                                                 |
| `emptyObject.js`                                     | Empty object for deep re-exports                                      |

When mocking a new external library in tests, add a file here rather than repeating `jest.mock()` in every test file.

### Mocking Pattern

```typescript
// Mock module before importing system under test (avoids hoisting issues)
jest.mock("@/api/requester", () => {
    const actual = jest.requireActual(
        "@/api/requester",
    ) as typeof import("@/api/requester");
    return {
        ...actual,
        makeAPIRequest: jest.fn<typeof actual.makeAPIRequest>(),
    };
});

// Use require() after jest.mock() to get the mocked version
const requester =
    require("@/api/requester") as typeof import("@/api/requester");
const { ApiRequester } =
    require("@/api/apiRequester") as typeof import("@/api/apiRequester");
```

### Component Testing Pattern

```tsx
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Button, ButtonTheme } from "@/components/atoms/Button/Button";

describe("Button", () => {
    it("renders children", () => {
        render(<Button>Click me</Button>);
        expect(
            screen.getByRole("button", { name: /click me/i }),
        ).toBeInTheDocument();
    });

    it("shows loading spinner when isLoading", () => {
        render(<Button isLoading>Action</Button>);
        // Assert loading indicator; not implementation details
        expect(screen.queryByText("Action")).not.toBeInTheDocument();
    });

    it("calls onClick handler", async () => {
        const handleClick = jest.fn();
        render(<Button onClick={handleClick}>Go</Button>);
        await userEvent.click(screen.getByRole("button"));
        expect(handleClick).toHaveBeenCalledTimes(1);
    });
});
```

**Context-dependent component testing** — use `renderWithAppContext` from `app/testing/utils.tsx`:

```tsx
import { renderWithAppContext, screen } from "@/testing/utils";

it("shows user name when logged in", () => {
    renderWithAppContext(<Header />, {
        user: { name: "Test" },
        locale: "en",
    });
    expect(screen.getByText("Test")).toBeInTheDocument();
});
```

### Translation Parity Test

```bash
# Always run before merge — verifies matching key sets across all locales
yarn --cwd app test -- testing/translations.spec.ts
```

### Quality Gate Commands (run from repo root)

```bash
yarn --cwd app lint                                    # ESLint
yarn --cwd app type-check                             # type-check script (see app/package.json)
yarn --cwd app test                                   # Jest (all tests + coverage)
yarn --cwd app test -- testing/translations.spec.ts   # i18n parity
```

### What to Test

| Test Target    | Test What                                                       |
| -------------- | --------------------------------------------------------------- |
| Atoms          | Render with required props; conditional class/variant logic     |
| Molecules      | User interaction (click, type, submit); local state transitions |
| Organisms      | Data flow; correct sub-component calls; context consumption     |
| API requesters | Request construction; auth header; error branch; ETag behavior  |
| Utilities      | Input/output; edge cases; null/undefined handling               |
| Hooks          | Effect cleanup; state transitions for inputs                    |

**Do not test**:

- Implementation details (internal state variable names, private methods)
- Tailwind class strings (visual regression belongs in Storybook)
- Third-party library internals

---

## Environment Configuration

### Env File Structure

```
app/env/
├── .development.env       # Used when APP_ENV=development
├── .localdevelopment.env  # Used when APP_ENV=localdevelopment (Docker local)
├── .staging.env           # Used when APP_ENV=staging
├── .production.env        # Used when APP_ENV=production
└── env.d.ts               # TypeScript interface for all vars
```

`app/next.config.js` selects the correct file at build/dev time based on `APP_ENV`.

### Variable Naming Rules

- **Browser-visible vars**: prefix with `NEXT_PUBLIC_` — Next.js inlines these at build time.
- **Server-only vars**: no prefix — `undefined` in browser bundles; fine for server-side code.
- **Never put secrets** (API keys, auth tokens) in any `NEXT_PUBLIC_*` var — they're visible in the browser.

### Adding a New Environment Variable

1. Add to ALL four `app/env/.[env].env` files with the correct `NEXT_PUBLIC_` prefix if browser-visible:

```bash
# app/env/.localdevelopment.env
NEXT_PUBLIC_NEW_FEATURE_URL=http://localhost:9090

# app/env/.development.env
NEXT_PUBLIC_NEW_FEATURE_URL=https://dev.feature.example.com

# (same pattern for .staging.env and .production.env)
```

2. Add to `app/env/env.d.ts :: EnvironmentVariables` without the `NEXT_PUBLIC_` prefix:

```typescript
export interface EnvironmentVariables {
    // ... existing vars ...
    NEW_FEATURE_URL: string; // Accessed as process.env.NEXT_PUBLIC_NEW_FEATURE_URL
}
```

3. Use in code:

```typescript
const featureUrl = process.env.NEXT_PUBLIC_NEW_FEATURE_URL;
```

### Key Environment Variables

| Variable                           | Purpose                                                            |
| ---------------------------------- | ------------------------------------------------------------------ |
| `NEXT_PUBLIC_API_URL`        | Backend API base URL                                         |
| `NEXT_PUBLIC_LEGACY_API_URL` | Legacy API URL                                               |
| `NEXT_PUBLIC_ID_URL`               | identity provider login/auth redirect URL                                    |
| `NEXT_PUBLIC_GTM_ID`               | Google Tag Manager container ID                                    |
| `NEXT_PUBLIC_SENTRY_DSN`           | Sentry error reporting DSN                                         |
| `NEXT_PUBLIC_ENVIRONMENT`          | One of: `localdevelopment`, `development`, `staging`, `production` |
| `NEXT_PUBLIC_SANITY_PROJECT_ID`    | Sanity CMS project ID                                              |
| `NEXT_PUBLIC_SANITY_DATASET`       | Sanity dataset (`production`, `staging`)                           |
| `SANITY_AUTH_TOKEN`                | Server-only Sanity API token (never browser-visible)               |

---

## Import Conventions

### Import Ordering

ESLint enforces import ordering. Maintain this structure (blank line between groups):

```typescript
// 1. React and framework
import React, { FC, useState } from "react";
import { GetServerSideProps } from "next";
import { useTranslation } from "next-i18next";

// 2. Third-party libraries
import clsx from "clsx";
import { motion } from "framer-motion";

// 3. Internal — components (alias @/components/**)
import { Button } from "@/components/atoms/Button/Button";
import { Header } from "@/components/organisms/Header/Header";

// 4. Internal — utils (alias @/utils/**)
import { useAppContext } from "@/utils/appContext/useAppContext";
import { getAppPageProps } from "@/utils/pages/getAppPageProps";

// 5. Internal — api (alias @/api/**)
import { ApiRequester } from "@/api/apiRequester";

// 6. Internal — const, types
import { routes } from "@/const/routes";
import type { ContentDetail } from "@/types/ContentDetail";

// 7. Assets (SVGs, images)
import SearchIcon from "@/public/images/icons/icon-search.svg";

// 8. Relative (same-component subfile) — avoid in most cases; prefer aliases
import styles from "./Component.module.scss";
```

**Prettier-enforced import order** (`app/.prettierrc.json` via `@trivago/prettier-plugin-sort-imports`):

```
@/components → @/utils → @/api → @/hooks → @/sanity → @/public → @/const → @/types → @/testing → relative
```

Prettier runs automatically via **lint-staged** (`app/.lintstagedrc.js`) on pre-commit for `.js`, `.jsx`, `.ts`, `.tsx`, and `.scss` files.

### Barrel Exports

Some components use `index.ts` barrel exports — primarily `design-system/`, many `organisms/`, and some `atoms/` and `templates/`. See the Component Conventions section for the full breakdown. Not all atoms and molecules have barrels — check sibling components before adding one.

```typescript
// app/components/atoms/Button/index.ts
export { Button, ButtonTheme } from "./Button";
```

Import from the named file directly (not barrel) when TypeScript resolves faster or when there are circular dependency risks.

---

## Performance

### Code Splitting

Next.js automatically splits on page boundaries. For heavy client-side components:

```tsx
import dynamic from "next/dynamic";

// Lazy-load heavy components
const VideoPlayer = dynamic(
    () =>
        import("@/components/molecules/VideoPlayer/VideoPlayer").then(
            (m) => m.VideoPlayer,
        ),
    { ssr: false, loading: () => <LoadingSpinner /> },
);
```

Use `ssr: false` only for components that truly cannot SSR (browser-only APIs like `window.matchMedia`).

### Image Optimization

Use Next.js `<Image>` component from `next/image` for image rendering — provides lazy loading and layout shift prevention via explicit `width`/`height`. Check `unoptimized` in `app/next.config.js :: nextConfig`: when it is `true`, automatic format conversion (WebP/AVIF) and resizing are disabled and images are served as-is.

### ETag Caching

`makeAPIRequest` uses an LRU cache (2000 entries) for ETag-based GET request deduplication. You get this automatically when using typed requesters.

### Bundle Size

- Prefer tree-shakeable imports: `import { motion } from 'framer-motion'` over default imports.
- Check bundle size with `yarn --cwd app build` and inspect `.next/` build output.
- SVGs imported via `@svgr/webpack` become inline React components — acceptable for icons, not for large decorative images.

### Storybook

Storybook can run from a repo-root `.storybook/` project, while story source files remain in `app/components/**/*.stories.*`. Stories exist primarily in:

- `design-system/` components
- Some organisms: `Header`, `Footer`, `Sidebar` stories
- Stories follow `ComponentName.stories.tsx` naming

Stories are **not** required for all components but are expected for `design-system/` additions. Run: `yarn --cwd .storybook storybook`.
The `app` TypeScript program excludes `*.stories.*`; Storybook-specific runtime dependencies are owned by `.storybook/package.json`.

### Additional Media & UI Libraries

| Library                          | Usage                                                           | Files                                |
| -------------------------------- | --------------------------------------------------------------- | ------------------------------------ |
| `react-aria`                     | Accessibility primitives for `design-system/` Button, Select, Chip | `design-system/Button/Button.tsx`, etc. |
| `react-slick` + `slick-carousel` | Content carousels/sliders                                       | `FeatureCardSlider`, homepage        |
| `@react-pdf/renderer`            | PDF certificate generation                                      | Completion components                |
| `video.js` + `react-player`      | Video playback                                                  | `molecules/VideoPlayer/`        |
| `react-lite-youtube-embed`       | Lightweight YouTube embeds                                      | Various content pages                |
| `draft-js`                       | Rich text editing (submissions)                                 | `molecules/DraftViewer/`             |
| `@portabletext/react`            | Sanity CMS Portable Text rendering                              | Content display components           |

### React Rendering

- Avoid creating object/array literals inline in JSX props — use `useMemo` when needed.
- Memoize expensive computations with `useMemo`; memoize stable callback references passed to children with `useCallback`.
- Use `React.StrictMode` (enabled via `reactStrictMode: true` in `next.config.js`) — double-invocation in dev is intentional.

### Framer Motion

`framer-motion` is available for animations. Respect `prefers-reduced-motion`:

```tsx
import { useReducedMotion } from "framer-motion";

const prefersReducedMotion = useReducedMotion();
const variants = prefersReducedMotion
    ? {}
    : { initial: { opacity: 0 }, animate: { opacity: 1 } };
```

---

## Instrumentation

### Production Logger (`app/instrumentation.prod.ts :: register`)

```typescript
export async function register() {
    if (process.env.NEXT_RUNTIME === "nodejs") {
        if (["production", "staging"].includes(process.env.ENVIRONMENT ?? "")) {
            await require("pino");
            await require("next-logger"); // Replaces console.* with structured pino output
        }
        await import("./sentry.server.config");
    }
    if (process.env.NEXT_RUNTIME === "edge") {
        await import("./sentry.edge.config");
    }
}
```

**Never remove or restructure** — this is the Sentry + production logger bootstrap.

### Logger Config (`app/next-logger.config.js`)

Pino configuration consumed by `next-logger`:

```javascript
// Preserve this export structure
module.exports = {
    logger: {
        // Pino options
    },
};
```

### Client-Side Tracing (`app/instrumentation-client.prod.ts`)

- Exports `onRouterTransitionStart` — called by Next.js on every client-side route change.
- Responsible for Sentry performance tracing around route transitions.
- Guarded by `process.env.NODE_ENV` check — silent in test environment.

### Logging in Application Code

```typescript
// Server-side (SSR): structured logging via next-logger → pino
import logger from "next-logger";
logger.info({ userId, action: "content-viewed" }, "User viewed content");
logger.error({ err: error, contentId }, "Failed to fetch content");

// Client-side: Sentry for unhandled errors
import * as Sentry from "@sentry/nextjs";
Sentry.captureException(error, { extra: { contentId } });
```

---

## Package Scripts Reference

All scripts run from `app/` (`yarn --cwd app <script>` from repo root):

| Command          | Purpose                                                         | Notes                    |
| ---------------- | --------------------------------------------------------------- | ------------------------ |
| `dev`            | Dev server (bundle selection via `scripts/devBundlerSelect.js`) | Use Docker, not local    |
| `dev:rspack`     | Dev server with Rspack bundler                                  | `DEV_BUNDLER=rspack`     |
| `dev:turbopack`  | Dev server with Turbopack bundler                               | `DEV_BUNDLER=turbopack`  |
| `dev:webpack`    | Dev server with Webpack bundler                                 | `DEV_BUNDLER=webpack`    |
| `build`          | Production build (`next build`)                                 |                          |
| `lint`           | ESLint (flat config)                                            | Quality gate             |
| `type-check`     | TypeScript check via `app/package.json` script                  | Quality gate |
| `test`           | Jest with coverage                                              | Quality gate             |
| `test-no-report` | Jest without coverage report                                    | Faster for iteration     |
| `test:watch`     | Jest watch mode                                                 | Dev workflow             |
| `prettier`       | Format check                                                    |                          |
| `prettier:fix`   | Auto-format all files                                           |                          |
| `i18n-sync`      | Sync translations with English baseline                         | `i18next-locales-sync`   |
| `pre-commit`     | lint-staged (auto ESLint + Prettier)                            | Runs on git pre-commit   |

In this example, Storybook commands run from the repo-root `.storybook/` project:

- `yarn --cwd .storybook storybook`
- `yarn --cwd .storybook build-storybook`

**Dev bundler selection**: The `scripts/devBundlerSelect.js` script reads `DEV_BUNDLER` env var to choose between Webpack (default), Turbopack, or Rspack. Rspack uses an isolated `.next-rspack/` dist directory to avoid conflicts with the Docker container's `.next/`. Keep the `next-rspack` version in sync with `next` when upgrading.

---

## Adding New Features — Step-by-Step Workflow

### A. Adding a New Page

1. **Create the page file** in `app/pages/{route}/index.tsx` or `app/pages/{route}.tsx`.
2. **Add `getServerSideProps`** with `getAppPageProps`:

```tsx
export const getServerSideProps: GetServerSideProps = async ({
    req,
    params,
}) => {
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common", "my-new-page"],
    });
    // Fetch page-specific data
    const requester = new ApiRequester();
    await requester.setAuth(req.cookies, false);
    const { json, hasError } = await requester.getMyNewData(
        params?.id as string,
    );
    return {
        props: {
            ...appPageProps, // Spread initialState + i18n
            myData: hasError ? null : json,
        },
    };
};
```

3. **Type the page props** — extend `AppPageProps` from `app/types/AppPageProps.d.ts`:

```typescript
import type { AppPageProps } from "@/types/AppPageProps";

type MyNewPageProps = AppPageProps & {
    myData: MyDataType | null;
};
```

4. **Create the visual component** in `app/components/pages/my-new-page/MyNewPageComponent.tsx`.
5. **Add namespace JSON files** to `app/public/locales/{lang}/my-new-page.json` for all supported locales.
6. **Add route constant** to `app/const/routes.ts`.
7. **Run quality gates**: `yarn --cwd app lint && yarn --cwd app type-check && yarn --cwd app test`.

### B. Adding a New Component

1. **Decide layer**: is this an atom (no deps), molecule (composes atoms), or organism (feature-level)?
2. **Create folder and files**:

```
app/components/atoms/MyWidget/
├── MyWidget.tsx
├── MyWidget.module.scss   # Only if Tailwind can't handle it
└── index.ts               # export { MyWidget } from './MyWidget';
```

3. **Define props interface** in the component file above the component.
4. **Export as named export** (not default) from the main file.
5. **Write tests** as `MyWidget.spec.tsx` in the same folder (co-located, not in `__tests__/`).
6. **Check import direction** — atoms cannot import molecules/organisms.

### C. Adding a New API Method

1. **Identify the correct requester** (`ApiRequester`, `LegacyApiRequester`, or `CMSRequester`).
2. **Add typed method** to the requester class:

```typescript
// In app/api/apiRequester.ts :: ApiRequester
async getMyFeatureData(id: string): Promise<{ json: MyFeatureResponse; hasError: boolean; /* ... */ }> {
  return makeAPIRequest(
    methodGet,
    `${this.baseURL}/my-feature/${id}`,
    this.headers,
  );
}
```

3. **Add response type** to `app/types/`.
4. **Write tests** in `app/api/__tests__/apiRequester.myFeature.test.ts`.

### D. Adding a New Environment Variable

1. Add to all four `app/env/.[env].env` files (see Environment Configuration section).
2. Add to `app/env/env.d.ts :: EnvironmentVariables`.
3. Restart container: `docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs`.

---

## Common Pitfalls

Agents frequently get these wrong:

| Pitfall                                                                 | Root cause                             | Correct approach                                                            |
| ----------------------------------------------------------------------- | -------------------------------------- | --------------------------------------------------------------------------- |
| Adding API calls directly in `useEffect` with raw `fetch`               | Unfamiliarity with requester pattern   | Always extend `ApiRequester` or another typed requester                   |
| Duplicating `getAppPageProps` logic inline in `getServerSideProps`    | Not reading the existing page pattern  | Call `getAppPageProps` and spread its return value                        |
| Missing translation namespace in one locale                             | Forgetting the locale parity requirement    | Add to all locales + run translations.spec.ts                               |
| Importing atoms from organisms (reversed deps)                          | Unclear mental model of Atomic Design  | Check the import direction table before writing any import                  |
| Using `any` as props type                                               | Quick workaround                       | Define explicit interface; use `unknown` + type guard for dynamic data      |
| Hardcoding Tailwind colors not in the custom palette                    | Not reading tailwind.config.js first   | Check `app/tailwind.config.js :: module.exports.theme.extend.colors`        |
| Inventing a type-check binary instead of the package script | Assuming a compiler from memory | Use `yarn --cwd app type-check` on the active branch |
| Removing `@ts-nocheck` from `_app.tsx` without fixing downstream errors | Treating suppression as debt to clean  | Leave it unless you're fixing all the type errors it suppresses             |
| Using `PUBLIC_` instead of `NEXT_PUBLIC_` as env var prefix             | Coming from other frameworks           | Next.js requires `NEXT_PUBLIC_` specifically                                |
| Importing from `components/pages/` in an organism                       | Layer confusion                        | `components/pages/` components belong to page-level routes only             |
| Calling `docker compose down` to restart frontend                       | Over-cautious teardown                 | Use `up -d --build --no-deps nextjs` to rebuild only the frontend container |
| Adding a component to the wrong Atomic Design tier                      | Not checking existing components first | Search `components/atoms/`, `molecules/`, `organisms/` before creating new  |

---

## Required Conventions

### Do

- Use `getAppPageProps` for every SSR page's server-side context and translation seeding.
- Extend `ApiRequester` (or `LegacyApiRequester`/`CMSRequester`) for all API calls; never bypass with raw `fetch`.
- Follow Atomic Design layering: `atoms → molecules → organisms`; never invert dependencies.
- Type all component props with explicit TypeScript interfaces; never use `any`.
- Use `clsx()` for all conditional Tailwind class merging.
- Keep cookie access server-only (middleware and `getServerSideProps`); use `cookies-next/client` or `js-cookie` only in browser code.
- Treat `AppContext` as request-seeded, read-only state; use `ProgressContextProvider` for client-side mutations.
- Add environment vars to all four `app/env/.[env].env` files; type in `env.d.ts`; use `NEXT_PUBLIC_` for browser-visible vars.
- Ensure translation namespaces exist in all supported locales; run `translations.spec.ts` before merge.
- Preserve all `app/instrumentation*.ts` files: `next-logger` + Sentry integration is mandatory.
- Extend `tailwind.config.js` tokens for new colors/spacing; never hardcode design values in components.
- Run all three quality gates before merge: `lint`, `type-check`, `test`.

### Don't

- Don't use ad-hoc `fetch()` in pages or components; always use typed requesters.
- Don't place business logic in `atoms/` or `molecules/` — defer to `organisms/` or page containers.
- Don't import molecules or organisms from inside `atoms/`.
- Don't mutate `AppContext` — it's immutable; use `ProgressContextProvider` or local state.
- Don't store secrets in `NEXT_PUBLIC_*` environment variables.
- Don't add translation keys to one locale only.
- Don't add global styles to component files; keep them in `app/styles/globals.scss`.
- Don't run `docker compose down` just to restart the frontend; stop/rebuild only `nextjs`.
- Don't use arbitrary Tailwind values (`bg-[#abc]`) when a design token exists.
- Don't widen the middleware matcher to include excluded static/API paths.
- Don't remove or restructure `instrumentation.prod.ts :: register` — it bootstraps production logging.
- Don't use default exports for library components (only Next.js pages require `export default`).
- Don't call a compiler binary directly for type-checking; use `yarn --cwd app type-check`, which selects the version pinned on the active branch.

---

## Verification Checklist

- [ ] Does every SSR page use `getAppPageProps`?
- [ ] Are all API calls routed through typed requesters (`ApiRequester`, etc.)?
- [ ] Do components follow Atomic Design layering (no inverted imports)?
- [ ] Are all new component props typed explicitly (no `any`)?
- [ ] Are Tailwind classes merged via `clsx()`?
- [ ] Are design tokens extended in `tailwind.config.js`, not hardcoded inline?
- [ ] Are global styles confined to `app/styles/globals.scss`?
- [ ] Do cookies follow server/client split (middleware/SSR vs `cookies-next/client`/`js-cookie`)?
- [ ] Does middleware preserve all `config.matcher` exclusions?
- [ ] Are environment vars added to all four `app/env/.[env].env` files and typed in `env.d.ts`?
- [ ] Do new browser-visible vars use `NEXT_PUBLIC_` prefix?
- [ ] Do all new translation namespaces exist in all supported locales?
- [ ] Do `instrumentation*.ts` files preserve `next-logger` + Sentry contracts?
- [ ] Have all three quality gates passed: `lint`, `type-check`, `test`?
- [ ] Have translation parity tests passed: `test -- testing/translations.spec.ts`?

### Practical Verification Commands

```bash
# From repository root
yarn --cwd app lint
yarn --cwd app type-check
yarn --cwd app test -- --runInBand
yarn --cwd app test -- testing/translations.spec.ts

# Structural invariants
test -f app/api/apiRequester.ts && echo "✅ apiRequester exists"
test -f app/api/requester.ts && echo "✅ requester transport exists"
test -d app/components/atoms && test -d app/components/molecules && test -d app/components/organisms && echo "✅ Atomic component layers exist"
test -f app/utils/pages/getAppPageProps.ts && echo "✅ SSR seeding utility exists"
grep -q "next-logger" app/instrumentation.prod.ts && echo "✅ next-logger in prod instrumentation"
grep -q "NEXT_PUBLIC_" app/env/.localdevelopment.env && echo "✅ env vars use NEXT_PUBLIC_ prefix"
```

---

## Rollback Plan

If changes break frontend behavior:

1. Identify the broken symbol anchor from the **Example source of truth anchors** table at the top of this file.
2. Revert changes with `git restore <path>` (targeted) — do not use `git reset --hard` without explicit user request.
3. Re-verify core symbols exist and are structurally intact:
    - `app/api/apiRequester.ts :: ApiRequester`
    - `app/middleware.ts :: middleware`
    - `app/utils/pages/getAppPageProps.ts :: getAppPageProps`
    - `app/utils/appContext/AppContext.ts :: AppContextValues`
    - `app/instrumentation.prod.ts :: register`
    - `app/tailwind.config.js :: module.exports`
4. Run quality gates: `yarn --cwd app lint && yarn --cwd app type-check && yarn --cwd app test`.
5. Verify local dev: `docker compose -f docker-compose.dev.yml up -d --build --no-deps nextjs`.
6. Check the affected routes at the configured local URL.

---

## Change and Maintenance Metadata

- Update the `Last verified` comment on every substantive edit.
- **Update expectations**: Update this file when:
    - Next.js or React major version changes.
    - Component architecture or routing paradigm shifts (App Router migration progress, Atomic Design changes).
    - Auth/middleware flow changes (identity provider updates, cookie structure changes).
    - Instrumentation/logging framework changes (Sentry, `next-logger`, pino versions).
    - Design system tokens or Tailwind config significantly expanded (`tailwind.config.js` additions).
    - State management changes (context additions, `AppContextValues` shape changes).
    - i18n namespace structure or locale coverage changes (`next-i18next.config.js`).
    - New requesters added to `app/api/`.
    - New custom hooks added to `app/hooks/`.
- **Owners**: Frontend engineers (component architecture, styling, state management); DevOps/SRE (instrumentation, monitoring).
