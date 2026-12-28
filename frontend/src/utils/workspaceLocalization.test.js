import assert from 'node:assert/strict'
import test from 'node:test'
import {
  formatWorkspaceCopy,
  getAppCopy,
  getWorkspaceCopy,
  SUPPORTED_LANGUAGES,
  WORKSPACE_COPY,
} from './workspaceLocalization.js'

test('English, Hindi, and Gujarati workspace dictionaries have identical nonempty keys', () => {
  const keys = Object.keys(WORKSPACE_COPY.en).sort()

  for (const language of SUPPORTED_LANGUAGES) {
    const copy = WORKSPACE_COPY[language]
    assert.deepEqual(Object.keys(copy).sort(), keys, `${language} key mismatch`)
    for (const [key, value] of Object.entries(copy)) {
      assert.equal(typeof value, 'string', `${language}.${key} must be a string`)
      assert.ok(value.trim(), `${language}.${key} must not be empty`)
    }
  }
})

test('workspace copy interpolation preserves unknown placeholders and fills provided values', () => {
  assert.equal(
    formatWorkspaceCopy('Hi {name}; {missing}', { name: 'Asha' }),
    'Hi Asha; {missing}'
  )
})

test('unknown workspace locales explicitly fall back to English copy', () => {
  assert.equal(getWorkspaceCopy('xx'), WORKSPACE_COPY.en)
})

test('application copy combines Results and workspace translations', () => {
  for (const language of SUPPORTED_LANGUAGES) {
    const copy = getAppCopy(language)
    assert.ok(copy.navSignIn)
    assert.ok(copy.authSignInTitle)
  }
})

test('activity and backend-unavailable messages are localized for Hindi and Gujarati', () => {
  for (const language of ['hi', 'gu']) {
    const copy = getWorkspaceCopy(language)
    assert.notEqual(copy.activityAccountRegistered, WORKSPACE_COPY.en.activityAccountRegistered)
    assert.notEqual(copy.authNoticeBackendUnavailable, WORKSPACE_COPY.en.authNoticeBackendUnavailable)
  }
})
