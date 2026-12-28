import assert from 'node:assert/strict'
import test from 'node:test'
import { getLandingCopy, LANDING_COPY } from './landingLocalization.js'

function collectPaths(value, prefix = '') {
  return Object.entries(value).flatMap(([key, entry]) => {
    const path = prefix ? `${prefix}.${key}` : key
    if (Array.isArray(entry)) return [path]
    if (entry && typeof entry === 'object') {
      return collectPaths(entry, path)
    }
    return [path]
  })
}

test('English, Hindi, and Gujarati landing copy have matching nonempty content', () => {
  const paths = collectPaths(LANDING_COPY.en).sort()

  for (const [language, copy] of Object.entries(LANDING_COPY)) {
    assert.deepEqual(collectPaths(copy).sort(), paths, `${language} key mismatch`)
    for (const section of Object.values(copy)) {
      for (const value of Object.values(section)) {
        if (Array.isArray(value)) {
          assert.ok(value.every((item) => typeof item === 'string' && item.trim()))
        } else {
          assert.equal(typeof value, 'string')
          assert.ok(value.trim())
        }
      }
    }
  }
})

test('unsupported landing language falls back to English copy', () => {
  assert.equal(getLandingCopy('fr'), LANDING_COPY.en)
})
