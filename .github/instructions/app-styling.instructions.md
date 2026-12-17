---
description: All CSS/SCSS/Tailwind styling conventions for app/ — tokens, file structure, import order, component patterns, responsive design, dark mode, typography, animation, and anti-patterns. Use for any styling task in app/, after checking the project's own tokens and config.
applyTo: "app/**/*.ts, app/**/*.tsx, app/**/*.js, app/**/*.jsx, app/**/*.scss, app/**/*.css, app/tailwind.config.js, app/postcss.config.js"
---

<!-- Last verified: 2026-12-17 for internal consistency; project facts must be discovered in the adopting checkout -->
<!-- markdownlint-disable MD013 MD031 MD032 MD060 -->

# App styling conventions

## Purpose

Reference for styling conventions in `app/`. Covers every tool in the stack — Tailwind CSS, SCSS Modules, global SCSS, and CSS files — so agents never invent patterns or fall back to community defaults that contradict this project's choices.

For TypeScript/React component patterns and runtime behaviour, see `app-frontend-conventions.instructions.md` and `app-frontend.instructions.md`. This file covers **only** styling: tokens, file placement, class authoring, imports, and anti-patterns.

Paths, symbols, scripts, versions, and component names in this file describe an example application layout. Treat them as patterns, not facts: locate the equivalent in the checkout, follow the project's own convention when it differs, and do not create a missing file only to match this guide. Where a rule depends on a tool the project does not use, skip it.

The token tables show an example scale. Read `app/tailwind.config.js` for the real names and values before using one.

## Scope

- **In scope**: `app/styles/`, `app/tailwind.config.js`, `app/postcss.config.js`, all `*.module.scss` files, all `.css` files under `app/components/`, design token usage in JSX/TSX.
- **Out of scope**: Non-styling TypeScript/React patterns (see `app-frontend-conventions.instructions.md`), backend Go code, E2E tests, infrastructure.

---

## 1. Stack Overview

| Layer                | Tool                                         |
| -------------------- | -------------------------------------------- |
| Utility-first CSS    | Tailwind CSS v3 (config in JavaScript)       |
| Component-scoped CSS | SCSS Modules (`*.module.scss`) with Dart Sass |
| Global styles        | SCSS + CSS (`app/styles/`)                   |
| Class composition    | `clsx`                                       |
| Form resets          | `@tailwindcss/forms`                         |
| Scrollbar utilities  | `tailwind-scrollbar`                         |
| JS animation         | Framer Motion                                |
| Font                 | `@fontsource/inter`                          |

Read `app/package.json` for installed versions. Tailwind CSS v4 moves configuration into CSS, so check the major version before applying the config guidance below.

**Guiding principle**: Tailwind utilities first. SCSS Modules only when Tailwind cannot express the requirement (complex selectors, pseudo-elements, `max-height` animation). Global SCSS for cross-cutting component classes (`heading*`, `body*`, `btn-*`, `link-*`). Never invent a new CSS approach when one of these tools covers it.

---

## 2. File and Folder Structure

```
app/styles/                          ← ALL global styles live here
│   globals.scss                     ← single entry point; _app.tsx imports this only
│   typography.css                   ← ds-text-* and text-heading-* utility classes
│   headings.scss                    ← heading component classes (headline → headingXXXS)
│   body.scss                        ← body/button/eyebrow component classes
│   step.scss                        ← step/content-area typography
│   button.css                       ← btn-primary, btn-secondary, btn-outlined, btn-sm/md/lg/xl
│   button-variants.css              ← toggle-btn, btn-arrow
│   link.css                         ← link-primary, link-secondary, standard-link
│   cards.css                        ← cards-scrollbar scrollbar track
│   Carousel.css
│   CarouselTextVisual.css
│   CarouselCards.css
│   SubmissionSlider.css

app/components/<Layer>/<ComponentName>/
│   ComponentName.tsx
│   ComponentName.module.scss        ← co-located; only when Tailwind is insufficient
│   ComponentSizes.scss              ← shared variable file (not a module) for cross-module constants

app/components/design-system/<ComponentName>/
│   ComponentName.tsx
│   componentName.css                ← global CSS (included via globals.scss @use, NOT a CSS Module)
```

**Rules**:

- Never add global style imports anywhere except `app/pages/_app.tsx`.
- Never add a `.module.scss` file under `app/styles/` — that directory is for global styles only.
- Never create component CSS files in `app/styles/` — co-locate with the component instead.
- `design-system` CSS files are loaded globally (not as CSS Modules); do not convert them.

---

## 3. Tailwind CSS Conventions

### Configuration location

All Tailwind customisation lives in `app/tailwind.config.js :: module.exports`. Do not define tokens anywhere else. PostCSS config is in `app/postcss.config.js`.

### Dark mode

```js
darkMode: "class"; // app/tailwind.config.js :: module.exports
```

