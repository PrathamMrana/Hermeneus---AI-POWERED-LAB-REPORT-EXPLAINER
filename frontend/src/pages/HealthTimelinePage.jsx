import { Fragment, useCallback, useEffect, useMemo, useRef, useState } from 'react'
import {
  AlertCircleIcon,
  ArrowLeftIcon,
  ArrowRightIcon,
  BookOpenIcon,
  CheckCircleIcon,
  ChevronDownIcon,
  FileDocxIcon,
  HistoryIcon,
  InfoCircleIcon,
  RefreshIcon,
  SearchIcon,
  ShieldCheckIcon,
  SlidersIcon,
  TableIcon,
  UploadCloudIcon,
} from '../components/Icons.jsx'
import DisclaimerBanner from '../components/DisclaimerBanner.jsx'
import TimelineTrendChart from '../components/TimelineTrendChart.jsx'
import {
  ApiError,
  compareTimelineReports,
  explainTimelineComparison,
  fetchTimelineReports,
} from '../utils/api.js'
import {
  buildHealthChangesAtGlance,
  filterComparableParameters,
  groupNonComparableItems,
  normalizeSelectedReportIds,
  sortComparableParameters,
  validateReportSelection,
} from '../utils/timelineHelpers.js'
import {
  formatWorkspaceCopy,
  getAppCopy,
} from '../utils/workspaceLocalization.js'

const DATE_LOCALE = {
  en: 'en-US',
  hi: 'hi-IN',
  gu: 'gu-IN',
}

