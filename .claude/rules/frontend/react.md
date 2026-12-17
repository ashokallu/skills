---
description: React conventions — component design, TypeScript props, hooks, refs, context, rendering, forms, performance, errors, and accessibility.
paths:
  - "**/*.tsx"
  - "**/*.jsx"
  - "**/hooks/**/*.ts"
---

<!-- markdownlint-disable MD013 MD060 -->

# React instructions

## Purpose and scope

Use these rules for components, hooks, contexts, and client interactions.
Project conventions take precedence. Before applying a version-specific API,
read the React, TypeScript, and framework versions from the nearest manifest and
lockfile.

Styling belongs in [styling.md](styling.md), and routing or server rendering in
[nextjs.md](nextjs.md).

## Discover local patterns

```bash
git grep -nE '"(react|react-dom|next|typescript|react-hook-form|@tanstack/react-query)"' -- '*package.json'
git grep -nE 'createContext|forwardRef|memo\(|useReducer|ErrorBoundary|"use client"' -- '*.ts' '*.tsx'
git ls-files '*.tsx' | xargs -r -n1 dirname | sort | uniq -c | sort -nr | head -30
```

Compare at least two maintained siblings. Frequency is useful evidence but is
not proof that an old pattern should spread. Do not migrate neighboring files
only to make them match a new component.

---

## Quick reference

| Topic | Default |
| --- | --- |
| Components | Functions with explicit props |
| Exports | Follow the project; framework entrypoints may require default exports |
| Local state | Minimal, non-derived state |
| Effects | Synchronize with external systems and clean them up |
| Context | Expose a typed hook and fail clearly when a provider is required |
| Keys | Stable identity from the data |
| Memoization | Use for a measured cost or required reference stability |
| Errors | Use the framework's route boundary plus local recovery where useful |
| Accessibility | Native semantic elements before ARIA |

---

## 1. Components and props

```tsx
import type { ButtonHTMLAttributes, ReactNode } from "react";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    children: ReactNode;
    isLoading?: boolean;
    variant?: "primary" | "secondary";
}

const variantClass: Record<NonNullable<ButtonProps["variant"]>, string> = {
    primary: "bg-blue-700 text-white",
    secondary: "border border-blue-700 text-blue-700",
};

export function Button({
    children,
    className,
    disabled,
    isLoading = false,
    type = "button",
    variant = "primary",
    ...rest
}: ButtonProps) {
    return (
        <button
            {...rest}
            aria-busy={isLoading || undefined}
            className={clsx(variantClass[variant], className)}
            disabled={disabled || isLoading}
            type={type}
        >
            {children}
        </button>
    );
}
```

- Match whether the project uses function declarations, arrow functions, or
  `FC`. Type `children` explicitly; current `FC` types do not add it.
- Extend native element props when wrapping an element, and use `Omit` for
  attributes the component owns.
- Be deliberate about spread order. Put owned accessibility and safety props
  after `...rest` when callers must not override them.
- Use a typed lookup for visual variants instead of nested conditionals.
- Keep helpers outside the component when they do not need props or state.
- Avoid boolean combinations that allow impossible states. Use a discriminated
  union:

  ```tsx
  type Result =
      | { status: "loading" }
      | { status: "error"; message: string }
      | { status: "ready"; items: Item[] };
  ```

### File order

Imports, types, constants, component, local subcomponents, and required framework
exports is a common order. Follow the surrounding files when they differ.

### Component boundaries

In an atomic-design repository, dependencies usually point downward:

| Layer | Responsibility |
| --- | --- |
| Atoms | One control or display primitive; props only |
| Molecules | Small compositions and local interaction |
| Organisms | Feature sections; may use feature state |
| Templates | Layout |
| Pages | Compose fetched data into templates |

Apply this only if the project uses it. Otherwise follow its feature or package
boundaries.

---

## 2. State

```tsx
const [query, setQuery] = useState("");
const [selectedId, setSelectedId] = useState<string | null>(null);
const [editorState, setEditorState] = useState(() => createEditorState());

const visibleItems = items.filter((item) => item.title.includes(query));
```

- Infer simple primitive types; annotate nullable values, unions, and collections.
- Use a lazy initializer for expensive initial work.
- Derive values during render rather than copying them into state.
- Use functional updates when the next value depends on the previous value.
- Update arrays, maps, sets, and objects immutably.
- Reset a subtree by changing its `key`, rather than syncing several states in an
  effect.
- Use `useReducer` when related transitions are easier to express and test as
  actions. Keep independent values in `useState`.

Copy before sorting:

```tsx
const sortedItems = useMemo(
    () => [...items].sort((a, b) => a.title.localeCompare(b.title)),
    [items],
);
```

Calling `items.sort()` mutates the prop, even inside `useMemo`.

---

## 3. Effects

Use an effect to synchronize with a system outside React. Put event-specific work
in the event handler.

```tsx
useEffect(() => {
    const media = window.matchMedia(query);
    const update = () => setMatches(media.matches);

    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
}, [query]);
```

- Clean up listeners, subscriptions, timers, and in-flight work.
- List every reactive dependency. Restructure code instead of suppressing the
  hook lint rule.
- Guard asynchronous results against unmounts and out-of-order responses, usually
  with `AbortController`.
- Access `window` and `document` only in browser-only code.
- Expect Strict Mode to run setup and cleanup an extra time in development. Fix
  non-idempotent effects instead of disabling it.
- Fetch through the framework or existing data library when it owns caching,
  server rendering, retries, or invalidation.

---

## 4. Refs

```tsx
const inputRef = useRef<HTMLInputElement>(null);
const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);
```

- Use refs for DOM access and mutable values that do not affect rendering.
- Do not read or write refs during render except for predictable initialization.
- Use state for anything the user should see change.
- In React 19, function components can receive `ref` as a prop. Earlier versions
  need `forwardRef`. Match the supported version and surrounding API.