Dark mode is toggled by adding a `dark` class to a parent element — **never** use `darkMode: 'media'`. Use `dark:` prefix on Tailwind utilities for inline dark variants.

### Content globs

The `content` array scans `./pages/**`, `./components/**`, and `./sanity/**`. The `app/` App Router directory and `styles/` are **not** scanned. Dynamic class names are preserved via the `safelist` array — do not add arbitrary classes in files outside scanned paths without adding them to `safelist`.

### Custom tokens — example inventory

#### Font families

```js
fontFamily: {
  sans:     ['var(--font-inter)', 'sans-serif'],  // font-sans
  inter:    ['var(--font-inter)', 'sans-serif'],  // font-inter
}
```

Both `font-sans` and `font-inter` resolve to the Inter CSS variable. If a font class appears in a stylesheet but not in the Tailwind config, define the token deliberately before using the class in new JSX.

#### Font sizes (custom scale)

| Token       | rem value  |
| ----------- | ---------- |
| `text-xxs`  | `0.625rem` |
| `text-xs`   | `0.75rem`  |
| `text-sm`   | `0.875rem` |
| `text-base` | `1rem`     |
| `text-md`   | `1.125rem` |
| `text-lg`   | `1.25rem`  |
| `text-xl`   | `1.5rem`   |
| `text-2xl`  | `1.625rem` |
| `text-3xl`  | `1.75rem`  |
| `text-4xl`  | `1.875rem` |
| `text-5xl`  | `2rem`     |
| `text-6xl`  | `2.25rem`  |
| `text-7xl`  | `2.75rem`  |
| `text-8xl`  | `3rem`     |
| `text-9xl`  | `6rem`     |

#### Line heights (custom numeric scale)

Custom project scale — NOT Tailwind's default ratio-based scale. All are `rem` values:

| Token        | Value      |
| ------------ | ---------- |
| `leading-1`  | `0.875rem` |
| `leading-2`  | `1.125rem` |
| `leading-3`  | `1.25rem`  |
| `leading-4`  | `1.375rem` |
| `leading-5`  | `1.5rem`   |
| `leading-6`  | `1.625rem` |
| `leading-7`  | `1.75rem`  |
| `leading-8`  | `1.875rem` |
| `leading-9`  | `2rem`     |
| `leading-10` | `2.125rem` |
| `leading-11` | `2.25rem`  |
| `leading-12` | `2.75rem`  |
| `leading-13` | `3rem`     |
| `leading-14` | `7rem`     |

#### Letter spacings

| Token        | Value      |
| ------------ | ---------- |
| `tracking-1` | `-0.016em` |
| `tracking-2` | `-0.012em` |
| `tracking-3` | `-0.006em` |
| `tracking-4` | `-0.003em` |
| `tracking-5` | `-0.002em` |
| `tracking-6` | `0.12em`   |
| `tracking-7` | `0.2em`    |
| `tracking-8` | `0.24em`   |
| `tracking-9` | `0.3em`    |

#### Breakpoints

| Token | px     |
| ----- | ------ |
| `sm`  | 480px  |
| `md`  | 744px  |
| `lg`  | 1024px |
| `xl`  | 1440px |

These override Tailwind defaults. Always use these — do not use arbitrary breakpoint values.

#### Container

Centered, responsive padding:

| Breakpoint | Padding  |
| ---------- | -------- |
| default    | `1rem`   |
| `md`       | `1.5rem` |
| `lg`       | `2rem`   |
| `xl`       | `4rem`   |

#### Custom colors

Two grey scales exist — **always use `grey.*` (canonical)**. The `gray.*` scale is legacy and must not be used in new code.

| Canonical token              | Note                                  |
| ---------------------------- | ------------------------------------- |
| `grey-10` through `grey-100` | percentage-based canonical grey scale |
| `gray-50` through `gray-900` | **legacy — do not use in new code**   |

Semantic color tokens:

| Token                                        | Value     | Note                                              |
| -------------------------------------------- | --------- | ------------------------------------------------- |
| `primary.DEFAULT`                            | `#1D4ED8` | Primary brand blue                                |
| `primary.extraLight`                         | —         | Light variant                                     |
| `primary.extraDark`                          | —         | Dark variant                                      |
| `accent.light`                               | —         | Purple light tone                                 |
| `accent.dark`                                | —         | Purple dark tone                                  |
| `error.extraLight` through `error.extraDark` | —         | Full error scale                                  |
| `success.light2`                             | —         | Success light variant                             |
| `red.DEFAULT`                                | `#FF5449` | Single red value                                  |
| `yellow`                                     | `#FFB017` | Single yellow value (no scale)                    |
| `blue.light`, `blue.50`–`blue.700`           | —         | Full blue scale; use for informational/link tones |

#### Additional extensions

