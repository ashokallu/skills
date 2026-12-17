---
description: React usage conventions for an app/ Next.js codebase — imports, component definitions, hooks, TypeScript types, context, conditional rendering, lists, event handlers, and anti-patterns.
applyTo: "app/**/*.tsx, app/**/*.ts, app/**/*.jsx, app/**/*.js"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD060 -->

# App React instructions

## Purpose

React engineering guidance for an `app/` Next.js codebase.
Covers React-specific conventions: import style, component definitions, native and custom hooks, TypeScript React types, context creation, conditional rendering, list keys, event handler naming, and prohibited patterns.
Complements (does not repeat) architecture, routing, Atomic Design layering, requesters, styling, auth, i18n, and testing conventions in `.github/instructions/app-frontend.instructions.md`.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

## Scope

- All TypeScript/JavaScript source files under `app/` — components, pages, hooks, utilities, contexts.
- Out of scope: CSS/SCSS styling patterns (`app-frontend.instructions.md :: Styling Conventions`), Go backend, infrastructure, E2E tests.
- Tech stack: React with Next.js and strict TypeScript. Read `app/package.json` on the active branch for versions.

---

## Quick Reference

| Category       | Rule                                                                                                                                      | Example                                                                                                                |
| -------------- | ----------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| React import   | Use new-style named imports; old-style only when calling `React.createContext` / `React.forwardRef` on the namespace                      | `app/components/atoms/Button/Button.tsx`, `app/pages/index.tsx`                                                        |
| Component type | Arrow function components only — no class components                                                                                      | `app/components/`                                                                                                      |
| Export         | Named export for library components; `export default` for Next.js pages and design-system barrels                                            | `app/components/atoms/Button/Button.tsx`, `app/pages/index.tsx`                                                        |
| `FC` variant   | `FC<Props>` standard; `FC<PropsWithChildren<Props>>` when children passed via props wrapper                                               | `app/components/atoms/Button/Button.tsx`                                                                               |
| `useContext`   | Never call `useContext(SomeContext)` directly in leaf components — always via `useXxx()` wrapper hook                                     | `app/utils/appContext/useAppContext.ts`                                                                            |
| `forwardRef`   | Form input atoms only; two equivalent typing variants — choose based on whether explicit `ForwardRefExoticComponent` annotation is needed | `app/components/atoms/TextInput/TextInput.tsx`, `app/components/atoms/RadioInput/RadioInput.tsx`                       |
| `memo()`       | Do not use in production UI without profiler evidence; use `useMemo`/`useCallback`/`next/dynamic` only for concrete render or bundle costs | Search production components                                                                                           |
| Key prop       | Always use semantic data IDs; never use array index                                                                                       | `app/components/templates/SurveyContent/SurveyContent.tsx`, `app/components/templates/ArticleContent/ArticleContent.tsx` |
| `'use client'` | Do not add — it has no effect under the Pages Router                                                                                     | See section 14a                                                                                                        |

---

## 1. React Import Style

Two styles can coexist while a codebase moves from old-style (React 16 default imports) to new-style (React 17+ JSX transform).

### 1a. Old style

Required when calling React namespace methods directly: `React.createContext`, `React.forwardRef`, `React.memo`.

```tsx
// app/components/atoms/Button/Button.tsx — old style required for namespace access
import React, { FC, useState, useEffect } from "react";

// app/utils/appContext/AppContext.ts — React.createContext requires namespace
import React, { useContext } from "react";
export const AppContext = React.createContext<AppContextValues>(
    DEFAULT_APP_CONTEXT,
);
```

### 1b. New style

Use when no direct namespace access is needed (most components, most hooks).

```tsx
// app/pages/index.tsx — new style; no namespace methods needed
import { FC, useState, useEffect } from "react";

// app/components/molecules/LoginDialog/LoginDialog.tsx
import { useContext, useEffect, useRef, useState } from "react";
```

### Rules

- **Do** use new-style named imports (`import { FC, useState } from 'react'`) for all new files unless you need namespace access.
- **Do** add `import React from 'react'` (or the combined namespace+named form) only when the file calls `React.createContext(...)`, `React.forwardRef(...)`, or `React.memo(...)` as a namespace expression. Named equivalents (`createContext`, `forwardRef`, `memo` imported as named exports) are acceptable too; the requirement is consistency within the file.
- **Do not** add `import React from 'react'` as a default import with no namespace usage — it is unnecessary with the React 17+ JSX transform.

---

## 2. Component Definitions

### 2a. Function components only

Use function components. Do not introduce class components, except for a reviewed error boundary (see section 15).

```tsx
// ✅ Correct — arrow function component
export const Button: FC<ButtonProps> = ({ children, ...rest }) => (
    <button {...rest}>{children}</button>
);

// ❌ Wrong — class component banned
class Button extends React.Component<ButtonProps> { ... }
```

