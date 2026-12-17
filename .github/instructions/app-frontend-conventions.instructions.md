---
description: Comprehensive naming conventions, file placement rules, import patterns, code organisation standards, and coding conventions for agents working in app/. Complements app-frontend.instructions.md (which covers architecture and runtime behaviour) without repeating it.
applyTo: "app/**/*.ts, app/**/*.tsx, app/**/*.js, app/**/*.jsx, app/**/*.scss, app/**/*.css"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# App frontend conventions

## Purpose

Conventions reference for agents working under `app/`. Covers **where code goes**, **how it is named**, **how it is typed**, and **how to wire it up** — so agents never fall back to their trained defaults and always follow the project's actual patterns.

For runtime behaviour (requesters, context seeding, auth flow, instrumentation), see `app-frontend.instructions.md`. When both files apply, this one governs naming and structure; the other governs behaviour.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

## Scope

- **In scope**: `app/pages/`, `app/components/`, `app/utils/`, `app/api/`, `app/hooks/`, `app/const/`, `app/types/`, `app/data/`, `app/styles/`, `app/env/`, `app/sanity/`, `app/testing/`, `app/server/`.
- **Out of scope**: `backend/`, `e2e/`, `infrastructure/`, `.github/`.
- **Relationship**: This file (`app-frontend-conventions.instructions.md`) covers naming conventions, file placement, import patterns, and code organisation. `app-frontend.instructions.md` covers runtime behaviour, task playbooks, and architecture decisions. Agents working in `app/` should read **both** files: use this one to answer "where does it go and what is it called?"; use `app-frontend.instructions.md` to answer "how does it behave at runtime?".

---

## 1. Directory Structure and File Placement

### Top-level `app/` layout

```
app/
├── api/            Typed HTTP requesters only — never ad-hoc fetch calls
├── app/            App Router — sitemap exports and XML route handlers only
├── components/     React component library (atomic design + extras)
├── const/          Shared constants (routes, locales, regex, theme, urls)
├── data/           Data-fetching helpers and content structure definitions
├── env/            Typed environment config (committed env files + env.d.ts)
├── hooks/          Custom React hooks (bare hooks; not context-bound)
├── pages/          Pages Router — ALL user-facing pages + API routes
├── public/         Static assets: images, i18n locale files
├── sanity/         Sanity CMS config and portable-text components
├── scripts/        Dev tooling scripts (not imported by app code)
├── server/         Server-only utilities (not imported by browser code)
├── styles/         Global SCSS + CSS (no component-scoped styles here)
├── testing/        Jest setup, test utilities, translation parity spec
├── types/          TypeScript type/interface declarations (domain models)
└── utils/          Shared utilities, organised in domain subfolders
```


### Where new files go — rules

| What you are creating          | Where it goes                                |
| ------------------------------ | -------------------------------------------- |
| API endpoint method            | Add to the existing requester in `app/api/`  |
| New page                       | `app/pages/<route>/index.tsx` (Pages Router) |
| Primitive visual component     | `app/components/atoms/<ComponentName>/`      |
| Composed interaction block     | `app/components/molecules/<ComponentName>/`  |
| Feature-level composite        | `app/components/organisms/<ComponentName>/`  |
| Page layout structure          | `app/components/templates/<Name>/`           |
| Page-specific wiring component | `app/components/pages/<domain>/`             |
| Custom hook                    | `app/hooks/use<Name>.ts`                     |
| Shared utility                 | `app/utils/<domain>/<utilityName>.ts`        |
| Domain type/interface          | `app/types/<DomainName>.d.ts`                |
| Route constant                 | `app/const/routes.ts`                        |
| Locale/regex/theme constant    | `app/const/<topic>.ts`                       |
| Translation string             | `app/public/locales/<lang>/<namespace>.json` |

**Do NOT** create files directly in `app/` root unless they are Next.js config files (`instrumentation*.ts`, `middleware.ts`, `next.config.js`, etc.).
Do not add `page.tsx`, `layout.tsx`, or client/server component files under
`app/app/`; that tree is reserved for sitemap generation until the router
architecture changes.

### Folder and file naming