| Token                                                            | Value                   | Usage                              |
| ---------------------------------------------------------------- | ----------------------- | ---------------------------------- |
| `aspect-2/1`, `aspect-3/4`, `aspect-4/3`                         | custom ratios           | `aspect-ratio` utilities           |
| `bg-primary-btn-hover`, `bg-gradient-dark`, et al.               | gradient strings        | button gradient fill-on-hover      |
| `bg-200-100`                                                     | `calc(200% + 4px) 100%` | background-size for fill animation |
| `shadow-underline-sm`, `shadow-underline`, `shadow-underline-lg` | box-shadow values       | text underline shadows             |
| `rounded-4xl`                                                    | `28px`                  | extra-large border radius          |
| `space-7.5`                                                      | `1.875rem`              | spacing token                      |
| `duration-400`                                                   | `400ms`                 | custom transition duration         |
| `transition-spacing`                                             | `margin, padding`       | spacing transition property        |
| `list-lower-alpha`                                               | `lower-alpha`           | list style type                    |

#### Custom animations

| Class                  | Keyframe         | Duration |
| ---------------------- | ---------------- | -------- |
| `animate-bounce-delay` | staggered bounce | `4s`     |
| `animate-space-float`  | slow float       | `6s`     |
| `animate-space-spin`   | slow spin        | `30s`    |
| `animate-wiggle`       | wiggle shake     | `1s`     |

### Applying Tailwind classes in JSX

```tsx
// DO — utility classes directly in className
<div className="flex items-center gap-4 px-6 py-4 rounded-4xl bg-grey-10 dark:bg-grey-90">

// DO — responsive with mobile-first base
<div className="grid-cols-1 md:grid-cols-12 gap-4">

// DO — `clsx` for conditional application
<div className={clsx('px-4 py-2 font-inter', isActive && 'bg-primary text-white', className)}>

// DON'T — inline style for static values
<div style={{ padding: '1rem', color: '#1D4ED8' }}>

// DON'T — arbitrary values in JSX (no token justification)
<div className="text-[13px] tracking-[0.05em]">
```

### Utility composition helper

Use **`clsx`** exclusively for conditional and composed class strings. Example:

```ts
import clsx from "clsx";
```

Do not introduce `tailwind-merge`, `cn`, or `classnames` alongside it. If the project already uses one of them, follow that instead.

### When NOT to use Tailwind

- Complex multi-step CSS animations (use `@keyframes` in `.module.scss` instead)
- `max-height` transitions (use SCSS module — Tailwind cannot animate to `auto`)
- `::webkit-scrollbar` and other vendor pseudo-elements (use SCSS module)
- Layout computations requiring Sass math (`math.div()`) — use SCSS module
- Multi-layer descendant selectors that would require `[&_selector]` arbitrary variants

---

## 4. SCSS Conventions

### When SCSS is appropriate

Use SCSS Modules (`.module.scss`) only when the following are required and cannot be expressed with Tailwind:

- Complex descendant/sibling selectors
- Pseudo-element styling (`::-webkit-scrollbar`, `::before`, `::after`)
- CSS transitions on `max-height` or other values that need `auto`
- Component-local `@keyframes`
- Sass math computations

Use global SCSS (`app/styles/`) for project-wide component classes (`headingXXL`, `btn-primary`, `link-primary`).

### File naming

| Type                   | Convention                           | Example                       |
| ---------------------- | ------------------------------------ | ----------------------------- |
| Component-scoped       | `ComponentName.module.scss`          | `Accordion.module.scss`       |
| Shared variable file   | `ComponentSizes.scss` (no `.module`) | `StatusIndicatorSizes.scss`   |
| Global component style | `topic.scss` or `topic.css`          | `headings.scss`, `button.css` |

### Importing CSS Modules in TS/TSX

```tsx
// DO — default import named `styles`, always last in the import block
import styles from './ComponentName.module.scss';

// DO — consume with clsx; module class first, then Tailwind, then passthrough className last
className={clsx(styles.accordionWrapper, 'px-4 py-2', isOpen && styles.active, className)}

// DON'T — named import
import { accordionWrapper } from './Accordion.module.scss';

// DON'T — mix style object spread
className={`${styles.wrapper} px-4`}
```

### SCSS variable naming

Variables use camelCase inside module files (`$headerHeight`, `$buttonSize`). Kebab-case in shared variable files (`$status-indicator-sm`, `$button-size`).

**Variables are local to each file** — no shared project-wide SCSS variable file exists. For cross-module constants, create a co-located non-module `.scss` file and `@use` it:

```scss
// StatusIndicatorSizes.scss (NOT a CSS Module)
$status-indicator-sm: 8px;
$status-indicator-md: 14px;
$status-indicator-lg: 24px;
$status-indicator-xl: 48px;

// StatusIndicator.module.scss
@use "./StatusIndicatorSizes" as sizes;
.sm {
    min-width: sizes.$status-indicator-sm;
}
```

