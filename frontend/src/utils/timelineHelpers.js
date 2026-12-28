/**
 * Pure helper utilities for Health Timeline selection, comparison analytics,
 * filtering, sorting, non-comparable grouping, and SVG chart geometry.
 */

export function normalizeSelectedReportIds(selectedIds = []) {
  return [
    ...new Set(
      (selectedIds || [])
        .filter((id) => typeof id === 'string' || typeof id === 'number')
        .map((id) => String(id).trim())
        .filter(Boolean)
    ),
  ]
}

export function validateReportSelection(selectedIds = []) {
  const uniqueIds = normalizeSelectedReportIds(selectedIds)
  return {
    uniqueIds,
    count: uniqueIds.length,
    isValid: uniqueIds.length >= 2,
  }
}

const OUTSIDE_RANGE_CLASSIFICATIONS = new Set([
  'below_range',
  'above_range',
  'low',
  'high',
])

const FLAGGED_CLASSIFICATIONS = new Set([
  'below_range',
  'above_range',
  'flagged',
  'low',
  'high',
])

export function isParameterFlagged(item) {
  if (!item) return false
  if (item.previous_flag || item.latest_flag) return true
  return (
    FLAGGED_CLASSIFICATIONS.has(item.previous_classification) ||
    FLAGGED_CLASSIFICATIONS.has(item.latest_classification)
  )
}

export function hasReferenceIntervalChanged(item) {
  if (!item) return false
  return item.reference_intervals_compatible === false
}

export function filterComparableParameters(
  parameters = [],
  { searchQuery = '', directionFilter = 'all' } = {}
) {
  const q = String(searchQuery || '').trim().toLowerCase()
  return (parameters || []).filter((item) => {
    if (directionFilter === 'changed' && item.direction === 'unchanged') {
      return false
    }
    if (
      directionFilter === 'increased' ||
      directionFilter === 'decreased' ||
      directionFilter === 'unchanged'
    ) {
      if (item.direction !== directionFilter) return false
    }
    if (directionFilter === 'flagged' && !isParameterFlagged(item)) {
      return false
    }
    if (directionFilter === 'ref_changed' && !hasReferenceIntervalChanged(item)) {
      return false
    }
    if (!q) return true

    const aliasNames = Array.isArray(item.observations)
      ? item.observations.map((o) => o?.original_parameter_name).filter(Boolean)
      : []

    const haystack = [
      item.parameter_name,
      item.canonical_key,
      item.panel_group,
      item.unit,
      item.specimen_context,
      item.previous_filename,
      item.latest_filename,
      ...aliasNames,
    ]
      .filter(Boolean)
      .join(' ')
      .toLowerCase()
    return haystack.includes(q)
  })
}

function _latestObservationIso(item) {
  const obs = Array.isArray(item?.observations) ? item.observations : []
  const plottableDates = obs
    .filter((o) => o?.report_date_iso)
    .map((o) => o.report_date_iso)
    .sort()
  return plottableDates.length ? plottableDates[plottableDates.length - 1] : ''
}

export function sortComparableParameters(
  parameters = [],
  { sortBy = 'parameter', sortDir = 'asc' } = {}
) {
  const factor = sortDir === 'desc' ? -1 : 1
  return [...(parameters || [])].sort((a, b) => {
    if (sortBy === 'abs_change') {
      const av = Math.abs(Number(a?.absolute_change || 0))
      const bv = Math.abs(Number(b?.absolute_change || 0))
      if (av !== bv) return (av - bv) * factor
    } else if (sortBy === 'pct_change') {
      const aHas = typeof a?.percent_change === 'number'
      const bHas = typeof b?.percent_change === 'number'
      if (aHas && !bHas) return -1
      if (!aHas && bHas) return 1
      if (aHas && bHas) {
        const av = Math.abs(a.percent_change)
        const bv = Math.abs(b.percent_change)
        if (av !== bv) return (av - bv) * factor
      }
    } else if (sortBy === 'latest_value') {
      const av = Number(a?.latest_numeric ?? 0)
      const bv = Number(b?.latest_numeric ?? 0)
      if (av !== bv) return (av - bv) * factor
    } else if (sortBy === 'date') {
      const ad = _latestObservationIso(a)
      const bd = _latestObservationIso(b)
      if (ad !== bd) return ad.localeCompare(bd) * factor
    }
    return String(a?.parameter_name || '').localeCompare(
      String(b?.parameter_name || '')
    ) * (sortBy === 'parameter' ? factor : 1)
  })
}

