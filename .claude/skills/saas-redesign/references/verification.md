# Verification checklist

Run after each phase where possible, and in full at the end. Take a "before" screenshot of every route BEFORE editing so you can compare.

## Build and console
- [ ] The production build passes (for Vite: `npm run build` in the client folder).
- [ ] Dev server starts with no errors; browser console has no new warnings (missing i18n keys, unknown components, duplicate keys).

## Navigation
- [ ] Every route in the router renders inside the new shell.
- [ ] Clicking each sidebar item navigates, and exactly one item shows the active state.
- [ ] Active state is correct on a direct page load and after browser back/forward.
- [ ] The nav item count and order match the old top nav (nothing dropped).
- [ ] No emojis anywhere in the UI.

## Preserved features
- [ ] Every control that lived in the old top bar still exists (language switcher, profile menu, anything else) and works.
- [ ] Global filters still render on the routes that had them, still sticky where they were sticky, and still change the data.
- [ ] Profile menu opens fully on screen (not clipped by the sidebar or viewport edge).
- [ ] Every modal opens ABOVE the sidebar and its backdrop covers it.
- [ ] Locale switch (all supported locales): labels update, persisted choice survives reload, and no label wraps or widens the sidebar.

## Visual consistency
- [ ] Padding, gaps and radii come from the tokens; no leftover hardcoded one-off values in files you touched.
- [ ] One primary color; status colors keep their meaning.
- [ ] Cards, page headers, tables and buttons look the same across all views.
- [ ] Content does not overflow horizontally at 1280px and 1920px widths.

## Responsive
- [ ] Below ~768px the sidebar becomes a drawer; the toggle opens it, backdrop click, Escape and navigating all close it.
- [ ] Content has no horizontal scroll at 375px width (wide tables may scroll inside their own container).

## Evidence
- [ ] "After" screenshots of every route (and each locale) saved next to the "before" set; summarize visible differences in the final report.
- [ ] Report anything you chose not to change (and why), plus any pre-existing bugs noticed.