### `@use` vs `@import`

Always use `@use` — `@import` is deprecated in modern Sass.

```scss
// DO
@use "sass:math";
@use "./StatusIndicatorSizes" as sizes;

// DON'T
@import "./StatusIndicatorSizes";
```

### Mixin patterns

Mixins are defined inline within the same file that uses them — there is no shared mixin library:

```scss
// LoginDialog.module.scss
@mixin loading-container {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
}
@mixin loading(
    $size: 24px,
    $border-color: rgba(255, 255, 255, 0.4),
    $border-top-color: #ffffff
) {
    width: $size;
    height: $size;
    border: 3px solid $border-color;
    border-top-color: $border-top-color;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
}
```

### Nesting conventions

SCSS nesting is permitted in modules. Allowed patterns:

```scss
// Descendant element nesting
.parent {
    .child {
    }
}

// State modifier via &
.wrapper {
    &.active {
    }
    &:hover {
    }
    &::-webkit-scrollbar {
    }
}

// Dark mode via .dark parent
.stepBody {
    code {
        @apply bg-gray-100 text-red-700;
    }
    .dark & {
        code {
            @apply bg-gray-800 text-red-200;
        }
    }
}
```

**No BEM** — CSS Modules provide local scope; BEM is not used. Class names use `camelCase` matching the module object.

### Arbitrary values in `@apply` (global styles only)

The global `app/styles/headings.scss` uses arbitrary Tailwind values in `@apply` (e.g., `@apply text-[58px] leading-[58px]`). This is **acceptable only in `app/styles/` global files**. It is **not acceptable in JSX className attributes** or in component SCSS modules.

---

## 5. CSS Custom Properties

Example project-wide properties:

| Property           | Value                      | Defined in                                  |
| ------------------ | -------------------------- | ------------------------------------------- |
| `--color-black`    | `theme('colors.black')`    | `app/styles/globals.scss :: :root`          |
| `--color-gray-700` | `theme('colors.gray.700')` | `app/styles/globals.scss :: :root`          |
| `--font-inter`     | `'Inter'`                  | `app/styles/globals.scss :: html, body`     |
| `--aspect-ratio`   | dynamic (set via JS)       | `app/components/design-system/Video/video.css` |

CSS custom properties are **minimally used**. Design tokens live in `tailwind.config.js`. Do not introduce new CSS custom properties for values that could be Tailwind tokens.

`--font-inter` is consumed by Tailwind:

```js
fontFamily: {
    sans: ["var(--font-inter)", "sans-serif"];
}
```

---

## 6. Global Styles

### Entry point

```ts
// app/pages/_app.tsx — the ONLY global style import in the entire app
import "../styles/globals.scss";
```

`globals.scss` uses `@use` to pull in all other style files:

```scss
@use "./typography.css";
@use "./headings";
@use "./body";
@use "./step";
@use "./button.css";
@use "./button-variants.css";
@use "./link.css";
// ... design-system component CSS files loaded here too
```

Do **not** add `import '...css'` or `import '...scss'` calls anywhere else in the codebase.

### Tailwind directives

Inside `globals.scss`, the three Tailwind directives appear in this order:

```scss
@tailwind base;
@tailwind components;
@tailwind utilities;
```

### `@layer base` resets

```scss
// globals.scss @layer base
* {
    @apply antialiased dark:text-white;
}
// dark SVG fill inheritance
```

Base resets also include:

```scss
html,
body {
    padding: 0;
    margin: 0;
    font-family:
        Inter,
        -apple-system,
        BlinkMacSystemFont,
        ...;
}
a {
    color: inherit;
    text-decoration: none;
}
* {
    box-sizing: border-box;
}
```

### `@layer utilities` additions

```scss
.h-screen-app {
    height: calc(100vh - 4.5rem);
} // viewport minus top nav
.no-scrollbar {
    /* hide scrollbar cross-browser */
}
```

### Named global utility classes

The following classes are defined in `globals.scss` **outside any `@layer`** and available globally:

- `.focus-ring`, `.a11y-ring` — accessible focus indicators
- `.portable-text-content` — rich text content container override
- Scrollbar utilities

### Font loading

`@fontsource/inter` subsets are loaded in `_app.tsx` **before** the app component:

```ts
import "@fontsource/inter/cyrillic-ext.css";
import "@fontsource/inter/cyrillic.css";
import "@fontsource/inter/latin-ext.css";
import "@fontsource/inter/latin.css";
```

This example self-hosts fonts with `@fontsource`. If the project uses `next/font`, keep that setup.

---

## 7. Design Tokens

### Token flow

```
app/tailwind.config.js (theme.extend)
  ↓  @apply in @layer components
app/styles/headings.scss, body.scss, step.scss
  ↓  @use in globals.scss
app/styles/globals.scss
  ↓  single import in _app.tsx
All pages and components (via Tailwind purge + global CSS)

CSS custom properties (minimal):
  :root { --color-black, --color-gray-700 }
  html { --font-inter: 'Inter' }
  Consumed via theme() in globals.scss, var() in components
```

