import assert from 'node:assert/strict'
import test from 'node:test'
import {
  findParameterExplanation,
  getSingleParameterExplanation,
  shouldAutoGenerateFullExplanation,
} from './explanationMatching.js'

test('only auto-generates a full explanation when there is no usable cache', () => {
  assert.equal(
    shouldAutoGenerateFullExplanation({
      parameterCount: 5,
      cachedFullExplanation: null,
      cachedParameterExplanations: {},
    }),
    true
  )
  assert.equal(
    shouldAutoGenerateFullExplanation({
      parameterCount: 5,
      cachedFullExplanation: null,
      cachedParameterExplanations: { hemoglobin: { cached: true } },
    }),
    false
  )
  assert.equal(
    shouldAutoGenerateFullExplanation({
      parameterCount: 5,
      cachedFullExplanation: { cached: true },
      cachedParameterExplanations: {},
    }),
    false
  )
  assert.equal(
    shouldAutoGenerateFullExplanation({
      parameterCount: 25,
      cachedFullExplanation: null,
      cachedParameterExplanations: {},
    }),
    false
  )
  for (const language of ['hi', 'gu']) {
    assert.equal(
      shouldAutoGenerateFullExplanation({
        language,
        parameterCount: 5,
        cachedFullExplanation: null,
        cachedParameterExplanations: {},
      }),
      false
    )
  }
})

test('matches explanation by analyte name rather than response position', () => {
  const hemoglobin = {
    parameter: 'Hemoglobin',
    medical_education: { parameter_key: 'hemoglobin' },
  }
  const protein = {
    parameter: 'Urine Protein',
    medical_education: { parameter_key: 'urine protein' },
  }

  assert.equal(
    findParameterExplanation([protein, hemoglobin], '  HEMOGLOBIN '),
    hemoglobin
  )
  assert.equal(
    findParameterExplanation([hemoglobin, protein], 'Urine Protein'),
    protein
  )
})

test('does not use a mismatched or ambiguous explanation', () => {
  assert.equal(
    findParameterExplanation(
      [
        {
          parameter: 'Hemoglobin',
          medical_education: { parameter_key: 'urine protein' },
        },
      ],
      'Hemoglobin'
    ),
    null
  )
  assert.equal(
    findParameterExplanation(
      [
        {
          parameter: 'Urine Protein',
          medical_education: { parameter_key: 'urine protein' },
        },
      ],
      'Hemoglobin'
    ),
    null
  )
  assert.equal(
    findParameterExplanation(
      [
        { parameter: 'WBC', medical_education: { parameter_key: 'wbc' } },
        { parameter: 'wbc', medical_education: { parameter_key: 'wbc' } },
      ],
      'WBC'
    ),
    null
  )
})

test('single-parameter API responses must match target and payload analyte keys', () => {
  const hemoglobin = {
    parameter: 'Hemoglobin',
    medical_education: { parameter_key: 'hemoglobin' },
  }
  const response = {
    scope: 'single_parameter',
    target_parameter: 'Hemoglobin',
    explanation: {
      parameters: [
        {
          parameter: 'Urine Protein',
          medical_education: { parameter_key: 'urine protein' },
        },
        hemoglobin,
      ],
    },
  }

  assert.equal(getSingleParameterExplanation(response, 'Hemoglobin'), hemoglobin)
  assert.equal(getSingleParameterExplanation(response, 'Urine Protein'), null)
  assert.equal(
    getSingleParameterExplanation(
      { ...response, target_parameter: 'Urine Protein' },
      'Hemoglobin'
    ),
    null
  )
})