| Concern          | Convention                           | Examples                                   |
| ---------------- | ------------------------------------ | ------------------------------------------ |
| Component folder | `PascalCase/`                        | `Button/`, `Header/`, `ContentOutline/`    |
| Component file   | `PascalCase.tsx` matching folder     | `Button.tsx`, `Header.tsx`                 |
| Hook file        | `useCamelCase.ts`                    | `useMediaQuery.ts`, `useTailwindTheme.ts`  |
| Utility file     | `camelCase.ts`                       | `getAppPageProps.ts`, `getApiUrl.ts`     |
| Type file        | `PascalCase.d.ts` or `PascalCase.ts` | `ContentDetail.d.ts`, `ContentType.ts`     |
| Constant file    | `camelCase.ts`                       | `locales.ts`, `routes.ts`                  |
| SCSS module      | `ComponentName.module.scss`          | `Header.module.scss`                       |
| Test file        | `ComponentName.spec.tsx`             | `FeaturedCollections.spec.tsx`                |
| Env files        | `.[env].env`                         | `.localdevelopment.env`, `.production.env` |
| SVG files        | `kebab-case.svg`                     | `icon-search.svg`                          |

---

## 2. Component Organisation (Atomic Design)

```
Page/getServerSideProps
  └─ Templates   (layout structure only — no data, no context)
     └─ Organisms (feature-level; data-aware; uses AppContext/ProgressContext)
        └─ Molecules (interaction blocks; local state only)
           └─ Atoms (primitive; stateless; no business logic)

components/pages/   (page-specific visual components — used by pages/, not nested)
components/design-system/  (design-system components; treat as atoms/molecules)
```


### Layer responsibilities

| Layer         | Folder                       | Purpose                         | May fetch data? | May read context?      |
| ------------- | ---------------------------- | ------------------------------- | --------------- | ---------------------- |
| `atoms/`      | `app/components/atoms/`      | Primitive visual primitives     | Never           | Theme/a11y only        |
| `molecules/`  | `app/components/molecules/`  | Composed interaction blocks     | Scoped only     | No feature context     |
| `organisms/`  | `app/components/organisms/`  | Feature-level composites        | Yes             | AppContext, Progress |
| `templates/`  | `app/components/templates/`  | Page layout structure           | Never           | Never                  |
| `pages/`      | `app/components/pages/`      | Page-specific visual components | Via props only  | As needed              |
| `design-system/` | `app/components/design-system/` | Internal design system          | Never           | Never                  |

### Import direction — always downward

```
✅ organisms   → molecules, atoms, design-system
✅ molecules   → atoms, design-system
✅ atoms       → nothing from components/
✅ templates   → atoms, molecules (not organisms)
✅ pages/Comp  → organisms, molecules, atoms
❌ atoms       → molecules     ← bug
❌ molecules   → organisms     ← bug
❌ atoms       → organisms     ← bug
```

### Component file structure

Each component lives in its own PascalCase folder:

```
components/atoms/Button/
├── Button.tsx            Component implementation (required)
├── Button.types.ts       Shared type definitions (optional)
├── Button.spec.tsx       Co-located test (optional)
├── Button.module.scss    Scoped styles (only when Tailwind can't express it)
└── index.ts              Barrel re-export (optional — see below)
```


### Barrel files (`index.ts`)

Barrel files are **not universal**. In this example they exist in:

- All `design-system/` components — default exports
- Most `organisms/` — named re-exports
- Some `atoms/`
- Some `templates/`
- Rarely in `molecules/`

Before adding a barrel file, check whether sibling components in the same layer have one.

---

## 3. TypeScript Conventions

### `interface` vs `type`

```typescript
// ✅ interface — for object shapes and component props
interface ButtonProps {
    theme?: ButtonTheme;
    isLoading?: boolean;
    className?: string;
}

// ✅ type — for unions, intersections, and mapped types
type ProgressStatus = "not_started" | "in_progress" | "completed";
type ContentPreview = { id: string; title: string };

// ✅ enum — for multi-variant constants used in component logic
export enum ButtonTheme {
    Primary,
    Secondary,
    None,
}
```