### Token naming conventions

| Token type     | Convention               | Example                                          |
| -------------- | ------------------------ | ------------------------------------------------ |
| Colors         | `semantic-scale` (kebab) | `primary.DEFAULT`, `grey-10`, `error.extraLight` |
| Font size      | `text-{scale}`           | `text-md`, `text-xxs`                            |
| Line height    | `leading-{number}`       | `leading-6`, `leading-14`                        |
| Letter spacing | `tracking-{number}`      | `tracking-3`, `tracking-9`                       |
| Breakpoint     | `sm/md/lg/xl`            | `lg:px-10`                                       |
| Animation      | `animate-{name}`         | `animate-wiggle`                                 |
| Custom spacing | explicit decimal         | `space-7.5`                                      |

### Grey vs gray

Two grey scales exist in the config. **`grey.*` is canonical** — always use it:

```tsx
// DO
<div className="bg-grey-10 text-grey-90 dark:bg-grey-90 dark:text-grey-10">

// DON'T — legacy scale
<div className="bg-gray-100 text-gray-900">
```

`gray.*` references in the existing codebase are legacy and must not be replicated.

---

## 8. Import Conventions

### Global style import order in `_app.tsx`

```ts
// 1. Third-party CSS (fonts)
import "@fontsource/inter/cyrillic-ext.css";
import "@fontsource/inter/cyrillic.css";
import "@fontsource/inter/latin-ext.css";
import "@fontsource/inter/latin.css";

// 2. Global SCSS entry point
import "../styles/globals.scss";
```

### CSS module import order in TSX files

Per `@trivago/prettier-plugin-sort-imports` rules, SCSS module imports go **last** in the import block:

```tsx
// 1. React / Next.js
import React, { useState } from "react";
import { useRouter } from "next/router";

// 2. Third-party libraries
import clsx from "clsx";

// 3. Internal utilities/hooks/types
import { useAppContext } from "../../utils/appContext/useAppContext";

// 4. CSS Module — ALWAYS LAST
import styles from "./ComponentName.module.scss";
```

---

## 9. Component Styling Patterns

### Decision hierarchy

| Situation                           | Tool                      | Rule                                                            |
| ----------------------------------- | ------------------------- | --------------------------------------------------------------- |
| Layout, spacing, color, typography  | Tailwind utilities inline | Default choice                                                  |
| Conditional class application       | `clsx()`                  | Always use `clsx`; never string concatenation                   |
| Complex selectors / pseudo-elements | `.module.scss` co-located | Only when Tailwind is insufficient                              |
| Global semantic component class     | Class from `app/styles/`  | Use when a named class (`.link-primary`, `.headingL`) covers it |
| JS-computed dynamic value           | `style={{}}` attribute    | Only for runtime-computed values, never for static values       |

### `clsx` argument order (required)

```tsx
// Canonical order: base module class → Tailwind utilities → conditional → passthrough className LAST
className={clsx(styles.listItem, 'px-4 py-2', isActive && styles.active, className)}
```

The passthrough `className` prop **must always be the last argument** to allow callers to override.

### Concrete examples

**Pure Tailwind:**

```tsx
// app/components/atoms/Pill/Pill.tsx :: Pill
"py-1 px-2 rounded-2xl text-gray-900 dark:text-white bg-gray-100 dark:bg-gray-700";
```

**`clsx` + SCSS module:**

```tsx
// app/components/molecules/Accordion/Accordion.tsx :: Accordion
className={clsx(styles.accordionWrapper, { [styles.active]: isOpen })}
className={clsx(active && styles.active, styles.accordionContent)}
```

**Mixed Tailwind + module + passthrough:**

```tsx
// app/components/molecules/SideRailStatusList/SideRailStatusList.tsx :: SideRailStatusList
className={clsx(styles.statusList, className)}
className={clsx(styles.listItem, listItemClassName, borderStyles)}
```

**Global semantic class:**

```tsx
// app/sanity/portableTextComponents.tsx
className={clsx('link-primary text-inherit', { 'opacity-50': disabled })}
```

### Mixing Tailwind and SCSS modules

Tailwind utilities may supplement SCSS module classes. The module class establishes structure; Tailwind adds spacing/color overrides:

```tsx
className={clsx(styles.card, 'p-6 rounded-xl shadow-lg', isHighlighted && 'border-2 border-primary')}
```

Do not replicate in Tailwind what is already expressed in the module, and vice versa.

---

## 10. Responsive Design

### Mobile-first

All responsive work uses Tailwind's mobile-first approach. Base classes apply to all widths; prefixed classes override upward. No SCSS `@media` queries are used in `.module.scss` files — responsive behaviour is exclusively via Tailwind prefixes.

