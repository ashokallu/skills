---
description: Frontend styling conventions — token discovery, Tailwind CSS, SCSS Modules, global styles, responsive design, dark mode, motion, and accessibility.
paths:
  - "**/*.scss"
  - "**/*.css"
  - "**/tailwind.config.*"
  - "**/postcss.config.*"
  - "**/*.tsx"
  - "**/*.jsx"
---

<!-- markdownlint-disable MD013 MD060 -->

# Frontend styling conventions

## Purpose

Use this guide for tokens, file placement, class authoring, imports, responsive
behavior, theming, and motion. It covers projects that combine Tailwind CSS,
SCSS Modules, and global styles. Skip sections for tools the repository does not
use, and do not introduce a new styling system to satisfy an example.

Component behavior belongs in [react.md](react.md).

---

## 1. Discover the styling system

```bash
git ls-files | grep -E '(tailwind|postcss)\.config\.|\.module\.(css|scss)$|(globals?|theme|tokens)\.(css|scss)$'
git grep -nE '"(tailwindcss|sass|clsx|classnames|tailwind-merge|styled-components|framer-motion|motion)"' -- '*package.json'
git grep -nE '@theme|@tailwind|@import "tailwindcss"|darkMode|@layer' -- '*.css' '*.scss' '*tailwind.config.*'
```

Record:

- Tailwind major version and where tokens live. Version 4 commonly uses CSS
  `@theme`; version 3 commonly uses `tailwind.config.*`.
- Global stylesheet entrypoint and its single allowed importer.
- Class-composition helper: `clsx`, `classnames`, `tailwind-merge`, or a wrapper.
- Breakpoints, color scales, typography classes, and legacy aliases.
- Dark-mode strategy and how the theme is applied.
- The shared component library and whether its CSS is global or local.

Read two nearby components that solve a similar problem before adding a pattern.

---

## 2. Choose the right tool

| Situation | Tool |
| --- | --- |
| Layout, spacing, color, or typography | Existing utilities and tokens |
| Conditional classes | The project's composition helper |
| Complex selectors, vendor pseudo-elements, or local keyframes | Co-located CSS or SCSS Module |
| Repeated semantic element style | Existing global component class or shared component |
| Runtime-calculated dimension | `style` prop or CSS custom property |
| A new reusable value | The canonical token source |

Prefer the first option that fits. Do not create a second button, card, heading,
or token because the existing one was not found.

---

## 3. File placement

```text
styles/
├── globals.scss                # One global entrypoint
├── typography.css
└── buttons.css

components/<layer>/<ComponentName>/
├── ComponentName.tsx
├── ComponentName.module.scss   # Only when utilities are insufficient
└── ComponentSizes.scss         # Shared Sass constants, if needed
```

- Import global styles only from the established application entrypoint.
- Co-locate component styles with their component.
- Do not convert a global library stylesheet to a CSS Module without tracing
  every class consumer.
- Adding a global file includes registering it in the existing entrypoint and
  checking cascade order.

---

## 4. Tailwind conventions

```tsx
// Utilities with a mobile-first base.
<div className="grid grid-cols-1 gap-4 px-4 md:grid-cols-12 md:px-6">

// Conditional classes; keep the caller's class last.
<button
    className={clsx(
        "rounded-lg px-4 py-2 transition-colors",
        isActive && "bg-primary text-white",
        className,
    )}
/>

// Runtime value: inline style is appropriate.
<div style={{ width: `${progressPercent}%` }} />
```

- Use semantic tokens before raw palette values.
- Use arbitrary values only for a real token gap, with a reason. Promote repeated
  values to tokens.
- Do not build utility names dynamically. Tailwind cannot discover
  `` `bg-${color}-500` ``. Use a complete lookup:

  ```tsx
  const toneClass: Record<Tone, string> = {
      info: "bg-blue-50 text-blue-900",
      warning: "bg-amber-50 text-amber-900",
  };
  ```

- Confirm that source detection includes every directory containing classes. A
  class that works only because another file uses it can disappear later.
- A last-position `className` does not guarantee override precedence. Plain
  `clsx` only joins strings; CSS order decides between conflicting utilities.
  Use `tailwind-merge` only if the project already does.

### Token changes

Search for all consumers before renaming or changing a token. Review light and
dark themes, hover, focus, disabled, and error states, plus visual baselines. If
an old and new scale coexist, use the documented canonical scale in new code and
do not combine a migration with unrelated work.

---

## 5. SCSS and CSS Modules

Use a module for descendant selectors, vendor pseudo-elements, local keyframes,
or Sass calculations that utilities would make unreadable.

```tsx
import clsx from "clsx";

import styles from "./Accordion.module.scss";

<div className={clsx(styles.wrapper, "px-4 py-2", isOpen && styles.active, className)} />
```