### 2b. FC type variants

| Variant                        | When to use                                                                                                  |
| ------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| `FC<Props>`                    | Standard for most components; children typed explicitly in props interface                                   |
| `FC<PropsWithChildren<Props>>` | When children is always present and `children: ReactNode` belongs in the props wrapper, not in the interface |
| `FC<PropsWithChildren>`        | Provider components that accept only children                                                                |

```tsx
// Standard — app/components/atoms/Button/Button.tsx
export const Button: FC<PropsWithChildren<ButtonProps>> = ({
    children,
    theme = ButtonTheme.Primary,
    isLoading = false,
    className,
    ...rest
}) => { ... };

// Provider — app/utils/context/progress/ProgressContextProvider.tsx
export const ProgressContextProvider: FC<PropsWithChildren<ProgressContextProviderProps>> = ...
```

### 2c. Named vs default exports

```tsx
// ✅ Named export — ALL library components (atoms, molecules, organisms, hooks, utilities)
export const Button: FC<ButtonProps> = ...
export const useAppContext = (): AppContextValues => ...
export const getAppPageProps = async (...) => ...

// ✅ Default export — Next.js page components (required by Next.js Pages Router)
const HomePageComponent: FC<HomePageProps> = ({ ... }) => { ... };
export default HomePageComponent;  // app/pages/index.tsx

// ✅ Default export — design-system barrel re-exports only
// app/components/design-system/Button/index.ts
import Button from './Button';
export default Button;

// ❌ Wrong — default export for a library component
export default function Button() { ... }
```

### 2d. Props interface placement and extension

Props interface (or type) is declared inline, immediately above the component function. Extend HTML element attribute types when the component wraps a native element.

```tsx
// app/components/atoms/Button/Button.tsx — extends ButtonHTMLAttributes
interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    className?: string; // Always expose for parent override
    theme?: ButtonTheme;
    isLoading?: boolean;
}

// app/components/atoms/TextInput/TextInput.tsx — Omit conflicting attrs
interface TextInputProps extends Omit<
    InputHTMLAttributes<HTMLInputElement>,
    "id" | "type"
> {
    errorMessage?: string;
    name: string;
}
```

Both `interface` and `type` are used for props. `interface` is dominant and preferred for component props. Use `type` for union variants or mapped types.

### 2e. Spread remaining HTML attributes at tail

Always forward unconsumed props using `...rest` destructuring, placed last in the JSX element's props.

```tsx
export const Button: FC<PropsWithChildren<ButtonProps>> = ({
    className, theme, isLoading, children,
    ...rest   // ← Capture remaining HTML button attributes
}) => (
    <button className={clsx(...)} {...rest}>
        {children}
    </button>
);
```

### 2f. Enum pattern for visual variants

```tsx
// app/components/atoms/Button/Button.tsx — enum + lookup map pattern
export enum ButtonTheme {
    Primary,
    Secondary,
    None,
}

const buttonThemeMap: Record<ButtonTheme, string> = {
    [ButtonTheme.Primary]:
        "border-2 border-blue-700 bg-blue-700 text-white ...",
    [ButtonTheme.Secondary]:
        "bg-white border-2 border-blue-700 text-blue-700 ...",
    [ButtonTheme.None]: "",
};
```

Use enums + `Record<Enum, string>` lookup maps for multi-variant components. Do not embed long variant strings in conditional expressions.

---

## 3. Native Hooks — Reference and Patterns

### 3a. Hook summary

| Hook          | Notes                                                          |
| ------------- | -------------------------------------------------------------- |
| `useState`    | Typed generics for non-primitives                              |
| `useEffect`   | Return cleanup for listeners, subscriptions, and timers        |
| `useContext`  | Only via `useXxx()` wrapper hooks                              |
| `useCallback` | Stable callbacks passed to children                            |
| `useMemo`     | Expensive derived values                                       |
| `useRef`      | Explicit generic for nullable refs                             |
| `useReducer`  | Use only when several values change together (see 3h)          |
| `useId`       | Stable IDs for accessible form labels (see 3i)                 |

### 3b. `useState` patterns

```tsx
// Inferred for primitives — app/components/templates/SubmissionSlider/SubmissionForm.tsx
const [isLoading, setIsLoading] = useState(false);
const [submissionError, setSubmissionError] = useState("");

// Typed generic for complex types — app/components/templates/SurveyContent/SurveyContent.tsx
const [correctSet, setCorrectSet] = useState<Set<string>>(new Set());
const [mediaItems, setMediaItems] = useState<ContentItem[]>([]);

// Typed undefined — app/components/templates/SubmissionSlider/SubmissionSlider.tsx
const [nav, setNav] = useState<Slider | undefined>();

// Lazy initializer for expensive initial state — SubmissionForm.tsx
const [editorState, setEditorState] = useState(() => createEditorState());

// Nullable with nullish coalescing default — SubmissionContext.tsx
const [submission, setSubmission] = useState<Submission | null>(
    initialSubmission ?? null,
);
```

