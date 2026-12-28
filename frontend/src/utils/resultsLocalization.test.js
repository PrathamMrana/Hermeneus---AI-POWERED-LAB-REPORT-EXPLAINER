import assert from 'node:assert/strict'
import test from 'node:test'
import {
  formatExtractionNotice,
  formatMetadataLabel,
  formatSourceLocation,
  formatResultsCount,
  formatSourceFlag,
  formatXaiAppliedRule,
  formatXaiCalculation,
  formatXaiClassification,
  formatXaiEvidenceItem,
  formatXaiInputEvidence,
  getResultsCopy,
  RESULTS_COPY,
} from './resultsLocalization.js'

test('supported Results locales expose the same copy and threshold categories', () => {
  const expectedKeys = Object.keys(RESULTS_COPY.en).sort()
  const expectedThresholdTypes = Object.keys(
    RESULTS_COPY.en.thresholdTypeLabels
  ).sort()
  const expectedParameterGroups = Object.keys(
    RESULTS_COPY.en.parameterGroupLabels
  ).sort()
  const expectedConfidenceLevels = Object.keys(
    RESULTS_COPY.en.confidenceLevels
  ).sort()
  const expectedSourceLocationTerms = Object.keys(
    RESULTS_COPY.en.sourceLocationTerms
  ).sort()
  const expectedCountLabels = Object.keys(RESULTS_COPY.en.countLabels).sort()
  const expectedSpecimenContextLabels = Object.keys(
    RESULTS_COPY.en.specimenContextLabels
  ).sort()

  for (const locale of ['en', 'hi', 'gu']) {
    const copy = getResultsCopy(locale)
    assert.deepEqual(Object.keys(copy).sort(), expectedKeys, `${locale} copy keys`)
    assert.deepEqual(
      Object.keys(copy.thresholdTypeLabels).sort(),
      expectedThresholdTypes,
      `${locale} threshold type keys`
    )
    assert.deepEqual(
      Object.keys(copy.parameterGroupLabels).sort(),
      expectedParameterGroups,
      `${locale} parameter group keys`
    )
    assert.deepEqual(
      Object.keys(copy.confidenceLevels).sort(),
      expectedConfidenceLevels,
      `${locale} confidence level keys`
    )
    assert.deepEqual(
      Object.keys(copy.sourceLocationTerms).sort(),
      expectedSourceLocationTerms,
      `${locale} source location keys`
    )
    assert.deepEqual(
      Object.keys(copy.countLabels).sort(),
      expectedCountLabels,
      `${locale} count label keys`
    )
    assert.deepEqual(
      Object.keys(copy.specimenContextLabels).sort(),
      expectedSpecimenContextLabels,
      `${locale} specimen context keys`
    )
    for (const label of expectedCountLabels) {
      assert.deepEqual(
        Object.keys(copy.countLabels[label]).sort(),
        ['one', 'other'],
        `${locale} ${label} count categories`
      )
    }
  }
})

test('Hindi and Gujarati overview summaries do not reuse English copy', () => {
  for (const locale of ['hi', 'gu']) {
    assert.notEqual(
      RESULTS_COPY[locale].reportContainsSummary,
      RESULTS_COPY.en.reportContainsSummary
    )
    assert.notEqual(
      RESULTS_COPY[locale].scopeLimitDetails,
      RESULTS_COPY.en.scopeLimitDetails
    )
    assert.notEqual(
      RESULTS_COPY[locale].overviewRuleSummary,
      RESULTS_COPY.en.overviewRuleSummary
    )
    assert.notEqual(
      RESULTS_COPY[locale].reportRequestFailed,
      RESULTS_COPY.en.reportRequestFailed
    )
    assert.notEqual(
      RESULTS_COPY[locale].reportRequestUnavailable,
      RESULTS_COPY.en.reportRequestUnavailable
    )
  }
})

test('unknown Results locale falls back to English copy', () => {
  assert.equal(getResultsCopy('unknown'), RESULTS_COPY.en)
})

test('Results count labels use singular and plural forms for each language', () => {
  assert.equal(formatResultsCount('en', 'entries', 1), '1 entry')
  assert.equal(formatResultsCount('en', 'entries', 2), '2 entries')
  assert.equal(formatResultsCount('hi', 'entries', 1), '1 प्रविष्टि')
  assert.equal(formatResultsCount('hi', 'entries', 2), '2 प्रविष्टियाँ')
  assert.equal(formatResultsCount('gu', 'notices', 1), '1 સૂચના')
  assert.equal(formatResultsCount('gu', 'notices', 2), '2 સૂચનાઓ')
})

