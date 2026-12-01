import { ref, computed } from 'vue'

// Shared theme state (module-level, same pattern as useSidebar) so every consumer agrees.
// The theme is applied as <html data-theme="light|dark">; the token overrides live in App.vue.
const STORAGE_KEY = 'theme'
const THEMES = ['light', 'dark']

// localStorage can throw (private mode, blocked storage), so access is wrapped and we fall back
// to the OS preference / no persistence.
const readSaved = () => {
  try {
    const value = window.localStorage.getItem(STORAGE_KEY)
    return THEMES.includes(value) ? value : null
  } catch (e) {
    return null
  }
}
const writeSaved = (value) => {
  try {
    window.localStorage.setItem(STORAGE_KEY, value)
  } catch (e) {
    /* ignore: preference just will not persist */
  }
}

const prefersDark = () =>
  typeof window !== 'undefined' && !!window.matchMedia &&
  window.matchMedia('(prefers-color-scheme: dark)').matches

// A saved choice always wins over the OS preference.
const theme = ref(readSaved() || (prefersDark() ? 'dark' : 'light'))

const apply = (value) => {
  document.documentElement.dataset.theme = value
}
// Apply at import time. main.js imports this before mounting, and index.html has an inline script
// that does the same even earlier (before first paint) to avoid a flash of the light theme.
apply(theme.value)

const isDark = computed(() => theme.value === 'dark')

const toggle = () => {
  theme.value = isDark.value ? 'light' : 'dark'
  apply(theme.value)
  writeSaved(theme.value)
}

export function useTheme() {
  return { theme, isDark, toggle }
}