**Rules**:

- **Do** let TypeScript infer the type for `boolean`, `string`, `number` initial values.
- **Do** use a typed generic `useState<T>(initial)` for arrays, objects, `Set`, custom types, or union types (including `T | undefined` and `T | null`).
- **Do** use a lazy initializer `useState(() => expensiveCompute())` when the initial value requires non-trivial computation.
- **Do not** derive state from props at initialization unless the prop is truly a one-time seed — use the lazy initializer with a `useEffect` if the prop can change.

### 3c. `useEffect` — always return cleanup

Every `useEffect` that registers a listener, subscription, or timer MUST return a cleanup function.

```tsx
// app/hooks/useMediaQuery.ts — canonical cleanup pattern
useEffect(() => {
    const media = window.matchMedia(query);
    setMatches(media.matches);
    const listener = () => setMatches(media.matches);
    window.addEventListener("resize", listener);
    return () => window.removeEventListener("resize", listener); // ← always
}, [matches, query]);
```

**Rules**:

- **Do** always return a cleanup function when the effect registers event listeners, subscriptions, or timers.
- **Do** list all external dependencies in the dependency array; never suppress the exhaustive-deps rule without a documented justification comment.
- **Do not** use `useEffect` for data fetching that should happen server-side; use `getServerSideProps` + typed requesters instead (see `app-frontend.instructions.md :: Data Fetching`).
- **Do** guard `window`/`document` access inside `useEffect` to avoid SSR crashes.

### 3d. `useCallback` — when to use

```tsx
// app/components/templates/SubmissionSlider/SubmissionSlider.tsx
const handlePrevSlide = useCallback(() => {
    nav?.slickPrev();
}, [nav]);

const handleNextSlide = useCallback(() => {
    nav?.slickNext();
}, [nav]);
```

**Rules**:

- **Do** use `useCallback` for callbacks passed as props to child components when those children could otherwise re-render unnecessarily.
- **Do not** use `useCallback` for event handlers that are only referenced in the JSX of the same component — it adds overhead with no benefit.

### 3e. `useMemo` — when to use

```tsx
// app/components/pages/collections/CollectionOverview.tsx
const sortedCollections = useMemo(
    () => [...collections].sort((a, b) => a.title.localeCompare(b.title)),
    [collections],
);
```

**Rules**:

- **Do** use `useMemo` for computed values that are expensive to recalculate (sorting, filtering, derived state combining multiple values).
- **Do not** use `useMemo` for trivial derivations; the overhead is not worth it.
- **Do not** create objects or arrays inline in JSX props when the reference equality matters for a child component — memoize them.

### 3f. `useRef` — typing pattern

```tsx
// app/components/templates/SubmissionSlider/SubmissionSlider.tsx
const sliderRef = useRef<Slider | null>(null);
const containerRef = useRef<HTMLDivElement | null>(null);
```

**Rules**:

- **Do** type `useRef` with the explicit generic: `useRef<ElementType | null>(null)` for DOM refs.
- **Do** use `useRef` for mutable values that should not trigger re-render (e.g., storing a previous value, timer IDs, or slider instance).
- **Do not** use `useRef` to bypass stateful UI updates that belong in `useState`.

### 3g. `useContext` — never use directly in leaf components

```tsx
// ❌ Wrong — direct useContext in a component body
const appContext = useContext(AppContext);

// ✅ Correct — always consume via the dedicated wrapper hook
const appContext = useAppContext();
const progress = useProgress();
```

Every context must have a co-located `useXxx()` hook that wraps `useContext(XContext)`. Leaf components only call the wrapper hook, never `useContext(...)` directly.

### 3h. `useReducer`

Prefer multiple `useState` calls for independent values. Use `useReducer` only when several values must change together, and check for an existing example first.

### 3i. `useId`

When a form input needs an accessible ID, follow the project's existing approach: an explicit `name` or `id` prop, or `useId`.

---

## 4. Custom Hooks

### 4a. Global hooks in `app/hooks/`

| Hook                            | File                                         | Return type             | Notes                                                      |
| ------------------------------- | -------------------------------------------- | ----------------------- | ---------------------------------------------------------- |
| `useMediaQuery`                 | `app/hooks/useMediaQuery.ts`                 | `boolean`               | Default export; uses `window.matchMedia` + resize listener |
| `useTailwindTheme`              | `app/hooks/useTailwindTheme.ts`              | Resolved Tailwind theme | Runtime theme access for dynamic CSS calculations          |
| `useFeatureEnabled`             | `app/hooks/useFeatureEnabled.ts`             | `boolean`               | Reads one feature flag                                     |

