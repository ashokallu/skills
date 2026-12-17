---
description: Next.js conventions for an app/ codebase that uses the Pages Router — router architecture, page structure, SSR patterns, _app.tsx, middleware, data fetching, context, i18n, API routes, image/link/head/dynamic, environment variables, and anti-patterns. Does NOT duplicate React component or Tailwind/styling patterns from app-react.instructions.md or app-frontend.instructions.md.
applyTo: "app/pages/**, app/app/**, app/middleware.ts, app/next.config.js, app/next-i18next.config.js, app/env/**, app/**/*.ts, app/**/*.tsx"
---

<!-- markdownlint-disable MD013 MD060 -->
<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->

# App Next.js Instructions

## Purpose

Next.js engineering guidance for an `app/` codebase that uses the Pages Router. If the project uses the App Router for pages, keep the security, i18n, and environment guidance here but follow App Router conventions for routing, data loading, and metadata.
Covers router architecture, page structure, the universal SSR pattern, `_app.tsx`/`_document.tsx`, middleware, data fetching, context hydration, i18n, API routes, Next.js built-ins (`next/image`, `next/link`, `next/head`, `next/dynamic`, `next/script`), environment variables, error handling, and anti-patterns.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

**Does NOT duplicate**:

- React component conventions (imports, hooks, FC types, conditional rendering) → see `app-react.instructions.md`
- Tailwind/SCSS styling, component layer (atoms/molecules/organisms), testing, Sentry, GTM → see `app-frontend.instructions.md`

**Version anchors**: read `app/package.json` on the active branch for the Next.js, React, TypeScript, and i18n versions before applying version-specific advice.

---

## 1. Router Architecture

### Verdict: Pages Router is primary; App Router is sitemap-support only

**Pages Router** (`app/pages/`) handles the user-facing page tree and API routing.

**App Router** (`app/app/`) is limited to sitemap and route-handler support in this example, with no rendered pages or layouts.

```
app/app/
├── article/sitemap.ts
├── collection/sitemap.ts
└── sitemap.xml/route.ts
```

**Consequences for new code**:

- New pages MUST go in `app/pages/` using Pages Router conventions.
- `'use client'` directives have no effect in Pages Router files.
- App Router hooks (`usePathname`, `useParams` from `next/navigation`) are NOT for Pages Router files.
- The `i18n` config in `app/next.config.js` is the Pages Router convention sourced from `app/next-i18next.config.js`.
- Validate routing changes against the real file tree; do not infer migration
  state from Next.js defaults or generic App Router guidance.

### Special Pages Router Files

| File                      | Role                                                           |
| ------------------------- | -------------------------------------------------------------- |
| `app/pages/_app.tsx`      | Custom App shell — providers, global styles, GTM, translations |
| `app/pages/_document.tsx` | Custom Document — cookie-consent provider `<Script>` only      |
| `app/pages/_error.tsx`    | Custom error page (404 and 5xx) with Sentry capture            |

### Dynamic Route Files

```
pages/[contentType]/[contentSlug]/
pages/[contentType]/[contentSlug]/article/[articleSlug]
pages/admin/organizations/[id]/
pages/api/path/[...index].ts      ← spread/catch-all segment
```

---

## 2. Page Structure and Conventions

### Anatomy of a Page File

Every page file exports two things:

1. A `getServerSideProps` function (typed `GetServerSideProps<PageProps>`)
2. A default-exported React component (the page component)

```tsx
// Source: app/pages/index.tsx
import { GetServerSideProps, NextPage } from "next";
import { getAppPageProps } from "@/utils/pages/getAppPageProps";

interface HomePageProps extends AppPageProps {
    content: HomepageContent;
    aggregatedStats: UserStats | null;
}

export const getServerSideProps: GetServerSideProps<HomePageProps> = async ({
    req,
}) => {
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common", "collections"],
    });
    // ... fetch content
    return { props: { ...appPageProps, content, aggregatedStats } };
};

const HomePageComponent: NextPage<HomePageProps> = ({
    content,
    aggregatedStats,
}) => {
    return <AppTemplate>...</AppTemplate>;
};

export default HomePageComponent;
```

### File Naming

- Folder names: **kebab-case** (e.g., `release-notes/`, `account-settings/`)
- Dynamic segments: `[paramName]` or `[...paramName]` (spread)
- Component names: **PascalCase** (e.g., `HomePageComponent`, `ArticlePage`)
- Page components are `NextPage<Props>` typed, not `FC<Props>`

---

## 3. Universal SSR Pattern (`getAppPageProps`)

### Rule: Every page calls `getAppPageProps`

In this pattern, every page calls `getAppPageProps` as the first step in `getServerSideProps`. It is the single canonical entry point for SSR hydration.

**Symbol**: `app/utils/pages/getAppPageProps.ts :: getAppPageProps`

