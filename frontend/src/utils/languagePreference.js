import {
  LANGUAGE_STORAGE_KEY,
  SUPPORTED_LANGUAGES,
} from './workspaceLocalization.js'

export function getLanguageStorageKey(userId = null) {
  return userId
    ? `${LANGUAGE_STORAGE_KEY}.user.${userId}`
    : `${LANGUAGE_STORAGE_KEY}.guest`
}

export function readLanguagePreference(storage, userId = null, fallback = 'en') {
  try {
    const key = getLanguageStorageKey(userId)
    const stored = (storage ?? globalThis.localStorage)?.getItem(
      key
    )
    return SUPPORTED_LANGUAGES.includes(stored) ? stored : fallback
  } catch {
    return fallback
  }
}

export function writeLanguagePreference(language, storage, userId = null) {
  if (!SUPPORTED_LANGUAGES.includes(language)) return false
  try {
    const key = getLanguageStorageKey(userId)
    const targetStorage = storage ?? globalThis.localStorage
    targetStorage?.setItem(
      key,
      language
    )
    return true
  } catch {
    return false
  }
}