```scss
@use "sass:math";
@use "./AccordionSizes" as sizes;

.wrapper {
    min-height: sizes.$header-height;

    &:hover .icon {
        transform: rotate(90deg);
    }

    &::-webkit-scrollbar {
        width: math.div(sizes.$gutter, 2);
    }
}
```

- Use Sass `@use`; Sass `@import` is deprecated.
- Follow the project's local class naming. CSS Modules already scope names, so
  camelCase is convenient for TypeScript access.
- Keep mixins local until several files need them.
- Keep nesting shallow and avoid element selectors with broad reach.
- In a CSS Module, a global ancestor needs `:global`:

  ```scss
  :global(.dark) .content {
      color: white;
  }
  ```

- Keep `@layer` declarations in global stylesheets, not inside CSS Modules.
- Utilities can supplement a module, but do not set the same property in both.
- Follow the configured import order; the local style import is commonly last.

---

## 6. Global styles and custom properties

Reserve global styles for resets, root variables, shared typography, focus
styles, and deliberately global component classes.

```css
:root {
    --surface: white;
    --text: #18181b;
}

.dark {
    --surface: #18181b;
    --text: white;
}
```

- Keep one source of truth for each token. If utilities and JavaScript both need
  it, expose it through the project's existing mechanism.
- Use `@layer base`, `components`, or `utilities` deliberately; unlayered styles
  can override layered ones regardless of source order.
- A universal color reset can break SVGs, embedded widgets, and nested themes.
- Load fonts through the repository's established approach. Check required
  language subsets, weights, fallback metrics, and licensing before changing it.

---

## 7. Responsive design

- Start with the smallest layout, then add breakpoints in ascending order.
- Read actual breakpoint values; projects often override Tailwind defaults.
- Prefer responsive utilities when they are the local convention. Use container
  queries when a component responds to its container rather than the viewport.
- Use CSS for layout. JavaScript breakpoint hooks can cause hydration mismatch
  and should control behavior only when CSS cannot.
- Test content between breakpoints, long labels, 200% zoom, and narrow screens.

---

## 8. Typography and rich text

- Use the project's heading and body styles rather than recreating sizes.
- Separate semantic level from visual size. Choose `h1` through `h6` by document
  structure and apply the needed style.
- Do not mix two parallel typography systems on one element.
- Scope rich-text styles to a container so CMS content does not affect the page.
- Allow long words, code, tables, and translated strings to wrap or scroll.

---

## 9. Dark mode

```tsx
className="border-neutral-200 bg-white text-neutral-900 dark:border-neutral-700 dark:bg-neutral-900 dark:text-neutral-50"
```

- Follow the configured class, data-attribute, or media strategy.
- Set foreground, background, border, icon, and focus colors together.
- Check nested themed sections, third-party widgets, and form controls.
- Apply the saved theme before first paint if the project supports persistence,
  otherwise users can see a theme flash.

---

## 10. Motion

- Prefer CSS transitions for simple state changes.
- Animate `transform` and `opacity` where possible. Measure layout-affecting
  animations such as height.
- Lazy-load a heavy animation library through the project's wrapper if present.
- Respect `prefers-reduced-motion` in CSS and JavaScript.

```css
.panel {
    transition: transform 200ms ease-out;
}

@media (prefers-reduced-motion: reduce) {
    .panel {
        transition: none;
    }
}
```

---

## 11. Accessibility

- Keep a visible `:focus-visible` style. Never remove an outline without an
  equivalent replacement.
- Meet contrast requirements in every state and theme.
- Do not communicate status by color alone.
- Keep pointer targets usable and avoid hover-only functionality.
- Check that hidden content is hidden for the intended users: `display: none`
  hides it from assistive technology; an `sr-only` class does not.

---

## 12. Anti-patterns

- Inline styles for static values.
- Unexplained arbitrary values or duplicated tokens.
- Dynamically assembled utility names.
- Global CSS imported from an arbitrary component, or `@layer` placed inside CSS Modules.
- A new styling, icon, or component library for one feature.
- `!important` or extreme `z-index` values used to bypass an unknown conflict.
- Broad class cleanup mixed into a behavioral change.
- Updating visual baselines without reviewing the rendered change.

## Verification checklist

- [ ] Existing tokens, components, and global classes were checked first.
- [ ] Class names are statically discoverable.
- [ ] Global imports stay in the established entrypoint.
- [ ] Responsive, hover, focus, disabled, error, and loading states were checked.
- [ ] Light and dark themes both work where supported.
- [ ] Reduced motion, keyboard focus, contrast, and text zoom were considered.
- [ ] Style lint, formatting, build, and relevant visual checks ran as configured.