```tsx
// Source: app/utils/pages/getAppPageProps.ts
export const getAppPageProps: GetAppPageProps = async ({
    req,
    translations = [],
}) => {
    const { APP_LANG, APP_TIMEZONE } = req.cookies;

    // Locale: cookie (set by middleware) → Accept-Language header → 'en'
    const browserLanguage = req.headers["accept-language"]?.split(",")[0];
    const browserLanguageLocale =
        LANGUAGE_LEGACY_LOCALE_MAP[browserLanguage ?? "en"];
    const locale = APP_LANG ?? browserLanguageLocale ?? DEFAULT_LOCALE;

    const ianaTimezone = APP_TIMEZONE ?? DEFAULT_IANA_TIMEZONE;
    const language = LEGACY_LOCALE_MAP[locale];

    // Always loads 'common' + page-specific namespaces
    const i18n = await serverSideTranslations(language, [
        "common",
        ...translations,
    ]);

    // Server-side user resolution (returns null for unauthenticated)
    const user = await getUserDetailsWithGroups(req);

    return {
        ...i18n,
        initialState: {
            language, // e.g. 'en'
            locale, // e.g. 'en' or 'zh-cn'
            ianaTimezone,
            location: req.headers.location ?? "/",
            host: req.headers.host ?? "",
            user, // User | null
        },
    };
};
```

### `initialState` Shape

Hydrated into `AppContext.Provider` in `_app.tsx`:

```ts
// Source: app/utils/appContext/AppContext.ts :: AppContextValues
interface AppContextValues {
    locale: string; // e.g. 'en', 'zh-cn'
    language: string; // e.g. 'en', 'zh_cn'
    location: string; // req.headers.location
    host: string; // req.headers.host
    user: User | null; // null for unauthenticated
    ianaTimezone: string; // from APP_TIMEZONE cookie or DEFAULT
}
```

### Standard Page `getServerSideProps` Structure

```tsx
export const getServerSideProps: GetServerSideProps<PageProps> = async ({
    req,
}) => {
    // 1. Hydrate AppContext + translations
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common", "page-namespace"],
    });

    // 2. Fetch CMS/API content
    const content = await new CMSRequester().pageName(locale);

    // 3. Conditional authenticated fetch
    const { auth } = req.cookies;
    if (auth) {
        const apiRequester = await new ApiRequester().setAuth(req.cookies);
        userData = await apiRequester.getUserData();
    }

    // 4. Guard — throw on missing required content
    if (!content) throw new Error(ERROR_FETCHING_CONTENT_CONTAINER);

    // 5. Return merged props (spread appPageProps first)
    return {
        props: {
            ...appPageProps, // initialState + _nextI18Next
            content,
            userData: userData ?? null,
        },
    };
};
```

### `getStaticProps` / `getStaticPaths`

Not used in this example, where every page depends on request cookies. Static generation suits pages without per-request state; check the project's caching and deployment model before introducing it.

---

## 4. `_app.tsx` — Provider Hierarchy

**Symbol**: `app/pages/_app.tsx :: MyApp`

### Provider Nesting Order (outermost → innermost)

```
appWithTranslation(MyApp)          — next-i18next HOC; i18n hydration
└── <Script> GTM init              — afterInteractive; prod/staging only
└── AppContext.Provider          — immutable global state (initialState from SSR)
    └── ProgressContextProvider   — mutable user progress (rootProgress from SSR)
        └── LoginContext.Provider — login dialog open/close state
            └── <div className="font-sans">
                └── <Component {...pageProps} />
```

### Key Setup Details

```tsx
// Source: app/pages/_app.tsx
import "@fontsource/inter/cyrillic-ext.css";
import "@fontsource/inter/cyrillic.css";
import "@fontsource/inter/latin-ext.css";
import "@fontsource/inter/latin.css";
import "../styles/globals.scss"; // single global CSS entry point

// Timezone: set APP_TIMEZONE cookie client-side on every render
const setGlobalTimezone = () => {
    const ianaTimezone = Intl.DateTimeFormat().resolvedOptions().timeZone;
    Cookies.set("APP_TIMEZONE", ianaTimezone);
};
useEffect(setGlobalTimezone);

export default appWithTranslation(MyApp); // i18n HOC wraps the exported component
```

### Type suppressions in `_app.tsx`

If the file carries `// @ts-nocheck`, find the recorded reason before removing it. Remove it only together with fixes for the errors it hides. Prefer narrow `@ts-expect-error` comments with an explanation in new code.

### Props Flow Through `_app.tsx`

- `initialState` (from `getAppPageProps`) → fed to `AppContext.Provider value={initialState}`
- `rootProgress` (from SSR in page `getServerSideProps`) → fed to `ProgressContextProvider`
- `_nextI18Next` (from `serverSideTranslations`) → consumed automatically by `appWithTranslation`

---

## 5. `_document.tsx`

**Symbol**: `app/pages/_document.tsx :: Document`

Minimal custom Document. Contains **only** the cookie-consent provider script injection:

```tsx
// Source: app/pages/_document.tsx
export default function Document() {
    return (
        <Html>
            <Head>
                <Script
                    id="cookie-consent-initialize"
                    strategy="lazyOnload"
                    type="text/javascript"
                    src={cookieConsentSrc} // NEXT_PUBLIC_COOKIE_CONSENT_SRC
                    data-domain-script={cookieConsentData} // NEXT_PUBLIC_COOKIE_CONSENT_DATA_DOMAIN_SCRIPT
                    crossOrigin=""
                    defer
                />
            </Head>
            <body>
                <Main />
                <NextScript />
            </body>
        </Html>
    );
}
```

### `_document.tsx` vs `_app.tsx`

| Goes in `_document.tsx`                                                                                   | Goes in `_app.tsx`                                                  |
| --------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------- |
| Scripts/tags that must be in the HTML `<head>` server-side (e.g., consent managers, global CSS link tags) | React providers, context, global styles import, client-side scripts |
| Cookie-consent provider `lazyOnload` script                                                                              | GTM `afterInteractive` script, `@fontsource` imports                |

**Do NOT add React providers or context to `_document.tsx`** — it runs outside the React tree.

