<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'

const { t } = useI18n()
const route = useRoute()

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

const drawerOpen = ref(false)
const closeDrawer = () => { drawerOpen.value = false }

// Close after navigation so the drawer does not keep covering the new page on mobile.
watch(() => route.fullPath, closeDrawer)

const onKeydown = (e) => { if (e.key === 'Escape') closeDrawer() }
onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="app-nav">
    <!-- Mobile top bar (hidden on desktop) -->
    <header class="topbar">
      <button
        class="hamburger"
        type="button"
        :aria-label="t('nav.menu')"
        :aria-expanded="drawerOpen"
        @click="drawerOpen = !drawerOpen"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
          <path d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>
      <span class="topbar-title">{{ t('nav.companyName') }}</span>
    </header>

    <div v-if="drawerOpen" class="backdrop" @click="closeDrawer"></div>

    <aside class="sidebar" :class="{ open: drawerOpen }">
      <div class="brand">
        <div class="brand-name" :title="t('nav.companyName')">{{ t('nav.companyName') }}</div>
        <div class="brand-subtitle" :title="t('nav.subtitle')">{{ t('nav.subtitle') }}</div>
      </div>

      <nav class="nav" aria-label="Main">
        <router-link
          v-for="item in navItems"
          :key="item.to"
          :to="item.to"
          class="nav-link"
          :title="t(item.labelKey)"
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
}

.brand {
  padding: var(--space-5) var(--space-4);
  border-bottom: 1px solid var(--color-border);
  min-width: 0;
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

.nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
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
  color: var(--color-primary);
  font-weight: 600;
}
.nav-link:focus-visible,
.hamburger:focus-visible {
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

.topbar, .backdrop { display: none; }

@media (max-width: 767px) {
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

  .backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: var(--color-text);
    opacity: 0.4;
    /* Above top bar and sticky filter bar, below the drawer. */
    z-index: calc(var(--z-sidebar) - 1);
  }
}
</style>