### Prop type naming

All component props interfaces use the `[ComponentName]Props` pattern:

```typescript
interface ButtonProps { ... }    // app/components/atoms/Button/Button.tsx :: ButtonProps
interface HeaderProps { ... }
interface AppContextValues { ... }   // Exception: context shapes use descriptive names
```

### Generics

Use generics when a function or component handles multiple shapes without losing type information. Do not use `any` as a substitute for generics.

### `any` is prohibited

```typescript
// ❌ Wrong
const handleResponse = (data: any) => { ... };

// ✅ Correct
const handleResponse = (data: unknown) => {
  if (isSomeShape(data)) { ... }  // type guard
};
```

TypeScript `strict: true` is enabled (`app/tsconfig.json`). `noUnusedParameters: true` — every function parameter must be used or prefixed with `_`.

### Named exports are the dominant pattern

```typescript
// ✅ Named export — atoms, molecules, organisms, utils, hooks, types
export const Button: FC<ButtonProps> = ({ ... }) => { ... };
export enum ButtonTheme { ... }

// ✅ Default export — page components only (Next.js requirement)
export default function ArticlePage({ ... }: ArticlePageProps) { ... }

// ✅ Default export — some hooks
export default useMediaQuery;

// ❌ Default export for a component (non-page)
export default function Button() { ... }
```

### File-level type exports

- Domain models live in `app/types/` as single-domain `.d.ts` files: `app/types/ContentDetail.d.ts`, `app/types/UserContentProgress.d.ts`.
- Component-specific prop interfaces are inline in the component file above the component.
- Constants with type implications live in `app/const/`: `app/const/locales.ts`, `app/const/routes.ts`.
- Sanity-generated types live in `app/sanity.types.ts` — **do not edit** this file manually.
- Environment typings live in `app/env/env.d.ts :: EnvironmentVariables`.

---

## 4. Import Conventions

### Path aliases — use these, never relative cross-directory imports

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

Additional bare aliases exist for specific deep paths (`data/SidebarItems`, `server/refreshUserSessionWithRequest`, etc.) — see `app/tsconfig.json :: paths` for the full list.

```typescript
// ✅ Always use path aliases
import { Button } from "@/components/atoms/Button/Button";
import { useAppContext } from "@/utils/appContext/useAppContext";
import { ApiRequester } from "@/api/apiRequester";

// ❌ Never use relative cross-directory paths from components/ to utils/
import { useAppContext } from "../../utils/appContext/useAppContext";
```

### Import ordering

Prettier (`app/.prettierrc.json` via `@trivago/prettier-plugin-sort-imports`) enforces this order (blank line between groups):

```typescript
// 1. React and framework
import React, { FC, useState } from "react";
import { GetServerSideProps } from "next";
import { useTranslation } from "next-i18next";

// 2. Third-party libraries
import clsx from "clsx";
import { motion } from "framer-motion";

// 3. Internal — @/components
import { Button } from "@/components/atoms/Button/Button";

// 4. Internal — @/utils
import { useAppContext } from "@/utils/appContext/useAppContext";

// 5. Internal — @/api
import { ApiRequester } from "@/api/apiRequester";

// 6. Internal — @/hooks, @/const, @/types, @/sanity
import { routes } from "@/const/routes";
import type { ContentDetail } from "@/types/ContentDetail";

// 7. Assets (SVGs, images) via @/public
import SearchIcon from "@/public/images/icons/icon-search.svg";

// 8. Relative — SCSS modules only (same-directory)
import styles from "./Component.module.scss";
```

Prettier runs automatically via lint-staged on pre-commit (`app/.lintstagedrc.js`).

> **Note**: Exact ordering is enforced automatically by Prettier/ESLint — the groups listed above are conceptual; final order is controlled by `app/.prettierrc.json` import order configuration.

### Named vs default exports

Each import style must match the export style:

```typescript
// Named export — import with braces
import { Button, ButtonTheme } from "@/components/atoms/Button/Button";

// Default export — import without braces (page components, some hooks)
import ArticlePage from "pages/article/[articleSlug]";
import useMediaQuery from "@/hooks/useMediaQuery";
```