---

## 6. Middleware (`middleware.ts`)

**Symbol**: `app/middleware.ts :: middleware`, `app/middleware.ts :: config`

Runs on every request **except** API routes, Next.js internals, static assets, and favicon.

### Matcher Config

```tsx
// Source: app/middleware.ts :: config
export const config = {
    matcher: [
        "/((?!api|_next/static|_next/image|images|favicon.ico).*)",
    ],
};
```

### Responsibility 1: Language Preference Cookie

```tsx
// Source: app/middleware.ts :: setUserLanguagePreferences
const setUserLanguagePreferences = (
    request: NextRequest,
    response: NextResponse,
) => {
    const reqLanguageCookie = request.cookies.get("APP_LANG");
    if (!reqLanguageCookie || !LEGACY_LOCALE_MAP[reqLanguageCookie.value]) {
        const acceptLanguage = request.headers.get("accept-language") ?? "";
        const language = getLanguageFromAcceptLanguageHeader(acceptLanguage);
        const expires = new Date();
        expires.setMonth(expires.getMonth() + 1);
        response.cookies.set("APP_LANG", LANGUAGE_LEGACY_LOCALE_MAP[language], {
            expires,
        });
    }
};
```

Sets `APP_LANG` cookie (1-month expiry) from `Accept-Language` header if missing or invalid. This cookie is **the locale source of truth** — read by `getAppPageProps` on every SSR request.

### Responsibility 2: JWT Refresh

```tsx
// Source: app/middleware.ts :: refreshAuthToken
const refreshAuthToken = async (
    request: NextRequest,
    response: NextResponse,
) => {
    const loginSession = request.cookies.get("session")?.value;
    const auth = request.cookies.get("auth")?.value;
    if (!loginSession || !auth) return response;

    // Decoding reads expiry only. It does not verify the token; the API must.
    const decodedAuthJWT = jwtDecode(auth);
    if (isJWTActive(decodedAuthJWT)) return response; // Still valid

    const {
        ok,
        auth: newAuthToken,
        cookies,
    } = await refreshUserSession(loginSession);

    if (!ok || !newAuthToken) {
        response.cookies.set("auth", "", { maxAge: -1 });
        response.cookies.set("session", "", { maxAge: -1 });
        // Only routes that require a session redirect to login; others clear cookies silently
        if (protectedRouteRegex.test(request.nextUrl.pathname)) {
            return NextResponse.redirect(process.env.NEXT_PUBLIC_ID_URL ?? "");
        }
        return response;
    }

    // Must create new NextResponse — cannot mutate existing response
    const newResponse = NextResponse.next({ request });
    if (cookies) newResponse.headers.set("Set-Cookie", cookies);
    return newResponse;
};
```

### `ErrorAuthTokenRequired` Pattern

`ApiRequester.setAuth(cookies, required=true)` throws `ErrorAuthTokenRequired` when the `auth` cookie is absent. This is caught upstream in `getUserDetailsWithGroups`, which returns `null` for unauthenticated users. Pages handle `null` user via conditional rendering — they do not throw or redirect (except protected routes, handled in middleware).

**Symbol**: `app/api/apiRequester.ts :: ErrorAuthTokenRequired`

---

## 7. Data Fetching Patterns

### Universal Rule: `getServerSideProps` only

In this pattern every page uses `getServerSideProps`.

### Adding a New Page

```tsx
import { GetServerSideProps, NextPage } from "next";
import { getAppPageProps } from "@/utils/pages/getAppPageProps";
import { AppTemplate } from "@/components/templates/AppTemplate/AppTemplate";

interface MyPageProps {
    initialState: AppContextValues; // from getAppPageProps
    _nextI18Next: SSRConfig; // from getAppPageProps (via serverSideTranslations)
    content: MyContent;
}

export const getServerSideProps: GetServerSideProps<MyPageProps> = async ({
    req,
}) => {
    const appPageProps = await getAppPageProps({
        req,
        translations: ["my-namespace"],
    });
    const content = await new CMSRequester().myContent();
    if (!content) throw new Error("Content unavailable");
    return { props: { ...appPageProps, content } };
};

const MyPage: NextPage<MyPageProps> = ({ content }) => (
    <AppTemplate metaData={{ title: content.title }}>
        {/* page content */}
    </AppTemplate>
);

export default MyPage;
```

### Query Parameters in SSR

```tsx
// Source: app/pages/admin/organizations/[id]/index.tsx
export const getServerSideProps: GetServerSideProps = async ({
    req,
    query,
}) => {
    const { id } = query;
    if (typeof id !== "string") throw new Error(ERROR_NO_REQUEST_DATA);
    // ...
};
```

### Route Guards in SSR

Feature flag guard (throws → `_error.tsx` 500):

```tsx
const enableUserPages = process.env.ENABLE_USER_PAGES === "true";
if (!enableUserPages) throw new Error(ERROR_ACCESS_NOT_ENABLED);
```

Auth guard (throws → `_error.tsx` 500, or middleware redirects for protected routes):

```tsx
const { auth } = req.cookies;
if (!auth) throw new Error(ERROR_NO_REQUEST_DATA);
```

---

## 8. Context — `AppContext` and `ProgressContextProvider`

### `AppContext` — Immutable Global State

**Symbol**: `app/utils/appContext/AppContext.ts :: AppContext`
**Hook**: `app/utils/appContext/useAppContext.ts :: useAppContext`

