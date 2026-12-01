# Vue component analysis checklist

Each row: what to look for, how to detect it, and the usual fix. Only report a finding you confirmed in the code.

## Performance

| Finding | Detect | Suggested fix |
|---|---|---|
| Heavy work in the template | Function calls, `.filter()/.map()/.reduce()/.sort()` inside `{{ }}` or `v-for` expressions | Move to a `computed` so it is cached |
| Method used where computed fits | `methods:`/functions called from the template that depend only on reactive state | Convert to `computed` |
| Watcher that derives state | `watch(x, () => { y.value = f(x.value) })` | Replace with `computed` |
| Deep watcher on big data | `{ deep: true }` or `watch` on a large array/object | Watch a specific getter or a version counter |
| Reactive data that is never mutated | Large API responses stored in `ref`/`reactive` and only read | `shallowRef` or `markRaw` |
| Sorting/filtering mutates source | `.sort()` on a reactive array in a computed | Copy first: `[...list].sort()` |
| Missing or index keys | `v-for` without `:key`, or `:key="index"` | Stable unique id (`sku`, `id`, `month`) |
| `v-if` with `v-for` | Both on one element | Filter in a computed, or wrap in `<template v-for>` |
| `v-if` vs `v-show` misuse | `v-if` toggled frequently on costly subtrees, or `v-show` hiding costly never-shown trees | `v-show` for frequent toggles, `v-if` for rarely shown |
| Long lists fully rendered | `v-for` over hundreds of rows with no pagination or windowing | Paginate or virtualize |
| Repeated identical requests | Same endpoint + params fetched from several components or on every filter tick | Share in a composable or cache; debounce filter-driven fetches |
| Sequential awaits that are independent | `await a(); await b();` with no dependency | `Promise.all` |
| Missing cleanup | `addEventListener`, `setInterval`, `setTimeout` or `matchMedia` listeners without removal in `onBeforeUnmount` | Add cleanup |
| Eager route components | `import X from './views/X.vue'` in the router for every route | `() => import(...)` lazy routes |
| Inline objects/functions as props | `:style="{...}"`, `:opts="[...]"`, arrow functions in `@click` for children in large lists | Hoist to computed/constant or method |
| Large inline SVG/charts recomputed | Chart geometry computed in the template | Computed that returns the geometry once |

## Code reuse

| Finding | Detect | Suggested fix |
|---|---|---|
| Repeated markup | Same element tree with different data in 2+ files | Shared component with props/slots |
| Repeated modal shell | Overlay + container + header + close button in several modals | `BaseModal.vue` with a default slot and `title` prop |
| Repeated fetch pattern | `loading`, `error`, `try/catch`, `onMounted(load)` in many views | `useAsyncData`-style composable |
| Repeated formatters | Local `formatCurrency/formatNumber/formatDate` functions | One `utils/format.js` |
| Repeated CSS | Same selector + declarations in several `<style>` blocks | Move to global/shared styles using design tokens |
| Near-duplicate components | Two components that differ by a few props or one section | Merge, parameterize with props |
| Duplicated constants | Same status/priority color maps or label lists in several files | Single exported constant module |

## Structure

| Finding | Detect | Suggested fix |
|---|---|---|
| Oversized component | Over about 300 lines, template over about 150, or 3+ unrelated responsibilities | Split into child components by section; move logic to composables |
| Prop drilling | Same prop passed through 2+ intermediate components | `provide/inject` or a composable with shared state |
| Mixed API styles | Options API and `<script setup>` in the same app | Pick one for new code; migrate when files are touched anyway |
| Weak contracts | Props without types/defaults, events without `emits` | Declare `defineProps`/`defineEmits` with types |
| Fetch and render tangled | Component both calls the API and owns complex presentation | Container/presentational split or data composable |
| Unused code | Imported but unused components, refs never read, dead props | Remove |
| Missing registration | Component used in template but never imported | Import it (this is a bug, not an optimization) |

## Judging impact

- High: affects every render or every user action, removes 100+ duplicated lines, or is a correctness bug.
- Medium: affects one view or removes 30 to 100 duplicated lines.
- Low: marginal gain; mention in the appendix only.
- Effort: S (under 30 minutes, local), M (a component or composable plus call sites), L (touches many files).