### 4b. Context-bound hooks (co-located with context)

| Hook                 | File                                                                      | Returns                     |
| -------------------- | ------------------------------------------------------------------------- | --------------------------- |
| `useAppContext`    | `app/utils/appContext/useAppContext.ts`                               | `AppContextValues`        |
| `useProgress`        | `app/utils/context/progress/useProgress.ts`                               | `ProgressContextValues`     |
| `useSubmission`      | `app/components/templates/ArticleContent/contexts/SubmissionContext.tsx` | `SubmissionContextValues`   |
| `useContentContext`  | `app/components/molecules/DraftViewer/contentContext.ts`                  | `DraftContentMap`           |
| `useChipGroup`       | `app/components/design-system/ChipGroup/useChipGroup.ts`                     | `ChipGroupContext`          |
| `useLocalFormatDate` | `app/utils/date/useLocalFormatDate.ts`                                    | Locale-aware date formatter |

### 4c. Writing a new custom hook

```tsx
// app/hooks/useMediaQuery.ts — canonical example
const useMediaQuery = (query: string): boolean => {
    const [matches, setMatches] = useState(false);

    useEffect(() => {
        const media = window.matchMedia(query);
        setMatches(media.matches); // Initialize synchronously
        const listener = () => setMatches(media.matches);
        window.addEventListener("resize", listener);
        return () => window.removeEventListener("resize", listener); // Always clean up
    }, [matches, query]);

    return matches;
};

export default useMediaQuery;
```

**Rules**:

- **Do** name every custom hook with the `use` prefix. File must be named `useCamelCase.ts`.
- **Do** declare an explicit return type.
- **Do** place general-purpose hooks in `app/hooks/`; co-locate feature-scoped hooks with the relevant context or component they serve.
- **Do** return a single value for simple hooks; return a plain object `{ a, b }` for hooks that expose multiple values. Avoid returning arrays unless the hook is intentionally designed as a tuple (e.g., `[state, setter]`).
- **Do** clean up all side effects in `useEffect` return.
- **Do not** call hooks conditionally inside other hooks.
- **Do not** access `window` or `document` at the top level of a hook — guard inside `useEffect` to avoid SSR crashes.

---

## 5. `forwardRef`

### 5a. When to use

Use `forwardRef` for form input atoms that must expose a ref to parent components. React 19 also accepts `ref` as a regular prop; check the installed version and the surrounding components before choosing. Examples: `TextInput`, `RadioInput`, `CheckboxInput`, `Select`, `TextAreaInput`.

### 5b. Two equivalent typing variants

**Variant 1 — explicit `ForwardRefExoticComponent` annotation** (preferred when the export symbol needs the full type visible):

```tsx
// app/components/atoms/TextInput/TextInput.tsx
export const TextInput: ForwardRefExoticComponent<TextInputProps> = forwardRef<
    HTMLInputElement,
    TextInputProps
>((props, ref) => {
    return <input ref={ref} {...props} />;
});
```

**Variant 2 — inferred type** (acceptable when the type is inferable from usage):

```tsx
// app/components/atoms/RadioInput/RadioInput.tsx
export const RadioInput = forwardRef<HTMLInputElement, RadioInputProps>(
    (props, ref) => <input ref={ref} {...props} />,
);
```

**Rules**:

- **Do** use `forwardRef` only on form input atoms that must expose a ref.
- **Do not** use `forwardRef` on container or presentational components — it is not needed there.
- **Do** provide both the ref type and the props type as generic parameters.

---

## 6. `memo()` — Only with evidence

Prefer these tools before `React.memo()`:

- `useMemo` — memoize expensive derived values
- `useCallback` — stabilize callback references passed to children
- `next/dynamic` with `ssr: false` — lazy-load heavy browser-only components

**Rule**: Do not introduce `React.memo()` without a profiler-backed performance justification and explicit code review.

---

## 7. Context Patterns

### 7a. Context creation

Three patterns, based on whether a meaningful default exists:

```tsx
// Pattern A — typed default value (global contexts with sensible defaults)
// app/utils/appContext/AppContext.ts
export const AppContext = React.createContext<AppContextValues>(
    DEFAULT_APP_CONTEXT,
);

// Pattern B — undefined sentinel (forces Provider presence; throws-on-miss)
// app/components/molecules/FileUploadInput/FileUploadsContext.tsx
const FileUploadsContext = createContext<FileUploadsContextValue | undefined>(
    undefined,
);

// Pattern C — NO_OP default actions (suppressible defaults for optional contexts)
// app/components/templates/ArticleContent/contexts/SubmissionContext.tsx
const SubmissionContext = React.createContext<SubmissionContextValues>(
    DEFAULT_SUBMISSION_CONTEXT,
);
```