Set by SSR via `getAppPageProps` → passed as `initialState` → provided in `_app.tsx`. **Read-only on client** — no setter exists.

```tsx
// Consuming in a component:
const { user, locale, language, ianaTimezone } = useAppContext();
```

Never call `useContext(AppContext)` directly — always use `useAppContext()`.

### `ProgressContextProvider` — Mutable User Progress

**Symbol**: `app/utils/context/progress/ProgressContextProvider.tsx :: ProgressContextProvider`
**Hook**: `app/utils/context/progress/useProgress.ts :: useProgress`

Wraps all pages in `_app.tsx`. Receives `rootProgress` from SSR. Flattens the user progress tree into a flat map; exposes `storeProgress` / `deleteProgress` mutations via `ApiRequester`.

```tsx
interface ProgressContextValues {
    progressMap: ProgressMap;
    storeProgress: StoreProgressFunction;
    deleteProgress: DeleteProgressFunction;
}

// Consuming in a component:
const { progressMap, storeProgress } = useProgress();
```

### `LoginContext` — Login Dialog State

**Symbol**: `app/utils/context/progress/LoginContext.tsx :: LoginContext`

Innermost provider; controls whether the login dialog overlay is open. Client-only state — not seeded from SSR.

### Provider Nesting in `_app.tsx`

```
AppContext.Provider          ← immutable (SSR initialState)
└── ProgressContextProvider    ← mutable (rootProgress from SSR)
    └── LoginContext.Provider  ← client-only login dialog state
        └── <Component />
```

---

## 9. Internationalization (i18n)

### Library Stack

- `next-i18next` — Next.js Pages Router integration
- `i18next` — Core i18n engine
- `react-i18next` — React hooks (`useTranslation`)

### Config (`app/next-i18next.config.js`)

```js
// Source: app/next-i18next.config.js
module.exports = {
    i18n: {
        defaultLocale: "en",
        localeDetection: false, // Manual detection in middleware, NOT Next.js built-in
        locales: ["en", "zh-cn", "ko", "ja", "ru", "es", "fr", "de", "pt"],
    },
    fallbackLng: { default: ["en"] },
    returnNull: false,
};
```

`localeDetection: false` — locale is detected manually in `middleware.ts` via `Accept-Language` and set as `APP_LANG` cookie, then read in `getAppPageProps`.

### How Translations Flow End-to-End

```
middleware.ts                   → sets APP_LANG cookie
↓
getAppPageProps({ req, translations: ['ns1', 'ns2'] })
    → serverSideTranslations(language, ['common', 'ns1', 'ns2'])
    → returns { _nextI18Next: SSRConfig, initialState }
↓
_app.tsx: appWithTranslation(MyApp)
    → hydrates client-side i18n from _nextI18Next prop
↓
Component: const { t } = useTranslation(['common', 'ns1'])
    → t('ns1:key') or t('common:key')
```

### Translation Files Location

`app/public/locales/{locale}/{namespace}.json`

Typical namespaces: `common`, `error-page`, and page-specific namespaces.

### Client-side Usage

```tsx
const { t } = useTranslation(["common", "error-page"]);
<h1>{t("error-page:error:404:title")}</h1>; // namespace:key syntax
```

### Adding a New Namespace

1. Create `app/public/locales/en/my-namespace.json` (and sibling locale files).
2. Pass `translations: ['my-namespace']` to `getAppPageProps`.
3. Use `useTranslation(['my-namespace'])` in components.

---

## 10. API Routes (`pages/api/`)

### Example API Routes

| File                                  | Purpose                                |
| ------------------------------------- | -------------------------------------- |
| `app/pages/api/health-check.ts`       | Liveness probe — returns `{}` with 200 |
| `app/pages/api/path/[...index].ts`    | Catch-all proxy to Go backend          |
| `app/pages/api/users/verify-email.ts` | Email verification endpoint            |

### Catch-all Proxy Pattern

The most significant route: proxies all `/api/path/*` requests to the Go backend.

```tsx
// Source: app/pages/api/path/[...index].ts
import httpProxy from "http-proxy";
import { NextApiRequest, NextApiResponse } from "next";

const proxy = httpProxy.createProxyServer();

// Strip the local route prefix before forwarding
proxy.on("proxyReq", function (proxyReq) {
    proxyReq.path = proxyReq.path.replace(/^\/api\/path/, "");
});

export const config = {
    api: { bodyParser: false }, // Required: http-proxy needs raw request body
};

export default function handler(req: NextApiRequest, res: NextApiResponse) {
    return new Promise((resolve, reject) => {
        proxy.web(
            req,
            res,
            {
                target: process.env.NEXT_PUBLIC_API_URL,
                changeOrigin: true,
                headers: { Authorization: req.headers["authorization"] || "" },
            },
            (err) => {
                if (err) reject(err);
                else resolve(null);
            },
        );
    });
}
```

`bodyParser: false` in `config.api` is **required** — http-proxy must forward the raw body.

Keep the target fixed in server configuration. Never build it from request input, and forward only the headers the backend needs.

### Health Check Pattern (Minimal API Route)

```tsx
// Source: app/pages/api/health-check.ts
export default function handler(_: NextApiRequest, res: NextApiResponse) {
    res.status(200).send({});
}
```

---

## 11. `next/image` Usage

### Configuration

```js
// Source: app/next.config.js :: images
images: {
 unoptimized: true,           // No Next.js optimization pipeline (Docker standalone)
 formats: ['image/avif', 'image/webp'],
 domains: [/* CDN/storage domains */],
},
```

