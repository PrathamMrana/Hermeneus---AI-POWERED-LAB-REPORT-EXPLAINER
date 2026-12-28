import assert from 'node:assert/strict'
import test from 'node:test'
import {
  AUTH_VISUAL_COPY,
  getAuthVisualCopy,
} from './authVisualLocalization.js'

function assertCopyShape(value, reference, path = 'copy') {
  if (Array.isArray(reference)) {
    assert.ok(Array.isArray(value), `${path} must be an array`)
    assert.equal(value.length, reference.length, `${path} length mismatch`)
    value.forEach((item, index) =>
      assertCopyShape(item, reference[index], `${path}[${index}]`)
    )
    return
  }

  if (reference && typeof reference === 'object') {
    assert.deepEqual(Object.keys(value).sort(), Object.keys(reference).sort(), path)
    for (const key of Object.keys(reference)) {
      assertCopyShape(value[key], reference[key], `${path}.${key}`)
    }
    return
  }

  assert.equal(typeof value, 'string', `${path} must be a string`)
  assert.ok(value.trim(), `${path} must not be empty`)
}

test('English, Hindi, and Gujarati authentication visuals have matching content shape', () => {
  for (const [language, copy] of Object.entries(AUTH_VISUAL_COPY)) {
    assertCopyShape(copy, AUTH_VISUAL_COPY.en, language)
  }
})

test('unsupported authentication locale falls back to English copy', () => {
  assert.equal(getAuthVisualCopy('fr'), AUTH_VISUAL_COPY.en)
})

test('authentication parser label is localized without changing the library name', () => {
  assert.equal(getAuthVisualCopy('hi').intelligence.parserLabel, 'python-docx पार्सर')
  assert.equal(getAuthVisualCopy('gu').intelligence.parserLabel, 'python-docx પાર્સર')
})