---

## 5. API and Data Fetching Patterns

Three typed requesters handle all backend communication. Never call `fetch` directly in pages or components.

| Requester              | File                              | Use for                                          |
| ---------------------- | --------------------------------- | ------------------------------------------------ |
| `ApiRequester`       | `app/api/apiRequester.ts`       | Application API — courses, users, progress    |
| `LegacyApiRequester` | `app/api/legacyApiRequester.ts` | Legacy API — older endpoints, media upload |
| `CMSRequester`         | `app/api/cmsRequester.ts`         | Sanity CMS content                               |

**Transport layer** (`app/api/requester.ts :: makeAPIRequest`): centralized auth, ETag LRU cache (2000 entries), timeouts, normalized response shape. Never call `makeAPIRequest` directly — always go through a requester method.

### Usage pattern

```typescript
// SSR (getServerSideProps) — pass server-side cookies
const requester = new ApiRequester();
await requester.setAuth(req.cookies, false); // false = auth optional
const { json, hasError, status } = await requester.getHomepageContent();
if (hasError) {
    /* handle gracefully */
}

// Required auth — throws ErrorAuthTokenRequired if no valid token
await requester.setAuth(req.cookies, true);

// Client-side — cookies provided by browser
const requester = new ApiRequester();
await requester.setAuth(getCookies(), false);
```

**Always check `hasError` before using `json`** — the response shape is `{ json, ok, status, statusText, hasError, error?, blob? }`.

### `ErrorAuthTokenRequired`

Thrown by `setAuth(cookies, true)` when no valid token exists. Catch in `getServerSideProps` to redirect:

```typescript
// app/api/apiRequester.ts :: ErrorAuthTokenRequired
try {
    await requester.setAuth(req.cookies, true);
} catch (e) {
    if (e === ErrorAuthTokenRequired) {
        return { redirect: { destination: "/auth/login", permanent: false } };
    }
    throw e;
}
```

### SSR vs client fetching

```typescript
// Prefer SSR: fetch in getServerSideProps; pass data as page props
export const getServerSideProps: GetServerSideProps = async ({ req }) => {
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common", "article"],
    });
    const requester = new ApiRequester();
    await requester.setAuth(req.cookies, false);
    const { json, hasError } = await requester.getArticle(slug);
    return { props: { ...appPageProps, article: hasError ? null : json } };
};

// Client fetching: only in event handlers or useEffect (not at render-time)
const handleEnroll = async () => {
    const requester = new ApiRequester();
    await requester.setAuth(getCookies(), true);
    const result = await requester.enrollUser(courseId);
};
```


---

## 6. State Management and Context

Three global contexts are mounted in `app/pages/_app.tsx :: MyApp`:

| Context                   | File                                                     | Shape                                                | Mutability                |
| ------------------------- | -------------------------------------------------------- | ---------------------------------------------------- | ------------------------- |
| `AppContext`            | `app/utils/appContext/AppContext.ts`                 | locale, language, location, host, user, ianaTimezone | Immutable (SSR-seeded)    |
| `LoginContext`            | `app/utils/context/progress/LoginContext.tsx`            | openLoginDialog, isReg flags                         | Mutable (client UI only)  |
| `ProgressContextProvider` | `app/utils/context/progress/ProgressContextProvider.tsx` | progressMap, store/delete functions                  | Mutable (client progress) |

### Consuming contexts

```typescript
// Read-only request state
import { useAppContext } from "@/utils/appContext/useAppContext";
const { user, locale, ianaTimezone } = useAppContext();

// Content progress
import { useProgress } from "@/utils/context/progress/useProgress";
const { progressMap, storeProgress } = useProgress();
```

**AppContext is immutable** — never add mutable interactive state to it. It holds only request-seeded read-only values.

### Feature-scoped contexts

When a feature needs shared state but not a global context, create a scoped `Context` + `Provider` wrapping only that subtree. Do NOT mount it in `_app.tsx`. Examples:

- `app/components/templates/ArticleContent/contexts/SubmissionContext.tsx :: SubmissionContext`
- `app/components/molecules/FileUploadInput/FileUploadsContext.tsx :: FileUploadsContext`
- `app/components/molecules/DraftViewer/contentContext.ts :: ContentContext`

### When to use what

| Need                                    | Solution                                                      |
| --------------------------------------- | ------------------------------------------------------------- |
| Locale, user info, timezone (read-only) | `useAppContext()`                                           |
| Content progress (read + write)         | `useProgress()`                                               |
| Login/registration dialog state         | `useContext(LoginContext)`                                    |
| Local component state                   | `useState`, `useReducer`                                      |
| Server-shared state (new page-level)    | Add to `AppContextValues` and seed in `getAppPageProps`   |
| Feature-scoped mutable state            | New `Context` + `Provider` wrapping only the relevant subtree |

### Custom hooks

All custom hooks live in `app/hooks/`. Name files `useCamelCase.ts` and always start function names with `use`.

```typescript
// app/hooks/useMediaQuery.ts :: useMediaQuery
const useMediaQuery = (query: string): boolean => {
    const [matches, setMatches] = useState(false);
    useEffect(() => {
        const media = window.matchMedia(query);
        setMatches(media.matches);
        const listener = () => setMatches(media.matches);
        window.addEventListener("resize", listener);
        return () => window.removeEventListener("resize", listener); // Always clean up
    }, [query]);
    return matches;
};
export default useMediaQuery;
```

Rules: always clean up effects; never call hooks conditionally; access `window` only inside `useEffect` to avoid SSR crashes.


---

## 7. Styling Conventions

### Tailwind — utility-first (primary tool)

- All class names must use tokens defined in `app/tailwind.config.js :: module.exports` — never arbitrary values like `bg-[#abc123]`.
- Responsive prefix order: `base → sm → md → lg → xl` (breakpoints: 480, 744, 1024, 1440 px).
- Use `dark:` prefix for dark mode (toggled via `dark` class on a parent).
- Canonical color tokens: `blue.*`, `grey.*` (note: **grey** not gray), `primary.*`, `accent.*`, `error.*`, `success.*`.
- Typography scale: `xxs` through `9xl` — use defined names, not arbitrary `text-[...]`.
- Always use `clsx()` for conditional classes — never string concatenation.

```tsx
import clsx from "clsx";
import styles from "./Component.module.scss";

<div
    className={clsx(
        "flex items-center gap-4",
        { "opacity-50 cursor-not-allowed": disabled },
        styles.customLayout, // SCSS module class
        className, // parent override always last
    )}
/>;
```


### SCSS modules — component-scoped

Use SCSS modules only when Tailwind cannot express the style (complex selectors, pseudoelements, parent/sibling targeting, custom keyframes):

```tsx
// Button.module.scss — co-located with the component
import styles from "./Button.module.scss";
<button className={clsx("base-classes", styles.buttonShape)} />;
```

File name must match the component: `ComponentName.module.scss`.

### Global styles

**File**: `app/styles/globals.scss` — Tailwind directives (`@tailwind base/components/utilities`), CSS resets, `@fontsource/inter` import, shared animation keyframes, utility overrides only. Never add component-specific rules here.

### CSS-in-JS

A CSS-in-JS dependency in `package.json` does not prove that the project uses it. Check source imports, and use Tailwind + SCSS modules when those are the surrounding convention.

### Do NOT use inline styles

```tsx
// ❌ Wrong — static value belongs in Tailwind
<div style={{ marginTop: '16px' }}>

// ✅ Correct
<div className="mt-4">

// ✅ Inline styles are acceptable only for dynamic JS calculations
<div style={{ width: `${dynamicWidth}px` }}>
```

---

## 8. Authentication Patterns

All auth logic is centralized. Never implement custom token handling.

### Middleware (`app/middleware.ts :: middleware`)

Runs on every request except excluded paths: `api`, `_next/static`, `_next/image`, `images`, `favicon.ico`.

Responsibilities:

1. Language normalization: reads `APP_LANG` cookie; derives from `Accept-Language` header if missing.
2. JWT refresh: reads `session` + `auth` cookies; calls `server/refreshUserSessionWithRequest :: refreshUserSession` if near expiry.
3. Failed refresh: clears cookies; redirects to identity provider login only for routes that require a session.