`unoptimized: true` serves images as-is. Standalone Docker deployments can run the optimizer, so treat this setting as a project decision and check who owns image resizing before changing it. Prefer `images.remotePatterns` over the deprecated `images.domains` when adding hosts.

### Standard Usage Pattern

```tsx
// Source: app/components/atoms/Avatar/Avatar.tsx
import Image from "next/image";

<Image src={avatarImageUrl} alt={userName} width={25} height={25} />;
```

### SVG Fallback Pattern

```tsx
// Source: app/components/atoms/Avatar/Avatar.tsx
import DefaultImage from "@/public/images/icons/icons-user.svg";

const image = avatarImageUrl ? (
    <Image src={avatarImageUrl} alt={userName} width={25} height={25} />
) : (
    <DefaultImage />
); // SVG imported as React component via @svgr/webpack
```

SVG files are importable as React components via `@svgr/webpack` (configured for both `webpack` and `turbopack.rules` in `app/next.config.js`).

### Required Props

Always provide `width`, `height`, and `alt`. `alt=""` is acceptable for decorative images.

---

## 12. `next/link` Usage

### Standard Internal Navigation

```tsx
// Source: app/components/atoms/Cards/ContentCard.tsx
import Link from 'next/link';

<Link href={href} className={clsx(...)}>
 {title}
</Link>
```

`href` is a plain string. No `legacyBehavior` prop is needed — Next.js 13+ `<Link>` renders its child directly without a wrapping `<a>`.

### Programmatic Navigation

```tsx
// Source: app/pages/admin/organizations/[id]/index.tsx
import { useRouter } from "next/router"; // Pages Router — NOT next/navigation

const router = useRouter();
router.push("/member/account");
```

### External Links

Use plain `<a href="...">` for external URLs — `next/link` adds no value for off-site navigation.

---

## 13. `next/head` — SEO and Metadata

### `AppHead` is the Canonical Pattern

**Symbol**: `app/components/templates/AppTemplate/AppHead.tsx :: AppHeadComponent`

All pages render inside `<AppTemplate>` which renders `<AppHeadComponent>` internally. Pages do **not** add their own `<Head>` — they pass metadata via `AppTemplate` props.

```tsx
// Source: app/components/templates/AppTemplate/AppHead.tsx
import Head from "next/head";

export const AppHeadComponent: FC<AppHeadProps> = (props) => {
    return (
        <Head>
            <title>{title}</title>
            <meta charSet="utf-8" />
            <link rel="icon" href={favicon.src} />
            <meta name="description" content={description} />
            <meta name="keywords" content={keywords} />
            {props.noIndex && <meta name="robots" content="noindex" />}
            {/* Open Graph */}
            <meta property="og:type" content="website" />
            <meta property="og:site_name" content="Example App" />
            <meta
                property="og:url"
                content={process.env.NEXT_PUBLIC_APP_URL}
            />
            <meta property="og:title" content={title} />
            <meta property="og:description" content={description} />
            {image && <meta property="og:image" content={image} />}
            {/* Twitter Card */}
            <meta name="twitter:card" content="summary_large_image" />
            <meta property="twitter:title" content={title} />
            <meta property="twitter:description" content={description} />
            {image && <meta property="twitter:image" content={image} />}
            <link rel="canonical" href={process.env.NEXT_PUBLIC_APP_URL} />
            {jsonLdScript} {/* JSON-LD schema.org structured data */}
        </Head>
    );
};
```

### JSON-LD Support

`AppHead` accepts `jsonLd?: JsonLdData | JsonLdData[]` for schema.org structured data rendered as `<script type="application/ld+json">`.

### `noIndex` Pattern

Pass `metaData={{ noIndex: true }}` to `<AppTemplate>` for pages that should not be indexed (e.g., error pages, admin pages).

---

## 14. `next/dynamic` — Dynamic Imports

### Pattern: Disable SSR for Client-Only Components

Primary use cases: Draft.js (SSR hydration mismatches), ReactPlayer, and other browser-only libraries.

```tsx
// Source: app/components/templates/ArticleContent/components/ArticleStep.tsx
import dynamic from "next/dynamic";

const DraftViewer = dynamic(
    () =>
        import("@/components/molecules/DraftViewer/DraftViewer").then(
            (mod) => mod.DraftViewer,
        ),
    {
        ssr: false,
        loading: () => (
            <div className="flex h-64 items-center justify-center">
                <LoadingSpinner />
            </div>
        ),
    },
) as FC<DraftJsViewerProps>;
```

### Pattern: Large Third-Party Library

```tsx
// Source: app/components/templates/SubmissionSlider/SubmissionSlide.tsx
const ReactPlayer = dynamic(() => import("react-player"), { ssr: false });
```

### When to Use `next/dynamic`

- Component uses browser-only APIs (DOM, `window`, `document`)
- Component causes SSR/hydration mismatches (e.g., Draft.js)
- Heavy library that should not be in the initial bundle
- Always provide a `loading` fallback for user experience

---

## 15. `next/router` and `next/navigation`

### Pages Router: Use `next/router`

```tsx
// Correct — Pages Router hook
import { useRouter } from "next/router";
const router = useRouter();

// Navigate programmatically
router.push("/some-path");

// Read query params (Pages Router)
const { id } = router.query;

// Read current path (Pages Router)
const { pathname } = router;
```

### `usePathname` in shared components

