import { ref, computed } from 'vue'

// Shared sidebar state (module-level so AppSidebar, App.vue and the footer controls agree).
// Viewport modes: mobile (<768, off-canvas drawer), tablet (768-1023, rail), desktop (>=1024).
const STORAGE_KEY = 'sidebar-collapsed'
const QUERIES = {
  desktop: '(min-width: 1024px)',
  tablet: '(min-width: 768px)'
}

// localStorage can throw (private mode, blocked storage, quota), so every access is wrapped
// and the sidebar simply falls back to expanded.
const readCollapsed = () => {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === 'true'
  } catch (e) {
    return false
  }
}
const writeCollapsed = (value) => {
  try {
    window.localStorage.setItem(STORAGE_KEY, String(value))
  } catch (e) {
    /* ignore: preference just will not persist */
  }
}

const computeViewport = () => {
  if (typeof window === 'undefined' || !window.matchMedia) return 'desktop'
  if (window.matchMedia(QUERIES.desktop).matches) return 'desktop'
  if (window.matchMedia(QUERIES.tablet).matches) return 'tablet'
  return 'mobile'
}

const viewport = ref(computeViewport())
const desktopCollapsed = ref(readCollapsed())
// Mobile: drawer open. Tablet: rail temporarily expanded as an overlay. Unused on desktop.
const open = ref(false)

// The rail is shown on desktop when collapsed, and on tablet unless the user expanded it.
// Tablet defaults to the rail because a 248px sidebar would eat a third of a 768px screen.
const isRail = computed(() =>
  (viewport.value === 'desktop' && desktopCollapsed.value) ||
  (viewport.value === 'tablet' && !open.value)
)
// Whether the content column should reserve rail width. On tablet the expanded sidebar overlays
// the content instead of pushing it, so the reservation stays at rail width.
const contentUsesRail = computed(() =>
  viewport.value === 'tablet' || (viewport.value === 'desktop' && desktopCollapsed.value)
)

const close = () => { open.value = false }

const toggle = () => {
  if (viewport.value === 'desktop') {
    desktopCollapsed.value = !desktopCollapsed.value
    writeCollapsed(desktopCollapsed.value)
  } else {
    open.value = !open.value
  }
}

// matchMedia listeners fire only when a breakpoint is crossed, unlike resize polling.
// Returns a cleanup function.
const initSidebarViewport = () => {
  if (!window.matchMedia) return () => {}
  const lists = Object.values(QUERIES).map((q) => window.matchMedia(q))
  const update = () => {
    viewport.value = computeViewport()
    // Overlay/drawer state does not carry across breakpoints.
    open.value = false
  }
  update()
  lists.forEach((l) => l.addEventListener('change', update))
  return () => lists.forEach((l) => l.removeEventListener('change', update))
}

export function useSidebar() {
  return { viewport, desktopCollapsed, open, isRail, contentUsesRail, toggle, close, initSidebarViewport }
}
