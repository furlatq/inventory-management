<script setup>
import { computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'
import { useSidebar } from '../composables/useSidebar'

const { t } = useI18n()
const route = useRoute()
const { viewport, open, isRail, toggle, close, initSidebarViewport } = useSidebar()

// Single source of truth for navigation. `icon` is a list of SVG path d-strings (24x24, stroke icons).
// Overview ('/') is excluded from the router-link-active style in CSS and uses
// router-link-exact-active instead: every path starts with '/', so it would be active on every route.
const navItems = [
  { to: '/', labelKey: 'nav.overview', icon: ['M3 3h7v9H3z', 'M14 3h7v5h-7z', 'M14 12h7v9h-7z', 'M3 16h7v5H3z'] },
  { to: '/inventory', labelKey: 'nav.inventory', icon: ['M21 8l-9-5-9 5v8l9 5 9-5V8z', 'M3 8l9 5 9-5', 'M12 13v8'] },
  { to: '/orders', labelKey: 'nav.orders', icon: ['M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2', 'M9 3h6v4H9z', 'M9 12h6', 'M9 16h6'] },
  { to: '/spending', labelKey: 'nav.finance', icon: ['M12 2v20', 'M17 6H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6'] },
  { to: '/demand', labelKey: 'nav.demandForecast', icon: ['M3 17l6-6 4 4 8-8', 'M15 7h6v6'] },
  { to: '/reports', labelKey: 'nav.reports', icon: ['M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z', 'M14 3v5h5', 'M9 13h6', 'M9 17h6'] }
]

// Compact brand mark: first character of the company name. Array.from splits by code point,
// so a Japanese (or astral) character is never cut in half.
const brandMark = computed(() => (Array.from(t('nav.companyName').trim())[0] || '').toUpperCase())

// Toggle label describes the action; aria-expanded reflects whether the full sidebar is shown.
const toggleLabel = computed(() => (isRail.value ? t('nav.expand') : t('nav.collapse')))

// Close after navigation so the drawer/overlay does not keep covering the new page.
watch(() => route.fullPath, close)

const onKeydown = (e) => { if (e.key === 'Escape') close() }
let stopViewport = () => {}
onMounted(() => {
  window.addEventListener('keydown', onKeydown)
  stopViewport = initSidebarViewport()
})
onBeforeUnmount(() => {
  window.removeEventListener('keydown', onKeydown)
  stopViewport()
})
</script>

<template>
  <div class="app-nav">
    <!-- Mobile top bar (hidden on tablet/desktop) -->
    <header class="topbar">
      <button
        class="hamburger"
        type="button"
        :aria-label="t('nav.menu')"
        :aria-expanded="open"
        @click="toggle"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <path d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>
      <span class="topbar-title">{{ t('nav.companyName') }}</span>
    </header>

    <!-- Rendered on mobile (drawer) and tablet (expanded overlay); `open` is always false on desktop. -->
    <div v-if="open" class="backdrop" @click="close"></div>

    <aside
      class="sidebar"
      :class="{ open, 'is-rail': isRail }"
      :data-viewport="viewport"
    >
      <div class="brand">
        <div class="brand-mark" aria-hidden="true">{{ brandMark }}</div>
        <div class="brand-text">
          <div class="brand-name" :title="t('nav.companyName')">{{ t('nav.companyName') }}</div>
          <div class="brand-subtitle" :title="t('nav.subtitle')">{{ t('nav.subtitle') }}</div>
        </div>
        <button
          class="collapse-toggle"
          type="button"
          :aria-label="toggleLabel"
          :title="toggleLabel"
          :aria-expanded="!isRail"
          @click="toggle"
        >
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"
               stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path v-if="isRail" d="M9 6l6 6-6 6" />
            <path v-else d="M15 6l-6 6 6 6" />
          </svg>
        </button>
      </div>

      <nav class="nav" aria-label="Main">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :title="t(item.labelKey)"
          :aria-label="t(item.labelKey)"
        >
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path v-for="d in item.icon" :key="d" :d="d" />
          </svg>
          <span class="nav-label">{{ t(item.labelKey) }}</span>
        </router-link>
      </nav>

      <div class="sidebar-footer">
        <slot name="footer" />
      </div>
    </aside>
  </div>
</template>

<style scoped>
.sidebar {
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  width: var(--sidebar-width);
  display: flex;
  flex-direction: column;
  background: var(--color-surface);
  border-right: 1px solid var(--color-border);
  /* Sidebar must stay below dropdowns/modals; its dropdown children live inside this stacking context. */
  z-index: var(--z-sidebar);
  transition: width 0.2s ease;
}
/* No overflow clipping on the sidebar or footer: in rail mode the footer dropdowns open sideways
   and must be able to extend past the 72px rail. Only the nav list scrolls. */
.sidebar.is-rail { width: var(--sidebar-width-collapsed); }

.brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-5) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  min-width: 0;
}
.brand-text { flex: 1; min-width: 0; }

