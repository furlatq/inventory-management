<template>
  <div class="app" :class="{ 'sidebar-collapsed': contentUsesRail }">
    <AppSidebar>
      <template #footer>
        <ThemeToggle />
        <LanguageSwitcher />
        <ProfileMenu
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
      </template>
    </AppSidebar>

    <div class="app-column">
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import { useSidebar } from './composables/useSidebar'
import AppSidebar from './components/AppSidebar.vue'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'
import ThemeToggle from './components/ThemeToggle.vue'

export default {
  name: 'App',
  components: {
    AppSidebar,
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher,
    ThemeToggle
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const { contentUsesRail } = useSidebar()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(loadTasks)

    return {
      t,
      contentUsesRail,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
/* ---------- Design tokens ---------- */
:root {
  /* Color: neutrals */
  --color-bg: #f8fafc;
  --color-surface: #ffffff;
  --color-border: #e2e8f0;
  --color-border-strong: #cbd5e1;
  --color-text: #0f172a;
  --color-text-body: #334155;
  --color-text-muted: #64748b;

  /* Color: brand. ONE primary; the old #3b82f6 / #1e40af variants collapse into this. */
  --color-primary: #2563eb;
  --color-primary-soft: #eff6ff;
  --color-primary-text: #2563eb; /* primary used as TEXT on surfaces; lighter in dark mode for contrast */

  /* Color: derived neutrals added for theming (values equal the hex previously hardcoded in components) */
  --color-surface-muted: #f8fafc; /* subtle fill: dropdown hover, form panels */
  --color-surface-hover: #f1f5f9; /* stronger hover/secondary-button fill */
  --color-text-secondary: #475569;
  --color-text-faint: #94a3b8;
  --color-overlay: rgba(15, 23, 42, 0.5); /* modal backdrop */
  --color-backdrop: rgba(15, 23, 42, 0.4); /* mobile drawer backdrop */
  --color-focus-ring: rgba(37, 99, 235, 0.15);
  --gradient-avatar: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
  --color-on-avatar: #ffffff;

  /* Color: status */
  --color-success: #16a34a;
  --color-warning: #ca8a04;
  --color-danger: #dc2626;
  --color-info: #2563eb;
  --color-success-soft: #dcfce7;
  --color-success-strong: #166534;
  --color-warning-soft: #fef3c7;
  --color-warning-strong: #92400e;
  --color-danger-soft: #fee2e2;
  --color-danger-strong: #991b1b;
  --color-info-soft: #dbeafe;
  --color-info-strong: #1e40af;
  --color-danger-border: #fecaca;
  --color-danger-hover: #fef2f2;
  /* Task-modal chips (slightly different tints than the generic -soft variants) */
  --color-danger-chip: #fecaca;
  --color-warning-chip: #fed7aa;
  --color-success-chip: #d1fae5;
  --color-success-chip-text: #065f46;

  /* Spacing: 4px steps */
  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-5: 1.25rem;
  --space-6: 1.5rem;
  --space-7: 2rem;
  --space-8: 3rem;

  /* Radius */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;

  /* Shadow */
  --shadow-sm: 0 1px 2px rgba(15, 23, 42, 0.06);
  --shadow-md: 0 4px 12px rgba(15, 23, 42, 0.08);
  --shadow-lg: 0 20px 50px rgba(15, 23, 42, 0.15);
  --shadow-popover-color: rgba(0, 0, 0, 0.1); /* colour part of the dropdown-menu shadow */

  /* Type scale */
  --font-size-xs: 0.75rem;
  --font-size-sm: 0.875rem;
  --font-size-md: 1rem;
  --font-size-lg: 1.25rem;
  --font-size-xl: 1.5rem;
  --font-size-2xl: 2rem;

  /* Layout */
  --sidebar-width: 248px;
  --sidebar-width-collapsed: 72px; /* icons-only rail */
  --topbar-height: 56px; /* mobile top bar only */
  --content-max-width: 1600px;
  --content-padding: clamp(1rem, 3vw, 2rem); /* fluid horizontal padding shared by filter bar and page content */
  --sticky-offset: 0px; /* where sticky bars stick: 0 on desktop, top bar height on mobile (see media query) */

  /*
   * z-index scale. Order matters:
   *   filters (30) < topbar (40) < drawer backdrop (49) < sidebar (50) < dropdowns (1000) < modals (2000).
   * The sidebar is below dropdowns/modals so modals cover it; the filter bar is below the
   * backdrop and drawer so an open mobile drawer is never overlapped by it.
   * Dropdowns in the sidebar footer are capped by the sidebar stacking context (50),
   * which is still above the page content and filter bar.
   */
  --z-filters: 30;
  --z-topbar: 40;
  --z-sidebar: 50;
  --z-dropdown: 1000;
  --z-modal: 2000;
}

/* Dark theme: only colour and shadow tokens are redefined; spacing/type/layout are shared.
   Selector has higher specificity than :root, so order in the file does not matter.
   Set by useTheme via document.documentElement.dataset.theme. */
:root[data-theme="dark"] {
  color-scheme: dark; /* native selects, scrollbars, date inputs follow the theme */

  --color-bg: #0f172a;
  --color-surface: #1e293b;
  --color-border: #334155;
  --color-border-strong: #475569;
  --color-text: #e2e8f0;
  --color-text-body: #cbd5e1;
  --color-text-muted: #94a3b8;

  --color-primary: #3b82f6;
  --color-primary-soft: rgba(59, 130, 246, 0.18); /* translucent so it works on bg and surface */
  --color-primary-text: #60a5fa;

  --color-surface-muted: #243247;
  --color-surface-hover: #2b3a50;
  --color-text-secondary: #cbd5e1;
  --color-text-faint: #64748b;
  --color-overlay: rgba(2, 6, 23, 0.7);
  --color-backdrop: rgba(2, 6, 23, 0.6);
  --color-focus-ring: rgba(96, 165, 250, 0.35);
  --gradient-avatar: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);

  --color-success: #22c55e;
  --color-warning: #eab308;
  --color-danger: #f87171;
  --color-info: #60a5fa;
  --color-success-soft: rgba(34, 197, 94, 0.16);
  --color-success-strong: #86efac;
  --color-warning-soft: rgba(234, 179, 8, 0.16);
  --color-warning-strong: #fcd34d;
  --color-danger-soft: rgba(248, 113, 113, 0.16);
  --color-danger-strong: #fca5a5;
  --color-info-soft: rgba(96, 165, 250, 0.18);
  --color-info-strong: #93c5fd;
  --color-danger-border: rgba(248, 113, 113, 0.4);
  --color-danger-hover: rgba(248, 113, 113, 0.12);
  --color-danger-chip: rgba(248, 113, 113, 0.28);
  --color-warning-chip: rgba(251, 146, 60, 0.24);
  --color-success-chip: rgba(52, 211, 153, 0.2);
  --color-success-chip-text: #6ee7b7;

  /* Shadows are barely visible on dark surfaces, so they are deeper. */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.4);
  --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.45);
  --shadow-lg: 0 20px 50px rgba(0, 0, 0, 0.6);
  --shadow-popover-color: rgba(0, 0, 0, 0.5);
}

