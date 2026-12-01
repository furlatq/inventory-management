---
name: saas-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style interface with a vertical navigation sidebar on the left instead of a top nav bar, consistent spacing and design tokens, and a polished professional look. Use when asked to redesign, modernize, restyle or "SaaS-ify" a Vue 3 app, add a sidebar, or replace a top navigation bar.
---

# SaaS Redesign (Vue 3)

Convert a Vue 3 + vue-router app from a top nav bar to a left-sidebar SaaS layout with a consistent design system. This is a visual and structural change only: routes, data fetching and business logic must not change.

Supporting files (copy and adapt, do not paste blindly):
- `references/design-tokens.css`: `:root` token template (colors, spacing, radius, shadow, type, layout, z-index)
- `references/sidebar-layout.vue`: sidebar + content shell skeleton with a mobile drawer
- `references/verification.md`: final checklist

## Guardrails

- Do not change routes, API calls, stores or business logic.
- Do not drop any control that lived in the old top bar (language switcher, profile menu, search, notifications, filters). Move it, do not remove it.
- Do not rename existing i18n keys. If a nav label is hardcoded, add a key to EVERY locale file.
- No emojis in the UI. Use inline SVG icons; do not add an icon library unless the project already has one.
- Keep the app's existing brand colors. Only collapse near-duplicates (for example two shades of blue) into one primary. Dark mode and rebranding are out of scope unless asked.
- Keep the app buildable after every phase.
- Add a short comment for any non-obvious logic you introduce (why a z-index is what it is, why something closes on route change).

## Workflow

### 1. Discover (read-only, then report)
Find the root component (usually `App.vue`), the router file, and the global stylesheet. Record:
- Nav items: label (and i18n key), route path, order, and how the active state is computed.
- Everything else in the top bar and anything positioned relative to it (sticky bars with `top: <nav height>`, dropdowns that open downward from the bar).
- Whether styles are global or scoped, and which CSS variables exist.
- A tally of the inconsistencies: distinct colors, radii, shadows, font sizes, duplicated `.card` / `.page-header` rules across views, and whether any `@media` queries exist.
- Fixed-position layers (modals, toasts) and their z-index values.

Summarize this to the user before editing. Take a "before" screenshot of every route.

### 2. Design tokens
Add the token block from `references/design-tokens.css` to the global stylesheet. Reuse the app's own primary and neutral colors where they exist. Spacing is on a 4px scale; use three radii, three shadows and one type scale. The z-index scale must keep the sidebar below dropdowns and modals.

### 3. App shell
Replace the top nav with the layout in `references/sidebar-layout.vue`:
- Fixed left sidebar: brand block at the top, nav list, and a footer that holds the profile and language controls.
- Content column with a max width and fluid padding.
- Render nav from ONE array of `{ to, label, icon }` and let `router-link-active` drive the active style instead of manual `$route.path` comparisons.
- Labels must truncate with an ellipsis. Long strings (for example Japanese company names) must never wrap or widen the sidebar.

### 4. Re-anchor coupled UI
Anything that assumed a top bar needs fixing: sticky filter bars (their `top` offset was the nav height, now 0 or the mobile top bar height), dropdown and popover placement (open upward or sideways from the sidebar footer so they are not clipped), and any hardcoded nav-height constants.

### 5. Normalize views
Replace per-view one-off values with tokens and shared classes: page header, card, stat card, table, badge, button, form control. Prefer CSS-only changes; touch templates only when markup must change. Fix duplicated global rules by defining them once. Keep each view's logic untouched.

### 6. Responsive
Below about 768px the sidebar becomes an off-canvas drawer with a toggle in a mobile top bar. It closes on backdrop click, Escape and route change. Content padding becomes fluid; wide tables scroll inside their own container.

### 7. Verify
Run through `references/verification.md`, take "after" screenshots, and report what changed, what you intentionally left alone, and any pre-existing bugs you noticed.

## Repo-specific notes (inventory-management)

Apply these only when working in this repository:
- The root `CLAUDE.md` requires delegating any create or significant edit of a `.vue` file to the `vue-expert` agent. Run phases 3 to 6 through it.
- Test in the browser with the Playwright MCP tools (`mcp__playwright__*`) against `http://localhost:3000` (frontend) with the API on `http://localhost:8001`.
- Palette: slate/gray `#0f172a`, `#64748b`, `#e2e8f0`; status colors green/blue/yellow/red. No emojis.
- Shell lives in `client/src/App.vue` (global, non-scoped styles). `FilterBar.vue` is sticky at `top: 70px`, which was the top nav height; `ProfileMenu.vue` and `LanguageSwitcher.vue` dropdowns open downward-right.
- Nav order is Overview, Inventory, Orders, Finance (`/spending`), Demand Forecast, Reports. The Reports label is hardcoded English; add `nav.reports` to `client/src/locales/en.js` and `ja.js`.
- `Backlog.vue` is not routed (it is embedded in the Dashboard). Do not add a route for it.
- `App.vue` must keep `ProfileDetailsModal` and `TasksModal` mounted and wired to `ProfileMenu` events. Modals sit at z-index 1000/2000, above the sidebar.
- `client/.npmrc` and the gitignored `package-lock.json` must be left alone; this repo is public, so commit nothing private.