.brand-mark {
  display: none;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  border-radius: var(--radius-md);
  background: var(--color-primary);
  color: #fff;
  font-weight: 700;
  font-size: var(--font-size-md);
  overflow: hidden;
}

.brand-name,
.brand-subtitle,
.nav-label,
.topbar-title {
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.brand-name {
  font-size: var(--font-size-md);
  font-weight: 700;
  letter-spacing: -0.025em;
  color: var(--color-text);
}
.brand-subtitle {
  margin-top: var(--space-1);
  font-size: var(--font-size-xs);
  color: var(--color-text-muted);
}

.collapse-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  width: 32px;
  height: 32px;
  background: none;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-muted);
  cursor: pointer;
  transition: background-color 0.15s ease, color 0.15s ease;
}
.collapse-toggle:hover { background: var(--color-bg); color: var(--color-text); }
.collapse-toggle svg { width: 18px; height: 18px; }

.nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overflow-x: hidden;
  padding: var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-link {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-width: 0;
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-md);
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
  font-weight: 500;
  text-decoration: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}
.nav-link:hover { background: var(--color-bg); color: var(--color-text); }
/* Section links use router-link-active; '/' uses router-link-exact-active so Overview is not always lit. */
.nav-link.router-link-active:not([href='/']),
.nav-link.router-link-exact-active {
  background: var(--color-primary-soft);
  color: var(--color-primary-text);
  font-weight: 600;
}
.nav-link:focus-visible,
.hamburger:focus-visible,
.collapse-toggle:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.nav-icon { width: 20px; height: 20px; flex-shrink: 0; }

.sidebar-footer {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--color-border);
  min-width: 0;
}

/* Rail presentation: icons only, centered. Labels are hidden but every link keeps aria-label + title. */
.sidebar.is-rail .brand {
  flex-direction: column;
  padding: var(--space-4) var(--space-3);
}
.sidebar.is-rail .brand-text { display: none; }
.sidebar.is-rail .brand-mark { display: flex; }
.sidebar.is-rail .nav-link { justify-content: center; padding: var(--space-3) 0; }
.sidebar.is-rail .nav-label { display: none; }
.sidebar.is-rail .sidebar-footer { padding: var(--space-3); }

.topbar { display: none; }

@media (max-width: 767px) {
  /* Mobile keeps the original drawer: never a rail, the collapse toggle is replaced by the hamburger. */
  .collapse-toggle { display: none; }

  /* Fixed (not sticky) so it works without a wrapper that spans the page. */
  .topbar {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    z-index: var(--z-topbar);
    display: flex;
    align-items: center;
    gap: var(--space-3);
    height: var(--topbar-height);
    padding: 0 var(--space-4);
    background: var(--color-surface);
    border-bottom: 1px solid var(--color-border);
  }
  .hamburger {
    display: inline-flex;
    padding: var(--space-2);
    background: none;
    border: 1px solid var(--color-border);
    border-radius: var(--radius-sm);
    color: var(--color-text);
    cursor: pointer;
  }
  .hamburger svg { width: 20px; height: 20px; }
  .topbar-title { font-weight: 700; font-size: var(--font-size-md); color: var(--color-text); }

  .sidebar {
    transform: translateX(-100%);
    transition: transform 0.2s ease;
    /* Hidden drawer must not leak a shadow onto the page. */
    box-shadow: none;
  }
  .sidebar.open { transform: translateX(0); box-shadow: var(--shadow-md); }
}

/* Tablet: expanded sidebar floats over the content (content margin stays at rail width). */
@media (min-width: 768px) and (max-width: 1023px) {
  .sidebar:not(.is-rail) { box-shadow: var(--shadow-md); }
}

.backdrop {
  position: fixed;
  inset: 0;
  background: var(--color-backdrop); /* was --color-text @ 0.4, which would turn light in dark mode */
  /* Above top bar and sticky filter bar, below the sidebar. */
  z-index: calc(var(--z-sidebar) - 1);
}

@media (prefers-reduced-motion: reduce) {
  .sidebar, .nav-link, .collapse-toggle { transition: none; }
}
</style>
