import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'

import {
  buildHealthChangesAtGlance,
  computeTimelineChartGeometry,
  filterComparableParameters,
  groupNonComparableItems,
  normalizeSelectedReportIds,
  selectGlanceHighlights,
  sortComparableParameters,
  validateReportSelection,
} from './timelineHelpers.js'
import {
  compareTimelineReports,
  explainTimelineComparison,
  fetchTimelineReports,
} from './api.js'
import { formatWorkspaceCopy, getAppCopy } from './workspaceLocalization.js'

test('report selection normalization and minimum two-report validation', () => {
  assert.deepEqual(normalizeSelectedReportIds([' r1 ', 'r2', 'r1', '', null]), ['r1', 'r2'])

  const single = validateReportSelection(['rep-1'])
  assert.equal(single.isValid, false)
  assert.equal(single.count, 1)

  const dupOnly = validateReportSelection(['rep-1', 'rep-1'])
  assert.equal(dupOnly.isValid, false)
  assert.equal(dupOnly.count, 1)

  const two = validateReportSelection(['rep-1', 'rep-2'])
  assert.equal(two.isValid, true)
  assert.equal(two.count, 2)
})

test('parameter filtering supports search queries and direction filters', () => {
  const sample = [
    {
      comparison_id: 'hb',
      parameter_name: 'Hemoglobin',
      panel_group: 'CBC',
      unit: 'g/dL',
      direction: 'increased',
    },
    {
      comparison_id: 'gluc',
      parameter_name: 'Fasting Blood Glucose',
      panel_group: 'Metabolic',
      unit: 'mg/dL',
      direction: 'decreased',
    },
    {
      comparison_id: 'na',
      parameter_name: 'Sodium',
      panel_group: 'Electrolytes',
      unit: 'mEq/L',
      direction: 'unchanged',
    },
  ]

  assert.equal(filterComparableParameters(sample, { directionFilter: 'all' }).length, 3)
  assert.equal(filterComparableParameters(sample, { directionFilter: 'changed' }).length, 2)
  assert.equal(filterComparableParameters(sample, { directionFilter: 'increased' })[0].comparison_id, 'hb')
  assert.equal(filterComparableParameters(sample, { directionFilter: 'decreased' })[0].comparison_id, 'gluc')
  assert.equal(filterComparableParameters(sample, { directionFilter: 'unchanged' })[0].comparison_id, 'na')
  assert.equal(filterComparableParameters(sample, { searchQuery: 'glucose' })[0].comparison_id, 'gluc')
  assert.equal(filterComparableParameters(sample, { searchQuery: 'cbc' })[0].comparison_id, 'hb')
  assert.equal(filterComparableParameters(sample, { searchQuery: 'nonexistent' }).length, 0)

  const sampleExtended = [
    {
      ...sample[0],
      previous_flag: 'L',
      latest_flag: 'L',
      reference_intervals_compatible: true,
      absolute_change: 1.3,
      percent_change: 12.7,
      latest_numeric: 11.5,
      observations: [{ original_parameter_name: 'Haemoglobin', report_date_iso: '2026-03-10' }],
    },
    {
      ...sample[1],
      previous_flag: null,
      latest_flag: 'H',
      reference_intervals_compatible: false,
      absolute_change: -13,
      percent_change: -10.4,
      latest_numeric: 112,
      observations: [{ original_parameter_name: 'FBS', report_date_iso: '2026-02-15' }],
    },
    {
      ...sample[2],
      previous_flag: null,
      latest_flag: null,
      reference_intervals_compatible: true,
      absolute_change: 0,
      percent_change: 0,
      latest_numeric: 138,
      observations: [{ original_parameter_name: 'Serum Sodium', report_date_iso: '2026-01-10' }],
    },
  ]

  // New filters & alias search
  assert.equal(filterComparableParameters(sampleExtended, { directionFilter: 'flagged' }).length, 2)
  assert.equal(filterComparableParameters(sampleExtended, { directionFilter: 'ref_changed' }).length, 1)
  assert.equal(filterComparableParameters(sampleExtended, { searchQuery: 'FBS' })[0].comparison_id, 'gluc')

  // Multi-field sorting
  assert.equal(sortComparableParameters(sampleExtended, { sortBy: 'abs_change', sortDir: 'desc' })[0].comparison_id, 'gluc')
  assert.equal(sortComparableParameters(sampleExtended, { sortBy: 'pct_change', sortDir: 'desc' })[0].comparison_id, 'hb')
  assert.equal(sortComparableParameters(sampleExtended, { sortBy: 'latest_value', sortDir: 'desc' })[0].comparison_id, 'na')
  assert.equal(sortComparableParameters(sampleExtended, { sortBy: 'date', sortDir: 'desc' })[0].comparison_id, 'hb')
})