### Breakpoint prefix order

Always write responsive classes in ascending breakpoint order:

```tsx
// DO
className = "grid-cols-1 md:grid-cols-12";
className = "px-6 lg:px-0";
className = "mx-6 lg:mx-10 my-20 p-6 lg:px-10 lg:py-10";

// DON'T — non-ascending order
className = "lg:px-0 px-6";
```

### Runtime breakpoint detection

For JS-level breakpoint detection, `app/components/design-system/breakpoint.ts` exists — use it rather than duplicating breakpoint values in JavaScript.

---

## 11. Typography

### Two parallel typography systems

Two systems coexist — **use the correct one for each context**:

| System              | Classes                                                                                                                                     | Files                                     | Use when                                |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------- | --------------------------------------- |
| **Legacy content**  | `headline`, `headingXXL`–`headingXXXS`, `bodyLg`, `body`, `bodyS`, `buttons`, `eyebrow`, `stepTitle`, `stepBody`, et al.                    | `headings.scss`, `body.scss`, `step.scss` | Content pages, article steps, legacy UI|
| **Design system**               | `ds-text-heading-*`, `ds-text-body`, `ds-text-body-large`, `ds-caption-*`, `text-heading-*`, `text-body`, `text-small`, `text-tiny` | `typography.css`                          | design-system components                |

Do **not** mix systems on the same element. Do **not** use `ds-*` classes outside design-system components.

### Legacy heading classes

| Class          | Size / Line-height | Weight   | Notes                        |
| -------------- | ------------------ | -------- | ---------------------------- |
| `.headline`    | `58px / 58px`      | semibold | tracking `-2.32px`           |
| `.headingXXL`  | `48px / 60px`      | medium   | tracking `-0.96px`           |
| `.headingXL`   | `34px / 45px`      | medium   | uppercase, tracking `6.8px`  |
| `.headingL`    | `32px / 42px`      | medium   |                              |
| `.headingM`    | `30px / 34px`      | medium   |                              |
| `.headingS`    | `24px / 32px`      | semibold | `text-gray-900`              |
| `.headingXS`   | `20px / 26px`      | medium   | `text-gray-900`              |
| `.headingXXS`  | `14px / 18px`      | semibold |                              |
| `.headingXXXS` | `12px / 15px`      | medium   | uppercase, tracking `0.72px` |

### Legacy body classes

| Class      | Size / Line-height | Weight                             |
| ---------- | ------------------ | ---------------------------------- |
| `.bodyLg`  | `20px / 24px`      | normal, tracking `-0.4px`          |
| `.body`    | `16px / 22px`      | normal                             |
| `.bodyS`   | `14px / 18px`      | normal                             |
| `.buttons` | `14px / 18px`      | bold, tracking `0.84px`            |
| `.eyebrow` | `14px / 20px`      | bold, uppercase, tracking `2.52px` |

### Step/content classes

| Class            | Size / Line-height | Weight                         |
| ---------------- | ------------------ | ------------------------------ |
| `.stepTitle`     | `38px / 50px`      | semibold, tracking `-0.76px`   |
| `.stepHeadline1` | `20px / 26px`      | semibold                       |
| `.stepHeadline2` | `16px / 22px`      | semibold                       |
| `.stepPullQuote` | `16px / 18px`      | italic normal, `text-gray-700` |
| `.stepBody`      | `16px / 24px`      | normal; nested `code` styling  |
| `.stepCaption`   | —                  | —                              |

### Prose / portable text

`.portable-text-content` is the class for rich text from Sanity CMS. It is defined in `globals.scss`. The `portable-text-content` token is also in the Tailwind `safelist`.

---

## 12. Animation and Transitions

### Tailwind custom animation classes

Use these project-defined animation utilities:

```tsx
className = "animate-bounce-delay"; // 4s staggered bounce
className = "animate-space-float"; // 6s slow float
className = "animate-space-spin"; // 30s slow spin
className = "animate-wiggle"; // 1s wiggle shake
```

### Standard transition pattern

The dominant pattern for interactive elements is:

```tsx
className = "transition-colors duration-300 ease-out";
```

For spacing transitions: `transition-spacing duration-400`.

`duration-400` is a project custom token (400ms) — available alongside standard `duration-300`.

### SCSS module transitions

When Tailwind's `transition-*` utilities are insufficient (e.g., `max-height: auto` transitions), define transitions in the SCSS module:

```scss
// Accordion.module.scss
.accordionContent {
    transition: max-height 0.25s ease-in-out;
}
.accordionChevron {
    transition: transform 0.3s;
}
```

### Framer Motion

Framer Motion is used for JS-driven animations only. **Always lazy-load** via the project wrapper, if one exists:

```tsx
import FramerMotionLazy from "../design-system/FramerMotionLazy/FramerMotionLazy";
```