Never widen `config.matcher` or add custom JWT refresh logic in pages/components.

### Requester auth

```typescript
// Required auth
await requester.setAuth(req.cookies, true); // throws ErrorAuthTokenRequired if no token

// Optional auth — proceeds without auth (public endpoints)
await requester.setAuth(req.cookies, false);
```

### What NOT to do

- Do not access `session` or `auth` cookies directly in pages/components.
- Do not call `refreshUserSession` outside of middleware.
- Do not roll custom JWT parsing — use `app/utils/auth/jwt.ts :: isJWTActive`.


---

## 9. Internationalisation (i18n) / Translations

### Configuration

**File**: `app/next-i18next.config.js` lists the supported locales and the default. In this example, built-in locale detection is disabled and the `APP_LANG` cookie drives the locale.

### Translation files

```
app/public/locales/
├── en/
│   ├── common.json        # Always auto-loaded by getAppPageProps
│   ├── article.json
│   ├── survey.json
│   └── ...
├── zh-cn/                 # Same namespace files must exist in ALL locales
│   ├── common.json
│   └── ...
└── ... (fr, de, es, ja, ko, ru, pt)
```

**The `common` namespace is auto-loaded** by `getAppPageProps`. Additional namespaces are passed via the `translations` argument.

### SSR pattern

```typescript
// In getServerSideProps
const appPageProps = await getAppPageProps({
  req,
  translations: ['article', 'survey'],  // common is always included automatically
});
return { props: { ...appPageProps } };

// In component
import { useTranslation } from 'next-i18next';
const { t } = useTranslation('article');
<h1>{t('pageTitle')}</h1>
```

### Adding translations

1. Add the key-value pair to `app/public/locales/en/{namespace}.json`.
2. Add the **same key** to **all** other language files immediately.
3. Run `yarn --cwd app test -- testing/translations.spec.ts` to verify parity before merge.
4. For a new namespace, create files in every language folder.

**Do NOT hardcode user-facing strings** — every visible string must come from a translation key.


---

## 10. Environment Variables

### File structure

```
app/env/
├── .localdevelopment.env  Local dev with Docker
├── .development.env       Development
├── .staging.env           Staging
├── .production.env        Production
└── env.d.ts               TypeScript interface — EnvironmentVariables
```

Selection is driven by `APP_ENV` at build/dev time via `app/next.config.js`.

### Naming rules

- **Browser-visible**: prefix with `NEXT_PUBLIC_`. Next.js inlines these at build time.
- **Server-only**: no prefix — they are `undefined` in the browser. Do not expose secrets here.
- **`env.d.ts` uses the name WITHOUT `NEXT_PUBLIC_`** — the interface represents the logical variable name.

### Adding a new variable

1. Add to ALL four `app/env/.[env].env` files with the `NEXT_PUBLIC_` prefix if browser-visible.
2. Add to `app/env/env.d.ts :: EnvironmentVariables` **without** the `NEXT_PUBLIC_` prefix.
3. Access in code as `process.env.NEXT_PUBLIC_<NAME>` (browser) or `process.env.<NAME>` (server-only).
4. Restart the Next.js container — hot-reload does not pick up new variable names.

**Never put secrets** (API keys, tokens) in `NEXT_PUBLIC_*` variables — they appear in the browser bundle.


---

## 11. Routing and Navigation

### Pages Router is primary

All user-facing pages live in `app/pages/` using the Next.js Pages Router. The `app/app/` directory is used **only** for sitemaps — never add user-facing pages there without architecture alignment.

### Route constants

Use `app/const/routes.ts` for all route paths. Never hardcode path strings in components or pages.

### Dynamic route segments

- Single segment: `[slug]` — `pages/article/[articleSlug]/index.tsx`
- Nested segments: `[contentType]/[contentSlug]` — `pages/[contentType]/[contentSlug]/index.tsx`
- Catch-all: `[...index]` — `pages/api/path/[...index].ts`

### Link component