function formatUploadDate(isoString, language = 'en') {
  if (!isoString) return '—'
  const d = new Date(isoString)
  if (Number.isNaN(d.getTime())) return isoString
  return d.toLocaleDateString(DATE_LOCALE[language] || 'en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

function DateStatusBadge({ report, copy }) {
  if (report.date_status === 'verified' && report.report_date_display) {
    return (
      <span className="inline-flex items-center gap-1 rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/12 px-2.5 py-0.5 text-[11px] font-medium text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
        <CheckCircleIcon className="h-3 w-3 shrink-0" />
        <span>{report.report_date_display}</span>
      </span>
    )
  }
  if (report.date_status === 'ambiguous') {
    return (
      <span
        className="inline-flex items-center gap-1 rounded-full border border-[#DCA45A]/45 bg-[#DCA45A]/12 px-2.5 py-0.5 text-[11px] font-medium text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]"
        title={report.date_note || ''}
      >
        <AlertCircleIcon className="h-3 w-3 shrink-0" />
        <span>
          {copy.timelineDateAmbiguous}
          {report.report_date_raw ? ` (${report.report_date_raw})` : ''}
        </span>
      </span>
    )
  }
  return (
    <span
      className="inline-flex items-center gap-1 rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-2.5 py-0.5 text-[11px] font-medium text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]"
      title={report.date_note || ''}
    >
      <InfoCircleIcon className="h-3 w-3 shrink-0" />
      <span>{copy.timelineDateMissing}</span>
    </span>
  )
}

function FlagBadge({ flag }) {
  if (!flag) {
    return <span className="text-xs text-[#929B94] dark:text-[#6F7B74]">—</span>
  }
  const upper = String(flag).toUpperCase()
  const isNormal = upper === 'N' || upper === 'NORMAL'
  return (
    <span
      className={
        isNormal
          ? 'inline-flex items-center rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/12 px-2 py-0.5 font-mono text-[11px] font-medium text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]'
          : 'inline-flex items-center rounded-full border border-[#DCA45A]/50 bg-[#DCA45A]/15 px-2 py-0.5 font-mono text-[11px] font-semibold text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]'
      }
    >
      {flag}
    </span>
  )
}

function DirectionPill({ direction, copy }) {
  const label =
    direction === 'increased'
      ? copy.timelineDirectionIncreased
      : direction === 'decreased'
        ? copy.timelineDirectionDecreased
        : copy.timelineDirectionUnchanged

  const arrow =
    direction === 'increased' ? '↑ ' : direction === 'decreased' ? '↓ ' : '• '

  const cls =
    direction === 'unchanged'
      ? 'border-[#D5CFC2] bg-[#F7F5F0] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]'
      : direction === 'increased'
        ? 'border-[#3B82A6]/35 bg-[#3B82A6]/10 text-[#1E5C7A] dark:border-[#6EC1E4]/35 dark:bg-[#6EC1E4]/14 dark:text-[#9FD8F0]'
        : 'border-[#5B6ED1]/35 bg-[#5B6ED1]/10 text-[#3B4C9E] dark:border-[#93A3F5]/35 dark:bg-[#93A3F5]/14 dark:text-[#BDC7F9]'

  return (
    <span
      className={`inline-flex items-center rounded-full border px-2.5 py-0.5 text-[11px] font-medium ${cls}`}
    >
      {arrow}
      {label}
    </span>
  )
}

function CompactEmptyNotice({ title, description }) {
  return (
    <div className="flex items-start gap-2.5 rounded-xl border border-dashed border-[#DFDAD0] bg-white/70 px-3 py-2.5 dark:border-[#24322D] dark:bg-[#131C19]/70">
      <InfoCircleIcon className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#929B94] dark:text-[#7E8C84]" />
      <div className="min-w-0">
        <p className="text-xs font-medium text-[#141817] dark:text-[#E2EAE6]">
          {title}
        </p>
        <p className="mt-0.5 text-[11px] leading-snug text-[#59615E] dark:text-[#9BA7A0]">
          {description}
        </p>
      </div>
    </div>
  )
}

export default function HealthTimelinePage({
  onNavigate,
  language = 'en',
}) {
  const copy = getAppCopy(language)

  const [reports, setReports] = useState([])
  const [dateCounts, setDateCounts] = useState({ verified: 0, unverified: 0 })
  const [loadingReports, setLoadingReports] = useState(true)
  const [reportsError, setReportsError] = useState('')
  const [refreshTick, setRefreshTick] = useState(0)

  const [selectedIds, setSelectedIds] = useState([])
  const [selectionError, setSelectionError] = useState('')

  const [comparing, setComparing] = useState(false)
  const [compareError, setCompareError] = useState('')
  const [comparison, setComparison] = useState(null)
  const [comparedIds, setComparedIds] = useState([])

  const [searchQuery, setSearchQuery] = useState('')
  const [directionFilter, setDirectionFilter] = useState('all')
  const [sortBy, setSortBy] = useState('parameter')
  const [sortDir, setSortDir] = useState('asc')
  const [expandedRows, setExpandedRows] = useState(() => new Set())

  const [selectedChartKey, setSelectedChartKey] = useState('')
  const [showAllGlanceChanges, setShowAllGlanceChanges] = useState(false)
  const [showNonComparable, setShowNonComparable] = useState(false)
  const [showInterpretationDetails, setShowInterpretationDetails] = useState(false)

  const [aiSummary, setAiSummary] = useState(null)
  const [explainingAi, setExplainingAi] = useState(false)
  const [aiError, setAiError] = useState('')

  const compareLockRef = useRef(false)
  const explainLockRef = useRef(false)
  const loadErrorCopyRef = useRef(copy.timelineReportsLoadError)

  useEffect(() => {
    loadErrorCopyRef.current = copy.timelineReportsLoadError
  }, [copy.timelineReportsLoadError])

  useEffect(() => {
    let active = true
    fetchTimelineReports()
      .then((data) => {
        if (!active) return
        const list = Array.isArray(data?.reports) ? data.reports : []
        setReports(list)
        setReportsError('')
        setDateCounts({
          verified: Number(data?.verified_date_count || 0),
          unverified: Number(data?.missing_or_ambiguous_date_count || 0),
        })
        setSelectedIds((prev) => {
          if (prev.length > 0) return prev
          const verified = list.filter((r) => r.date_status === 'verified')
          if (verified.length >= 2) {
            return verified.slice(0, 3).map((r) => r.report_id)
          }
          return []
        })
      })
      .catch((err) => {
        if (!active) return
        setReportsError(
          err instanceof ApiError ? err.message : loadErrorCopyRef.current
        )
      })
      .finally(() => {
        if (active) setLoadingReports(false)
      })
    return () => {
      active = false
    }
  }, [refreshTick])

  const reloadReports = () => {
    setLoadingReports(true)
    setReportsError('')
    setRefreshTick((n) => n + 1)
  }

  const runComparison = useCallback(
    async (idsToCompare, targetLanguage = language) => {
      const { uniqueIds, isValid } = validateReportSelection(idsToCompare)
      if (!isValid) {
        setSelectionError(copy.timelineMinTwoError)
        return
      }
      if (compareLockRef.current) return

      compareLockRef.current = true
      setSelectionError('')
      setCompareError('')
      setAiError('')
      setComparing(true)

      try {
        const result = await compareTimelineReports(uniqueIds, targetLanguage)
        setComparison(result)
        setComparedIds(uniqueIds)
        setAiSummary(null)
        setShowAllGlanceChanges(false)
        setExpandedRows(new Set())

        const comps = result?.comparable_parameters || []
        if (comps.length > 0) {
          setSelectedChartKey((prev) =>
            comps.some((c) => c.comparison_id === prev)
              ? prev
              : comps[0].comparison_id
          )
        } else {
          setSelectedChartKey('')
        }
      } catch (err) {
        setCompareError(
          err instanceof ApiError ? err.message : copy.timelineCompareError
        )
      } finally {
        setComparing(false)
        compareLockRef.current = false
      }
    },
    [copy.timelineCompareError, copy.timelineMinTwoError, language]
  )

  const prevLanguageRef = useRef(language)
  useEffect(() => {
    if (prevLanguageRef.current === language) return
    prevLanguageRef.current = language
    if (comparedIds.length < 2) return
    let active = true
    compareTimelineReports(comparedIds, language)
      .then((result) => {
        if (!active) return
        setComparison(result)
        setAiSummary(null)
        setCompareError('')
      })
      .catch((err) => {
        if (!active) return
        setCompareError(
          err instanceof ApiError ? err.message : copy.timelineCompareError
        )
      })
    return () => {
      active = false
    }
  }, [language, comparedIds, copy.timelineCompareError])

  const handleToggleReport = (reportId) => {
    setSelectionError('')
    setSelectedIds((prev) => {
      const normalized = normalizeSelectedReportIds(prev)
      if (normalized.includes(reportId)) {
        return normalized.filter((id) => id !== reportId)
      }
      return [...normalized, reportId]
    })
  }

  const handleSelectVerified = () => {
    setSelectionError('')
    setSelectedIds(
      reports
        .filter((r) => r.date_status === 'verified')
        .map((r) => r.report_id)
    )
  }

  const handleClearSelection = () => {
    setSelectionError('')
    setSelectedIds([])
  }

  const toggleExpandRow = (comparisonId) => {
    setExpandedRows((prev) => {
      const next = new Set(prev)
      if (next.has(comparisonId)) {
        next.delete(comparisonId)
      } else {
        next.add(comparisonId)
      }
      return next
    })
  }

  const handleGenerateAiSummary = async () => {
    if (comparedIds.length < 2 || explainLockRef.current) return
    explainLockRef.current = true
    setExplainingAi(true)
    setAiError('')
    try {
      const data = await explainTimelineComparison(comparedIds, language)
      setAiSummary(data)
    } catch (err) {
      setAiError(
        err instanceof ApiError ? err.message : copy.timelineCompareError
      )
    } finally {
      setExplainingAi(false)
      explainLockRef.current = false
    }
  }

  const filteredAndSortedComparable = useMemo(() => {
    if (!comparison?.comparable_parameters) return []
    const filtered = filterComparableParameters(
      comparison.comparable_parameters,
      { searchQuery, directionFilter }
    )
    return sortComparableParameters(filtered, { sortBy, sortDir })
  }, [comparison, searchQuery, directionFilter, sortBy, sortDir])

  const glanceData = useMemo(
    () => buildHealthChangesAtGlance(comparison),
    [comparison]
  )

  const groupedNonComparable = useMemo(
    () => groupNonComparableItems(comparison?.not_comparable_parameters || []),
    [comparison]
  )

  const comparableCountByReportId = useMemo(() => {
    const counts = new Map()
    if (!comparison?.comparable_parameters) return counts
    for (const param of comparison.comparable_parameters) {
      for (const obs of param.observations || []) {
        if (obs && !obs.missing_in_report) {
          counts.set(obs.report_id, (counts.get(obs.report_id) || 0) + 1)
        }
      }
    }
    return counts
  }, [comparison])

  const activeChartComparison = useMemo(() => {
    const list = comparison?.comparable_parameters || []
    return (
      list.find((c) => c.comparison_id === selectedChartKey) || list[0] || null
    )
  }, [comparison, selectedChartKey])

  const categoryTitles = useMemo(
    () => ({
      single_observation: copy.timelineCatSingleObservation,
      incompatible_units: copy.timelineCatIncompatibleUnits,
      different_specimens: copy.timelineCatDifferentSpecimens,
      different_methods: copy.timelineCatDifferentMethods,
      qualitative_results: copy.timelineCatQualitativeResults,
      date_issues: copy.timelineCatDateIssues,
      value_issues: copy.timelineCatValueIssues,
      duplicate_or_ambiguous: copy.timelineCatDuplicateOrAmbiguous,
    }),
    [copy]
  )

  const selectionState = validateReportSelection(selectedIds)
  const chartSectionRef = useRef(null)

  const handleInspectInChart = (comparisonId) => {
    setSelectedChartKey(comparisonId)
    chartSectionRef.current?.scrollIntoView?.({
      behavior: 'smooth',
      block: 'nearest',
    })
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
      {/* SECTION A — Page Header */}
      <header className="rounded-2xl border border-white/10 bg-[#090C0B] p-6 text-[#F2F4F3] sm:p-7 dark:border-[#24322D] dark:bg-[#111916]">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          <div className="space-y-2 max-w-2xl">
            <p className="font-mono text-xs font-semibold tracking-[0.14em] text-[#6FD0A8] uppercase">
              {copy.timelineEyebrow}
            </p>
            <h1 className="font-display text-2xl font-semibold tracking-tight text-white sm:text-3xl">
              {copy.timelineHeading}
            </h1>
            <p className="text-sm text-[#B6BEB9]">
              {copy.timelineSubtitle}
            </p>
            <div className="flex flex-wrap items-center gap-2 pt-1">
              <span className="inline-flex items-center gap-1.5 rounded-full border border-white/14 bg-white/8 px-3 py-1 text-xs font-medium text-[#E8EFEA]">
                <HistoryIcon className="h-3.5 w-3.5 text-[#6FD0A8]" />
                <span>
                  {comparison
                    ? formatWorkspaceCopy(copy.timelineSelectionSummary, {
                        reports: comparison.summary.total_reports_selected,
                        comparable: comparison.summary.comparable_count,
                      })
                    : formatWorkspaceCopy(copy.timelineSelectionPendingSummary, {
                        reports: selectionState.count,
                      })}
                </span>
              </span>
              <span className="inline-flex items-center rounded-full border border-[#6FD0A8]/30 bg-[#6FD0A8]/12 px-3 py-1 text-xs font-medium text-[#9EE8C8]">
                {comparison
                  ? formatWorkspaceCopy(copy.timelineLastStatusReady, {
                      verified: comparison.summary.verified_date_report_count,
                    })
                  : copy.timelineLastStatusPending}
              </span>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2.5 lg:justify-end">
            <button
              type="button"
              onClick={() => onNavigate('dashboard')}
              className="inline-flex items-center gap-2 rounded-full border border-white/16 bg-white/8 px-4 py-2 text-xs font-medium text-[#F2F4F3] transition-colors hover:bg-white/14 motion-reduce:transition-none sm:text-sm"
            >
              <ArrowLeftIcon className="h-4 w-4" />
              <span>{copy.timelineBackDashboard}</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate('upload')}
              className="inline-flex items-center gap-2 rounded-full bg-white px-4 py-2 text-xs font-medium text-[#171C19] shadow-xs transition-all hover:bg-[#E6F4ED] active:scale-[0.98] motion-reduce:transition-none sm:text-sm"
            >
              <UploadCloudIcon className="h-4 w-4 text-[#2E7458]" />
              <span>{copy.uploadNew}</span>
            </button>
          </div>
        </div>
      </header>

      {/* SECTION B — Compact Report Selection Experience */}
      <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
        <div className="flex flex-col gap-3 border-b border-[#EFECE5] px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:border-[#222F2A]">
          <div>
            <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {copy.timelineSelectReportsTitle}
            </h2>
            <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
              {copy.timelineSelectReportsHelp}
              {reports.length > 0 && (
                <>
                  {' '}
                  ·{' '}
                  {formatWorkspaceCopy(copy.timelineVerifiedDatesSummary, {
                    verified: dateCounts.verified,
                    unverified: dateCounts.unverified,
                  })}
                </>
              )}
            </p>
          </div>

          {reports.length >= 2 && (
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={handleSelectVerified}
                className="inline-flex items-center rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-1.5 text-xs font-medium text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] motion-reduce:transition-none dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
              >
                {copy.timelineSelectAllVerified}
              </button>
              <button
                type="button"
                onClick={handleClearSelection}
                className="inline-flex items-center rounded-full border border-[#D5CFC2] bg-white px-3 py-1.5 text-xs font-medium text-[#59615E] transition-colors hover:border-[#2E7458] hover:text-[#141817] motion-reduce:transition-none dark:border-[#2D3C37] dark:bg-[#131C19] dark:text-[#B4BEB9] dark:hover:border-[#70D0A8] dark:hover:text-[#F2F5F3]"
              >
                {copy.timelineClearSelection}
              </button>
              <button
                type="button"
                onClick={() => runComparison(selectionState.uniqueIds)}
                disabled={comparing}
                className="inline-flex items-center gap-2 rounded-full bg-[#090C0B] px-4 py-1.5 text-xs font-semibold text-[#6FD0A8] shadow-xs transition-colors hover:bg-[#1B2320] disabled:opacity-60 motion-reduce:transition-none dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
              >
                {comparing ? (
                  <>
                    <RefreshIcon className="h-3.5 w-3.5 animate-spin" />
                    <span>{copy.timelineComparingButton}</span>
                  </>
                ) : (
                  <>
                    <span>
                      {formatWorkspaceCopy(copy.timelineCompareButton, {
                        count: selectionState.count,
                      })}
                    </span>
                    <ArrowRightIcon className="h-3.5 w-3.5" />
                  </>
                )}
              </button>
            </div>
          )}
        </div>

        <div className="p-5 sm:p-6 space-y-4">
          {loadingReports && (
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3" aria-busy="true">
              {[0, 1, 2].map((idx) => (
                <div
                  key={idx}
                  className="h-24 animate-pulse rounded-xl border border-[#EFECE5] bg-[#F7F5F0] dark:border-[#222F2A] dark:bg-[#18221E]"
                />
              ))}
              <p className="col-span-full text-center text-xs text-[#59615E] dark:text-[#B4BEB9]">
                {copy.timelineLoadingReports}
              </p>
            </div>
          )}

          {!loadingReports && reportsError && (
            <div
              role="alert"
              className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 p-4 text-sm text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
            >
              <div className="flex items-center gap-2">
                <AlertCircleIcon className="h-5 w-5 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
                <span>{reportsError}</span>
              </div>
              <button
                type="button"
                onClick={reloadReports}
                className="inline-flex items-center gap-1.5 rounded-full border border-[#D5CFC2] bg-white px-3 py-1 text-xs font-medium text-[#141817] hover:border-[#2E7458] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
              >
                <RefreshIcon className="h-3.5 w-3.5" />
                {copy.retry}
              </button>
            </div>
          )}

          {!loadingReports && !reportsError && reports.length < 2 && (
            <div className="rounded-xl border border-dashed border-[#D5CFC2] bg-[#FAF9F6] p-8 text-center space-y-2 dark:border-[#2D3C37] dark:bg-[#0E1613]">
              <FileDocxIcon className="mx-auto h-7 w-7 text-[#929B94]" />
              <p className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                {copy.timelineNeedMoreReportsTitle}
              </p>
              <p className="mx-auto max-w-md text-xs sm:text-sm text-[#59615E] dark:text-[#B4BEB9]">
                {copy.timelineNeedMoreReportsHelp}
              </p>
              <div className="pt-2">
                <button
                  type="button"
                  onClick={() => onNavigate('upload')}
                  className="inline-flex items-center gap-2 rounded-full bg-[#090C0B] px-4 py-2 text-xs font-semibold text-[#6FD0A8] hover:bg-[#1B2320] dark:bg-[#70D0A8] dark:text-[#080D0B]"
                >
                  <UploadCloudIcon className="h-4 w-4" />
                  <span>{copy.uploadNew}</span>
                </button>
              </div>
            </div>
          )}

          {!loadingReports && !reportsError && reports.length >= 2 && (
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {reports.map((report) => {
                const checked = selectedIds.includes(report.report_id)
                const comparableCount = comparableCountByReportId.get(
                  report.report_id
                )
                return (
                  <label
                    key={report.report_id}
                    className={[
                      'group flex items-start gap-3 rounded-xl border p-3.5 cursor-pointer transition-all motion-reduce:transition-none',
                      checked
                        ? 'border-[#2E7458] bg-[#E6F4ED]/65 shadow-2xs dark:border-[#70D0A8] dark:bg-[#12221C]'
                        : 'border-[#E3DFD6] bg-[#FAF9F6] hover:border-[#2E7458]/45 hover:bg-white dark:border-[#24322D] dark:bg-[#18221E]/60 dark:hover:border-[#70D0A8]/45 dark:hover:bg-[#18221E]',
                    ].join(' ')}
                  >
                    <input
                      type="checkbox"
                      checked={checked}
                      onChange={() => handleToggleReport(report.report_id)}
                      className="mt-0.5 h-4 w-4 rounded border-[#C7C1B5] text-[#2E7458] focus:ring-[#2E7458] dark:border-[#394A43] dark:bg-[#0E1613] dark:text-[#70D0A8]"
                    />
                    <div className="min-w-0 flex-1 space-y-1.5">
                      <div className="flex items-center justify-between gap-2">
                        <p className="truncate text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                          {report.filename}
                        </p>
                      </div>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <DateStatusBadge report={report} copy={copy} />
                        <span className="inline-flex items-center rounded-full border border-[#E3DFD6] bg-white px-2 py-0.5 font-mono text-[10.5px] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#131C19] dark:text-[#B4BEB9]">
                          {formatWorkspaceCopy(copy.timelineParameterCountLabel, {
                            count: report.parameter_count,
                          })}
                        </span>
                        {comparableCount !== undefined && (
                          <span className="inline-flex items-center rounded-full border border-[#4D9E7A]/35 bg-[#4D9E7A]/10 px-2 py-0.5 font-mono text-[10.5px] text-[#2E7458] dark:text-[#8CE7C0]">
                            {formatWorkspaceCopy(
                              copy.timelineComparableInSetLabel,
                              { count: comparableCount }
                            )}
                          </span>
                        )}
                      </div>
                      <p className="text-[11px] text-[#59615E] dark:text-[#A5B0AA] truncate">
                        {formatWorkspaceCopy(copy.timelineUploadDateLabel, {
                          date: formatUploadDate(report.uploaded_at, language),
                        })}
                        {report.specimen ? ` · ${report.specimen}` : ''} ·{' '}
                        {report.processing_status === 'completed'
                          ? copy.statusProcessed
                          : report.processing_status}
                      </p>
                    </div>
                  </label>
                )
              })}
            </div>
          )}

          {(selectionError || compareError) && (
            <div
              role="alert"
              className="flex items-center gap-2 rounded-xl border border-[#DCA45A]/60 bg-[#DCA45A]/15 px-4 py-3 text-xs sm:text-sm text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#DCA45A]/15 dark:text-[#F0C27B]"
            >
              <AlertCircleIcon className="h-4 w-4 shrink-0" />
              <span>{selectionError || compareError}</span>
            </div>
          )}
        </div>
      </section>

      {!comparison && !comparing && reports.length >= 2 && (
        <section className="rounded-2xl border border-[#E3DFD6] bg-white p-8 text-center shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <TableIcon className="mx-auto h-7 w-7 text-[#929B94]" />
          <h2 className="mt-2 font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
            {copy.timelineComparePromptTitle}
          </h2>
          <p className="mx-auto mt-1 max-w-lg text-xs sm:text-sm text-[#59615E] dark:text-[#B4BEB9]">
            {copy.timelineComparePromptHelp}
          </p>
        </section>
      )}

      {comparison && (
        <>
          {/* SECTION C — Executive Comparison Overview (6 KPI Cards) */}
          <section
            aria-label={copy.timelineOverviewTitle}
            className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-6"
          >
            {[
              {
                label: copy.timelineKpiReportsCompared,
                value: comparison.summary.total_reports_selected,
                sub: `${comparison.summary.verified_date_report_count} ✓`,
                tone: 'text-[#141817] dark:text-[#F2F5F3]',
              },
              {
                label: copy.timelineKpiComparable,
                value: comparison.summary.comparable_count,
                sub: copy.timelineKpiVerifiedSub,
                tone: 'text-[#2E7458] dark:text-[#8CE7C0]',
              },
              {
                label: copy.timelineKpiIncreased,
                value: comparison.summary.increased_count,
                sub: `↑ ${copy.timelineKpiNumericNote}`,
                tone: 'text-[#1E5C7A] dark:text-[#9FD8F0]',
              },
              {
                label: copy.timelineKpiDecreased,
                value: comparison.summary.decreased_count,
                sub: `↓ ${copy.timelineKpiNumericNote}`,
                tone: 'text-[#3B4C9E] dark:text-[#BDC7F9]',
              },
              {
                label: copy.timelineKpiUnchanged,
                value: comparison.summary.unchanged_count,
                sub: copy.timelineDirectionUnchanged,
                tone: 'text-[#59615E] dark:text-[#B4BEB9]',
              },
              {
                label: copy.timelineKpiNonComparable,
                value: comparison.summary.not_comparable_count,
                sub: copy.timelineKpiExcludedNote,
                tone: 'text-[#8E601D] dark:text-[#F0C27B]',
              },
            ].map((kpi) => (
              <div
                key={kpi.label}
                className="rounded-2xl border border-[#E3DFD6] bg-white p-4 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
              >
                <p className="text-[11px] font-medium text-[#59615E] dark:text-[#B4BEB9]">
                  {kpi.label}
                </p>
                <p className={`mt-1.5 font-mono text-2xl font-semibold ${kpi.tone}`}>
                  {kpi.value}
                </p>
                <p className="mt-1 text-[11px] text-[#626B65] dark:text-[#9BA7A0] truncate">
                  {kpi.sub}
                </p>
              </div>
            ))}
          </section>

          {/* SECTION D — Health Changes at a Glance */}
          {!compareError && comparison.comparable_parameters.length > 0 && (
            <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
              <div className="flex flex-col gap-1 border-b border-[#EFECE5] px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:border-[#222F2A]">
                <div>
                  <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                    {copy.timelineGlanceTitle}
                  </h2>
                  <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                    {copy.timelineGlanceSubtitle}
                  </p>
                </div>
                <span className="inline-flex w-fit items-center rounded-full border border-[#E3DFD6] bg-[#FAF9F6] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {formatWorkspaceCopy(copy.timelineComparableInSetLabel, {
                    count: glanceData.highlights.length,
                  })}
                </span>
              </div>

              <div className="grid items-start gap-4 p-5 lg:grid-cols-12 sm:p-6">
                {/* Primary Left Panel (~67%): Scannable Observed Numerical Changes */}
                <div className="lg:col-span-8 rounded-xl border border-[#EFECE5] bg-[#FAF9F6] dark:border-[#222F2A] dark:bg-[#18221E]">
                  <div className="flex items-center justify-between border-b border-[#EFECE5] px-4 py-3 dark:border-[#222F2A]">
                    <div className="flex items-center gap-2">
                      <SlidersIcon className="h-4 w-4 text-[#2E7458] dark:text-[#70D0A8]" />
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-[#141817] dark:text-[#F2F5F3]">
                        {copy.timelineGlanceNumericalShifts}
                      </h3>
                    </div>
                    {glanceData.highlights.length > 4 && (
                      <button
                        type="button"
                        onClick={() => setShowAllGlanceChanges((v) => !v)}
                        className="text-xs font-semibold text-[#2E7458] hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#F2F5F3]"
                      >
                        {showAllGlanceChanges
                          ? copy.timelineGlanceShowLess
                          : formatWorkspaceCopy(copy.timelineGlanceViewAll, {
                              count: glanceData.highlights.length,
                            })}
                      </button>
                    )}
                  </div>

                  <div className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
                    {(showAllGlanceChanges
                      ? glanceData.highlights
                      : glanceData.highlights.slice(0, 4)
                    ).map((item) => {
                      const unitText = item.unit ? ` ${item.unit}` : ''
                      const pctText =
                        item.percent_change_display ||
                        copy.timelinePercentUnavailable
                      return (
                        <button
                          key={item.comparison_id}
                          type="button"
                          onClick={() => handleInspectInChart(item.comparison_id)}
                          className="flex w-full flex-col gap-2 px-4 py-3 text-left transition-colors hover:bg-white motion-reduce:transition-none sm:flex-row sm:items-center sm:justify-between dark:hover:bg-[#131C19]"
                        >
                          <div className="min-w-0 space-y-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="font-semibold text-sm text-[#141817] dark:text-[#F2F5F3]">
                                {item.parameter_name}
                              </span>
                              {!item.reference_intervals_compatible && (
                                <span className="rounded-full border border-[#DCA45A]/45 bg-[#DCA45A]/12 px-2 py-0.5 text-[10px] font-medium text-[#8E601D] dark:text-[#F0C27B]">
                                  {copy.timelineStatusRefDiffers}
                                </span>
                              )}
                            </div>
                            <p className="text-[11px] text-[#59615E] dark:text-[#9BA7A0]">
                              {item.previous_date_display || item.previous_filename}{' '}
                              →{' '}
                              {item.latest_date_display || item.latest_filename}
                            </p>
                          </div>

                          <div className="flex flex-wrap items-center gap-2.5 sm:justify-end shrink-0">
                            <div className="text-left sm:text-right">
                              <p className="font-mono text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                {item.previous_value}
                                {unitText} → {item.latest_value}
                                {unitText}
                              </p>
                              <p className="font-mono text-[11px] text-[#59615E] dark:text-[#B4BEB9]">
                                {item.absolute_change_display}
                                {unitText} · {pctText}
                              </p>
                            </div>
                            <DirectionPill direction={item.direction} copy={copy} />
                          </div>
                        </button>
                      )
                    })}
                  </div>

                  {glanceData.highlights.length > 4 && (
                    <div className="border-t border-[#EFECE5] px-4 py-2.5 dark:border-[#222F2A]">
                      <button
                        type="button"
                        onClick={() => setShowAllGlanceChanges((v) => !v)}
                        className="inline-flex items-center gap-1 text-xs font-medium text-[#2E7458] hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#F2F5F3]"
                      >
                        <span>
                          {showAllGlanceChanges
                            ? copy.timelineGlanceShowLess
                            : formatWorkspaceCopy(copy.timelineGlanceViewAll, {
                                count: glanceData.highlights.length,
                              })}
                        </span>
                        <ChevronDownIcon
                          className={`h-3.5 w-3.5 transition-transform ${
                            showAllGlanceChanges ? 'rotate-180' : ''
                          }`}
                        />
                      </button>
                    </div>
                  )}
                </div>

                {/* Secondary Right Stack (~33%): Flag Changes & Reference Interval Status */}
                <div className="lg:col-span-4 space-y-4">
                  {/* Card 1: Laboratory Flag Changes */}
                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 space-y-2.5 dark:border-[#222F2A] dark:bg-[#18221E]">
                    <div className="flex items-center gap-2">
                      <AlertCircleIcon className="h-4 w-4 text-[#8E601D] dark:text-[#F0C27B]" />
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-[#141817] dark:text-[#F2F5F3]">
                        {copy.timelineGlanceFlagChanges}
                      </h3>
                    </div>

                    {glanceData.flagChanges.length === 0 ? (
                      <CompactEmptyNotice
                        title={copy.timelineNoFlagChangesTitle}
                        description={copy.timelineNoFlagChangesDesc}
                      />
                    ) : (
                      <ul className="space-y-2 text-xs">
                        {glanceData.flagChanges.slice(0, 4).map((item) => (
                          <li
                            key={item.comparison_id}
                            className="flex items-center justify-between gap-2 rounded-lg border border-[#EFECE5] bg-white px-3 py-2 dark:border-[#222F2A] dark:bg-[#131C19]"
                          >
                            <span className="truncate font-medium text-[#141817] dark:text-[#E2EAE6]">
                              {item.parameter_name}
                            </span>
                            <span className="flex items-center gap-1 shrink-0">
                              <FlagBadge flag={item.previous_flag} />
                              <span className="text-[#929B94]">→</span>
                              <FlagBadge flag={item.latest_flag} />
                            </span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  {/* Card 2: Reference Interval Status */}
                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 space-y-3 dark:border-[#222F2A] dark:bg-[#18221E]">
                    <div className="flex items-center gap-2">
                      <ShieldCheckIcon className="h-4 w-4 text-[#2E7458] dark:text-[#70D0A8]" />
                      <h3 className="text-xs font-semibold uppercase tracking-wider text-[#141817] dark:text-[#F2F5F3]">
                        {copy.timelineGlanceRefStatusTitle}
                      </h3>
                    </div>

                    <div className="space-y-1.5">
                      <p className="text-[11px] font-semibold text-[#59615E] dark:text-[#B4BEB9]">
                        {copy.timelineGlanceStayedOutside}
                      </p>
                      {glanceData.stayedOutsideRange.length === 0 ? (
                        <CompactEmptyNotice
                          title={copy.timelineNoOutsideTitle}
                          description={copy.timelineNoOutsideDesc}
                        />
                      ) : (
                        <ul className="space-y-1.5 text-xs">
                          {glanceData.stayedOutsideRange.slice(0, 4).map((item) => (
                            <li
                              key={item.comparison_id}
                              className="flex items-center justify-between gap-2 rounded-lg border border-[#EFECE5] bg-white px-2.5 py-1.5 dark:border-[#222F2A] dark:bg-[#131C19]"
                            >
                              <span className="truncate font-medium text-[#141817] dark:text-[#E2EAE6]">
                                {item.parameter_name}
                              </span>
                              <span className="font-mono text-[11px] font-medium text-[#8E601D] dark:text-[#F0C27B] shrink-0">
                                {item.previous_value} → {item.latest_value}
                                {item.unit ? ` ${item.unit}` : ''}
                              </span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>

                    <div className="space-y-1.5 border-t border-[#E3DFD6] pt-2.5 dark:border-[#24322D]">
                      <p className="text-[11px] font-semibold text-[#59615E] dark:text-[#B4BEB9]">
                        {copy.timelineGlanceRangeTransitions}
                      </p>
                      {glanceData.movedIntoRange.length === 0 &&
                      glanceData.movedOutsideRange.length === 0 ? (
                        <CompactEmptyNotice
                          title={copy.timelineNoTransitionsTitle}
                          description={copy.timelineNoTransitionsDesc}
                        />
                      ) : (
                        <ul className="space-y-1.5 text-xs">
                          {glanceData.movedIntoRange.slice(0, 3).map((item) => (
                            <li
                              key={item.comparison_id}
                              className="rounded-lg border border-[#EFECE5] bg-white px-2.5 py-1.5 dark:border-[#222F2A] dark:bg-[#131C19]"
                            >
                              <span className="block font-medium text-[#141817] dark:text-[#E2EAE6]">
                                {item.parameter_name}
                              </span>
                              <span className="block text-[11px] text-[#2E7458] dark:text-[#8CE7C0]">
                                {copy.timelineMovedIntoRange} ({item.latest_value}
                                {item.unit ? ` ${item.unit}` : ''})
                              </span>
                            </li>
                          ))}
                          {glanceData.movedOutsideRange.slice(0, 3).map((item) => (
                            <li
                              key={item.comparison_id}
                              className="rounded-lg border border-[#EFECE5] bg-white px-2.5 py-1.5 dark:border-[#222F2A] dark:bg-[#131C19]"
                            >
                              <span className="block font-medium text-[#141817] dark:text-[#E2EAE6]">
                                {item.parameter_name}
                              </span>
                              <span className="block text-[11px] text-[#8E601D] dark:text-[#F0C27B]">
                                {copy.timelineMovedOutsideRange} ({item.latest_value}
                                {item.unit ? ` ${item.unit}` : ''})
                              </span>
                            </li>
                          ))}
                        </ul>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            </section>
          )}

          {/* SECTION E — Advanced Parameter Comparison */}
          <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="space-y-3 border-b border-[#EFECE5] px-5 py-4 sm:px-6 dark:border-[#222F2A]">
              <div className="flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
                <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                  {copy.timelineTableTitle}
                </h2>

                <div className="flex flex-col gap-2 sm:flex-row sm:items-center">
                  <div className="relative sm:w-60">
                    <SearchIcon className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#929B94]" />
                    <input
                      type="search"
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder={copy.timelineSearchPlaceholder}
                      aria-label={copy.timelineSearchPlaceholder}
                      className="w-full rounded-full border border-[#D5CFC2] bg-[#FAF9F6] py-1.5 pl-9 pr-3 text-xs text-[#141817] placeholder-[#929B94] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:placeholder-[#7F8B85] dark:focus:border-[#70D0A8]"
                    />
                  </div>

                  <div className="flex items-center gap-1.5">
                    <label htmlFor="timeline-sort-by" className="text-xs text-[#59615E] dark:text-[#B4BEB9] shrink-0">
                      {copy.timelineSortByLabel}
                    </label>
                    <select
                      id="timeline-sort-by"
                      value={sortBy}
                      onChange={(e) => setSortBy(e.target.value)}
                      className="rounded-full border border-[#D5CFC2] bg-[#FAF9F6] px-3 py-1.5 text-xs font-medium text-[#141817] focus:border-[#2E7458] focus:outline-none dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8]"
                    >
                      <option value="parameter">{copy.timelineSortParam}</option>
                      <option value="abs_change">{copy.timelineSortAbsChange}</option>
                      <option value="pct_change">{copy.timelineSortPctChange}</option>
                      <option value="latest_value">{copy.timelineSortLatestValue}</option>
                      <option value="date">{copy.timelineSortDate}</option>
                    </select>
                    <button
                      type="button"
                      onClick={() =>
                        setSortDir((d) => (d === 'asc' ? 'desc' : 'asc'))
                      }
                      aria-label={
                        sortDir === 'asc' ? copy.timelineSortAsc : copy.timelineSortDesc
                      }
                      title={
                        sortDir === 'asc' ? copy.timelineSortAsc : copy.timelineSortDesc
                      }
                      className="rounded-full border border-[#D5CFC2] bg-[#FAF9F6] px-2.5 py-1.5 font-mono text-xs font-medium text-[#141817] hover:border-[#2E7458] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8]"
                    >
                      {sortDir === 'asc' ? '↑' : '↓'}
                    </button>
                  </div>
                </div>
              </div>

              <div className="flex flex-wrap items-center gap-1.5">
                {[
                  ['all', copy.timelineFilterAll],
                  ['changed', copy.timelineFilterChanged],
                  ['increased', copy.timelineFilterIncreased],
                  ['decreased', copy.timelineFilterDecreased],
                  ['unchanged', copy.timelineFilterUnchanged],
                  ['flagged', copy.timelineFilterFlagged],
                  ['ref_changed', copy.timelineFilterRefChanged],
                ].map(([key, label]) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => setDirectionFilter(key)}
                    className={[
                      'rounded-full border px-3 py-1 text-xs font-medium transition-colors motion-reduce:transition-none',
                      directionFilter === key
                        ? 'border-[#090C0B] bg-[#090C0B] text-[#6FD0A8] dark:border-[#70D0A8] dark:bg-[#70D0A8] dark:text-[#080D0B]'
                        : 'border-[#E3DFD6] bg-[#FAF9F6] text-[#59615E] hover:border-[#2E7458]/50 hover:text-[#141817] dark:border-[#24322D] dark:bg-[#18221E] dark:text-[#B4BEB9] dark:hover:border-[#70D0A8]/50 dark:hover:text-[#F2F5F3]',
                    ].join(' ')}
                  >
                    {label}
                  </button>
                ))}
              </div>
            </div>

            <div className="p-5 sm:p-6 space-y-4">
              {filteredAndSortedComparable.length === 0 ? (
                <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-6 text-center text-sm text-[#59615E] dark:border-[#222F2A] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {copy.timelineNoFilteredMatches}
                </div>
              ) : (
                <>
                  {/* Desktop Table */}
                  <div className="hidden md:block overflow-x-auto rounded-xl border border-[#E3DFD6] dark:border-[#24322D]">
                    <table className="w-full border-collapse text-left text-sm">
                      <thead className="border-b border-[#EFECE5] bg-[#FAF9F6] text-[11px] font-semibold uppercase tracking-wider text-[#59615E] dark:border-[#222F2A] dark:bg-[#18221E] dark:text-[#A5B0AA]">
                        <tr>
                          <th className="py-3 px-4">{copy.timelineColParameter}</th>
                          <th className="py-3 px-3">{copy.timelineColPrevious}</th>
                          <th className="py-3 px-3">{copy.timelineColLatest}</th>
                          <th className="py-3 px-3">{copy.timelineColAbsChange}</th>
                          <th className="py-3 px-3">{copy.timelineColPctChange}</th>
                          <th className="py-3 px-3">{copy.timelineColReference}</th>
                          <th className="py-3 px-3">{copy.timelineColFlags}</th>
                          <th className="py-3 px-3 text-right">{copy.timelineColStatus}</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
                        {filteredAndSortedComparable.map((item) => {
                          const isExpanded = expandedRows.has(item.comparison_id)
                          return (
                            <Fragment key={item.comparison_id}>
                              <tr
                                onClick={() => toggleExpandRow(item.comparison_id)}
                                className={[
                                  'cursor-pointer transition-colors motion-reduce:transition-none',
                                  isExpanded
                                    ? 'bg-[#E6F4ED]/45 dark:bg-[#12221C]'
                                    : 'hover:bg-[#FAF9F6] dark:hover:bg-[#18221E]/70',
                                ].join(' ')}
                              >
                                <td className="py-3.5 px-4">
                                  <div className="flex items-center gap-2">
                                    <ChevronDownIcon
                                      className={`h-4 w-4 shrink-0 text-[#59615E] transition-transform motion-reduce:transition-none ${
                                        isExpanded ? 'rotate-180' : ''
                                      }`}
                                    />
                                    <div>
                                      <div className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                        {item.parameter_name}
                                      </div>
                                      <div className="text-[11px] text-[#59615E] dark:text-[#A5B0AA]">
                                        {[item.unit, item.panel_group]
                                          .filter(Boolean)
                                          .join(' · ')}
                                      </div>
                                    </div>
                                  </div>
                                </td>
                                <td className="py-3.5 px-3 font-mono text-xs text-[#141817] dark:text-[#E2EAE6]">
                                  <div>
                                    {item.previous_value}
                                    {item.unit ? ` ${item.unit}` : ''}
                                  </div>
                                  <div className="font-sans text-[11px] text-[#59615E] dark:text-[#9BA7A0]">
                                    {item.previous_date_display || item.previous_filename}
                                  </div>
                                </td>
                                <td className="py-3.5 px-3 font-mono text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                  <div>
                                    {item.latest_value}
                                    {item.unit ? ` ${item.unit}` : ''}
                                  </div>
                                  <div className="font-sans font-normal text-[11px] text-[#59615E] dark:text-[#9BA7A0]">
                                    {item.latest_date_display || item.latest_filename}
                                  </div>
                                </td>
                                <td className="py-3.5 px-3">
                                  <div className="flex flex-col items-start gap-1">
                                    <span className="font-mono text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                      {item.absolute_change_display}
                                      {item.unit ? ` ${item.unit}` : ''}
                                    </span>
                                    <DirectionPill direction={item.direction} copy={copy} />
                                  </div>
                                </td>
                                <td className="py-3.5 px-3 font-mono text-xs text-[#59615E] dark:text-[#B4BEB9]">
                                  {item.percent_change_display || copy.timelinePercentUnavailable}
                                </td>
                                <td className="py-3.5 px-3 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                                  <div className="font-mono text-[11px]">
                                    {item.previous_reference_range || '—'}
                                  </div>
                                  {item.latest_reference_range !==
                                    item.previous_reference_range && (
                                    <div className="font-mono text-[11px]">
                                      → {item.latest_reference_range || '—'}
                                    </div>
                                  )}
                                </td>
                                <td className="py-3.5 px-3">
                                  <div className="flex items-center gap-1">
                                    <FlagBadge flag={item.previous_flag} />
                                    <span className="text-[#929B94] text-xs">→</span>
                                    <FlagBadge flag={item.latest_flag} />
                                  </div>
                                </td>
                                <td className="py-3.5 px-3 text-right">
                                  {item.reference_intervals_compatible ? (
                                    <span className="inline-flex items-center rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/12 px-2.5 py-0.5 text-[11px] font-medium text-[#2E7458] dark:text-[#8CE7C0]">
                                      {copy.timelineStatusComparable}
                                    </span>
                                  ) : (
                                    <span className="inline-flex items-center rounded-full border border-[#DCA45A]/45 bg-[#DCA45A]/12 px-2.5 py-0.5 text-[11px] font-medium text-[#8E601D] dark:text-[#F0C27B]">
                                      {copy.timelineStatusRefDiffers}
                                    </span>
                                  )}
                                </td>
                              </tr>
                              {isExpanded && (
                                <tr
                                  key={`${item.comparison_id}-expanded`}
                                  className="bg-[#FAF9F6] dark:bg-[#0E1613]"
                                >
                                  <td colSpan={8} className="px-6 py-4">
                                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 text-xs">
                                      <div className="space-y-1">
                                        <p className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                          {copy.timelineSourceReportsLabel}
                                        </p>
                                        <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                          {copy.timelinePreviousLabel}{' '}
                                          <span className="font-medium text-[#141817] dark:text-[#E2EAE6]">
                                            {item.previous_filename}
                                          </span>{' '}
                                          ({item.previous_date_display}) ·{' '}
                                          <span className="font-mono">
                                            {item.previous_value}
                                            {item.unit ? ` ${item.unit}` : ''}
                                          </span>
                                        </p>
                                        <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                          {copy.timelineLatestLabel}{' '}
                                          <span className="font-medium text-[#141817] dark:text-[#E2EAE6]">
                                            {item.latest_filename}
                                          </span>{' '}
                                          ({item.latest_date_display}) ·{' '}
                                          <span className="font-mono">
                                            {item.latest_value}
                                            {item.unit ? ` ${item.unit}` : ''}
                                          </span>
                                        </p>
                                      </div>

                                      <div className="space-y-1">
                                        <p className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                          {copy.timelineComparabilityLabel}
                                        </p>
                                        <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                          {item.reference_intervals_compatible &&
                                          item.verified_reference_band
                                            ? formatWorkspaceCopy(
                                                copy.timelineVerifiedIntervalsEqual,
                                                {
                                                  range:
                                                    item.verified_reference_band
                                                      .reference_range_text,
                                                }
                                              )
                                            : copy.timelineIntervalsDifferDetail}
                                        </p>
                                        <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                          {item.change_summary}
                                        </p>
                                      </div>

                                      <div className="flex items-end justify-start lg:justify-end">
                                        <button
                                          type="button"
                                          onClick={(e) => {
                                            e.stopPropagation()
                                            handleInspectInChart(item.comparison_id)
                                          }}
                                          className="inline-flex items-center gap-1.5 rounded-full border border-[#2E7458]/40 bg-white px-3.5 py-1.5 text-xs font-medium text-[#2E7458] hover:bg-[#E6F4ED] dark:border-[#70D0A8]/45 dark:bg-[#18221E] dark:text-[#8CE7C0] dark:hover:bg-[#1E2B26]"
                                        >
                                          <SlidersIcon className="h-3.5 w-3.5" />
                                          <span>{copy.timelineViewInChart}</span>
                                        </button>
                                      </div>
                                    </div>
                                  </td>
                                </tr>
                              )}
                            </Fragment>
                          )
                        })}
                      </tbody>
                    </table>
                  </div>

                  {/* Mobile Stacked Comparison Cards (tested down to 346px) */}
                  <div className="grid grid-cols-1 gap-3 md:hidden">
                    {filteredAndSortedComparable.map((item) => {
                      const isExpanded = expandedRows.has(item.comparison_id)
                      return (
                        <div
                          key={item.comparison_id}
                          className="rounded-xl border border-[#E3DFD6] bg-[#FAF9F6] p-4 space-y-3 dark:border-[#24322D] dark:bg-[#18221E]"
                        >
                          <button
                            type="button"
                            onClick={() => toggleExpandRow(item.comparison_id)}
                            className="flex w-full items-start justify-between gap-2 text-left"
                          >
                            <div className="min-w-0">
                              <p className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                {item.parameter_name}
                              </p>
                              <p className="text-[11px] text-[#59615E] dark:text-[#A5B0AA]">
                                {[item.unit, item.panel_group]
                                  .filter(Boolean)
                                  .join(' · ')}
                              </p>
                            </div>
                            <div className="flex items-center gap-1.5 shrink-0">
                              <DirectionPill direction={item.direction} copy={copy} />
                              <ChevronDownIcon
                                className={`h-4 w-4 text-[#59615E] transition-transform ${
                                  isExpanded ? 'rotate-180' : ''
                                }`}
                              />
                            </div>
                          </button>

                          <div className="grid grid-cols-2 gap-2 text-xs">
                            <div className="rounded-lg border border-[#EFECE5] bg-white p-2.5 dark:border-[#222F2A] dark:bg-[#131C19]">
                              <span className="block text-[11px] text-[#59615E] dark:text-[#A5B0AA]">
                                {copy.timelinePreviousLabel}{' '}
                                {item.previous_date_display || ''}
                              </span>
                              <span className="mt-0.5 block font-mono font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                {item.previous_value}
                                {item.unit ? ` ${item.unit}` : ''}
                              </span>
                              <div className="mt-1">
                                <FlagBadge flag={item.previous_flag} />
                              </div>
                            </div>

                            <div className="rounded-lg border border-[#EFECE5] bg-white p-2.5 dark:border-[#222F2A] dark:bg-[#131C19]">
                              <span className="block text-[11px] text-[#59615E] dark:text-[#A5B0AA]">
                                {copy.timelineLatestLabel}{' '}
                                {item.latest_date_display || ''}
                              </span>
                              <span className="mt-0.5 block font-mono font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                {item.latest_value}
                                {item.unit ? ` ${item.unit}` : ''}
                              </span>
                              <div className="mt-1">
                                <FlagBadge flag={item.latest_flag} />
                              </div>
                            </div>
                          </div>

                          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                            <span className="font-mono font-semibold text-[#141817] dark:text-[#F2F5F3]">
                              {item.absolute_change_display}
                              {item.unit ? ` ${item.unit}` : ''} (
                              {item.percent_change_display ||
                                copy.timelinePercentUnavailable}
                              )
                            </span>
                            {!item.reference_intervals_compatible && (
                              <span className="text-[11px] font-medium text-[#8E601D] dark:text-[#F0C27B]">
                                {copy.timelineStatusRefDiffers}
                              </span>
                            )}
                          </div>

                          {isExpanded && (
                            <div className="space-y-2 border-t border-[#E3DFD6] pt-2.5 text-xs dark:border-[#24322D]">
                              <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                {item.previous_reference_range || '—'} →{' '}
                                {item.latest_reference_range || '—'}
                              </p>
                              <p className="text-[#59615E] dark:text-[#B4BEB9]">
                                {item.change_summary}
                              </p>
                              <button
                                type="button"
                                onClick={() => handleInspectInChart(item.comparison_id)}
                                className="inline-flex items-center gap-1.5 rounded-full border border-[#2E7458]/40 bg-white px-3 py-1 text-xs font-medium text-[#2E7458] dark:border-[#70D0A8]/45 dark:bg-[#131C19] dark:text-[#8CE7C0]"
                              >
                                <SlidersIcon className="h-3.5 w-3.5" />
                                <span>{copy.timelineViewInChart}</span>
                              </button>
                            </div>
                          )}
                        </div>
                      )
                    })}
                  </div>
                </>
              )}
            </div>
          </section>

          {/* SECTION F — Grouped Collapsible Non-Comparable Explanations */}
          {comparison.not_comparable_parameters.length > 0 && (
            <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
              <button
                type="button"
                onClick={() => setShowNonComparable((v) => !v)}
                aria-expanded={showNonComparable}
                className="flex w-full flex-col items-start justify-between gap-3 px-5 py-4 text-left sm:flex-row sm:items-center sm:px-6"
              >
                <div className="flex min-w-0 items-start gap-3">
                  <div className="mt-0.5 flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#DCA45A]/45 bg-[#DCA45A]/12 text-[#8E601D] dark:text-[#F0C27B]">
                    <InfoCircleIcon className="h-4 w-4" />
                  </div>
                  <div className="min-w-0">
                    <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                      {copy.timelineWhyTitle} ({comparison.not_comparable_parameters.length})
                    </h2>
                    <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      {copy.timelineWhySubtitle}
                    </p>
                  </div>
                </div>
                <span className="inline-flex max-w-full items-center gap-1 rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-1 text-xs font-medium text-[#141817] sm:shrink-0 dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#F2F5F3]">
                  <span>
                    {showNonComparable
                      ? copy.timelineHideNonComparable
                      : formatWorkspaceCopy(copy.timelineShowNonComparable, {
                          count: comparison.not_comparable_parameters.length,
                        })}
                  </span>
                  <ChevronDownIcon
                    className={`h-3.5 w-3.5 transition-transform ${
                      showNonComparable ? 'rotate-180' : ''
                    }`}
                  />
                </span>
              </button>

              {showNonComparable && (
                <div className="space-y-4 border-t border-[#EFECE5] p-5 sm:p-6 dark:border-[#222F2A]">
                  {groupedNonComparable.map((group) => (
                    <div key={group.category} className="space-y-2.5">
                      <h3 className="font-mono text-xs font-semibold uppercase tracking-wider text-[#8E601D] dark:text-[#F0C27B]">
                        {categoryTitles[group.category] || group.category} ({group.items.length})
                      </h3>
                      <div className="grid grid-cols-1 gap-3 md:grid-cols-2">
                        {group.items.map((nc) => (
                          <div
                            key={nc.comparison_id}
                            className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-3.5 text-xs space-y-2 dark:border-[#222F2A] dark:bg-[#18221E]"
                          >
                            <div className="flex items-start justify-between gap-2">
                              <span className="text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                                {nc.parameter_name}
                              </span>
                              <span className="rounded-full border border-[#DCA45A]/45 bg-[#DCA45A]/12 px-2 py-0.5 font-mono text-[10.5px] text-[#8E601D] dark:text-[#F0C27B]">
                                {nc.reason_code}
                              </span>
                            </div>
                            <p className="text-[#59615E] dark:text-[#B4BEB9] leading-relaxed">
                              {nc.reason_summary}
                            </p>
                            {Array.isArray(nc.observations) &&
                              nc.observations.length > 0 && (
                                <div className="pt-1 border-t border-[#E3DFD6] dark:border-[#24322D]">
                                  <p className="text-[10.5px] font-semibold text-[#59615E] dark:text-[#A5B0AA] mb-1">
                                    {copy.timelineObservedInReports}:
                                  </p>
                                  <div className="flex flex-wrap gap-1.5">
                                    {nc.observations.map((obs, idx) => (
                                      <span
                                        key={`${obs.report_id}-${idx}`}
                                        className="rounded-md border border-[#E3DFD6] bg-white px-2 py-0.5 font-mono text-[11px] text-[#141817] dark:border-[#2C3B36] dark:bg-[#131C19] dark:text-[#E2EAE6]"
                                      >
                                        {obs.filename}:{' '}
                                        {obs.raw_value ?? '—'}
                                        {obs.unit ? ` ${obs.unit}` : ''}
                                      </span>
                                    ))}
                                  </div>
                                </div>
                              )}
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </section>
          )}

          {/* SECTION G — Advanced Trend Visualization */}
          {comparison.comparable_parameters.length > 0 && (
            <section
              ref={chartSectionRef}
              className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
            >
              <div className="flex flex-col gap-3 border-b border-[#EFECE5] px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:border-[#222F2A]">
                <div>
                  <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                    {copy.timelineChartTitle}
                  </h2>
                  <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                    {copy.timelineChartHelp}
                  </p>
                </div>

                <div className="sm:min-w-[230px]">
                  <label htmlFor="timeline-chart-parameter" className="sr-only">
                    {copy.timelineSelectParameterLabel}
                  </label>
                  <select
                    id="timeline-chart-parameter"
                    value={activeChartComparison?.comparison_id || ''}
                    onChange={(e) => setSelectedChartKey(e.target.value)}
                    className="w-full rounded-full border border-[#D5CFC2] bg-[#FAF9F6] px-3.5 py-2 text-xs font-medium text-[#141817] focus:border-[#2E7458] focus:outline-none dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8]"
                  >
                    {comparison.comparable_parameters.map((c) => (
                      <option key={c.comparison_id} value={c.comparison_id}>
                        {c.parameter_name}
                        {c.unit ? ` (${c.unit})` : ''}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="p-5 sm:p-6">
                <TimelineTrendChart
                  comparison={activeChartComparison}
                  parameters={comparison.comparable_parameters}
                  onSelectParameter={setSelectedChartKey}
                  onResetSelection={() =>
                    setSelectedChartKey(
                      comparison.comparable_parameters[0]?.comparison_id || ''
                    )
                  }
                  copy={copy}
                  formatCopy={formatWorkspaceCopy}
                />
              </div>
            </section>
          )}

          {/* SECTION H — Understanding Your Changes (AI & Deterministic Interpretation) */}
          <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="flex flex-col gap-3 border-b border-[#EFECE5] px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:border-[#222F2A]">
              <div className="space-y-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                    {copy.timelineUnderstandingTitle}
                  </h2>
                  <span className="inline-flex items-center rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-2.5 py-0.5 font-mono text-[10.5px] font-medium text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                    {aiSummary && !aiSummary.is_deterministic_fallback
                      ? formatWorkspaceCopy(copy.timelineAiGroundedBadge, {
                          provider: aiSummary.provider_used,
                        })
                      : copy.timelineDeterministicBadge}
                  </span>
                </div>
                <p className="text-xs text-[#59615E] dark:text-[#B4BEB9]">
                  {copy.timelineUnderstandingSubtitle}
                </p>
              </div>

              {comparison.comparable_parameters.length > 0 && (
                <button
                  type="button"
                  onClick={handleGenerateAiSummary}
                  disabled={explainingAi}
                  className="inline-flex shrink-0 items-center gap-1.5 rounded-full bg-[#090C0B] px-4 py-2 text-xs font-semibold text-[#6FD0A8] shadow-xs transition-colors hover:bg-[#1B2320] disabled:opacity-60 motion-reduce:transition-none dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
                >
                  {explainingAi ? (
                    <>
                      <RefreshIcon className="h-3.5 w-3.5 animate-spin" />
                      <span>{copy.timelineGeneratingAiButton}</span>
                    </>
                  ) : (
                    <>
                      <BookOpenIcon className="h-3.5 w-3.5" />
                      <span>{copy.timelineGenerateAiButton}</span>
                    </>
                  )}
                </button>
              )}
            </div>

            <div className="p-5 sm:p-6 space-y-4">
              {aiError && (
                <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-4 py-2.5 text-xs text-[#141817] dark:text-[#F2F5F3]">
                  <span>{aiError}</span>
                  <button
                    type="button"
                    onClick={handleGenerateAiSummary}
                    className="inline-flex items-center gap-1 font-semibold underline"
                  >
                    <RefreshIcon className="h-3 w-3" />
                    {copy.retry}
                  </button>
                </div>
              )}

              {explainingAi ? (
                <div className="space-y-2.5" aria-busy="true">
                  <div className="h-4 w-5/6 animate-pulse rounded bg-[#EFECE5] dark:bg-[#1E2A25]" />
                  <div className="h-4 w-2/3 animate-pulse rounded bg-[#EFECE5] dark:bg-[#1E2A25]" />
                </div>
              ) : (
                <p className="text-sm leading-relaxed text-[#141817] dark:text-[#F2F5F3]">
                  {aiSummary ? aiSummary.summary : comparison.deterministic_overview}
                </p>
              )}

              <div className="grid gap-3 md:grid-cols-2">
                <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 dark:border-[#222F2A] dark:bg-[#18221E]">
                  <p className="text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                    {copy.timelineUnderstandingKeyChanges}
                  </p>
                  <ul className="mt-2 space-y-1.5 text-xs text-[#59615E] dark:text-[#B4BEB9] list-disc pl-4">
                    {(aiSummary?.highlights?.length
                      ? aiSummary.highlights
                      : glanceData.highlights
                          .filter((c) => c.direction !== 'unchanged')
                          .slice(0, 3)
                          .map((c) => c.change_summary)
                    ).map((line, idx) => (
                      <li key={idx}>{line}</li>
                    ))}
                  </ul>
                </div>

                <div className="space-y-3">
                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 dark:border-[#222F2A] dark:bg-[#18221E]">
                    <p className="text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                      {copy.timelineUnderstandingStable}
                    </p>
                    <p className="mt-1.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      {glanceData.unchanged.length > 0
                        ? glanceData.unchanged
                            .map(
                              (u) =>
                                `${u.parameter_name} (${u.latest_value}${
                                  u.unit ? ` ${u.unit}` : ''
                                })`
                            )
                            .join(', ')
                        : copy.timelineNoGlanceItems}
                    </p>
                  </div>

                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 dark:border-[#222F2A] dark:bg-[#18221E]">
                    <p className="text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]">
                      {copy.timelineUnderstandingFlagShifts}
                    </p>
                    <p className="mt-1.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      {glanceData.flagChanges.length > 0
                        ? glanceData.flagChanges
                            .map(
                              (f) =>
                                `${f.parameter_name} (${f.previous_flag || '—'} → ${
                                  f.latest_flag || '—'
                                })`
                            )
                            .join(', ')
                        : copy.timelineNoFlagChangesDesc}
                    </p>
                  </div>
                </div>
              </div>

              <div>
                <button
                  type="button"
                  onClick={() => setShowInterpretationDetails((v) => !v)}
                  className="inline-flex items-center gap-1.5 text-xs font-medium text-[#2E7458] hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#F2F5F3]"
                >
                  <span>
                    {showInterpretationDetails
                      ? copy.timelineHideDetails
                      : copy.timelineShowDetails}
                  </span>
                  <ChevronDownIcon
                    className={`h-3.5 w-3.5 transition-transform ${
                      showInterpretationDetails ? 'rotate-180' : ''
                    }`}
                  />
                </button>

                {showInterpretationDetails && (
                  <div className="mt-2.5 rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-4 text-xs text-[#59615E] space-y-1.5 dark:border-[#222F2A] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                    <p className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                      {copy.timelineUnderstandingLimitations}
                    </p>
                    <p>{copy.timelineNeutralityNote}</p>
                    <p>
                      {copy.timelineSourceReportsLabel}:{' '}
                      {comparison.reports
                        .map(
                          (r) =>
                            `${r.filename} (${
                              r.report_date_display || copy.timelineDateMissing
                            })`
                        )
                        .join(' · ')}
                    </p>
                  </div>
                )}
              </div>

              <div className="flex items-start gap-2.5 rounded-xl border border-[#DCA45A]/45 bg-[#EFECE5]/70 px-4 py-3 text-xs text-[#171C19] dark:border-[#DCA45A]/40 dark:bg-[#18221E] dark:text-[#E2EAE6]">
                <ShieldCheckIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#8E601D] dark:text-[#F0C27B]" />
                <span>{copy.timelineSafetyDisclaimer}</span>
              </div>
            </div>
          </section>

          <DisclaimerBanner language={language} />
        </>
      )}
    </div>
  )
}