test('health changes at a glance and non-comparable 8-category grouping work accurately', () => {
  const glance = buildHealthChangesAtGlance({
    comparable_parameters: [
      {
        comparison_id: 'ket',
        parameter_name: 'Ketones',
        direction: 'unchanged',
        absolute_change: 0,
        percent_change: null,
        previous_flag: null,
        latest_flag: null,
        previous_classification: 'within_range',
        latest_classification: 'within_range',
      },
      {
        comparison_id: 'hb',
        parameter_name: 'Hemoglobin',
        direction: 'increased',
        absolute_change: 1.3,
        percent_change: 12.7,
        previous_flag: 'L',
        latest_flag: 'L',
        previous_classification: 'below_range',
        latest_classification: 'below_range',
      },
      {
        comparison_id: 'gluc',
        parameter_name: 'Fasting Blood Glucose',
        direction: 'decreased',
        absolute_change: -13,
        percent_change: -10.4,
        previous_flag: 'H',
        latest_flag: null,
        previous_classification: 'above_range',
        latest_classification: 'within_range',
      },
    ],
  })
  // Changed parameters prioritized over unchanged for initial glance highlights
  assert.equal(glance.highlights[0].comparison_id, 'hb')
  assert.equal(glance.highlights[2].comparison_id, 'ket')
  assert.equal(selectGlanceHighlights(glance.highlights).length, 3)
  assert.equal(glance.increased.length, 1)
  assert.equal(glance.decreased.length, 1)
  assert.equal(glance.unchanged.length, 1)
  assert.equal(glance.flagChanges.length, 1)
  assert.equal(glance.stayedOutsideRange.length, 1)
  assert.equal(glance.movedIntoRange.length, 1)
  assert.equal(glance.movedOutsideRange.length, 0)

  const grouped = groupNonComparableItems([
    { comparison_id: '1', reason_code: 'single_observation_only' },
    { comparison_id: '2', reason_code: 'incompatible_units' },
    { comparison_id: '3', reason_code: 'specimen_mismatch' },
    { comparison_id: '4', reason_code: 'methodology_mismatch' },
    { comparison_id: '5', reason_code: 'qualitative_result' },
    { comparison_id: '6', reason_code: 'missing_report_date' },
    { comparison_id: '7', reason_code: 'invalid_numeric_value' },
    { comparison_id: '8', reason_code: 'duplicate_within_report' },
  ])
  assert.equal(grouped.length, 8)
  assert.equal(grouped[0].category, 'single_observation')
  assert.equal(grouped[7].category, 'duplicate_or_ambiguous')
})

test('chart geometry splits segments around missing intermediate reports and guards unverified bands', () => {
  const withGap = {
    parameter_name: 'Hemoglobin',
    unit: 'g/dL',
    reference_intervals_compatible: true,
    verified_reference_band: {
      lower: 12.0,
      upper: 15.5,
      kind: 'two_sided',
      reference_range_text: '12.0 - 15.5',
    },
    observations: [
      {
        report_id: 'r1',
        report_date_iso: '2026-01-10',
        report_date_display: '10 Jan 2026',
        numeric_value: 10.2,
        is_plottable: true,
        missing_in_report: false,
      },
      {
        report_id: 'r2',
        report_date_iso: null,
        report_date_display: null,
        numeric_value: null,
        is_plottable: false,
        missing_in_report: true,
      },
      {
        report_id: 'r3',
        report_date_iso: '2026-03-10',
        report_date_display: '10 Mar 2026',
        numeric_value: 11.5,
        is_plottable: true,
        missing_in_report: false,
      },
    ],
  }

  const geom = computeTimelineChartGeometry(withGap)
  assert.equal(geom.isRenderable, true)
  assert.equal(geom.points.length, 2)
  assert.equal(geom.missingIntermediateCount, 1)
  // Must NOT connect point 0 directly to point 2 across the missing intermediate report
  assert.equal(geom.segments.length, 2)
  assert.equal(geom.band.kind, 'two_sided')
  assert.ok(geom.yTicks.length === 5)
  assert.ok(geom.width - geom.plotRight >= 48)

  const insufficientDates = {
    ...withGap,
    reference_intervals_compatible: false,
    verified_reference_band: null,
    observations: [withGap.observations[0], withGap.observations[1]],
  }
  const notRenderable = computeTimelineChartGeometry(insufficientDates)
  assert.equal(notRenderable.isRenderable, false)
  assert.equal(notRenderable.band, null)
})