- Expose a ref when callers need focus, measurement, or library integration.

---

## 5. Custom hooks

```tsx
export function useMediaQuery(query: string): boolean {
    const [matches, setMatches] = useState(false);

    useEffect(() => {
        const media = window.matchMedia(query);
        const update = () => setMatches(media.matches);
        update();
        media.addEventListener("change", update);
        return () => media.removeEventListener("change", update);
    }, [query]);

    return matches;
}
```

- Name hooks `useSomething` and call them unconditionally.
- Give shared hooks an explicit return type.
- Return one value directly, a tuple for a familiar pair, or an object for several
  named values.
- Extract a hook to share stateful behavior or isolate synchronization, not merely
  to shorten a component.
- Place it with its feature until another feature genuinely needs it.
- Define server-rendered behavior so the first client render matches.

---

## 6. Context

```tsx
interface SessionContextValue {
    user: User | null;
    signOut: () => Promise<void>;
}

const SessionContext = createContext<SessionContextValue | undefined>(undefined);

export function useSession(): SessionContextValue {
    const value = useContext(SessionContext);
    if (value === undefined) {
        throw new Error("useSession must be used within SessionProvider");
    }
    return value;
}
```

- Use an `undefined` sentinel when a provider is mandatory. Use a typed default
  only when it is meaningful.
- Do not use no-op actions that hide a missing provider.
- Consume context through the exported hook.
- Put providers around the smallest subtree that needs them.
- Memoize a provider value when a new reference would cause costly consumer
  updates. Split frequently changing state from stable actions if measured.

| Need | Location |
| --- | --- |
| One component | Local state |
| Nearby components | Closest common parent |
| Deep feature subtree | Feature context |
| Server data | Framework or query cache |
| Shareable filters and pagination | URL |

---

## 7. Conditional rendering and lists

```tsx
{message && <ErrorMessage>{message}</ErrorMessage>}
{items.length > 0 && <ItemList items={items} />}
{isLoading ? <LoadingState /> : <Content />}

{items.map((item) => (
    <ItemRow key={item.id} item={item} />
))}
```

- `{count && <Badge />}` renders `0`. Use `count > 0`.
- Use `??` for nullish defaults; `||` also replaces `0`, `false`, and `""`.
- Prefer an early return or helper over nested ternaries.
- Never use `Math.random()` or the current time as a key. Use an index only for a
  static list that cannot be reordered, filtered, or edited.
- Design loading, empty, error, partial, and permission-denied states explicitly.

---

## 8. Events and forms

- Name internal handlers `handleSomething` and callback props `onSomething`.
- Keep short handlers inline; extract logic with several steps.
- Disable or guard repeat submission while a request is pending. Server-side
  idempotency is still required for consequential actions.
- Associate every field with a visible label. Connect help and errors through
  `aria-describedby`, and set `aria-invalid` when appropriate.
- Preserve user input after a recoverable error and move focus to a useful place.
- Treat client validation as user feedback. Validate and authorize on the server.

```tsx
const errorId = `${inputId}-error`;

<label htmlFor={inputId}>Email</label>
<input
    aria-describedby={error ? errorId : undefined}
    aria-invalid={Boolean(error)}
    id={inputId}
    type="email"
/>
{error && <p id={errorId} role="alert">{error}</p>}
```

Use `useId` for reusable components when callers do not supply an ID. Do not use
it for list keys.

---

## 9. Performance

1. Measure with the React Profiler, bundle analysis, or user metrics.
2. Move state closer to its consumer and reduce render work.
3. Fix unstable keys, large subtrees, and repeated requests.
4. Add `memo`, `useMemo`, or `useCallback` for a demonstrated cost or a child whose
   memoization depends on stable references.

Check whether React Compiler is enabled before adding manual memoization. Load
heavy or browser-only components lazily, provide a fallback, and reserve their
space to avoid layout shift.

---

## 10. Errors and unsafe HTML

- Use existing route-level error handling and monitoring.
- Add an error boundary when one widget can fail and recover independently.
  Boundaries do not catch event-handler or ordinary asynchronous errors.
- Show useful recovery text without exposing internal messages.
- Capture an unexpected error once, at the layer that has useful context.
- Avoid `dangerouslySetInnerHTML`. If required, sanitize at a defined trust
  boundary with the project's approved sanitizer and test hostile input.
- Validate untrusted link protocols; escaping text does not make a
  `javascript:` URL safe.

---

## 11. Accessibility

- Use a `button` for actions and a link for navigation.
- Preserve heading order and landmarks.
- Give icon-only controls an accessible name and hide decorative icons.
- Use an established accessible primitive for dialogs, menus, tabs, and comboboxes.
- Restore focus after a dialog closes and support expected keyboard behavior.
- Announce asynchronous status only when a user needs it.

---

## 12. TypeScript

- Avoid `any` in props and public functions. Parse or narrow `unknown` values.
- Do not use an assertion to hide missing runtime validation.
- Prefer `@ts-expect-error` with a reason over `@ts-ignore` when suppression is
  unavoidable.
- Derive handler and response types from shared contracts where available.
- Use exhaustive checks for discriminated unions.

## Verification checklist

- [ ] The component follows local export, typing, and folder conventions.
- [ ] State is minimal and props are not mutated.
- [ ] Effects synchronize external systems, clean up, and have full dependencies.
- [ ] Required providers fail clearly when missing.
- [ ] Keys are stable.
- [ ] Loading, empty, error, and permission states are handled.
- [ ] Keyboard use, accessible names, focus, and error announcements were checked.
- [ ] Memoization has a reason.
- [ ] Type checking, lint, and behavior-focused tests pass.