`usePathname` from `next/navigation` can run in Pages Router components, but it can return `null` during fallback rendering. Use `useRouter()` from `next/router` in components that only serve the Pages Router:

```tsx
import { useRouter } from "next/router";
const { pathname } = useRouter();
// or for full path including query:
const { asPath } = useRouter();
```

---

## 16. Environment Variables

### File Hierarchy

```
app/.env                        — developer-local overrides (gitignored)
app/.env.test                   — test environment
app/env/.localdevelopment.env   — local dev (committed)
app/env/.development.env        — development environment
app/env/.staging.env            — staging environment
app/env/.production.env         — production environment
app/env/env.d.ts                — TypeScript type declarations (source of truth)
```

### `NEXT_PUBLIC_*` vs Server-Only

- `NEXT_PUBLIC_*` prefix — embedded in the browser bundle at build time; safe to expose to clients
- No prefix — server-only; accessible only in `getServerSideProps`, API routes, and middleware

### Type Declarations

**Symbol**: `app/env/env.d.ts :: EnvironmentVariables`

```ts
// Source: app/env/env.d.ts
export interface EnvironmentVariables {
    APP_URL: string;
    API_URL: string;
    SERVER_API_URL: string; // server-only internal URL
    SENTRY_DSN: string;
    GTM_ID: string;
    ENVIRONMENT: "localdevelopment" | "development" | "staging" | "production";
    ID_URL: string;
    CMS_PROJECT_ID: string;
    CMS_AUTH_TOKEN: string; // server-only secret
}
```

### Adding a New Environment Variable

1. Add the type declaration to `app/env/env.d.ts :: EnvironmentVariables`.
2. Add `NEXT_PUBLIC_` prefix if the value needs to be client-accessible.
3. Add the variable to all relevant env files (`app/env/*.env`).
4. Access via `process.env.NEXT_PUBLIC_MY_VAR` (client-safe) or `process.env.MY_VAR` (server-only).

---

## 17. `next.config.js`

**Symbol**: `app/next.config.js`

### Key Configuration Sections

```js
// Source: app/next.config.js
const nextConfig = {
    reactStrictMode: true,
    output: "standalone", // Docker: bundles all deps into .next/standalone

    i18n, // Pages Router i18n from next-i18next.config.js

    webpack(config) {
        // SVG as React components via @svgr/webpack
        config.module.rules.push({ test: /\.svg$/, use: ["@svgr/webpack"] });
        return config;
    },
    turbopack: {
        rules: { "*.svg": { loaders: ["@svgr/webpack"], as: "*.js" } },
    },

    allowedDevOrigins: ["app.example.test"],

    rewrites: async () => ({
        beforeFiles: [
            { source: "/legacy-app/:path*", destination: "/:path*" },
            { source: "/article-v2/:path*", destination: "/article/:path*" },
        ],
    }),

    images: {
        unoptimized: true,
        formats: ["image/avif", "image/webp"],
        domains: [
            /* CDN/storage domains */
        ],
    },
};
```

### What to Change vs. What to Leave Alone

| Safe to change                                  | Do NOT change without careful review                         |
| ----------------------------------------------- | ------------------------------------------------------------ |
| `images.domains` — add new CDN domains          | `output: 'standalone'` — Docker deployment depends on this   |
| `rewrites.beforeFiles` — add new URL migrations | `webpack` SVG rule — needed for all SVG imports              |
| `images.formats`                                | `reactStrictMode: true` — intentional                        |
|                                                 | `i18n` — sourced from `next-i18next.config.js`; change there |
|                                                 | `turbopack.rules` SVG — mirrors webpack rule                 |

### Dev Bundler Selection

A project can support several bundlers, for example webpack, rspack (`DEV_BUNDLER=rspack`), and turbopack (`DEV_BUNDLER=turbopack`). Read the `dev` scripts in `app/package.json` for the default and the switch, and test a bundler-specific change with the one CI uses.

---

## 18. Error Handling

### Custom Error Page

**Symbol**: `app/pages/_error.tsx :: ErrorPage`

Handles all unhandled server exceptions and 404s. Uses `getServerSideProps` like all other pages.

```tsx
// Source: app/pages/_error.tsx
export const getServerSideProps: GetServerSideProps = async ({ res, req }) => {
    await Sentry.captureUnderscoreErrorException({ req, res });
    const appPageProps = await getAppPageProps({ req });
    const statusCode = res?.statusCode ?? 500;
    return { props: { ...appPageProps, statusCode } };
};

const ErrorPage: NextPage<ErrorPageProps> = ({ statusCode }) => {
    return (
        <AppTemplate metaData={{ noIndex: true }}>
            {/* Renders 404 or 500 content based on statusCode */}
        </AppTemplate>
    );
};
```

`Sentry.captureUnderscoreErrorException` is called **only** in `_error.tsx` `getServerSideProps`.

### Error Surfacing Patterns

| Pattern                                        | Usage                                                                        |
| ---------------------------------------------- | ---------------------------------------------------------------------------- |
| `throw new Error(...)` in `getServerSideProps` | Sends the request to `_error.tsx` (500) with Sentry capture                  |
| `ErrorAuthTokenRequired` from `ApiRequester` | Caught in `getUserDetailsWithGroups`; returns `null` user (not a hard error) |
| `Sentry.captureException(err)`                 | Manual client-side/server-side error capture in components                   |
| `hasError` flags on requester responses        | Soft errors for partial page failures                                        |

### React Error Boundaries