Import `Link` from `next/link` for client-side navigation. Do not use `<a>` tags for internal routes.

### Example rewrites (`app/next.config.js :: rewrites`)

| Source                 | Destination        |
| ---------------------- | ------------------ |
| `/legacy-app/:path*`        | `/:path*`          |
| `/article-v2/:path*` | `/article/:path*` |

These rewrites exist for legacy URL compatibility — do not remove or modify without reviewing downstream impact.


---

## 12. Error Handling

### API error pattern

```typescript
const { json, hasError, status, error } = await requester.getData(id);
if (hasError) {
    console.error("Failed to fetch data:", status, error);
    setErrorState(true);
    return;
}
// Safe to type-assert after confirming !hasError
const content = json as ContentDetail;
```

**Never expose raw error messages to the UI** — show a user-friendly fallback.

### `_error.tsx`

Custom error page: `app/pages/_error.tsx`. Handles unhandled exceptions and 4xx/5xx responses. Do not duplicate error display logic outside this page.

### Sentry instrumentation

- Production bootstrap: `app/instrumentation.prod.ts :: register` — do not modify.
- Client-side error capture: `app/instrumentation-client.prod.ts :: onRouterTransitionStart`.
- Use `Sentry.captureException(error)` only in catch blocks where automatic capture is insufficient.
- Never hardcode the Sentry DSN — use `process.env.NEXT_PUBLIC_SENTRY_DSN`.


---

## 13. Testing

### Framework

- Jest with the `next/jest` preset — `app/jest.config.js`.
- Environment: `jest-environment-jsdom`.
- Setup file: `app/testing/jest.setup.js` — includes `@testing-library/jest-dom` matchers.
- Path aliases mirrored automatically in `moduleNameMapper`.

### Test file convention

```
app/components/organisms/FeaturedCollections/FeaturedCollections.spec.tsx  ← co-located
app/utils/url/getAppUrl.spec.ts                                    ← co-located
app/testing/translations.spec.ts                                     ← always run before merge
```

**Co-locate using `.spec.{ts,tsx}` files** in the same directory as the source. Use `__tests__/` subdirectories only when there is already a pre-existing one (e.g., `app/api/__tests__/`).

### Testing pattern

```tsx
// Simple component test
import { render, screen } from "@testing-library/react";
import { Button } from "@/components/atoms/Button/Button";

describe("Button", () => {
    it("renders children", () => {
        render(<Button>Click</Button>);
        expect(
            screen.getByRole("button", { name: /click/i }),
        ).toBeInTheDocument();
    });
});

// Context-dependent component
import { renderWithAppContext } from "@/testing/utils";
renderWithAppContext(<Header />, { user: { name: "Test" }, locale: "en" });
```

### Translation parity (always run before merge)

```bash
yarn --cwd app test -- testing/translations.spec.ts
```

### Mocking

Add new shared library mocks to `app/__mocks__/` (auto-resolved by Jest), not inline `jest.mock()` repeated across files.

### Quality gate commands

```bash
yarn --cwd app lint                                   # ESLint
yarn --cwd app type-check                            # type-check script (see app/package.json)
yarn --cwd app test                                  # All tests + coverage
yarn --cwd app test -- testing/translations.spec.ts  # i18n parity
```

### What to test

| Target     | Test focus                                            |
| ---------- | ----------------------------------------------------- |
| Atoms      | Render with props; class/variant logic                |
| Molecules  | User interaction; local state transitions             |
| Organisms  | Data flow; context consumption; sub-component calls   |
| Requesters | Request construction; auth header; error branch; ETag |
| Utilities  | Input/output; null/undefined edge cases               |
| Hooks      | Effect cleanup; state transitions                     |

Do not test Tailwind class strings or third-party library internals.


---

## 14. Code Quality Rules

### File size

Keep component and utility files under **~500 lines**. If a file grows beyond that, split it into smaller cohesive units and improve test coverage while doing so.

### TypeScript strictness

- `strict: true` in `app/tsconfig.json` — all strict flags are on.
- `noUnusedParameters: true` — prefix unused parameters with `_`.
- Never use `// @ts-ignore` or `// @ts-expect-error` without a comment explaining why.
- Do not add new `@ts-nocheck` suppressions in production code. Retire existing
  ones only with focused type fixes and `yarn --cwd app type-check`.

