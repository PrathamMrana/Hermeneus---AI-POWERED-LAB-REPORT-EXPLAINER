import assert from 'node:assert/strict'
import test from 'node:test'
import {
  applyThemeToDocument,
  readExplicitThemePreference,
  readThemePreference,
  writeThemePreference,
} from './themePreference.js'

function createMemoryStorage(initial = {}) {
  const map = new Map(Object.entries(initial))
  return {
    getItem(key) {
      return map.has(key) ? map.get(key) : null
    },
    setItem(key, value) {
      map.set(key, String(value))
    },
  }
}

test('explicit saved theme takes priority over system preference', () => {
  const storage = createMemoryStorage({ 'hermeneus.theme': 'light' })
  const darkOs = () => ({ matches: true })
  assert.equal(readThemePreference(storage, darkOs), 'light')

  const darkStorage = createMemoryStorage({ 'hermeneus.theme': 'dark' })
  const lightOs = () => ({ matches: false })
  assert.equal(readThemePreference(darkStorage, lightOs), 'dark')
})

test('falls back to operating system preference when no explicit theme is saved', () => {
  const emptyStorage = createMemoryStorage()
  assert.equal(readExplicitThemePreference(emptyStorage), null)
  assert.equal(readThemePreference(emptyStorage, () => ({ matches: true })), 'dark')
  assert.equal(readThemePreference(emptyStorage, () => ({ matches: false })), 'light')
})

test('ignores invalid stored theme values and falls back to system preference', () => {
  const badStorage = createMemoryStorage({ 'hermeneus.theme': 'neon' })
  assert.equal(readExplicitThemePreference(badStorage), null)
  assert.equal(readThemePreference(badStorage, () => ({ matches: true })), 'dark')
})

test('persists only supported theme values', () => {
  const storage = createMemoryStorage()
  assert.equal(writeThemePreference('dark', storage), true)
  assert.equal(readExplicitThemePreference(storage), 'dark')
  assert.equal(writeThemePreference('invalid', storage), false)
  assert.equal(readExplicitThemePreference(storage), 'dark')
})

test('applies dark class, data-theme attribute, and colorScheme on documentElement', () => {
  const classes = new Set()
  const mockDoc = {
    documentElement: {
      dataset: {},
      style: {},
      classList: {
        toggle(name, force) {
          if (force) classes.add(name)
          else classes.delete(name)
        },
      },
    },
  }

  applyThemeToDocument('dark', mockDoc)
  assert.equal(classes.has('dark'), true)
  assert.equal(mockDoc.documentElement.dataset.theme, 'dark')
  assert.equal(mockDoc.documentElement.style.colorScheme, 'dark')

  applyThemeToDocument('light', mockDoc)
  assert.equal(classes.has('dark'), false)
  assert.equal(mockDoc.documentElement.dataset.theme, 'light')
  assert.equal(mockDoc.documentElement.style.colorScheme, 'light')
})