export function selectGlanceHighlights(parameters = []) {
  const list = Array.isArray(parameters) ? parameters : []
  return [...list].sort((a, b) => {
    const aChanged = a?.direction !== 'unchanged' ? 0 : 1
    const bChanged = b?.direction !== 'unchanged' ? 0 : 1
    if (aChanged !== bChanged) return aChanged - bChanged
    const aPct = typeof a?.percent_change === 'number' ? Math.abs(a.percent_change) : -1
    const bPct = typeof b?.percent_change === 'number' ? Math.abs(b.percent_change) : -1
    if (aPct !== bPct) return bPct - aPct
    return Math.abs(Number(b?.absolute_change || 0)) - Math.abs(Number(a?.absolute_change || 0))
  })
}

export function buildHealthChangesAtGlance(comparison) {
  const items = Array.isArray(comparison?.comparable_parameters)
    ? comparison.comparable_parameters
    : []

  const highlights = selectGlanceHighlights(items)
  const increased = items.filter((i) => i.direction === 'increased')
  const decreased = items.filter((i) => i.direction === 'decreased')
  const unchanged = items.filter((i) => i.direction === 'unchanged')

  const flagChanges = items.filter(
    (i) => (i.previous_flag || '') !== (i.latest_flag || '')
  )

  const stayedOutsideRange = items.filter(
    (i) =>
      OUTSIDE_RANGE_CLASSIFICATIONS.has(i.previous_classification) &&
      OUTSIDE_RANGE_CLASSIFICATIONS.has(i.latest_classification)
  )

  const movedIntoRange = items.filter(
    (i) =>
      OUTSIDE_RANGE_CLASSIFICATIONS.has(i.previous_classification) &&
      i.latest_classification === 'within_range'
  )

  const movedOutsideRange = items.filter(
    (i) =>
      i.previous_classification === 'within_range' &&
      OUTSIDE_RANGE_CLASSIFICATIONS.has(i.latest_classification)
  )

  return {
    highlights,
    increased,
    decreased,
    unchanged,
    flagChanges,
    stayedOutsideRange,
    movedIntoRange,
    movedOutsideRange,
  }
}

export const NON_COMPARABLE_CATEGORY_ORDER = [
  'single_observation',
  'incompatible_units',
  'different_specimens',
  'different_methods',
  'qualitative_results',
  'date_issues',
  'value_issues',
  'duplicate_or_ambiguous',
]

const REASON_TO_CATEGORY = {
  single_observation_only: 'single_observation',
  incompatible_units: 'incompatible_units',
  missing_unit: 'incompatible_units',
  specimen_mismatch: 'different_specimens',
  methodology_mismatch: 'different_methods',
  qualitative_result: 'qualitative_results',
  missing_report_date: 'date_issues',
  missing_value: 'value_issues',
  invalid_numeric_value: 'value_issues',
  duplicate_within_report: 'duplicate_or_ambiguous',
  ambiguous_extraction: 'duplicate_or_ambiguous',
}

export function groupNonComparableItems(items = []) {
  const buckets = new Map(NON_COMPARABLE_CATEGORY_ORDER.map((key) => [key, []]))
  for (const item of items || []) {
    const category = REASON_TO_CATEGORY[item?.reason_code] || 'duplicate_or_ambiguous'
    buckets.get(category).push(item)
  }
  return NON_COMPARABLE_CATEGORY_ORDER
    .map((category) => ({ category, items: buckets.get(category) }))
    .filter((group) => group.items.length > 0)
}