### Single responsibility

One component, one concern. Each file should have one clear reason to change.

### No workarounds

Every implementation must be a full, long-term solution. No hacks, shims, or compatibility patches. If a proper solution requires backend changes or architecture decisions, surface that — do not work around it.

### Prettier formatting

- Follow `app/.prettierrc.json` for quotes, indentation, and semicolons.
- Check whether a pre-commit hook runs the formatter through lint-staged.
- Manually: `yarn --cwd app prettier:fix`.


---

## 15. Common Pitfalls to Avoid

| Pitfall                                         | Correct approach                                                        |
| ----------------------------------------------- | ----------------------------------------------------------------------- |
| Ad-hoc `fetch()` in pages/components            | Add a method to the appropriate requester in `app/api/`                 |
| `atoms` importing `molecules` or `organisms`    | Keep imports strictly downward in the atomic layering                   |
| New colors/spacing hardcoded in className       | Extend tokens in `app/tailwind.config.js` first                         |
| Global CSS in component files                   | Keep in `app/styles/globals.scss` only                                  |
| Inline styles for static values                 | Use Tailwind classes                                                    |
| Custom JWT refresh in pages/components          | Rely on `app/middleware.ts :: middleware` and `ApiRequester.setAuth`  |
| Adding an env var to only one env file          | Add to all four `app/env/.[env].env` files + `env.d.ts`                 |
| Translation key in one locale only              | Add to every language; run translations.spec.ts                        |
| Hardcoded route strings                         | Use `app/const/routes.ts`                                               |
| Adding a page to `app/app/`                     | Use Pages Router (`app/pages/`); App Router is sitemap-support only     |
| Using `styled-components`                       | Use Tailwind + SCSS modules                                             |
| Accessing `session`/`auth` cookies directly in pages | Leave cookie handling to middleware and requester auth                  |
| Using `any` instead of a type guard             | Use `unknown` + type guard, or define a proper interface                |
| Reading `window.*` during render (SSR crash)    | Access browser APIs only inside `useEffect`                             |
| Skipping `hasError` check before using `json`   | Always check `hasError` before consuming API response `json`            |
| Extending `AppContext` with mutable state     | `AppContext` is immutable; use `useState` or a scoped context instead |


---

## 16. Verification Checklist

Run these checks to confirm you are following the conventions in this file.

```bash
# 1. Formatting matches the project's Prettier config
yarn --cwd app prettier

# 2. TypeScript type-check passes with zero errors
yarn --cwd app type-check

# 3. Translation parity passes
yarn --cwd app test -- testing/translations.spec.ts

# 4. No ad-hoc fetch() calls directly in pages/ (should use requesters)
grep -rn 'fetch(' app/pages/ --include='*.ts' --include='*.tsx'
# Expected: no matches, apart from reviewed exceptions

# 5. No styled-components usage added (Tailwind + SCSS modules only)
grep -rn "from 'styled-components'" app/components/ app/pages/ app/hooks/ app/utils/
# Expected: no matches

# 6. No relative cross-directory imports (@ alias paths required)
grep -rn "from '\.\./'" app/components/ app/pages/ --include='*.ts' --include='*.tsx' | grep -v 'module.scss'
# Expected: relative imports only for same-directory files (SCSS modules)

# 7. No direct access to session/auth cookies in pages or components
grep -rn 'cookies\[.session.\]\|cookies\[.auth.\]\|req\.cookies\.session\b\|req\.cookies\.auth\b' app/pages/ app/components/
# Expected: no matches

# 8. Lint and type-check both pass
yarn --cwd app lint && yarn --cwd app type-check
```

---

## Change and Maintenance Metadata

- **Update expectation**: Update this file and bump `Last verified` whenever a structural or naming convention in `app/` changes — for example: a new top-level directory is added to `app/`, a path alias changes in `tsconfig.json`, an atomic design layer is added or renamed, a new requester file is added, or the Prettier config is updated.