**Rules**:

- **Do** pass a typed default value to `createContext<T>(default)` — it keeps the type parameter explicit.
- **Do** use `createContext<T | undefined>(undefined)` when the context MUST be provided by a `Provider` and consuming without a `Provider` is a programming error. Pair with a runtime check in the hook wrapper.
- **Do not** pass `null` as the default without a good reason — it forces consumers to null-check in ways that obscure logic.

### 7b. Provider component pattern

Feature-scoped contexts own their Provider component. The Provider is always a named function component that encapsulates the `useState` logic.

```tsx
// app/utils/context/progress/ProgressContextProvider.tsx
export const ProgressContextProvider: FC<
    PropsWithChildren<ProgressContextProviderProps>
> = ({ rootProgress, apiRequester, children }) => {
    const [progressMap, setProgressMap] = useState<ProgressMap>(
        buildProgressMap(rootProgress),
    );

    return (
        <ProgressContext.Provider
            value={{ progressMap, storeProgress, deleteProgress }}
        >
            {children}
        </ProgressContext.Provider>
    );
};
```

### 7c. Co-located `useXxx()` hook — mandatory

Every context must have a custom hook that wraps `useContext(XContext)`. The hook is the only public API for consuming the context.

```tsx
// app/utils/appContext/useAppContext.ts — canonical wrapper hook
export const useAppContext = (): AppContextValues => {
    const appContext = useContext(AppContext);
    return appContext ?? {};
};
```

**Rules**:

- **Do** create a `useXxx()` hook in the same file as the context (or as a sibling file in the same directory).
- **Do** declare an explicit return type on the hook.
- **Do not** export the raw `Context` object for direct consumption via `useContext(TheContext)` — only export the wrapper hook.

### 7d. When to add a new context

| Need                                                    | Solution                                                                              |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| Request-seeded read-only state visible across all pages | Add field to `AppContextValues` + seed in `getAppPageProps`                       |
| Client mutable state shared across all pages            | Add to `ProgressContextProvider` or create a new global context mounted in `_app.tsx` |
| Feature-scoped mutable state (subtree only)             | Create a new `Context` + `Provider` wrapping only the relevant subtree                |
| Per-component interactive state                         | `useState` in the component                                                           |

### 7e. Context Provider nesting (from `app/pages/_app.tsx :: MyApp`)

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

Mount only global contexts in `_app.tsx`. Feature-scoped contexts wrap only the component subtree that needs them.

---

## 8. TypeScript React Types

### 8a. Type reference table

| Type                                      | When to use                                                           | Example                                                                         |
| ----------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| `FC<Props>`                               | Explicit component type with props                                    | `app/components/atoms/Button/Button.tsx`                                        |
| `FC<PropsWithChildren<Props>>`            | Props interface + children via wrapper                                | `app/components/atoms/Button/Button.tsx`                                     |
| `PropsWithChildren<T>`                    | Props type that includes `children: ReactNode`                        | `app/utils/context/progress/ProgressContextProvider.tsx`                     |
| `ReactNode`                               | `children` in interfaces; any renderable value                        | `app/components/molecules/FileUploadInput/FileUploadsContext.tsx`               |
| `ReactElement`                            | Test utility return types; when you need an element (not string/null) | `app/testing/utils.tsx`                                                      |
| `JSX.Element`                             | Narrow label prop that must be a JSX element                          | `app/components/atoms/TextInput/TextInput.tsx`                                 |
| `ForwardRefExoticComponent<Props>`        | Explicit type annotation for `forwardRef` components                  | `app/components/atoms/TextInput/TextInput.tsx`                               |
| `ButtonHTMLAttributes<HTMLButtonElement>` | Interface extension for button wrappers                               | `app/components/atoms/Button/Button.tsx`                                        |
| `InputHTMLAttributes<HTMLInputElement>`   | Interface extension for input wrappers                                | `app/components/atoms/TextInput/TextInput.tsx`                                  |
| `Dispatch<SetStateAction<T>>`             | Context setter exposed to consumers                                   | `app/utils/context/progress/LoginContext.tsx`                                   |
| `GetServerSideProps<Props>`               | Type annotation for page's `getServerSideProps`                       | `app/pages/index.tsx`                                                           |

### 8b. `children` typing rules

```tsx
// Option 1: FC<PropsWithChildren<Props>> — preferred when children is always present
export const Button: FC<PropsWithChildren<ButtonProps>> = ({ children }) => ...

// Option 2: children?: ReactNode in the interface — preferred when children is optional
interface AccordionProps {
    children: React.ReactNode;
    title: React.ReactNode;
}
```