export function computeTimelineChartGeometry(
  comparison,
  {
    width = 680,
    height = 290,
    padLeft = 64,
    padRight = 52,
    padTop = 28,
    padBottom = 50,
  } = {}
) {
  const observations = Array.isArray(comparison?.observations) ? comparison.observations : []
  const plottableIndices = []
  observations.forEach((obs, idx) => {
    if (obs && obs.is_plottable && typeof obs.numeric_value === 'number' && obs.report_date_iso) {
      plottableIndices.push(idx)
    }
  })

  if (plottableIndices.length < 2) {
    return {
      isRenderable: false,
      plottableCount: plottableIndices.length,
      missingIntermediateCount: observations.filter((o) => o && (o.missing_in_report || !o.is_plottable)).length,
      points: [],
      segments: [],
      yTicks: [],
      band: null,
      width,
      height,
    }
  }

  const plotW = Math.max(120, width - padLeft - padRight)
  const plotH = Math.max(100, height - padTop - padBottom)

  const bandInfo =
    comparison.reference_intervals_compatible && comparison.verified_reference_band
      ? comparison.verified_reference_band
      : null

  const numericValues = plottableIndices.map((idx) => observations[idx].numeric_value)
  if (bandInfo) {
    if (typeof bandInfo.lower === 'number') numericValues.push(bandInfo.lower)
    if (typeof bandInfo.upper === 'number') numericValues.push(bandInfo.upper)
  }

  let minVal = Math.min(...numericValues)
  let maxVal = Math.max(...numericValues)
  if (minVal === maxVal) {
    const pad = Math.abs(minVal) > 0 ? Math.abs(minVal) * 0.15 : 1
    minVal -= pad
    maxVal += pad
  } else {
    const span = maxVal - minVal
    minVal -= span * 0.14
    maxVal += span * 0.14
  }

  const yForValue = (val) => {
    const ratio = (val - minVal) / (maxVal - minVal || 1)
    return padTop + plotH - ratio * plotH
  }

  const timestamps = plottableIndices.map((idx) => Date.parse(`${observations[idx].report_date_iso}T00:00:00Z`))
  const minT = Math.min(...timestamps)
  const maxT = Math.max(...timestamps)

  const xForObsIndex = (plottablePos) => {
    if (maxT > minT) {
      const ratio = (timestamps[plottablePos] - minT) / (maxT - minT)
      return padLeft + ratio * plotW
    }
    const denom = Math.max(1, plottableIndices.length - 1)
    return padLeft + (plottablePos / denom) * plotW
  }

  const points = plottableIndices.map((obsIdx, pos) => {
    const obs = observations[obsIdx]
    return {
      ...obs,
      obsIndex: obsIdx,
      x: xForObsIndex(pos),
      y: yForValue(obs.numeric_value),
    }
  })

  // Group into contiguous segments only where no missing/unplottable report observation sits between
  const segments = []
  let currentSeg = []
  for (let i = 0; i < points.length; i++) {
    const pt = points[i]
    if (currentSeg.length === 0) {
      currentSeg.push(pt)
    } else {
      const prevPt = currentSeg[currentSeg.length - 1]
      if (pt.obsIndex === prevPt.obsIndex + 1) {
        currentSeg.push(pt)
      } else {
        segments.push(currentSeg)
        currentSeg = [pt]
      }
    }
  }
  if (currentSeg.length > 0) {
    segments.push(currentSeg)
  }

  const yTicks = []
  const tickCount = 5
  for (let i = 0; i < tickCount; i++) {
    const ratio = i / (tickCount - 1)
    const val = minVal + ratio * (maxVal - minVal)
    const rounded = Math.abs(val) >= 100 ? val.toFixed(0) : Math.abs(val) >= 10 ? val.toFixed(1) : val.toFixed(2)
    yTicks.push({
      value: Number(rounded),
      label: rounded.replace(/\.00$/, '').replace(/(\.\d)0$/, '$1'),
      y: yForValue(val),
    })
  }

  let band = null
  if (bandInfo) {
    if (bandInfo.kind === 'two_sided' && typeof bandInfo.lower === 'number' && typeof bandInfo.upper === 'number') {
      const yTop = yForValue(bandInfo.upper)
      const yBottom = yForValue(bandInfo.lower)
      band = {
        kind: 'two_sided',
        yTop,
        yBottom,
        rectHeight: Math.max(0, yBottom - yTop),
        lowerY: yBottom,
        upperY: yTop,
        label: bandInfo.reference_range_text,
      }
    } else if (bandInfo.kind === 'upper_bound' && typeof bandInfo.upper === 'number') {
      band = {
        kind: 'upper_bound',
        upperY: yForValue(bandInfo.upper),
        label: bandInfo.reference_range_text,
      }
    } else if (bandInfo.kind === 'lower_bound' && typeof bandInfo.lower === 'number') {
      band = {
        kind: 'lower_bound',
        lowerY: yForValue(bandInfo.lower),
        label: bandInfo.reference_range_text,
      }
    }
  }

  return {
    isRenderable: true,
    plottableCount: points.length,
    missingIntermediateCount: observations.filter((o) => o && (o.missing_in_report || !o.is_plottable)).length,
    points,
    segments,
    yTicks,
    band,
    plotLeft: padLeft,
    plotRight: width - padRight,
    plotTop: padTop,
    plotBottom: height - padBottom,
    width,
    height,
  }
}
