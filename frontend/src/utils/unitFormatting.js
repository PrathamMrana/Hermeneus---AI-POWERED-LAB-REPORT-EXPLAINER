/**
 * Centralized presentation formatter for medical parameter values and units.
 *
 * Preserves original extracted numeric precision (e.g. "13.4", "8.1", "1.0")
 * without rounding or coercing stored source values, while ensuring consistent
 * spacing for scientific notation, superscripts, micro symbols, percentages,
 * and compound laboratory units.
 */

export function preserveNumericPrecision(value) {
  if (value === null || value === undefined) return ''
  return String(value).trim()
}

export function formatUnitToken(unit) {
  if (unit === null || unit === undefined) return ''
  const trimmed = String(unit).trim()
  if (!trimmed || trimmed === '—' || trimmed === '-') return ''
  return trimmed
    .replace(/\s+/g, ' ')
    .replace(/\s*\^\s*/g, '^')
    .replace(/\s*\/\s*/g, '/')
}

export function hasDisplayableUnit(unit) {
  return formatUnitToken(unit).length > 0
}

export function shouldAttachUnitDirectly(unit) {
  const normalized = formatUnitToken(unit)
  return normalized === '%'
}

export function formatValueUnitParts(
  value,
  unit,
  { missingFallback = '' } = {}
) {
  const valueText = preserveNumericPrecision(value)
  if (!valueText || valueText === '—') {
    return {
      valueText: missingFallback,
      unitText: '',
      separator: '',
      fullText: missingFallback,
    }
  }
  const unitText = formatUnitToken(unit)
  if (!unitText) {
    return {
      valueText,
      unitText: '',
      separator: '',
      fullText: valueText,
    }
  }
  const separator = shouldAttachUnitDirectly(unitText) ? '' : ' '
  return {
    valueText,
    unitText,
    separator,
    fullText: `${valueText}${separator}${unitText}`,
  }
}

export function formatValueWithUnit(value, unit, options = {}) {
  return formatValueUnitParts(value, unit, options).fullText
}