**Rule**: Use `PropsWithChildren<Props>` when the component always accepts children and children is not a named variant. Use `children?: ReactNode` in the interface when children is optional or when the interface already has many members.

### 8c. Prohibitions

- **`any` is banned** for props interfaces and function signatures. Use `unknown` + type guard for genuinely unknown shapes.
- **Do not** suppress TypeScript errors with `// @ts-ignore` in new code. Remove an existing `@ts-nocheck` only together with fixes for the errors it hides.

---

## 9. Conditional Rendering

Three patterns are used. Prefer in the order shown.

### 9a. Short-circuit — dominant pattern

```tsx
// app/components/templates/ArticleContent/ArticleContent.tsx
{
    overviewVideo && <OverviewVideoCard overviewVideo={overviewVideo} />;
}

// app/components/templates/AppTemplate/AppTemplate.tsx
{
    openLoginDialog && <LoginDialog isReg={isReg} />;
}

// app/components/atoms/FileUploadInput/FileUploadInput.tsx
{
    errorMessage && <p className="text-sm text-red-400">{errorMessage}</p>;
}
```

Use when rendering or not rendering a single element based on a truthy/falsy value.

**Warning**: for number values, `{count && <Component />}` renders `0` when count is 0. Use `{count > 0 && <Component />}` or `{!!count && <Component />}` instead.

### 9b. Ternary — for binary alternates

```tsx
// app/components/atoms/Button/Button.tsx
{
    isLoading ? <LoadingSpinner /> : children;
}
```

Use when rendering one of two elements based on a condition. Do not nest ternaries.

### 9c. Boolean coercion

```tsx
// app/components/templates/ArticleContent/ArticleStep.tsx
const showForm = !!user && isEnabled;
```

Use `!!` to explicitly coerce a value to boolean before using it in conditions — avoids rendering `undefined` or `null` as `"false"`.

### 9d. Nullish coalescing for defaults

```tsx
activeUnit ?? null;
initialSubmission ?? null;
```

Use `??` (not `||`) for null/undefined defaults, since `||` also swallows `false`, `0`, and `""`.

---

## 10. Lists and Keys

### 10a. Always use semantic data IDs

```tsx
// app/components/templates/SurveyContent/SurveyContent.tsx
{
    questions.map((question) => (
        <SurveyQuestion key={`survey-question-${question.id}`} {...question} />
    ));
}

// app/components/templates/ArticleContent/ArticleContent.tsx
{
    sections.map((section) => (
        <ArticleSection key={`article-section-${section.id}`} {...section} />
    ));
}

// app/components/pages/submission/SubmissionForm.tsx
{
    mediaItems.map((item) => <MediaItem key={item.id} item={item} />);
}
```

### 10b. Template literal prefix when disambiguation is needed

Use a descriptive prefix with a template literal when multiple lists of the same type render in the same parent, or when the ID alone is not globally unique in the rendered tree.

```tsx
key={`survey-question-${question.id}`}
key={`article-section-${sectionId}`}
```

### Rules

- **Do** always set `key` to a stable, unique identifier from the data (`id`, `slug`, `categoryId`, etc.).
- **Do not** use array index as `key` — reordering or inserting items then attaches state to the wrong element.
- **Do not** use random values (e.g., `Math.random()`, `Date.now()`) as keys — they change on every render and force remount.

---

## 11. Event Handler Naming

### 11a. Internal handlers

Functions defined inside the component that handle DOM events use the `handleXxx` prefix.

```tsx
// app/components/pages/article/ArticleSummary.tsx
const handleNextItemClick = () => { ... };

// app/components/templates/SubmissionSlider/SubmissionSlider.tsx
const handlePrevSlide = useCallback(() => { nav?.slickPrev(); }, [nav]);
```

### 11b. Prop callbacks

Props that are callbacks use the `onXxx` prefix.

```tsx
// app/components/organisms/UnitCompletionModal/UnitCompletionModal.tsx
onClose={() => setIsOpen(false)}

// Inline simple handlers are acceptable for one-liner prop callbacks
<Button onClick={() => setIsOpen(false)}>Close</Button>
```

### Rules

- **Do** use `handleXxx` for internal event handler functions defined in the component body.
- **Do** use `onXxx` for prop names that receive callback functions from the parent.
- **Do** define handlers with `useCallback` when they are passed as props to child components (stabilize reference).
- **Do not** define lengthy handler logic inline in JSX `onClick={...}` — extract to a named `handleXxx` function.

---

## 12. Component File Internal Structure

Top-to-bottom order within every component file:

```
1. Imports
   React/Next.js → third-party → @/components → @/utils → @/api → @/const → @/types → relative

2. Enums (visual variant types — e.g., ButtonTheme)

3. Props interface / type (inline, immediately above the component function)

4. Constant variant lookup maps (enum → Tailwind class strings — e.g., buttonThemeMap)

5. export const ComponentName: FC<Props> = (...) => {
     // a. Hook calls (always at the top of the function body)
     // b. Derived values and stable callbacks (useMemo, useCallback)
     // c. Event handlers (handleXxx functions)
     // d. return (JSX)
   };

6. [Page files only] export const getServerSideProps: GetServerSideProps<Props> = async ({ req }) => { ... };

7. [Page files only] export default ComponentName;
```

**Rules**:

- **Do not** mix hook calls with conditional logic — hooks must always run in the same order (React rules of hooks).
- **Do** declare all hooks unconditionally at the top of the function body before any conditional logic or early returns.
- **Do not** place helper functions that don't use any hook or closure variable inside the component body — move them outside or to a separate utility file.

---

## 13. Atomic Design — React-Level Conventions

This section covers the React-specific rules per layer. Architecture, import direction rules, and layer definitions live in `app-frontend.instructions.md :: Component Architecture`.

### 13a. Data fetching per layer

| Layer        | Data source                                                                                           |
| ------------ | ----------------------------------------------------------------------------------------------------- |
| `atoms/`     | Props only — never fetch data                                                                         |
| `molecules/` | Props only or highly scoped local state — never full-page fetches                                     |
| `organisms/` | May access `useAppContext`, `useProgress`, or other global hooks; may receive fetched data as props |
| `templates/` | Props only — structural layout, no data access                                                        |
| `pages/`     | Receives fetched data from the paired Next.js page's `getServerSideProps`                             |

### 13b. Context consumption per layer

- `atoms/`: never consume feature contexts
- `molecules/`: never consume global feature contexts
- `organisms/`: may consume `useAppContext()`, `useProgress()` — confirm access is appropriate for the feature
- `templates/`: never consume any feature context (layout-only)
- `pages/` components: consume as needed via hooks

---

## 14. Next.js + React Integration

### 14a. `'use client'` and `'use server'`

`'use client'` and `'use server'` are App Router conventions. In this example the UI uses the Pages Router, and `app/app/` hosts only sitemap exports and route handlers.

**Rule**: Do not add `'use client'` to Pages Router components. If a component must access browser APIs (`window`, `document`), guard the access inside `useEffect` instead.
Do not add `'use server'` to app code either; Pages Router data functions, API
routes, middleware, and App Router sitemap handlers are the current server
surfaces.

### 14b. `next/dynamic` with `ssr: false`

Use `next/dynamic` with `ssr: false` for components that use browser-only libraries (Draft.js, react-player, etc.):

```tsx
// app/components/templates/ArticleContent/components/ArticleStep.tsx
const DraftViewer = dynamic(
    () =>
        import("@/components/molecules/DraftViewer/DraftViewer").then(
            (m) => m.DraftViewer,
        ),
    { ssr: false, loading: () => <LoadingSpinner /> },
);

// app/components/design-system/homepage/Carousel/CarouselTextVisual.tsx
const ReactPlayer = dynamic(() => import("react-player"), { ssr: false });
```

**Rules**:

- **Do** use `ssr: false` only for components that genuinely cannot SSR (access `window`, `document`, WebGL, etc.).
- **Do** provide a `loading` fallback when the lazy-loaded component is visible above the fold.
- **Do not** use `ssr: false` as a workaround for fixing SSR errors — fix the root cause instead.

### 14c. `reactStrictMode: true`

`next.config.js` sets `reactStrictMode: true`. This causes React to double-invoke component functions, state initializers, and effects in development. This is intentional; do not disable it.

**Rule**: Strict mode does not double-invoke in production builds. Test with strict mode enabled in development, and confirm production-only bugs against a production build.

### 14d. `next/link` and `next/image`

```tsx
import Link from 'next/link';
import Image from 'next/image';

// Link wraps anchor — do not nest <a> inside <Link> in Next.js 13+
<Link href={routes.article(slug)}>
    <span>{title}</span>
</Link>

// Image requires explicit width/height; unoptimized: true is set in next.config.js
// (no automatic WebP/AVIF conversion — serve optimized images from source)
<Image src={imageUrl} alt={title} width={400} height={300} />
```

**Rules**:

- **Do** use `next/link` for all internal page navigation — never raw `<a href>` for route changes.
- **Do** use `next/image` for all images — provides lazy loading and layout shift prevention.
- Note: `next.config.js` sets `unoptimized: true` — Next.js image optimization pipeline (WebP/AVIF auto-conversion) is disabled. Serve pre-optimized images from the asset source.

### 14e. SVG imports

SVGs in `app/public/images/icons/` are imported as React components via `@svgr/webpack`:

```tsx
import SearchIcon from "@/public/images/icons/icon-search.svg";

<SearchIcon className="w-5 h-5" aria-hidden="true" />;
```

