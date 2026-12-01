---
name: vue-optimize
description: Analyze the structure of Vue 3 components and report prioritized suggestions for performance and code reuse (oversized components, duplicated templates/styles/logic, candidates for shared components and composables, reactivity and rendering problems). Report only; it never edits files. Use when asked to analyze, audit, review or optimize Vue components, find duplication, or suggest refactors for a Vue 3 app.
---

# Vue Optimize (analysis and report)

Read Vue 3 single-file components, measure their structure, and produce a ranked list of concrete suggestions. This skill is READ-ONLY: do not edit, create or delete any app file. The only output is a report in the chat (and, if the user asks, a markdown file they name).

Supporting files:
- `references/checklist.md`: what to look for, with the signal to grep/measure and the suggested fix for each finding type
- `references/report-template.md`: the exact report format

## Guardrails

- Never modify app files. If the user wants fixes applied, tell them the changes need a separate step (in repos that mandate a Vue agent for `.vue` edits, delegate to it).
- Every finding must cite `path:line` and quote or paraphrase the actual code. No generic advice that you did not see in the code.
- Verify before reporting: re-read the lines, check the pattern is really present, and check whether the "duplicate" is really identical in behavior. Drop anything you cannot confirm.
- Do not suggest a change whose cost exceeds its benefit. A 6-line helper used twice is not worth a composable. Say "leave as is" where that is the honest answer.
- Distinguish measured facts (line counts, number of occurrences) from judgment (impact). Label impact High / Medium / Low.
- Do not report style preferences (naming, formatting) unless they hide a real defect.

## Workflow

### 1. Scope
Ask only if unclear; otherwise default to every `.vue` file under `src/` plus the composables and API module. Note the Vue API style in use (Options, `<script setup>`, or a mix), the router, and whether state is shared through composables or a store.

### 2. Inventory (measure, do not guess)
For each `.vue` file record: total lines, and the line span of `<template>`, `<script>`, `<style>`; number of refs/computed/watchers; props and emits declared; child components used; whether styles are scoped. Use Grep/Bash for counts. Sort by size and flag anything over about 300 lines or with a template over about 150 lines.

### 3. Find duplication (code reuse)
Compare across files, not within one:
- Repeated template blocks (same markup with different data: stat cards, tables, badges, modal shells, loading/error states).
- Repeated CSS rule sets (same selectors and declarations in several `<style>` blocks, or restated global classes).
- Repeated script logic (fetch + loading + error pattern, number/date/currency formatters, sort/filter helpers, modal open/close state).
- Near-identical components that differ by a prop (candidate for one component).
For each, list every location, estimate the lines saved, and propose the target: shared component (with proposed props/slots), composable (with proposed signature), or shared CSS.

### 4. Find performance problems
Use `references/checklist.md`. Typical categories: work done in the template instead of a computed, computeds with side effects, watchers that should be computeds, `deep` watchers on large data, `v-for` with index keys or no key, `v-if` and `v-for` on the same element, large lists without virtualization or pagination, whole objects made reactive when only read (candidates for `shallowRef`), repeated identical API calls, missing cleanup of listeners and timers, route components not lazy-loaded, and components re-rendering because of inline object/array/function props.

### 5. Structure review
Oversized components that mix several responsibilities, prop drilling more than two levels, mixed Options/Composition API in one app, missing prop types or `emits`, state that belongs in a composable, and components that fetch data and render it with no separation.

### 6. Report
Fill `references/report-template.md`. Rank findings by impact divided by effort, top 10 maximum in the main list; put the rest in an appendix. End with a short "Do first" list and a list of things reviewed and found fine.

## Repo-specific notes (inventory-management)

Apply only when working in this repository:
- Views are in `client/src/views/` (Dashboard is the largest, then Spending); shared components in `client/src/components/`; composables in `client/src/composables/` (`useFilters`, `useI18n`, `useAuth`, `useSidebar`). Global styles and design tokens live in `client/src/App.vue`.
- Known duplication to check first: the modal shells (`*DetailModal.vue`) and their overlay/header/close styles, and per-view loading/error/fetch patterns repeated across the views.
- Data flow: filters (`useFilters` singleton) change query params in `client/src/api.js`; views hold raw data in refs and derive with computed. Flag derived data stored in refs, and repeated calls for the same endpoint from several views.
- Rules from `CLAUDE.md` to respect in suggestions: unique `v-for` keys (never the index), validate dates before `.getMonth()`, no emojis in the UI, slate palette and CSS variables.
- Do not suggest routing `Backlog.vue` (it is embedded in the Dashboard) or rewriting the custom SVG charts into a chart library.
- Any `.vue` change the user later approves must be delegated to the `vue-expert` agent. This skill itself edits nothing.
