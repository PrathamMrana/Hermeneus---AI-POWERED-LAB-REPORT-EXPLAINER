import assert from 'node:assert/strict'
import test from 'node:test'
import {
  getLanguageStorageKey,
  readLanguagePreference,
  writeLanguagePreference,
} from './languagePreference.js'

function createStorage(initial = {}) {
  const values = new Map(Object.entries(initial))
  return {
    getItem: (key) => values.get(key) ?? null,
    setItem: (key, value) => values.set(key, value),
  }
}

test('language preference restores supported locales and defaults invalid values to English', () => {
  assert.equal(
    readLanguagePreference(createStorage({ [getLanguageStorageKey()]: 'gu' })),
    'gu'
  )
  assert.equal(
    readLanguagePreference(createStorage({ [getLanguageStorageKey()]: 'fr' })),
    'en'
  )
})

test('language preference persists only supported language codes', () => {
  const storage = createStorage()
  assert.equal(writeLanguagePreference('hi', storage), true)
  assert.equal(readLanguagePreference(storage), 'hi')
  assert.equal(writeLanguagePreference('fr', storage), false)
  assert.equal(readLanguagePreference(storage), 'hi')
})

test('authenticated users keep separate language preferences from guests and each other', () => {
  const storage = createStorage()
  writeLanguagePreference('gu', storage)
  writeLanguagePreference('hi', storage, 'user-a')
  writeLanguagePreference('en', storage, 'user-b')

  assert.equal(readLanguagePreference(storage), 'gu')
  assert.equal(readLanguagePreference(storage, 'user-a'), 'hi')
  assert.equal(readLanguagePreference(storage, 'user-b'), 'en')
  assert.equal(readLanguagePreference(storage, 'new-user', 'gu'), 'gu')
})