**Rule**: Import SVGs via the alias path, not relative paths. Use inline SVG components for icons — do not use `<img src=...>` for SVGs that need color theming.

---

## 15. Error Boundaries

This example has no class-based React error boundaries. Error handling is implemented via:

- `app/pages/_error.tsx` — Next.js custom error page for unhandled exceptions and 4xx/5xx responses
- `Sentry.captureException(error)` — client-side manual error capture in catch blocks
- `hasError` flag — all API responses from typed requesters
- `ErrorAuthTokenRequired` sentinel — auth failures in `ApiRequester`

**Rule**: Do not introduce React error boundary classes. If a specific subtree requires isolated error handling, discuss with the team before introducing a new pattern.

---

## 16. Anti-Patterns (Prohibited)

Avoid the following patterns unless the project already uses them deliberately.

| Anti-Pattern                                                | Status and Rule                                                                                                                                           |
| ----------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Class components (`class X extends React.Component`)        | Use arrow function components exclusively.                                                                                          |
| `React.memo()` / `memo()`                                   | Use `useMemo`, `useCallback`, and `next/dynamic` for performance.                                                                 |
| `useReducer`                                                | Prefer multiple `useState` calls; add a context + typed setters if state is shared.                                            |
| `styled-components`                                         | Use Tailwind + SCSS modules. A listed dependency does not prove usage; check source imports first.                             |
| Raw `fetch()` in pages or components                        | All API calls go through `ApiRequester`, `LegacyApiRequester`, or `CMSRequester`.                                                         |
| Direct `useContext(SomeContext)` in leaf components         | Always consume via `useXxx()` wrapper hook.                                                                                                   |
| `'use client'` / `'use server'` directives in UI components | Pages Router dominates; guard browser APIs in `useEffect` instead.                                                                            |
| Array index as React `key` prop                             | Always use stable semantic data IDs.                                                                                                          |
| `any` in component props or function signatures             | Strict mode rejects only implicit `any`; avoid explicit `any` too. Use `unknown` + type guard.                                                                                         |
| Atoms importing molecules or organisms                      | **Strictly forbidden.** Always import downward: organisms → molecules → atoms.                                                                            |
| Error boundary classes                                      | Use `_error.tsx` + Sentry + `hasError` pattern.                                                                                               |
| Inline `style={{ ... }}` for static properties              | Use Tailwind or SCSS modules; reserve inline styles for runtime-calculated values only (e.g., dynamic widths from JS math). |

---

## Verification Checklist

- [ ] All new components are arrow function components with named exports (not class components, not default exports).
- [ ] `FC<Props>` or `FC<PropsWithChildren<Props>>` type is applied; no untyped components.
- [ ] Props interface uses `interface` (or `type` for unions) and is placed inline, above the component.
- [ ] Components that wrap native elements extend the appropriate HTML attribute type and spread `...rest`.
- [ ] React imports use new-style named imports (`import { FC, useState } from 'react'`) unless namespace access is needed.
- [ ] No `React.memo()` in new code.
- [ ] `useEffect` has a cleanup return wherever it registers listeners, subscriptions, or timers.
- [ ] `useCallback` is used for callbacks passed to child components; not used for handlers used only in the same component's JSX.
- [ ] Custom hooks have the `use` prefix, declare an explicit return type, and are in `app/hooks/` or co-located.
- [ ] Every context has a co-located `useXxx()` hook; no `useContext(X)` directly in leaf components.
- [ ] `forwardRef` is used only for form input atoms and has explicit type parameters.
- [ ] Event handlers are named `handleXxx` (internal) or `onXxx` (prop callbacks).
- [ ] List keys use stable semantic data IDs — never array index.
- [ ] Conditional rendering uses short-circuit for single elements and ternary for binary alternates; no nested ternaries.
- [ ] No `'use client'` or `'use server'` directives added to any file.
- [ ] `next/dynamic` with `ssr: false` used only for truly browser-only components.
- [ ] `any` does not appear in any new props interface or function signature.
- [ ] Internal navigation uses `next/link`; images use `next/image`.

---

## Change and Maintenance Metadata

- **Update expectations**: Update this file when:
    - React major version changes and new hooks are stabilized (e.g., `useActionState`, `useOptimistic`).
    - The project adopts the App Router and `'use client'` becomes a used pattern.
    - New custom hooks are added to `app/hooks/` or new context-bound hooks are created.
    - New `forwardRef` usage appears outside form input atoms.
    - `memo()` is intentionally adopted after profiler-backed justification.
    - Any anti-pattern from §16 is intentionally introduced (update the table entry and remove the prohibition).
- **Owners**: Frontend engineers responsible for `app/components/`, `app/hooks/`, and `app/utils/context/`.