test('timeline API client deduplicates simultaneous identical requests', async () => {
  const originalFetch = globalThis.fetch
  let callCount = 0

  globalThis.fetch = async (url) => {
    callCount += 1
    await new Promise((r) => setTimeout(r, 15))
    return {
      ok: true,
      status: 200,
      headers: new Map([['content-type', 'application/json']]),
      json: async () => ({ ok: true, url }),
      text: async () => JSON.stringify({ ok: true, url }),
    }
  }

  try {
    const [l1, l2] = await Promise.all([fetchTimelineReports(), fetchTimelineReports()])
    assert.equal(l1.ok, true)
    assert.equal(l2.ok, true)
    assert.equal(callCount, 1)

    const [c1, c2] = await Promise.all([
      compareTimelineReports(['r1', 'r2'], 'en'),
      compareTimelineReports(['r2', 'r1'], 'en'),
    ])
    assert.equal(c1.ok, true)
    assert.equal(c2.ok, true)
    assert.equal(callCount, 2)

    const [e1, e2] = await Promise.all([
      explainTimelineComparison(['r1', 'r2'], 'hi'),
      explainTimelineComparison(['r2', 'r1'], 'hi'),
    ])
    assert.equal(e1.ok, true)
    assert.equal(e2.ok, true)
    assert.equal(callCount, 3)
  } finally {
    globalThis.fetch = originalFetch
  }
})

test('multilingual English, Hindi, and Gujarati timeline copy renders cleanly with dark/responsive UI markers', () => {
  for (const lang of ['en', 'hi', 'gu']) {
    const copy = getAppCopy(lang)
    assert.ok(copy.navTimeline.length > 0)
    assert.ok(copy.timelineRefPrefix.length > 0)
    assert.ok(copy.timelineTitle.length > 0)
    assert.ok(copy.timelineMinTwoError.length > 0)
    assert.ok(formatWorkspaceCopy(copy.timelineCompareButton, { count: 2 }).includes('2'))
  }

  const pageSrc = fs.readFileSync(
    path.resolve('src/pages/HealthTimelinePage.jsx'),
    'utf8'
  )
  const chartSrc = fs.readFileSync(
    path.resolve('src/components/TimelineTrendChart.jsx'),
    'utf8'
  )
  const dashboardSrc = fs.readFileSync(
    path.resolve('src/pages/DashboardPage.jsx'),
    'utf8'
  )

  // Verify dark mode tokens, accessible roles, mobile card support, and no language-switch refetch loop
  assert.ok(pageSrc.includes('CompactEmptyNotice'))
  assert.ok(pageSrc.includes('lg:col-span-8'))
  assert.ok(pageSrc.includes('lg:col-span-4'))
  assert.ok(pageSrc.includes('timelineGlanceViewAll'))
  assert.ok(pageSrc.includes('dark:'))
  assert.ok(pageSrc.includes('md:hidden'))
  assert.ok(pageSrc.includes('DisclaimerBanner'))
  assert.ok(pageSrc.includes('}, [refreshTick])'))
  assert.ok(!dashboardSrc.includes('flex shrink-0 flex-wrap items-center gap-2.5'))
  assert.ok(chartSrc.includes('dark:stroke-'))
  assert.ok(chartSrc.includes('role="img"'))
})