test('localized source flags retain their exact original report text', () => {
  assert.equal(formatSourceFlag('hi', 'Low'), 'कम (Low)')
  assert.equal(formatSourceFlag('gu', 'H'), 'વધુ (H)')
  assert.equal(formatSourceFlag('hi', 'POSITIVE'), 'POSITIVE')
  assert.equal(formatSourceFlag('en', 'LOW'), 'LOW')
})

test('Results technical labels and source locations are localized', () => {
  assert.equal(formatMetadataLabel('hi', 'patient_name'), 'मरीज़ का नाम')
  assert.equal(formatMetadataLabel('gu', 'patient_name'), 'દર્દીનું નામ')
  assert.equal(formatSourceLocation('Table 1, Row 2', 'hi'), 'तालिका 1, पंक्ति 2')
  assert.equal(formatSourceLocation('Table 1, Row 2', 'gu'), 'કોષ્ટક 1, પંક્તિ 2')
})

test('specimen-context labels are localized and never expose raw identifiers', () => {
  for (const locale of ['hi', 'gu']) {
    const copy = getResultsCopy(locale)
    assert.notEqual(copy.testSpecimen, RESULTS_COPY.en.testSpecimen)
    for (const context of ['blood', 'urine', 'other', 'unknown']) {
      assert.ok(copy.specimenContextLabels[context])
      assert.notEqual(copy.specimenContextLabels[context], context)
    }
  }
})

test('XAI evidence localization preserves original values and numeric intervals', () => {
  const value = formatXaiEvidenceItem(
    'gu',
    { label: 'Extracted value', value: '12.3 g/dL' },
    null
  )
  const interval = formatXaiEvidenceItem(
    'hi',
    { label: 'Printed interval', value: '12.0 - 16.0 g/dL' },
    null
  )

  assert.equal(value.value, '12.3 g/dL')
  assert.equal(interval.value, '12.0 - 16.0 g/dL')
  assert.notEqual(value.label, 'Extracted value')
  assert.notEqual(interval.label, 'Printed interval')
})

test('Hindi and Gujarati reasoning traces localize technical rules and statuses', () => {
  for (const language of ['hi', 'gu']) {
    const observed = formatXaiInputEvidence(language, 'Observed=3–5')
    const reference = formatXaiInputEvidence(language, 'Reference=0–2 /HPF')
    const status = formatXaiInputEvidence(
      language,
      'ExtractionStatus=complete'
    )
    const rule = formatXaiAppliedRule(
      language,
      'Observed numeric interval overlaps a printed boundary'
    )
    const math = formatXaiCalculation(language, '3 ≥ 0 and 5 ≤ 5')
    const outcome = formatXaiClassification(language, 'within_range')

    assert.match(observed, /3–5/)
    assert.match(reference, /0–2 \/HPF/)
    assert.notEqual(status, 'ExtractionStatus=complete')
    assert.notEqual(rule, 'Observed numeric interval overlaps a printed boundary')
    assert.match(math, /3 ≥ 0/)
    assert.match(math, /5 ≤ 5/)
    assert.notEqual(outcome, 'within_range')
  }
})

test('unknown reasoning prose is withheld from Hindi and Gujarati traces', () => {
  assert.notEqual(
    formatXaiAppliedRule('hi', 'Unrecognized English rule'),
    'Unrecognized English rule'
  )
  assert.notEqual(
    formatXaiCalculation('gu', 'Unrecognized English calculation'),
    'Unrecognized English calculation'
  )
  assert.notEqual(
    formatXaiInputEvidence('hi', 'Unrecognized=English value'),
    'Unrecognized=English value'
  )
  assert.notEqual(
    formatXaiCalculation('gu', 'Not calculable (observed value is missing)'),
    'Not calculable (observed value is missing)'
  )
})

test('known and unknown extraction notices do not leak English in Hindi or Gujarati', () => {
  const notice =
    '1 parameter record(s) marked as ambiguous due to uncertain layout or conflicting duplicates.'

  for (const language of ['hi', 'gu']) {
    const localized = formatExtractionNotice(language, notice)
    const unknown = formatExtractionNotice(language, 'Unrecognized warning text')
    assert.notEqual(localized, notice)
    assert.notEqual(unknown, 'Unrecognized warning text')
  }
})

test('preview template copy is localized in Hindi and Gujarati', () => {
  for (const language of ['hi', 'gu']) {
    const copy = getResultsCopy(language)
    assert.notEqual(copy.previewExplanationText, RESULTS_COPY.en.previewExplanationText)
    assert.notEqual(copy.previewRangeContext, RESULTS_COPY.en.previewRangeContext)
    assert.notEqual(copy.previewObservedValue, RESULTS_COPY.en.previewObservedValue)
    assert.ok(copy.templateParameterLabels['slot-2'])
  }
})