This example has no class-based `ErrorBoundary` components. Check the checkout before introducing one, and keep a single reporting path to Sentry to avoid duplicate events.

---

## 19. Sitemaps (App Router Integration)

The App Router surface is limited to sitemap exports and sitemap XML route handlers. It does not host rendered pages or layouts.

```
app/app/article/sitemap.ts
app/app/collection/sitemap.ts
app/app/sitemap.xml/route.ts
```

The `sitemap.ts` files export functions returning `MetadataRoute.Sitemap`; the `route.ts` files emit sitemap XML responses. These files have no `page.tsx` sibling and do not render any UI. Do not add user-facing App Router pages to `app/app/`.

---

## 20. Anti-Patterns — What NOT To Do

Avoid the following patterns when the project follows this layout:

### Do NOT use App Router for new pages

```tsx
// ❌ Wrong — App Router conventions; do not create these
// app/app/some-feature/page.tsx
'use client';
export default function SomePage() { ... }
```

All new pages must go in `app/pages/` using Pages Router conventions.

### Do NOT use `getStaticProps` or `getStaticPaths`

```tsx
// ❌ Wrong — static generation is not used
export const getStaticProps = async () => { ... };
export const getStaticPaths = async () => { ... };
```

When every page depends on request state, use `getServerSideProps` + `getAppPageProps`.

### Do NOT use `usePathname` from `next/navigation` in Pages Router code

```tsx
// ❌ Wrong — App Router hook in Pages Router context
import { usePathname } from "next/navigation";

// ✅ Correct — Pages Router hook
import { useRouter } from "next/router";
const { pathname } = useRouter();
```

### Do NOT add providers or context to `_document.tsx`

```tsx
// ❌ Wrong — _document.tsx runs outside the React tree
export default function Document() {
    return (
        <MyProvider>
            <Html>...</Html>
        </MyProvider>
    );
}
```

All providers belong in `_app.tsx`.

### Do NOT bypass `getAppPageProps` for new pages

```tsx
// ❌ Wrong — manual SSR without getAppPageProps
export const getServerSideProps = async ({ req }) => {
    const i18n = await serverSideTranslations("en", ["common"]);
    return { props: { ...i18n } };
};

// ✅ Correct — always use the shared helper
export const getServerSideProps: GetServerSideProps<PageProps> = async ({
    req,
}) => {
    const appPageProps = await getAppPageProps({
        req,
        translations: ["common"],
    });
    return { props: { ...appPageProps } };
};
```

`getAppPageProps` handles locale resolution, timezone, user hydration, and SSR translations in a single consistent call.

### Do NOT use `next/router` in App Router sitemap files

The `app/app/**/sitemap.ts` and `app/app/**/route.ts` sitemap files are App Router files and must not import from `next/router`. They are isolated sitemap-generation surfaces with no routing hooks.

### Do NOT use `'use client'` directive

The Pages Router does not require it, and it incorrectly signals App Router context.

Do not add `'use server'` either; server behavior in this app is expressed
through Pages Router data functions, API routes, middleware, and the isolated
App Router sitemap route handlers.

### Do NOT use `dangerouslySetInnerHTML` without sanitization

If raw HTML must be rendered, use DOMPurify. See `app-frontend.instructions.md` for details.

### Do NOT remove a type suppression as cleanup

