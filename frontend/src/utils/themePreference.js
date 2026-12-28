export const SUPPORTED_THEMES = Object.freeze(['light', 'dark'])
export const THEME_STORAGE_KEY = 'hermeneus.theme'

export function getSystemTheme(matchMediaFn) {
  try {
    const matcher =
      matchMediaFn ??
      (typeof globalThis.window !== 'undefined' &&
      typeof globalThis.window.matchMedia === 'function'
        ? globalThis.window.matchMedia.bind(globalThis.window)
        : null)
    if (!matcher) return 'light'
    return matcher('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
  } catch {
    return 'light'
  }
}

export function readExplicitThemePreference(storage) {
  try {
    const targetStorage = storage ?? globalThis.localStorage
    const stored = targetStorage?.getItem(THEME_STORAGE_KEY)
    return SUPPORTED_THEMES.includes(stored) ? stored : null
  } catch {
    return null
  }
}

export function readThemePreference(storage, matchMediaFn) {
  const explicit = readExplicitThemePreference(storage)
  if (explicit) return explicit
  return getSystemTheme(matchMediaFn)
}

export function writeThemePreference(theme, storage) {
  if (!SUPPORTED_THEMES.includes(theme)) return false
  try {
    const targetStorage = storage ?? globalThis.localStorage
    targetStorage?.setItem(THEME_STORAGE_KEY, theme)
    return true
  } catch {
    return false
  }
}

export function applyThemeToDocument(theme, doc) {
  const targetDoc = doc ?? globalThis.document
  if (!targetDoc?.documentElement) return
  const isDark = theme === 'dark'
  targetDoc.documentElement.classList.toggle('dark', isDark)
  targetDoc.documentElement.dataset.theme = isDark ? 'dark' : 'light'
  targetDoc.documentElement.style.colorScheme = isDark ? 'dark' : 'light'
}
