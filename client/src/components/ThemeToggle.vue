<script setup>
import { computed } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useSidebar } from '../composables/useSidebar'
import { useTheme } from '../composables/useTheme'

const { t } = useI18n()
const { isRail } = useSidebar()
const { isDark, toggle } = useTheme()

// The label names the mode the click switches TO; aria-pressed carries the current state.
const label = computed(() => (isDark.value ? t('nav.lightMode') : t('nav.darkMode')))
</script>

<template>
  <div class="theme-toggle" :class="{ compact: isRail }">
    <button
      class="theme-button"
      type="button"
      :aria-label="label"
      :title="label"
      :aria-pressed="isDark"
      @click="toggle"
    >
      <svg class="theme-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor"
           stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
        <!-- Sun while dark (action: go light), moon while light (action: go dark) -->
        <template v-if="isDark">
          <circle cx="12" cy="12" r="4" />
          <path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M4.93 19.07l1.41-1.41M17.66 6.34l1.41-1.41" />
        </template>
        <path v-else d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z" />
      </svg>
      <span class="theme-label">{{ label }}</span>
    </button>
  </div>
</template>

<style scoped>
/* Mirrors .language-button so the footer controls look like one family. */
.theme-button {
  width: 100%;
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  padding: 0.5rem 0.875rem;
  background: var(--color-surface);
  border: 1px solid var(--color-border);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s ease;
  font-family: inherit;
  font-size: 0.875rem;
  color: var(--color-text-body);
}

.theme-button:hover {
  background: var(--color-surface-muted);
  border-color: var(--color-border-strong);
}

.theme-icon {
  color: var(--color-text-muted);
  flex-shrink: 0;
}

.theme-label {
  flex: 1;
  min-width: 0;
  text-align: left;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.theme-button:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

/* Compact (rail): icon only; label stays in aria-label and title. */
.compact .theme-button { justify-content: center; padding: 0.5rem 0; }
.compact .theme-label { display: none; }
</style>