See [Type suppressions](#type-suppressions-in-_apptsx).

---

## Quick Reference Table

| Pattern                   | Status                          | Primary Symbol                                                                            |
| ------------------------- | ------------------------------- | ----------------------------------------------------------------------------------------- |
| Pages Router              | Primary — all pages             | `app/pages/`                                                                              |
| App Router                | Sitemap exports + route handlers | `app/app/*/sitemap.ts`, `app/app/*/route.ts`                                              |
| `getServerSideProps`      | Universal — all pages           | All page files                                                                            |
| `getStaticProps`          | Not in this example                  | —                                                                                         |
| `getAppPageProps`       | Called by every page            | `app/utils/pages/getAppPageProps.ts :: getAppPageProps`                               |
| `_app.tsx` providers      | AppContext + Progress + Login | `app/pages/_app.tsx :: MyApp`                                                             |
| `_document.tsx`           | Cookie-consent provider only                   | `app/pages/_document.tsx :: Document`                                                     |
| `_error.tsx`              | 404/5xx + Sentry                | `app/pages/_error.tsx :: ErrorPage`                                                       |
| API routes                | Thin handlers + catch-all proxy    | `app/pages/api/`                                                                          |
| Middleware                | JWT refresh + lang detect       | `app/middleware.ts :: middleware`                                                         |
| `next/image`              | Check `unoptimized`  | `app/components/atoms/Avatar/Avatar.tsx`                                                  |
| `next/link`               | String `href`        | `app/components/atoms/Cards/ContentCard.tsx`                                              |
| `next/head`               | Via `AppHead` only            | `app/components/templates/AppTemplate/AppHead.tsx :: AppHeadComponent`              |
| `next/dynamic`            | `ssr: false`          | `app/components/templates/ArticleContent/components/ArticleStep.tsx`                    |
| `next/script`             | GTM + Cookie-consent provider                  | `app/pages/_app.tsx`, `app/pages/_document.tsx`                                           |
| i18n                      | `next-i18next`            | `app/next-i18next.config.js`, `app/utils/pages/getAppPageProps.ts :: getAppPageProps` |
| Env vars                  | Typed in `env.d.ts`             | `app/env/env.d.ts :: EnvironmentVariables`                                                |
| `AppContext`            | Immutable, SSR-seeded           | `app/utils/appContext/AppContext.ts :: AppContext`                                  |
| `useAppContext`         | Context hook                    | `app/utils/appContext/useAppContext.ts :: useAppContext`                            |
| `ProgressContextProvider` | Mutable progress                | `app/utils/context/progress/ProgressContextProvider.tsx :: ProgressContextProvider`       |
| `useProgress`             | Progress hook                   | `app/utils/context/progress/useProgress.ts :: useProgress`                                |

## Scope

### In Scope

- `app/pages/**` — all Next.js page components and API routes
- `app/app/**` — App Router files for sitemap exports and sitemap XML route handlers
- `app/middleware.ts` — request middleware
- `app/next.config.js` — Next.js configuration
- `app/next-i18next.config.js` — i18n configuration
- `app/env/**` — environment variable declarations and files
- `app/utils/pages/getAppPageProps.ts` — universal SSR helper
- `app/pages/_app.tsx`, `app/pages/_document.tsx`, `app/pages/_error.tsx` — Next.js special files

### Out of Scope

- React component patterns → see [app-react.instructions.md](app-react.instructions.md)
- Styling, Tailwind, SCSS → see [app-frontend.instructions.md](app-frontend.instructions.md)
- TypeScript general conventions → see [app-frontend.instructions.md](app-frontend.instructions.md)
- Testing patterns
- Backend Go code

---

## Required Conventions

### Do

- **Use Pages Router** for all new pages — create files under `app/pages/`
- **Always call `getAppPageProps`** inside `getServerSideProps` for every new page
- **Spread `initialState`** from `getAppPageProps` return into page props
- **Use `useRouter` from `next/router`** for navigation in Pages Router components
- **Use `next/image`** for all images — configure new external domains in `next.config.js` under `images.remotePatterns`
- **Use `next/link`** for all internal navigation links
- **Declare new env vars** in `app/env/env.d.ts` before using them
- **Prefix client-exposed env vars** with `NEXT_PUBLIC_`
- **Use `next/dynamic` with `{ ssr: false }`** for components that use browser-only APIs (Draft.js, ReactPlayer, etc.)
- **Use `AppTemplate` → `AppHead`** for SEO metadata in pages — do not inline `next/head` directly
- **Use `appWithTranslation`** wrapper (already in `_app.tsx`) — pass `_nextI18Next` props from `getAppPageProps`
- **Update `middleware.ts` matcher** only when adding routes that must bypass JWT refresh

### Don't

- **Do NOT create `page.tsx` or `layout.tsx` files** — App Router is limited to sitemap support
- **Do NOT use `getStaticProps` or `getStaticPaths`** — all pages are SSR
- **Do NOT use `usePathname` from `next/navigation`** in Pages Router components — use `useRouter().pathname`
- **Do NOT add providers in `_document.tsx`** — only script injection belongs there; providers go in `_app.tsx`
- **Do NOT bypass `getAppPageProps`** for new pages — it handles auth, i18n, and context initialization
- **Do NOT remove a type suppression** without fixing the errors it hides
- **Do NOT switch font loading** as part of another change — follow the existing self-hosted or `next/font` setup
- **Do NOT add raw script tags to `_app.tsx`** — use `_document.tsx` for script injection

---

## Verification Checklist

Use this checklist when adding or modifying Next.js pages, routes, or configuration:

### New Page

- [ ] Page file is in `app/pages/` (not `app/app/`)
- [ ] Page exports a `getServerSideProps` function
- [ ] `getAppPageProps` is called inside `getServerSideProps`
- [ ] Return value includes `...(await getAppPageProps(...))` spread
- [ ] `getStaticProps` and `getStaticPaths` are NOT present
- [ ] `use client` directive is NOT present

### Navigation

- [ ] Internal links use `<Link>` from `next/link`
- [ ] Router access uses `useRouter` from `next/router` (not `next/navigation`)

### Images

- [ ] Images use `<Image>` from `next/image`
- [ ] New external image domains are added to `next.config.js` `images.remotePatterns`

### Environment Variables

- [ ] New env var is declared in `app/env/env.d.ts`
- [ ] Client-exposed vars use `NEXT_PUBLIC_` prefix
- [ ] Var is added to all relevant `app/env/*.env` files

### Client-Only Components

- [ ] Browser-only components use `next/dynamic` with `{ ssr: false }`

### SEO / Head

- [ ] Page metadata goes through `AppTemplate` → `AppHead`, not inline `<Head>`

### i18n

- [ ] New page includes `serverSideTranslations` call from `getAppPageProps` or directly
- [ ] New namespace keys are added to the translation files

---

## Change and Maintenance Metadata

### When to Update This File

Update this file when any of the following change:

- Next.js version upgrade (verify all patterns and remove deprecated APIs)
- Router architecture change (e.g., migration to App Router pages)
- New global data fetching helper that replaces or extends `getAppPageProps`
- New environment variable conventions or `env.d.ts` structure
- Changes to `_app.tsx` provider hierarchy
- Changes to `middleware.ts` matcher or JWT logic
- New required patterns established through `code-authoring` or by the owning engineering team
- New anti-patterns discovered during code review

### Verification Schedule

- **On Next.js upgrade**: Re-verify all sections against new version behavior; update `<!-- Last verified -->` date
- **Quarterly**: Spot-check 5 sections against live code; update date if still accurate
- **On PR review failure**: Add the missed pattern as a new convention or anti-pattern entry