Use `useReducedMotion()` when implementing motion to respect accessibility preferences.

---

## 13. Dark Mode

### Strategy

`darkMode: 'class'` — a `dark` class on any parent element enables dark mode for its subtree.

### Inline Tailwind (preferred)

```tsx
className =
    "bg-white dark:bg-grey-90 text-grey-90 dark:text-grey-10 border-grey-20 dark:border-grey-70";
```

### SCSS module dark mode

Use `.dark &` parent selector nesting in SCSS modules:

```scss
.stepBody {
    code {
        @apply bg-gray-100 text-red-700;
    }
    .dark & {
        code {
            @apply bg-gray-800 text-red-200;
        }
    }
}
```

> **Note**: The `.dark &` parent-selector pattern shown above is sourced from global SCSS files (`app/styles/`), not from `.module.scss` files. In CSS Modules, the equivalent dark-mode patterns use `&.dark` (element-has-class) or the Tailwind `dark:` prefix inline. Apply `.dark &` in `.module.scss` only when the SCSS module must respond to a `.dark` ancestor class; confirm this is possible because CSS Modules still emit global selectors for descendant combinators.

### Theme enum

A `Theme` enum is used as a component prop to propagate dark/light context programmatically:

```tsx
<ComponentName theme={Theme.DARK} />
<ComponentName theme={Theme.LIGHT} />
```

### Global base

`@layer base` in `globals.scss` applies `dark:text-white` to `*` — all text inherits white in dark mode unless overridden.

---

## 14. Third-Party UI Library Integration

### Example packages

| Package                          | Role                                            |
| -------------------------------- | ----------------------------------------------- |
| `@tailwindcss/forms`             | Form element normalization (loaded as plugin)   |
| `tailwind-scrollbar`             | `.scrollbar-*` utilities (`nocompatible: true`) |
| `framer-motion`                  | JS-driven animation                             |
| `react-slick` + `slick-carousel` | Carousel; uses `.slick-*` CSS classes           |
| `@fontsource/inter`              | Self-hosted Inter font                          |

### How external CSS is integrated

All external CSS that requires global scope is loaded through `app/styles/globals.scss` using `@use`, never via direct page/component imports.

### `styled-components`

Do not add `styled-components` usage to a Tailwind and SCSS codebase, even if the package is still listed in `package.json`.

### New UI libraries

Check `app/package.json` before importing from Radix UI, Headless UI, Heroicons, Lucide, or a similar library. Do not add one without an agreed need.

### Internal design system

`app/components/design-system/` is the internal design system. Each component ships a `.css` file using `@layer components` with `@apply`. These files are loaded **globally** via `globals.scss @use` — they are **not** CSS Modules.

Pattern:

```css
/* chip.css — app/components/design-system/Chip/chip.css */
@layer components {
    .chip-light {
        @apply ...;
    }
    .chip-dark {
        @apply ...;
    }
    .chip-small {
        @apply ...;
    }
}
```

Adding a new design-system component requires adding its CSS file to the `@use` block in `globals.scss`.

---

## 15. Anti-Patterns and Forbidden Patterns

Do not introduce the following patterns when the project follows the conventions above:

### Forbidden — inline styles for static values

```tsx
// FORBIDDEN
<div style={{ color: '#1D4ED8', padding: '16px', fontSize: '14px' }}>

// ALLOWED — inline style for JS-computed dynamic values only
<div style={{ width: `${dynamicWidth}px` }}>
```

### Forbidden — arbitrary Tailwind values in JSX without token justification

```tsx
// FORBIDDEN — use a defined token instead
<div className="text-[13px] tracking-[0.05em] w-[237px]">

// CORRECT — use project tokens
<div className="text-sm tracking-3 w-60">
```

Arbitrary values are only acceptable in `app/styles/` global SCSS files (existing `headings.scss` precedent) and must be justified as a gap in the token system.

### Forbidden — using `gray.*` in new code

```tsx
// FORBIDDEN — legacy scale
<div className="bg-gray-100 text-gray-700">

// CORRECT — canonical scale
<div className="bg-grey-10 text-grey-70">
```

### Forbidden — adding global style imports outside `_app.tsx`

```ts
// FORBIDDEN — in any page, component, or layout file
import "../../../styles/some-global.css";

// CORRECT — all global styles flow through globals.scss → _app.tsx only
```

### Forbidden — `styled-components` (new usage)

```tsx
// FORBIDDEN
import styled from "styled-components";
const Wrapper = styled.div`
    color: blue;
`;
```

### Forbidden — `tailwind-merge` / `cn` / `classnames`

```tsx
// FORBIDDEN
import { cn } from "@/lib/utils";
import { twMerge } from "tailwind-merge";
import classnames from "classnames";

// CORRECT — use clsx exclusively
import clsx from "clsx";
```

### Forbidden — SCSS `@import`

