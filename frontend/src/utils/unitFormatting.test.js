import assert from 'node:assert/strict'
import test from 'node:test'
import {
  formatBoundaryMarginLabel,
  formatXaiCalculation,
} from './resultsLocalization.js'
import {
  formatUnitToken,
  formatValueUnitParts,
  formatValueWithUnit,
  preserveNumericPrecision,
} from './unitFormatting.js'

test('formatValueWithUnit enforces clean space for standard and scientific units', () => {
  assert.equal(formatValueWithUnit('13.4', 'g/dL'), '13.4 g/dL')
  assert.equal(formatValueWithUnit('8.1', '10^3/µL'), '8.1 10^3/µL')
  assert.equal(formatValueWithUnit('92', 'mL/min/1.73m²'), '92 mL/min/1.73m²')
  assert.equal(formatValueWithUnit('2.50', 'µIU/mL'), '2.50 µIU/mL')
})

test('formatValueWithUnit preserves trailing decimal precision and percent formatting', () => {
  assert.equal(preserveNumericPrecision('1.0'), '1.0')
  assert.equal(preserveNumericPrecision('10.00'), '10.00')
  assert.equal(formatValueWithUnit('1.0', 'mg/dL'), '1.0 mg/dL')
  assert.equal(formatValueWithUnit('42.5', '%'), '42.5%')
})

test('formatValueUnitParts provides explicit text separator and handles missing units/values', () => {
  const parts = formatValueUnitParts('8.1', '10 ^ 3 / µL')
  assert.equal(parts.valueText, '8.1')
  assert.equal(parts.separator, ' ')
  assert.equal(parts.unitText, '10^3/µL')
  assert.equal(parts.fullText, '8.1 10^3/µL')

  assert.equal(formatUnitToken('—'), '')
  assert.equal(formatValueWithUnit('121', '—'), '121')
  assert.equal(formatValueWithUnit(null, 'mg/dL', { missingFallback: 'Missing' }), 'Missing')
})

test('formatBoundaryMarginLabel localizes one-sided within-range margins without fake zeros', () => {
  const ldlCalc = {
    compared_boundary: 'upper_threshold',
    limit_value: '< 130',
    observed_value: '121',
    difference: null,
    percentage_deviation: null,
    boundary_margin: '9',
    boundary_margin_label: '9 mg/dL below < 130',
    formula: '130 - 121 = 9 mg/dL margin (121 < 130)',
    unit: 'mg/dL',
  }
  assert.equal(formatBoundaryMarginLabel('en', ldlCalc), '9 mg/dL below < 130')
  assert.match(formatBoundaryMarginLabel('hi', ldlCalc), /9 mg\/dL/)
  assert.match(formatBoundaryMarginLabel('gu', ldlCalc), /9 mg\/dL/)
  assert.match(formatXaiCalculation('hi', ldlCalc.formula), /अंतर/)
  assert.match(formatXaiCalculation('gu', ldlCalc.formula), /અંતર/)
})
