<script setup>
// Reference template: SaaS-style left sidebar layout.
// Copy and adapt: replace navItems, brand props, and the default slot content.
import { ref, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'

defineProps({
  // Each item: { to: '/path', label: 'Text', icon: 'SVG path d-string' }
  navItems: { type: Array, required: true },
  brandName: { type: String, default: 'Inventory' },
  brandSubtitle: { type: String, default: '' }
})

// Example items (pass your own from the parent):
// [
//   { to: '/', label: 'Dashboard', icon: 'M3 3h7v9H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 16h7v5H3z' },
//   { to: '/inventory', label: 'Inventory', icon: 'M21 8l-9-5-9 5v8l9 5 9-5V8zM3 8l9 5 9-5M12 13v8' },
//   { to: '/orders', label: 'Orders', icon: 'M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2v0a2 2 0 0 1-2 2h-2a2 2 0 0 1-2-2zM9 12h6M9 16h6' }
// ]

const drawerOpen = ref(false)
const route = useRoute()

const toggleDrawer = () => { drawerOpen.value = !drawerOpen.value }
const closeDrawer = () => { drawerOpen.value = false }

// Close after navigation so the drawer doesn't cover the new page on mobile.
watch(() => route.fullPath, closeDrawer)

const onKeydown = (e) => { if (e.key === 'Escape') closeDrawer() }
onMounted(() => window.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <button
        class="hamburger"
        type="button"
        aria-label="Toggle navigation"
        :aria-expanded="drawerOpen"
        @click="toggleDrawer"
      >
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
          <path d="M4 6h16M4 12h16M4 18h16" />
        </svg>
      </button>
      <span class="topbar-title">{{ brandName }}</span>
    </header>

    <div v-if="drawerOpen" class="backdrop" @click="closeDrawer"></div>

    <aside class="sidebar" :class="{ open: drawerOpen }">
      <div class="brand">
        <slot name="brand">
          <div class="brand-name">{{ brandName }}</div>
          <div v-if="brandSubtitle" class="brand-subtitle">{{ brandSubtitle }}</div>
        </slot>
      </div>

      <nav class="nav" aria-label="Main">
        <RouterLink v-for="item in navItems" :key="item.to" :to="item.to" class="nav-link">
          <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor"
               stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path :d="item.icon" />
          </svg>
          <span class="nav-label">{{ item.label }}</span>
        </RouterLink>
      </nav>

      <div class="sidebar-footer">
        <slot name="footer" />
      </div>
    </aside>

    <main class="content">
      <div class="content-inner">
        <!-- Default slot: <RouterView /> or filter bar + <RouterView /> -->
        <slot />
      </div>
    </main>
  </div>
</template>

<style scoped>
.app-shell {
  min-height: 100vh;
  background: var(--color-bg);
  color: var(--color-text);
}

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
  /* Above sticky headers, below dropdowns (1000) and modals (2000). */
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

.brand-name { font-size: var(--font-size-md); font-weight: 600; }
.brand-subtitle { margin-top: var(--space-1); font-size: var(--font-size-xs); color: var(--color-text-muted); }

.nav {
  flex: 1;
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
  text-decoration: none;
}
.nav-link:hover { background: var(--color-bg); color: var(--color-text); }
/* Exact-active avoids "/" matching every route; use router-link-active for section parents. */
.nav-link.router-link-exact-active { background: var(--color-primary-soft); color: var(--color-primary); font-weight: 600; }

.nav-icon { width: 20px; height: 20px; flex-shrink: 0; }

.sidebar-footer {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--color-border);
  min-width: 0;
}

.topbar, .backdrop { display: none; }

.content {
  /* Must equal the fixed sidebar width so content is not covered by it. */
  margin-left: var(--sidebar-width);
  padding: var(--space-6) var(--space-8);
}
.content-inner { max-width: var(--content-max-width); margin: 0 auto; min-width: 0; }

@media (max-width: 767px) {
  .topbar {
    position: sticky;
    top: 0;
    z-index: var(--z-sticky);
    display: flex;
    align-items: center;
    gap: var(--space-3);
    height: var(--topbar-height);
    padding: 0 var(--space-4);
    background: var(--color-surface);
    border-bottom: 1px solid var(--color-border);
    box-shadow: var(--shadow-sm);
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
  .topbar-title { font-weight: 600; font-size: var(--font-size-md); }

  .sidebar {
    transform: translateX(-100%);
    transition: transform 0.2s ease;
    box-shadow: var(--shadow-md);
  }
  .sidebar.open { transform: translateX(0); }

  .backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: var(--color-text);
    opacity: 0.4;
    z-index: var(--z-sticky);
  }
  /* Drawer must sit above its own backdrop. */
  .sidebar { z-index: var(--z-sidebar); }

  .content { margin-left: 0; padding: var(--space-4); }
}
</style>