```scss
/* FORBIDDEN */
@import "./StatusIndicatorSizes";

/* CORRECT */
@use "./StatusIndicatorSizes" as sizes;
```

### Forbidden — BEM class naming in SCSS modules

```scss
/* FORBIDDEN — BEM is not used; CSS Modules provide scope */
.accordion__wrapper--active {
}

/* CORRECT — camelCase for local CSS Module scope */
.accordionWrapper {
}
.accordionWrapperActive {
}
```

### Forbidden — `@media` queries in SCSS modules

```scss
/* FORBIDDEN — use Tailwind responsive prefixes instead */
@media (min-width: 1024px) {
    .container {
        padding: 2rem;
    }
}
```

### Forbidden — `@layer` in CSS Modules

```scss
/* FORBIDDEN — @layer is a global stylesheet concern only */
@layer components {
    .myClass {
    }
}
```

### Forbidden — passthrough `className` not last in `clsx`

```tsx
// FORBIDDEN — className must be last to allow caller override
className={clsx(className, styles.base, 'px-4')}

// CORRECT
className={clsx(styles.base, 'px-4', className)}
```

### Forbidden — adding a new `@fontsource` import outside `_app.tsx`

Font subset imports must remain co-located in `_app.tsx` before the app component render.

---

## 16. When Project Conventions Override Community Standards

The following are explicit divergences from Tailwind/SCSS community defaults:

| Community default                                                                   | Project override                                              | Reason                                                   |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------- | -------------------------------------------------------- |
| Tailwind grey: `gray-*`                                                             | Use `grey-*` (percentage scale)                               | Legacy migration; `grey-*` is canonical going forward    |
| Tailwind default breakpoints (`sm`: 640px, `md`: 768px, `lg`: 1024px, `xl`: 1280px) | Custom (`sm`: 480px, `md`: 744px, `lg`: 1024px, `xl`: 1440px) | Product design system breakpoints                        |
| Tailwind ratio-based line heights                                                   | Numeric rem scale (`leading-1` through `leading-14`)          | Precision control for content typography                 |
| Tailwind ratio-based letter spacings                                                | Project numeric scale (`tracking-1` through `tracking-9`)     | Matches design specifications                            |
| `next/font` for font loading                                                        | `@fontsource/inter`                                           | Self-hosted font files with explicit subsets             |
| CSS Modules as primary component styling                                            | Tailwind-first; Modules as last resort                        | Reduces style file count; co-location only where needed  |
| `tailwind-merge` / `cn` for class composition                                       | `clsx` only                                                   | One composition helper across the codebase               |
| SCSS `@import`                                                                      | SCSS `@use`                                                   | `@import` is deprecated in Dart Sass                     |
| BEM naming in SCSS                                                                  | camelCase local names                                         | CSS Modules provide scope; BEM overhead not needed       |
| Design tokens in CSS custom properties                                              | Tailwind `theme.extend` as source of truth                    | Config-first, reduces duplication; CSS vars kept minimal |
| Arbitrary Tailwind values in JSX                                                    | Forbidden in JSX (allowed only in `styles/` global files)     | Enforces use of project token system                     |

---

## Verification checklist

Reviewers can execute these checks to validate styling compliance:

- [ ] **Token usage**: `grep -r 'gray-[0-9]' app/components` should show no new additions (existing uses are legacy)
- [ ] **CSS Module imports**: `grep -r "import styles from" app/components` — every `.module.scss` imported via default `styles` alias
- [ ] **clsx exclusivity**: `grep -r "classnames\|twMerge\|tailwind-merge\|cn(" app/components` — zero matches
- [ ] **Inline styles**: `grep -r 'style={{' app/components` — review each occurrence; static values are violations
- [ ] **Global import leakage**: `grep -r "import.*\.css\|import.*\.scss" app/components app/pages` — no global CSS/SCSS imports outside `_app.tsx`
- [ ] **Tailwind content coverage**: New class names used in `app/app/`, `styles/`, or other unscanned directories added to `safelist` in `tailwind.config.js`
- [ ] **SCSS @import**: `grep -r "@import" app/` — zero matches (all should be `@use`)
- [ ] **styled-components**: `grep -r "from 'styled-components'" app/` — zero matches
- [ ] **Arbitrary values in JSX**: `grep -r '\[.*px\]\|\[.*rem\]\|\[.*em\]' app/components app/pages` — review; none allowed without token gap justification

---

## Change and maintenance metadata

- Update `<!-- Last verified: YYYY-MM-DD against repo code -->` in the file header on every substantive edit.
- When `app/tailwind.config.js` custom tokens change (colors, breakpoints, font sizes, animations), update the affected tables in §3 and §7.
- When a new design-system component is added, update §14 (third-party integration table and component list) and the folder structure diagram in §2.
- When a new global style file is added under `app/styles/`, update the folder structure diagram in §2 and the `@use` list in §6.