@media (max-width: 767px) {
  :root {
    --sticky-offset: var(--topbar-height);
  }
}

/* ---------- Base ---------- */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
  background: var(--color-bg);
  color: var(--color-text-body);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ---------- Shell ---------- */
.app {
  min-height: 100vh;
}

/* Column to the right of the fixed sidebar. Left margin must equal the current sidebar width.
   .sidebar-collapsed is set from useSidebar (desktop collapsed, or tablet where the rail is the default;
   an expanded tablet sidebar overlays instead of pushing, so the margin stays at rail width). */
.app-column {
  margin-left: var(--sidebar-width);
  transition: margin-left 0.2s ease;
  min-width: 0; /* let wide tables scroll inside their container instead of stretching the page */
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.main-content {
  flex: 1;
  width: 100%;
  max-width: var(--content-max-width);
  margin: 0 auto;
  padding: var(--space-6) var(--content-padding);
  min-width: 0;
}

.app.sidebar-collapsed .app-column {
  margin-left: var(--sidebar-width-collapsed);
}

@media (max-width: 767px) {
  .app-column,
  .app.sidebar-collapsed .app-column {
    margin-left: 0;
    padding-top: var(--topbar-height); /* room for the fixed mobile top bar */
  }
}

@media (prefers-reduced-motion: reduce) {
  .app-column { transition: none; }
}

/* ---------- Page header ---------- */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--font-size-xl);
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.025em;
}

.page-header p {
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

/* ---------- Stat cards ---------- */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr));
  gap: var(--space-5);
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--color-surface);
  padding: var(--space-5) var(--space-6);
  border-radius: var(--radius-lg);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.stat-card:hover {
  border-color: var(--color-border-strong);
  box-shadow: var(--shadow-md);
}

.stat-label {
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  margin-bottom: var(--space-2);
}

.stat-value {
  font-size: var(--font-size-2xl);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.stat-card.warning .stat-value { color: var(--color-warning); }
.stat-card.success .stat-value { color: var(--color-success); }
.stat-card.danger .stat-value { color: var(--color-danger); }
.stat-card.info .stat-value { color: var(--color-info); }

/* ---------- Card ---------- */
.card {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  padding: var(--space-6);
  border: 1px solid var(--color-border);
  box-shadow: var(--shadow-sm);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-4);
  border-bottom: 1px solid var(--color-border);
}

.card-title {
  font-size: var(--font-size-md);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

/* ---------- Tables ---------- */
/* Scrolls horizontally inside the card; sticky header sticks to the top of a scrolling container if one has a max-height. */
.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
}

thead {
  background: var(--color-bg);
}

thead th {
  position: sticky;
  top: 0;
  z-index: 1;
  background: var(--color-bg);
  box-shadow: inset 0 -1px 0 var(--color-border); /* border-collapse drops borders on sticky cells; use a shadow */
}

th {
  text-align: left;
  padding: var(--space-3) var(--space-4);
  font-weight: 600;
  color: var(--color-text-muted);
  font-size: var(--font-size-xs);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  white-space: nowrap;
}

td {
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--color-border);
  color: var(--color-text-body);
  font-size: var(--font-size-sm);
}

tbody tr:first-child td {
  border-top: none;
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: var(--color-bg);
}

/* ---------- Badges ---------- */
.badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.025em;
}

.badge.success,
.badge.increasing {
  background: var(--color-success-soft);
  color: var(--color-success-strong);
}

.badge.warning,
.badge.medium {
  background: var(--color-warning-soft);
  color: var(--color-warning-strong);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
}

.badge.info,
.badge.low {
  background: var(--color-info-soft);
  color: var(--color-info-strong);
}

.badge.stable {
  background: var(--color-border);
  color: var(--color-text-body);
}

/* ---------- States ---------- */
.loading {
  text-align: center;
  padding: var(--space-8);
  color: var(--color-text-muted);
  font-size: var(--font-size-sm);
}

.error {
  background: var(--color-danger-soft);
  border: 1px solid var(--color-danger-border);
  color: var(--color-danger-strong);
  padding: var(--space-4);
  border-radius: var(--radius-md);
  margin: var(--space-4) 0;
  font-size: var(--font-size-sm);
}
</style>

