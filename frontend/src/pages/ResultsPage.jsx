import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import DisclaimerBanner from '../components/DisclaimerBanner.jsx'
import ExplanationPanel from '../components/ExplanationPanel.jsx'
import {
  AlertCircleIcon,
  ArrowLeftIcon,
  CheckCircleIcon,
  ChevronDownIcon,
  FileDocxIcon,
  InfoCircleIcon,
  RefreshIcon,
  UploadCloudIcon,
} from '../components/Icons.jsx'
import ResultsTable from '../components/ResultsTable.jsx'
import { explainReport, fetchReportXai } from '../utils/api.js'
import {
  findParameterExplanation,
  getSingleParameterExplanation,
  normalizeParameterKey,
  shouldAutoGenerateFullExplanation,
} from '../utils/explanationMatching.js'
import { isReportExplanationLocalized } from '../utils/explanationLocalization.js'
import { formatFileSize } from '../utils/fileValidation.js'
import {
  formatDeviationLabel,
  formatExtractionNotice,
  formatFallbackReason,
  formatMetadataLabel,
  formatResultsCount,
  formatSourceLocation,
  getResultsCopy,
} from '../utils/resultsLocalization.js'
import { formatValueWithUnit } from '../utils/unitFormatting.js'

const PROVIDER_DISPLAY_NAMES = {
  gemini: 'Gemini AI',
  groq: 'Groq AI',
  sarvam: 'Sarvam AI',
  cerebras: 'Cerebras AI',
  openrouter: 'OpenRouter AI',
  huggingface: 'Hugging Face AI',
  local_deterministic: 'Deterministic Educational Explanation',
}

function formatProviderMeta(resp, copy, language) {
  if (!resp) return null
  const isLocal =
    resp.provider_used === 'local_deterministic' ||
    Boolean(resp.is_deterministic_fallback)
  if (isLocal) {
    return {
      isFallback: true,
      badgeText: resp.cached
        ? `${copy.educationalFallback} · ${copy.cached}`
        : copy.educationalFallback,
      subLabel: resp.fallback_reason
        ? `${copy.localFallback} (${formatFallbackReason(language, resp.fallback_reason)})`
        : copy.generatedLocally,
    }
  }
  const name = PROVIDER_DISPLAY_NAMES[resp.provider_used] || resp.provider_used
  const modeLabel = resp.cached ? copy.cached : copy.live
  return {
    isFallback: Boolean(resp.fallback_occurred),
    badgeText: `${name} — ${modeLabel}`,
    subLabel: [
      resp.model_used || null,
      !resp.cached && resp.total_duration_ms
        ? `${(resp.total_duration_ms / 1000).toFixed(1)}s`
        : null,
    ]
      .filter(Boolean)
      .join(' · '),
  }
}

function getReportTypeLabel(reportType, copy) {
  const keyByType = {
    laboratory_parameters: 'reportTypeLab',
    microbiology_culture_sensitivity: 'reportTypeMicrobiology',
    narrative_report: 'reportTypeNarrative',
    mixed_report: 'reportTypeMixed',
    unstructured_or_empty: 'reportTypeUnstructured',
  }
  return copy[keyByType[reportType]] || copy.report
}

const TEMPLATE_ROWS = [
  {
    id: 'slot-1',
    parameter: 'Hemoglobin (Preview Slot)',
    normalizedParameter: 'Hemoglobin',
    locationLabel: 'Table 1, Row 1',
    value: '[Observed value]',
    isMissingValue: false,
    unit: 'g/dL',
    referenceRange: '12.0 - 16.0',
    resultFlag: null,
    remarks: null,
    rawText: null,
    confidence: 'high',
    validationWarnings: [],
    missingFields: [],
    isAbnormal: false,
    deviationSource: null,
    deviationLabelKey: null,
    statusVariant: 'in_range',
    explanationTemplate:
      'Displays deterministic boundary comparisons, exact differences, percentage deviations, and verifiable source evidence.',
    rangeContextTemplate:
      'Compares the reported value strictly against the reference interval printed in your uploaded .docx document.',
  },
  {
    id: 'slot-2',
    parameter: 'Example Flagged Parameter',
    normalizedParameter: null,
    locationLabel: 'Table 1, Row 2',
    value: '[Observed value]',
    isMissingValue: false,
    unit: 'U/L',
    referenceRange: '10 - 40',
    resultFlag: 'H',
    remarks: null,
    rawText: null,
    confidence: 'high',
    validationWarnings: [],
    missingFields: [],
    isAbnormal: true,
    deviationSource: 'source_flag',
    deviationLabelKey: 'sourceFlag',
    statusVariant: 'out_of_range',
    explanationTemplate:
      'Source-reported abnormal flags (such as H or L) are surfaced alongside arithmetic step traces without making diagnoses.',
    rangeContextTemplate:
      'Distinguishes laboratory-printed flags from calculated interval comparisons.',
  },
  {
    id: 'slot-3',
    parameter: 'Example Unlisted Interval',
    normalizedParameter: null,
    locationLabel: 'Table 1, Row 3',
    value: '[Observed value]',
    isMissingValue: false,
    unit: '—',
    referenceRange: 'Not listed in report',
    resultFlag: null,
    remarks: null,
    rawText: null,
    confidence: 'high',
    validationWarnings: [],
    missingFields: ['unit', 'range'],
    isAbnormal: false,
    deviationSource: null,
    deviationLabelKey: null,
    statusVariant: 'unlisted',
    explanationTemplate:
      'When a laboratory report omits a reference interval or unit, Hermeneus preserves the gap cleanly instead of inventing values.',
    rangeContextTemplate:
      'No reference range is fabricated when one is absent from the source .docx document.',
  },
]

function formatUploadTimestamp(isoString, language) {
  if (!isoString) return null
  const dt = new Date(isoString)
  if (Number.isNaN(dt.getTime())) return null
  const locale =
    { en: 'en', hi: 'hi-IN-u-nu-latn', gu: 'gu-IN-u-nu-latn' }[language] ||
    'en'
  return dt.toLocaleString(locale, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  })
}

function parseStrictNumeric(raw) {
  if (raw == null) return null
  const cleaned = String(raw).trim().replace(/,/g, '')
  const match = cleaned.match(/^[-+]?\d+(?:\.\d+)?$/)
  return match ? Number(match[0]) : null
}

function classifyDeviation(item) {
  const rawFlag = (item.result_flag || '').trim()
  const flagNorm = rawFlag.toLowerCase()
  const isNormalRemark =
    !flagNorm ||
    flagNorm === '-' ||
    flagNorm === '—' ||
    flagNorm === 'none' ||
    flagNorm === 'normal' ||
    flagNorm.includes('within')

  if (!isNormalRemark) {
    return {
      isAbnormal: true,
      deviationSource: 'source_flag',
      deviationLabelKey:
        flagNorm === 'h' ||
        flagNorm === 'high' ||
        flagNorm === 'l' ||
        flagNorm === 'low'
          ? 'sourceFlag'
          : 'flagged',
    }
  }

  const valNum = parseStrictNumeric(item.value)
  const refStr = (item.reference_range || '').trim()
  if (valNum == null || !refStr) {
    return { isAbnormal: false, deviationSource: null, deviationLabelKey: null }
  }

  const rangeMatch = refStr.match(
    /([-+]?\d[\d,]*(?:\.\d+)?)\s*(?:-|–|—|\bto\b)\s*([-+]?\d[\d,]*(?:\.\d+)?)/i
  )
  if (rangeMatch) {
    const low = Number(rangeMatch[1].replace(/,/g, ''))
    const high = Number(rangeMatch[2].replace(/,/g, ''))
    if (!Number.isNaN(low) && !Number.isNaN(high) && high >= low) {
      if (valNum < low) {
        return {
          isAbnormal: true,
          deviationSource: 'calculated',
          deviationLabelKey: 'belowPrintedRange',
        }
      }
      if (valNum > high) {
        return {
          isAbnormal: true,
          deviationSource: 'calculated',
          deviationLabelKey: 'abovePrintedRange',
        }
      }
    }
    return { isAbnormal: false, deviationSource: null, deviationLabelKey: null }
  }

  const ltMatch = refStr.match(/(<=?|≤|less\s+than)\s*([-+]?\d[\d,]*(?:\.\d+)?)/i)
  if (ltMatch) {
    const op = ltMatch[1].toLowerCase()
    const ceiling = Number(ltMatch[2].replace(/,/g, ''))
    const isStrict = op === '<' || op === 'less than'
    if (
      !Number.isNaN(ceiling) &&
      (isStrict ? valNum >= ceiling : valNum > ceiling)
    ) {
      return {
        isAbnormal: true,
        deviationSource: 'calculated',
        deviationLabelKey: 'abovePrintedThreshold',
      }
    }
    return { isAbnormal: false, deviationSource: null, deviationLabelKey: null }
  }

  const gtMatch = refStr.match(/(>=?|≥|greater\s+than)\s*([-+]?\d[\d,]*(?:\.\d+)?)/i)
  if (gtMatch) {
    const op = gtMatch[1].toLowerCase()
    const floor = Number(gtMatch[2].replace(/,/g, ''))
    const isStrict = op === '>' || op === 'greater than'
    if (
      !Number.isNaN(floor) &&
      (isStrict ? valNum <= floor : valNum < floor)
    ) {
      return {
        isAbnormal: true,
        deviationSource: 'calculated',
        deviationLabelKey: 'belowPrintedThreshold',
      }
    }
  }

  return { isAbnormal: false, deviationSource: null, deviationLabelKey: null }
}

function CollapsibleDisclosure({
  id,
  title,
  countLabel = null,
  subtitle = null,
  isOpen,
  onToggle,
  children,
}) {
  return (
    <div className="border-t border-[#EFECE5] first:border-t-0 dark:border-[#222F2A]">
      <button
        type="button"
        aria-expanded={isOpen}
        aria-controls={id}
        onClick={onToggle}
        className="flex w-full items-center justify-between gap-3 px-5 py-4 text-left transition-colors hover:bg-[#F7F5F0]/70 focus:outline-none focus-visible:bg-[#6FD0A8]/12 sm:px-6 dark:hover:bg-[#18221E]"
      >
        <div className="min-w-0">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {title}
            </span>
            {countLabel && (
              <span className="rounded-full border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                {countLabel}
              </span>
            )}
          </div>
          {subtitle && (
            <p className="mt-0.5 text-xs text-[#626B65] dark:text-[#A5B0AA]">{subtitle}</p>
          )}
        </div>
        <ChevronDownIcon
          className={[
            'h-4 w-4 shrink-0 text-[#59615E] transition-transform duration-150 dark:text-[#A5B0AA]',
            isOpen ? 'rotate-180' : '',
          ].join(' ')}
        />
      </button>
      {isOpen && (
        <div id={id} className="border-t border-[#EFECE5] bg-[#FAF9F6] px-5 py-4 sm:px-6 dark:border-[#222F2A] dark:bg-[#0E1513]">
          {children}
        </div>
      )}
    </div>
  )
}

export default function ResultsPage({
  selectedFile,
  extractionResult,
  loadingReport = false,
  reportError = null,
  language: explanationLanguage = 'en',
  onNavigate,
}) {
  const isExtracted = Boolean(extractionResult)
  const copy = getResultsCopy(explanationLanguage)

  const rows = useMemo(() => {
    if (!extractionResult) {
      return TEMPLATE_ROWS.map((row) => ({
        ...row,
        parameter: copy.templateParameterLabels[row.id],
        value: copy.previewObservedValue,
        referenceRange:
          row.id === 'slot-3'
            ? copy.rangeNotListedInReport
            : row.referenceRange,
        explanationTemplate: copy.previewExplanationText,
        rangeContextTemplate: copy.previewRangeContext,
      }))
    }
    return (extractionResult.parameters || []).map((item, idx) => {
      const missingFields = []
      if (item.value == null) missingFields.push('value')
      if (!item.unit) missingFields.push('unit')
      if (item.reference_range == null) missingFields.push('range')
      const deviation = classifyDeviation(item)

      return {
        id: `extracted-${idx}`,
        parameter: item.parameter,
        normalizedParameter: item.normalized_parameter || null,
        locationLabel: item.source_location?.location_label || null,
        value:
          item.value ??
          (item.extraction_status === 'failed'
            ? copy.extractionFailed
            : copy.missingInReport),
        isMissingValue: item.value == null,
        unit: item.unit ?? '—',
        referenceRange:
          item.reference_range ?? copy.rangeNotListedInReport,
        resultFlag: item.result_flag || null,
        remarks: item.remarks || null,
        sectionContext: item.section_context || null,
        specimenContext: item.specimen_context || null,
        rawText: item.raw_text || null,
        confidence: item.confidence || null,
        validationWarnings: item.validation_warnings || [],
        missingFields,
        isAbnormal: deviation.isAbnormal,
        deviationSource: deviation.deviationSource,
        deviationLabelKey: deviation.deviationLabelKey,
        statusVariant: item.extraction_status || 'complete',
      }
    })
  }, [copy, extractionResult])

  const [selectedRowId, setSelectedRowId] = useState(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [activeFilter, setActiveFilter] = useState('all')
  const [warningsExpanded, setWarningsExpanded] = useState(false)
  const [overviewRuleOpen, setOverviewRuleOpen] = useState(false)
  const [openExtra, setOpenExtra] = useState({
    narrative: false,
    metadata: false,
    warnings: false,
    rawText: false,
  })

  const filterCounts = useMemo(
    () => ({
      all: rows.length,
      abnormal: rows.filter((r) => r.isAbnormal).length,
      partial: rows.filter((r) => r.statusVariant === 'partial').length,
    }),
    [rows]
  )

  const keyFindings = useMemo(
    () => rows.filter((r) => r.isAbnormal),
    [rows]
  )

  const filteredRows = useMemo(() => {
    const q = searchQuery.trim().toLowerCase()
    return rows.filter((row) => {
      if (activeFilter === 'abnormal' && !row.isAbnormal) return false
      if (activeFilter === 'partial' && row.statusVariant !== 'partial') return false
      if (!q) return true
      return (
        row.parameter.toLowerCase().includes(q) ||
        (row.normalizedParameter &&
          row.normalizedParameter.toLowerCase().includes(q)) ||
        String(row.value).toLowerCase().includes(q) ||
        (row.resultFlag && row.resultFlag.toLowerCase().includes(q)) ||
        (row.remarks && row.remarks.toLowerCase().includes(q))
      )
    })
  }, [rows, activeFilter, searchQuery])

  const activeRow = useMemo(() => {
    if (rows.length === 0) return null
    return rows.find((row) => row.id === selectedRowId) || filteredRows[0] || rows[0]
  }, [rows, filteredRows, selectedRowId])

  const handleSelectKeyFinding = useCallback((rowId) => {
    setActiveFilter('all')
    setSearchQuery('')
    setSelectedRowId(rowId)
  }, [])

  const handleSelectParameterByName = useCallback(
    (paramName) => {
      const found = rows.find(
        (r) => r.parameter.trim().toLowerCase() === paramName.trim().toLowerCase()
      )
      if (found) {
        setActiveFilter('all')
        setSearchQuery('')
        setSelectedRowId(found.id)
      }
    },
    [rows]
  )

  const toggleExtraSection = useCallback((sectionKey) => {
    setOpenExtra((prev) => ({ ...prev, [sectionKey]: !prev[sectionKey] }))
  }, [])

  const allNotices = useMemo(() => {
    if (!extractionResult) return []
    return [
      ...(extractionResult.unsupported_content_warnings || []),
      ...(extractionResult.warnings || []),
    ]
  }, [extractionResult])

  const narrativeFindings = useMemo(
    () => extractionResult?.narrative_findings || [],
    [extractionResult]
  )

  const sensitivityPanels = useMemo(
    () => extractionResult?.antibiotic_sensitivity_panels || [],
    [extractionResult]
  )

  const totalSensitivityEntries = useMemo(
    () =>
      sensitivityPanels.reduce((acc, p) => acc + (p.total_count || 0), 0),
    [sensitivityPanels]
  )

  const metadataEntries = useMemo(() => {
    const fields = extractionResult?.metadata?.fields
    if (!fields) return []
    return Object.entries(fields)
  }, [extractionResult])

  const hasImportantNotices =
    isExtracted &&
    ((extractionResult.parameter_count === 0 &&
      narrativeFindings.length === 0 &&
      sensitivityPanels.length === 0) ||
      (extractionResult.partial_count || 0) > 0 ||
      (extractionResult.ambiguous_count || 0) > 0 ||
      (extractionResult.failed_count || 0) > 0 ||
      sensitivityPanels.some((p) => (p.missing_count || 0) > 0) ||
      narrativeFindings.some((nf) => nf.status !== 'reported') ||
      (extractionResult.unsupported_content_warnings?.length || 0) > 0)

  const reportId = extractionResult?.report_id || null

  // Hybrid State: Layer-1 immediate XAI + Layer-2 progressive full/single-param AI enrichment
  const [xaiState, setXaiState] = useState({
    reportId: null,
    overviewXai: null,
    paramXaiMap: {},
    xaiMs: 0,
  })
  const [aiState, setAiState] = useState({
    reportId: null,
    language: null,
    fullData: null,
    paramMap: {},
    error: '',
    loadingFull: false,
    loadingParamKey: null,
  })
  const requestedParamsRef = useRef(new Set())
  const activeContextRef = useRef({ reportId, language: explanationLanguage })
  const activeParamNameRef = useRef(activeRow?.parameter || null)
  const inflightSummaryKeyRef = useRef(null)
  const autoUpgradedFallbackKeysRef = useRef(new Set())

  useEffect(() => {
    activeContextRef.current = { reportId, language: explanationLanguage }
    activeParamNameRef.current = activeRow?.parameter || null
  }, [reportId, explanationLanguage, activeRow?.parameter])

  useEffect(() => {
    if (!reportId) return
    let active = true
    requestedParamsRef.current = new Set()

    // Phase 6 Step 1: Instant deterministic XAI + any already-cached AI explanations (<15ms)
    fetchReportXai(reportId, { language: explanationLanguage })
      .then((xaiResp) => {
        if (!active) return
        const pMap = {}
        for (const item of xaiResp.parameters_xai || []) {
          pMap[normalizeParameterKey(item.parameter)] = item
        }
        setXaiState({
          reportId,
          overviewXai: xaiResp.report_overview_xai || null,
          paramXaiMap: pMap,
          xaiMs: xaiResp.generated_ms || 0,
        })

        const cachedFull = xaiResp.cached_full_explanation || null
        const cachedParams = xaiResp.cached_parameter_explanations || {}
        const paramCount = (extractionResult?.parameters || []).length
        const firstParamName = extractionResult?.parameters?.[0]?.parameter || null
        const willAutoGenerateFull = shouldAutoGenerateFullExplanation({
          language: explanationLanguage,
          parameterCount: paramCount,
          cachedFullExplanation: cachedFull,
          cachedParameterExplanations: cachedParams,
        })

        const upgradeKey = `${reportId}:${explanationLanguage}:full`
        const shouldUpgradeStaleFallback = Boolean(
          cachedFull &&
            cachedFull.is_deterministic_fallback &&
            cachedFull.fallback_occurred &&
            paramCount > 0 &&
            !autoUpgradedFallbackKeysRef.current.has(upgradeKey)
        )

        setAiState({
          reportId,
          language: explanationLanguage,
          fullData: cachedFull,
          paramMap: cachedParams,
          error: '',
          loadingFull: Boolean(
            (!cachedFull && willAutoGenerateFull) || shouldUpgradeStaleFallback
          ),
          loadingParamKey: null,
        })

        // If full AI is already cached and not a stale network fallback, zero further requests needed!
        if (cachedFull) {
          if (shouldUpgradeStaleFallback) {
            autoUpgradedFallbackKeysRef.current.add(upgradeKey)
            explainReport(reportId, {
              language: explanationLanguage,
              regenerate: true,
            })
              .then((freshResp) => {
                if (!active) return
                setAiState((prev) =>
                  prev.reportId === reportId &&
                  prev.language === explanationLanguage
                    ? {
                        ...prev,
                        fullData: freshResp,
                        error: '',
                        loadingFull: false,
                      }
                    : prev
                )
              })
              .catch(() => {
                if (!active) return
                setAiState((prev) =>
                  prev.reportId === reportId &&
                  prev.language === explanationLanguage
                    ? { ...prev, loadingFull: false }
                    : prev
                )
              })
          }
          return
        }

        // Phase 6 Step 2: Progressive non-blocking AI enrichment
        if (willAutoGenerateFull) {
          // Compact reports finish all parameters + overview quickly in 1-2 batches
          explainReport(reportId, { language: explanationLanguage, regenerate: false })
            .then((fullResp) => {
              if (!active) return
              setAiState((prev) =>
                prev.reportId === reportId && prev.language === explanationLanguage
                  ? {
                      ...prev,
                      fullData: fullResp,
                      error: '',
                      loadingFull: false,
                      loadingParamKey: null,
                    }
                  : prev
              )
            })
            .catch((err) => {
              if (!active) return
              setAiState((prev) =>
                prev.reportId === reportId && prev.language === explanationLanguage
                  ? {
                      ...prev,
                      fullData: null,
                      error:
                        err instanceof Error
                          ? err.message
                          : 'Unable to load educational AI context right now.',
                      loadingFull: false,
                      loadingParamKey: null,
                    }
                  : prev
              )
            })

          // When a report has multiple parameters, also fetch the currently visible parameter
          // individually in parallel so the user sees its explanation immediately instead of
          // waiting for the full-report batch to finish.
          const targetParamName = activeParamNameRef.current || firstParamName
          if (paramCount > 1 && targetParamName) {
            const targetKey = normalizeParameterKey(targetParamName)
            if (!cachedParams[targetKey] && !requestedParamsRef.current.has(targetKey)) {
              requestedParamsRef.current.add(targetKey)
              setAiState((prev) =>
                prev.reportId === reportId && prev.language === explanationLanguage
                  ? { ...prev, loadingParamKey: targetKey }
                  : prev
              )
              explainReport(reportId, {
                parameter: targetParamName,
                language: explanationLanguage,
                regenerate: false,
              })
                .then((singleResp) => {
                  if (!active) return
                  setAiState((prev) =>
                    prev.reportId === reportId && prev.language === explanationLanguage
                      ? {
                          ...prev,
                          paramMap: { ...prev.paramMap, [targetKey]: singleResp },
                          loadingParamKey:
                            prev.loadingParamKey === targetKey
                              ? null
                              : prev.loadingParamKey,
                        }
                      : prev
                  )
                })
                .catch(() => {
                  if (!active) return
                  setAiState((prev) =>
                    prev.reportId === reportId &&
                    prev.language === explanationLanguage &&
                    prev.loadingParamKey === targetKey
                      ? { ...prev, loadingParamKey: null }
                      : prev
                  )
                })
            }
          }
        } else {
          // Reuse cached parameter explanations and request only the currently viewed missing parameter.
          const targetParamName = activeParamNameRef.current || firstParamName
          if (targetParamName) {
            const targetKey = normalizeParameterKey(targetParamName)
            if (!cachedParams[targetKey] && !requestedParamsRef.current.has(targetKey)) {
              requestedParamsRef.current.add(targetKey)
              setAiState((prev) =>
                prev.reportId === reportId && prev.language === explanationLanguage
                  ? { ...prev, loadingParamKey: targetKey }
                  : prev
              )
              explainReport(reportId, {
                parameter: targetParamName,
                language: explanationLanguage,
                regenerate: false,
              })
                .then((singleResp) => {
                  if (!active) return
                  setAiState((prev) =>
                    prev.reportId === reportId && prev.language === explanationLanguage
                      ? {
                          ...prev,
                          paramMap: { ...prev.paramMap, [targetKey]: singleResp },
                          loadingParamKey:
                            prev.loadingParamKey === targetKey
                              ? null
                              : prev.loadingParamKey,
                        }
                      : prev
                  )
                })
                .catch((err) => {
                  if (!active) return
                  setAiState((prev) =>
                    prev.reportId === reportId &&
                    prev.language === explanationLanguage &&
                    prev.loadingParamKey === targetKey
                      ? {
                          ...prev,
                          loadingParamKey: null,
                          error:
                            err instanceof Error
                              ? err.message
                              : 'Unable to load parameter AI explanation.',
                        }
                      : prev
                  )
                })
            }
          }
        }
      })
      .catch(() => {
        if (!active) return
        // Fallback: call explain directly if /xai unavailable
        setAiState({
          reportId,
          language: explanationLanguage,
          fullData: null,
          paramMap: {},
          error: '',
          loadingFull: true,
          loadingParamKey: null,
        })
        explainReport(reportId, { language: explanationLanguage, regenerate: false })
          .then((payload) => {
            if (!active) return
            setAiState({
              reportId,
              language: explanationLanguage,
              fullData: payload,
              paramMap: {},
              error: '',
              loadingFull: false,
              loadingParamKey: null,
            })
          })
          .catch((err) => {
            if (!active) return
            setAiState({
              reportId,
              language: explanationLanguage,
              fullData: null,
              paramMap: {},
              error:
                err instanceof Error
                  ? err.message
                  : 'Unable to load educational explanations right now.',
              loadingFull: false,
              loadingParamKey: null,
            })
          })
      })

    return () => {
      active = false
    }
  }, [reportId, extractionResult, explanationLanguage])

  // On-demand single-parameter AI fetch when user selects a row before background full hydration finishes
  useEffect(() => {
    if (!reportId || !activeRow?.parameter) return
    if (
      aiState.reportId !== reportId ||
      aiState.language !== explanationLanguage ||
      aiState.fullData
    ) {
      return
    }
    const key = normalizeParameterKey(activeRow.parameter)
    const existingSingle = aiState.paramMap[key]
    const singleUpgradeKey = `${reportId}:${explanationLanguage}:param:${key}`
    const shouldUpgradeSingleFallback = Boolean(
      existingSingle &&
        existingSingle.is_deterministic_fallback &&
        existingSingle.fallback_occurred &&
        !autoUpgradedFallbackKeysRef.current.has(singleUpgradeKey)
    )
    if ((existingSingle && !shouldUpgradeSingleFallback) || requestedParamsRef.current.has(key)) {
      return
    }
    if (shouldUpgradeSingleFallback) {
      autoUpgradedFallbackKeysRef.current.add(singleUpgradeKey)
    }

    let active = true
    requestedParamsRef.current.add(key)
    queueMicrotask(() => {
      if (!active) return
      setAiState((prev) =>
        prev.reportId === reportId
          ? { ...prev, loadingParamKey: key }
          : prev
      )
    })

    explainReport(reportId, {
      parameter: activeRow.parameter,
      language: explanationLanguage,
      regenerate: shouldUpgradeSingleFallback,
    })
      .then((singleResp) => {
        if (!active) return
        setAiState((prev) =>
          prev.reportId === reportId
            ? {
                ...prev,
                paramMap: { ...prev.paramMap, [key]: singleResp },
                error: '',
                loadingParamKey:
                  prev.loadingParamKey === key ? null : prev.loadingParamKey,
              }
            : prev
        )
      })
      .catch(() => {
        if (!active) return
        setAiState((prev) =>
          prev.reportId === reportId && prev.language === explanationLanguage
            ? {
                ...prev,
                loadingParamKey:
                  prev.loadingParamKey === key ? null : prev.loadingParamKey,
                error: prev.loadingFull
                  ? prev.error
                  : 'Unable to load this parameter explanation. Please retry.',
              }
            : prev
        )
      })

    return () => {
      active = false
      requestedParamsRef.current.delete(key)
    }
  }, [
    reportId,
    activeRow,
    aiState.reportId,
    aiState.language,
    aiState.fullData,
    aiState.paramMap,
    explanationLanguage,
  ])

  const handleRegenerateOrRetry = useCallback(
    (regenerate = false) => {
      if (!reportId) return
      const isStaleFullFallback = Boolean(
        aiState.fullData?.is_deterministic_fallback &&
          aiState.fullData?.fallback_occurred
      )
      const shouldRegenerate = Boolean(regenerate || isStaleFullFallback)
      const reqKey = `${reportId}:${explanationLanguage}:${shouldRegenerate}`
      if (inflightSummaryKeyRef.current === reqKey) return
      inflightSummaryKeyRef.current = reqKey

      setAiState((prev) => ({
        ...prev,
        reportId,
        language: explanationLanguage,
        error: '',
        loadingFull: true,
      }))
      explainReport(reportId, { language: explanationLanguage, regenerate: shouldRegenerate })
        .then((payload) => {
          if (
            activeContextRef.current.reportId !== reportId ||
            activeContextRef.current.language !== explanationLanguage
          ) {
            return
          }
          setAiState((prev) =>
            prev.reportId === reportId && prev.language === explanationLanguage
              ? {
                  ...prev,
                  fullData: payload,
                  error: '',
                  loadingFull: false,
                  loadingParamKey: null,
                }
              : prev
          )
        })
        .catch((err) => {
          if (
            activeContextRef.current.reportId !== reportId ||
            activeContextRef.current.language !== explanationLanguage
          ) {
            return
          }
          setAiState((prev) =>
            prev.reportId === reportId && prev.language === explanationLanguage
              ? {
                  ...prev,
                  fullData: null,
                  error:
                    err instanceof Error
                      ? err.message
                      : 'Unable to generate educational explanation.',
                  loadingFull: false,
                  loadingParamKey: null,
                }
              : prev
          )
        })
        .finally(() => {
          if (inflightSummaryKeyRef.current === reqKey) {
            inflightSummaryKeyRef.current = null
          }
        })
    },
    [
      reportId,
      explanationLanguage,
      aiState.fullData?.is_deterministic_fallback,
      aiState.fullData?.fallback_occurred,
    ]
  )

  const handleRetryActiveExplanation = useCallback(() => {
    const parameter = activeRow?.parameter
    if (!reportId || !parameter) return

    const key = normalizeParameterKey(parameter)
    setAiState((prev) => ({
      ...prev,
      reportId,
      language: explanationLanguage,
      error: '',
      loadingParamKey: key,
    }))
    explainReport(reportId, {
      parameter,
      language: explanationLanguage,
      regenerate: true,
    })
      .then((response) => {
        setAiState((prev) =>
          prev.reportId === reportId && prev.language === explanationLanguage
            ? {
                ...prev,
                paramMap: { ...prev.paramMap, [key]: response },
                error: '',
                loadingParamKey:
                  prev.loadingParamKey === key ? null : prev.loadingParamKey,
              }
            : prev
        )
      })
      .catch(() => {
        setAiState((prev) =>
          prev.reportId === reportId && prev.language === explanationLanguage
            ? {
                ...prev,
                error: 'Unable to load this parameter explanation. Please retry.',
                loadingParamKey:
                  prev.loadingParamKey === key ? null : prev.loadingParamKey,
              }
            : prev
        )
      })
  }, [reportId, activeRow?.parameter, explanationLanguage])

  const isCurrentExplanationState =
    aiState.reportId === reportId && aiState.language === explanationLanguage
  const currentFullExplanation = isCurrentExplanationState
    ? aiState.fullData
    : null
  const currentFullExplanationLocalized = isReportExplanationLocalized(
    explanationLanguage,
    currentFullExplanation
  )
  const currentExplanationError =
    isCurrentExplanationState ? aiState.error : ''
  const localizedExplanationError =
    explanationLanguage === 'en'
      ? currentExplanationError
      : currentExplanationError
        ? copy.translationUnavailable
        : ''
  const isLoadingFullExplanation = Boolean(
    reportId && (!isCurrentExplanationState || aiState.loadingFull)
  )

  const activeParamKey = normalizeParameterKey(activeRow?.parameter)

  const activeSingleResponse =
    isCurrentExplanationState && activeParamKey
      ? aiState.paramMap[activeParamKey] || null
      : null

  const activeParameterXai =
    reportId && xaiState.reportId === reportId && activeParamKey
      ? xaiState.paramXaiMap[activeParamKey] || null
      : null

  const activeParameterExplanation = useMemo(() => {
    if (!activeParamKey) return null
    const fullMatch = findParameterExplanation(
      currentFullExplanation?.explanation?.parameters,
      activeParamKey
    )
    if (fullMatch) return fullMatch

    return getSingleParameterExplanation(activeSingleResponse, activeParamKey)
  }, [activeParamKey, currentFullExplanation, activeSingleResponse])
  const parameterEvidenceMismatch = Boolean(
    !activeParameterExplanation &&
      ((currentFullExplanation?.explanation?.parameters?.length || 0) > 0 ||
        activeSingleResponse)
  )

  const activeExplanationMeta = useMemo(() => {
    if (currentFullExplanation && activeParameterExplanation) {
      return formatProviderMeta(
        currentFullExplanation,
        copy,
        explanationLanguage
      )
    }
    if (activeSingleResponse) {
      return formatProviderMeta(
        activeSingleResponse,
        copy,
        explanationLanguage
      )
    }
    return null
  }, [
    currentFullExplanation,
    activeParameterExplanation,
    activeSingleResponse,
    copy,
    explanationLanguage,
  ])

  const overviewMeta = useMemo(
    () => formatProviderMeta(currentFullExplanation, copy, explanationLanguage),
    [currentFullExplanation, copy, explanationLanguage]
  )

  const activeParamLoading = Boolean(
    !activeParameterExplanation &&
      (isLoadingFullExplanation ||
        (isCurrentExplanationState &&
          activeParamKey &&
          aiState.loadingParamKey === activeParamKey))
  )

  const overviewXai =
    (xaiState.reportId === reportId ? xaiState.overviewXai : null) ||
    currentFullExplanation?.report_overview_xai ||
    null

  const uploadTimestamp = formatUploadTimestamp(
    extractionResult?.created_at,
    explanationLanguage
  )
  const hasAdditionalSections =
    isExtracted &&
    (narrativeFindings.length > 0 ||
      metadataEntries.length > 0 ||
      allNotices.length > 0 ||
      Boolean(extractionResult?.extracted_text))

  if (loadingReport) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-8 text-center shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <p className="font-mono text-xs font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#70D0A8]">
            {copy.loadingStoredReport}
          </p>
          <p className="mt-2 text-sm text-[#59615E] dark:text-[#B4BEB9]">
            {copy.fetchingReport}
          </p>
        </div>
      </div>
    )
  }

  if (reportError) {
    return (
      <div className="mx-auto max-w-7xl space-y-4 px-4 py-12 sm:px-6 lg:px-8">
        <div
          role="alert"
          className="rounded-2xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 p-6 text-sm text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
        >
          <div className="flex items-start gap-3">
            <AlertCircleIcon className="mt-0.5 h-5 w-5 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
            <div>
              <p className="font-semibold">{copy.unableLoadReport}</p>
              <p className="mt-1 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                {reportError?.status
                  ? `${copy.reportRequestFailed} (${reportError.status})`
                  : copy.reportRequestUnavailable}
              </p>
            </div>
          </div>
        </div>
        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={() => onNavigate('reports')}
            className="inline-flex items-center gap-1.5 rounded-full border border-[#D5CFC2] bg-white px-4 py-2 text-xs font-semibold text-[#141817] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
          >
            <ArrowLeftIcon className="h-3.5 w-3.5" />
            {copy.backToReports}
          </button>
          <button
            type="button"
            onClick={() => onNavigate('upload')}
            className="inline-flex items-center gap-1.5 rounded-full bg-[#090C0B] px-4 py-2 text-xs font-semibold text-[#6FD0A8] dark:bg-[#70D0A8] dark:text-[#080D0B]"
          >
            <UploadCloudIcon className="h-3.5 w-3.5" />
            {copy.uploadReport}
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-7xl space-y-6 px-4 py-8 sm:px-6 sm:py-10 lg:px-8">
      {/* A. REPORT HEADER */}
      <header className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <button
            type="button"
            onClick={() => onNavigate('reports')}
            className="inline-flex items-center gap-1.5 text-sm font-medium text-[#59615E] transition-colors hover:text-[#2E7458] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#B4BEB9] dark:hover:text-[#8CE7C0]"
          >
            <ArrowLeftIcon className="h-4 w-4" />
            {copy.backToReports}
          </button>

          <button
            type="button"
            onClick={() => onNavigate('upload')}
            className="inline-flex items-center gap-2 rounded-full border border-[#D5CFC2] bg-white px-4 py-2 text-xs font-medium text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#F7F5F0] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
          >
            <UploadCloudIcon className="h-3.5 w-3.5 text-[#2E7458] dark:text-[#70D0A8]" />
            {copy.uploadAnother}
          </button>
        </div>

        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div className="min-w-0">
            <div className="flex flex-wrap items-center gap-2.5">
              <h1 className="font-display text-2xl font-semibold tracking-tight text-[#141817] sm:text-3xl dark:text-[#F2F5F3]">
                {isExtracted ? copy.report : copy.reportPreview}
              </h1>
              <span
                className={[
                  'inline-flex items-center gap-1.5 rounded-full border px-3 py-1 font-mono text-[11px] font-medium',
                  isExtracted
                    ? hasImportantNotices
                      ? 'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]'
                      : 'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]'
                    : 'border-[#D5CFC2] bg-white text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]',
                ].join(' ')}
              >
                {isExtracted ? (
                  hasImportantNotices ? (
                    <AlertCircleIcon className="h-3.5 w-3.5" />
                  ) : (
                    <CheckCircleIcon className="h-3.5 w-3.5" />
                  )
                ) : (
                  <InfoCircleIcon className="h-3.5 w-3.5" />
                )}
                <span>
                  {isExtracted
                    ? hasImportantNotices
                      ? copy.extractionCompletedNotices
                      : copy.extractionCompleted
                    : copy.layoutPreview}
                </span>
              </span>
            </div>

            <div className="mt-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-[#59615E] dark:text-[#B4BEB9]">
              <span className="inline-flex items-center gap-1.5 font-medium text-[#141817] dark:text-[#F2F5F3]">
                <FileDocxIcon className="h-3.5 w-3.5 text-[#2E7458] dark:text-[#70D0A8]" />
                <span className="break-all">
                  {extractionResult?.filename ||
                    selectedFile?.name ||
                    copy.sampleReport}
                </span>
              </span>
              {(() => {
                const matchedFileSize =
                  extractionResult?.file_size_bytes ??
                  (selectedFile &&
                  (!extractionResult?.filename ||
                    selectedFile.name === extractionResult.filename)
                    ? selectedFile.size
                    : null)
                if (matchedFileSize === null || matchedFileSize === undefined) {
                  return null
                }
                return (
                  <span className="font-mono text-[#626B65] dark:text-[#A5B0AA]">
                    {formatFileSize(matchedFileSize)}
                  </span>
                )
              })()}
              {uploadTimestamp && <span>{uploadTimestamp}</span>}
              {isExtracted && (
                <span>
                  {getReportTypeLabel(extractionResult.report_type, copy)}
                </span>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* B. REPORT OVERVIEW (Deterministic XAI Breakdown + Progressive AI Overview) */}
      <section
        aria-labelledby="report-overview-heading"
        className="overflow-hidden rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
      >
        <h2 id="report-overview-heading" className="sr-only">
          {copy.reportOverview}
        </h2>

        {/* Clean Metric Strip */}
        <div className="grid grid-cols-2 divide-y divide-[#EFECE5] border-b border-[#EFECE5] sm:grid-cols-4 sm:divide-x sm:divide-y-0 dark:divide-[#222F2A] dark:border-[#222F2A]">
          <div className="px-5 py-4">
            <p className="font-mono text-[11px] font-medium tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
              {isExtracted &&
              extractionResult.parameter_count === 0 &&
              totalSensitivityEntries > 0
                ? copy.sensitivityEntries
                : copy.parameters}
            </p>
            <p className="mt-1 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {isExtracted
                ? extractionResult.parameter_count === 0 &&
                  totalSensitivityEntries > 0
                  ? totalSensitivityEntries
                  : extractionResult.parameter_count
                : rows.length}
            </p>
            {isExtracted &&
              totalSensitivityEntries > 0 &&
              extractionResult.parameter_count > 0 && (
                <p className="mt-0.5 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                  +{' '}
                  {formatResultsCount(
                    explanationLanguage,
                    'microbiologyEntries',
                    totalSensitivityEntries
                  )}
                </p>
              )}
          </div>

          <div className="px-5 py-4">
            <p className="font-mono text-[11px] font-medium tracking-wider text-[#2E7458] uppercase dark:text-[#70D0A8]">
              {copy.complete}
            </p>
            <p className="mt-1 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {isExtracted ? extractionResult.complete_count || 0 : 1}
            </p>
            <p className="mt-0.5 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
              {copy.valueUnitInterval}
            </p>
          </div>

          <div className="px-5 py-4">
            <p className="font-mono text-[11px] font-medium tracking-wider text-[#8E601D] uppercase dark:text-[#F0C27B]">
              {copy.partial}
            </p>
            <p className="mt-1 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {isExtracted ? extractionResult.partial_count || 0 : 1}
            </p>
            <p className="mt-0.5 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
              {copy.missingUnitRangeValue}
            </p>
          </div>

          <div className="px-5 py-4">
            <p className="font-mono text-[11px] font-medium tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
              {isExtracted &&
              ((extractionResult.ambiguous_count || 0) > 0 ||
                (extractionResult.failed_count || 0) > 0)
                ? copy.ambiguousFailed
                : copy.highlightedFindings}
            </p>
            <p className="mt-1 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {isExtracted &&
              ((extractionResult.ambiguous_count || 0) > 0 ||
                (extractionResult.failed_count || 0) > 0)
                ? `${extractionResult.ambiguous_count || 0} / ${extractionResult.failed_count || 0}`
                : keyFindings.length}
            </p>
            <p className="mt-0.5 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
              {isExtracted &&
              ((extractionResult.ambiguous_count || 0) > 0 ||
                (extractionResult.failed_count || 0) > 0)
                ? copy.conflictingFailedItems
                : copy.sourceFlagsRangeDeviations}
            </p>
          </div>
        </div>

        {/* Structured Explainable Overview Body */}
        {isExtracted && (
          <div className="space-y-4 p-5 sm:p-6">
            {/* 1. Instant Deterministic Overview Summary & Classification Distribution */}
            {overviewXai && (
              <div className="space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex flex-wrap items-center gap-2">
                    <h3 className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                      {copy.explainableOverview}
                    </h3>
                    <span className="rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                      {copy.deterministicEvidence} · {xaiState.xaiMs}ms
                    </span>
                  </div>
                  {reportId && currentFullExplanation && (
                    <button
                      type="button"
                      disabled={isLoadingFullExplanation}
                      onClick={() => handleRegenerateOrRetry(true)}
                      className="inline-flex items-center gap-1.5 rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-1 text-xs font-medium text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] disabled:opacity-55 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
                    >
                      <RefreshIcon className="h-3 w-3" />
                      {copy.regenerateAI}
                    </button>
                  )}
                </div>

                <p className="text-sm leading-relaxed text-[#141817] dark:text-[#F2F5F3]">
                  {explanationLanguage === 'en'
                    ? overviewXai.what_report_contains
                    : copy.reportContainsSummary
                        .replace('{total}', String(overviewXai.total_parameters))
                        .replace('{complete}', String(overviewXai.complete_count))
                        .replace('{partial}', String(overviewXai.partial_count))}
                </p>

                {/* Exact Classification Distribution Pills */}
                <div className="flex flex-wrap gap-2 font-mono text-[11px]">
                  <span className="rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/10 px-2.5 py-0.5 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
                    {copy.withinRange}: {overviewXai.within_range_count}
                  </span>
                  <span className="rounded-full border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-2.5 py-0.5 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]">
                    {copy.belowRange}: {overviewXai.below_range_count}
                  </span>
                  <span className="rounded-full border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-2.5 py-0.5 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]">
                    {copy.aboveRange}: {overviewXai.above_range_count}
                  </span>
                  {overviewXai.uncertain_count > 0 && (
                    <span className="rounded-full border border-[#DCA45A]/55 bg-[#EFECE5] px-2.5 py-0.5 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]">
                      {copy.needsContext}: {overviewXai.uncertain_count}
                    </span>
                  )}
                  {overviewXai.range_unavailable_count > 0 && (
                    <span className="rounded-full border border-[#DCA45A]/55 bg-[#EFECE5] px-2.5 py-0.5 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]">
                      {copy.noPrintedInterval}: {overviewXai.range_unavailable_count}
                    </span>
                  )}
                  {overviewXai.missing_value_count > 0 && (
                    <span className="rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-2.5 py-0.5 text-[#59615E] dark:border-[#2C3B36] dark:bg-[#192420] dark:text-[#B4BEB9]">
                      {copy.blankValues}: {overviewXai.missing_value_count}
                    </span>
                  )}
                  {overviewXai.qualitative_count > 0 && (
                    <span className="rounded-full border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-0.5 text-[#59615E] dark:border-[#2C3B36] dark:bg-[#192420] dark:text-[#B4BEB9]">
                      {copy.qualitative}: {overviewXai.qualitative_count}
                    </span>
                  )}
                  {overviewXai.flag_conflict_count > 0 && (
                    <span className="rounded-full border border-[#D46A6A]/60 bg-[#D46A6A]/12 px-2.5 py-0.5 font-semibold text-[#B94A4A] dark:border-[#E17B7B]/55 dark:bg-[#E17B7B]/20 dark:text-[#F39C9C]">
                      {copy.flagConflicts}: {overviewXai.flag_conflict_count}
                    </span>
                  )}
                </div>

                {/* Source Flags vs Calculated Comparisons & Missing Data Summary */}
                <div className="grid gap-3 text-xs sm:grid-cols-2">
                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-3 dark:border-[#24322D] dark:bg-[#0E1513]">
                    <p className="font-mono text-[10px] font-semibold tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
                      {copy.flagsVsIntervals}
                    </p>
                    <p className="mt-1 text-[#59615E] dark:text-[#B4BEB9]">
                      {formatResultsCount(
                        explanationLanguage,
                        'sourceFlaggedResults',
                        overviewXai.source_flagged_items.length
                      )}
                      ;{' '}
                      {formatResultsCount(
                        explanationLanguage,
                        'calculatedOutOfRange',
                        overviewXai.calculated_out_of_range_items.length
                      )}
                      . {copy.highlightsNotSeverity}
                    </p>
                  </div>

                  <div className="rounded-xl border border-[#EFECE5] bg-[#FAF9F6] p-3 dark:border-[#24322D] dark:bg-[#0E1513]">
                    <p className="font-mono text-[10px] font-semibold tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
                      {copy.relatedPanelGroups}
                    </p>
                    <p className="mt-1 text-[#59615E] dark:text-[#B4BEB9]">
                      {overviewXai.parameter_groups.length > 0
                        ? overviewXai.parameter_groups
                            .map(
                              (group) =>
                                `${copy.parameterGroupLabels[group.group_name] || group.group_name} (${group.count})`
                            )
                            .join(' · ')
                        : copy.individualParametersBelow}
                    </p>
                  </div>
                </div>

                {(explanationLanguage !== 'en' ||
                  overviewXai.what_report_cannot_establish?.length > 0) && (
                  <p className="text-xs text-[#626B65] dark:text-[#A5B0AA]">
                    <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.scopeLimits}</strong>{' '}
                    {explanationLanguage === 'en'
                      ? overviewXai.what_report_cannot_establish.join(' ')
                      : copy.scopeLimitDetails}
                  </p>
                )}

                {/* Expandable "How this overview was generated" */}
                <div>
                  <button
                    type="button"
                    aria-expanded={overviewRuleOpen}
                    onClick={() => setOverviewRuleOpen((prev) => !prev)}
                    className="inline-flex items-center gap-1 font-mono text-[11px] font-medium text-[#2E7458] hover:text-[#141817] focus:outline-none focus-visible:underline dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
                  >
                    <span>{copy.overviewGenerated}</span>
                    <ChevronDownIcon
                      className={[
                        'h-3.5 w-3.5 transition-transform duration-150',
                        overviewRuleOpen ? 'rotate-180' : '',
                      ].join(' ')}
                    />
                  </button>
                  {overviewRuleOpen && (
                    <ul className="mt-2 list-disc space-y-1 rounded-xl border border-[#E3DFD6] bg-[#FAF9F6] py-2.5 pr-3 pl-7 text-xs text-[#59615E] dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#B4BEB9]">
                      {explanationLanguage === 'en' ? (
                        overviewXai.how_overview_was_generated.map((rule) => (
                          <li key={rule}>{rule}</li>
                        ))
                      ) : (
                        <li>{copy.overviewRuleSummary}</li>
                      )}
                    </ul>
                  )}
                </div>
              </div>
            )}

            {/* 2. Progressive AI Educational Summary Layer */}
            {reportId && (
              <div className="rounded-xl border border-[#4D9E7A]/25 bg-[#F4FAF7]/75 p-4 dark:border-[#4D9E7A]/35 dark:bg-[#12221C]">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="font-mono text-[11px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                    {copy.plainLanguageSummary}
                  </span>
                  {overviewMeta ? (
                    <span
                      className={[
                        'rounded-full border px-2.5 py-0.5 font-mono text-[10px] font-medium',
                        overviewMeta.isFallback
                          ? 'border-[#DCA45A]/55 bg-[#EFECE5] text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#1E1A14] dark:text-[#F0C27B]'
                          : 'border-[#4D9E7A]/35 bg-white text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#18221E] dark:text-[#8CE7C0]',
                      ].join(' ')}
                    >
                      {overviewMeta.badgeText}
                      {overviewMeta.subLabel ? ` (${overviewMeta.subLabel})` : ''}
                    </span>
                  ) : isLoadingFullExplanation ? (
                    <span className="inline-flex items-center gap-1.5 font-mono text-[10px] text-[#2E7458] dark:text-[#8CE7C0]">
                      <span
                        aria-hidden="true"
                        className="h-3 w-3 animate-spin rounded-full border-2 border-[#2E7458]/25 border-t-[#2E7458] dark:border-[#70D0A8]/25 dark:border-t-[#70D0A8]"
                      />
                      {copy.enrichingSummary}
                    </span>
                  ) : null}
                </div>

                {currentExplanationError && !currentFullExplanation ? (
                  <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs text-[#B94A4A] dark:text-[#F39C9C]">
                    <span>
                      {explanationLanguage === 'en'
                        ? `${copy.generationFailed} (${currentExplanationError})`
                        : copy.translationUnavailable}
                    </span>
                    <button
                      type="button"
                      onClick={() => handleRegenerateOrRetry(true)}
                      className="inline-flex items-center gap-1 rounded-full border border-[#D46A6A]/55 bg-white px-3 py-1 font-medium text-[#141817] hover:bg-[#FFFBFB] dark:border-[#E17B7B]/50 dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:bg-[#231618]"
                    >
                      <RefreshIcon className="h-3 w-3" />
                      {copy.retry}
                    </button>
                  </div>
                ) : currentFullExplanation && currentFullExplanationLocalized ? (
                  <p className="mt-2 text-xs leading-relaxed text-[#141817] sm:text-sm dark:text-[#F2F5F3]">
                    {currentFullExplanation.explanation.summary}
                  </p>
                ) : currentFullExplanation ? (
                  <p role="status" className="mt-2 text-xs text-[#76551F] dark:text-[#F0C27B]">
                    {copy.translationUnavailable}
                  </p>
                ) : (
                  <div className="mt-2 flex flex-wrap items-center justify-between gap-2">
                    <p className="text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      {copy.deterministicReady}
                    </p>
                    <button
                      type="button"
                      disabled={isLoadingFullExplanation}
                      onClick={() => handleRegenerateOrRetry(false)}
                      className="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-[#2E7458]/40 bg-white px-3 py-1 text-xs font-medium text-[#2E7458] transition-colors hover:bg-[#E6F4ED] disabled:opacity-55 dark:border-[#70D0A8]/45 dark:bg-[#18221E] dark:text-[#8CE7C0] dark:hover:bg-[#1E2B26]"
                    >
                      {copy.generateSummary}
                    </button>
                  </div>
                )}
              </div>
            )}
          </div>
        )}

        {/* Slim Collapsible Warnings Bar */}
        {isExtracted && allNotices.length > 0 && (
          <div className="border-t border-[#DCA45A]/35 bg-[#EFECE5]/65 px-5 py-3 sm:px-6 dark:border-[#DCA45A]/30 dark:bg-[#1B1914]">
            <button
              type="button"
              aria-expanded={warningsExpanded}
              onClick={() => setWarningsExpanded((prev) => !prev)}
              className="flex w-full items-center justify-between gap-2 text-left text-xs font-medium text-[#8E601D] focus:outline-none focus-visible:underline dark:text-[#F0C27B]"
            >
              <span className="inline-flex items-center gap-2">
                <AlertCircleIcon className="h-4 w-4 shrink-0" />
                <span>
                  {copy.extractionNotices} ({allNotices.length})
                </span>
              </span>
              <span className="inline-flex items-center gap-1 font-mono text-[11px]">
                {warningsExpanded ? copy.hideDetails : copy.reviewNotices}
                <ChevronDownIcon
                  className={[
                    'h-3.5 w-3.5 transition-transform duration-150',
                    warningsExpanded ? 'rotate-180' : '',
                  ].join(' ')}
                />
              </span>
            </button>
            {warningsExpanded && (
              <ul className="mt-2.5 list-disc space-y-1 pl-5 text-xs text-[#626B65] dark:text-[#C5BDB0]">
                {allNotices.map((warning) => (
                  <li key={warning}>
                    {formatExtractionNotice(explanationLanguage, warning)}
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </section>

      {/* C. KEY FINDINGS (With Why-Flagged Reason & Source vs Calculated Distinction) */}
      {isExtracted && rows.length > 0 && (
        <section
          aria-labelledby="key-findings-heading"
          className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:p-6 dark:border-[#24322D] dark:bg-[#131C19]"
        >
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2
                id="key-findings-heading"
                className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]"
              >
                {copy.keyFindings}
              </h2>
              <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                {copy.highlightedFromReport}
              </p>
            </div>
            <span className="font-mono text-xs text-[#626B65] dark:text-[#A5B0AA]">
              {keyFindings.length === 0
                ? copy.zeroHighlighted
                : formatResultsCount(
                    explanationLanguage,
                    'highlightedResults',
                    keyFindings.length
                  )}
            </span>
          </div>

          {keyFindings.length === 0 ? (
            <p className="mt-3 rounded-xl border border-[#EFECE5] bg-[#F7F5F0] px-4 py-3 text-xs text-[#59615E] dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#B4BEB9]">
              {copy.noAbnormalFlags}
            </p>
          ) : (
            <div className="mt-4 grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
              {keyFindings.map((finding) => {
                const isSelected = activeRow?.id === finding.id
                const isSourceFlag = finding.deviationSource === 'source_flag'
                const fXai =
                  xaiState.reportId === reportId
                    ? xaiState.paramXaiMap[finding.parameter.trim().toLowerCase()]
                    : null
                const devBadge =
                  fXai?.calculation?.percentage_deviation_label &&
                  fXai?.calculation?.difference != null
                    ? `${formatValueWithUnit(fXai.calculation.difference, finding.unit)} (${fXai.calculation.percentage_deviation_label})`
                    : null

                return (
                  <button
                    key={finding.id}
                    type="button"
                    onClick={() => handleSelectKeyFinding(finding.id)}
                    className={[
                      'flex flex-col justify-between gap-2 rounded-xl border p-3.5 text-left transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8]',
                      isSelected
                        ? 'border-[#2E7458] bg-[#E6F4ED]/65 dark:border-[#70D0A8] dark:bg-[#172B23]'
                        : 'border-[#E3DFD6] bg-[#FAF9F6] hover:border-[#2E7458]/60 hover:bg-[#F7F5F0] dark:border-[#24322D] dark:bg-[#0E1513] dark:hover:border-[#70D0A8]/55 dark:hover:bg-[#18221E]',
                    ].join(' ')}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <span className="text-sm font-semibold break-words text-[#141817] dark:text-[#F2F5F3]">
                        {finding.parameter}
                      </span>
                      <span
                        className={[
                          'shrink-0 rounded-full border px-2 py-0.5 font-mono text-[10px] font-medium whitespace-nowrap',
                          isSourceFlag
                            ? 'border-[#D46A6A]/50 bg-[#D46A6A]/10 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]'
                            : 'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
                        ].join(' ')}
                      >
                        {formatDeviationLabel(
                          explanationLanguage,
                          finding.deviationLabelKey,
                          finding.resultFlag
                        )}
                      </span>
                    </div>
                    <div className="flex flex-wrap items-baseline justify-between gap-2 text-xs">
                      <span className="font-mono font-semibold text-[#B94A4A] dark:text-[#F39C9C]">
                        {finding.isMissingValue
                          ? finding.value
                          : formatValueWithUnit(finding.value, finding.unit)}
                      </span>
                      <span className="font-mono text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                        {copy.referenceShort}: {finding.referenceRange}
                      </span>
                    </div>
                    {devBadge && (
                      <span className="font-mono text-[11px] font-medium text-[#141817] dark:text-[#F2F5F3]">
                        {devBadge}
                      </span>
                    )}
                    <span className="font-mono text-[10px] text-[#626B65] dark:text-[#8E9994]">
                      {isSourceFlag
                        ? copy.sourcePrintedFlag
                        : copy.intervalComparison}
                    </span>
                  </button>
                )
              })}
            </div>
          )}
        </section>
      )}

      {/* D. LABORATORY RESULTS + E. XAI PARAMETER DETAILS */}
      {(!isExtracted ||
        rows.length > 0 ||
        (narrativeFindings.length === 0 && sensitivityPanels.length === 0)) && (
        <div className="grid gap-6 lg:grid-cols-12 lg:items-start">
          <div className="min-w-0 lg:col-span-7">
            <ResultsTable
              rows={filteredRows}
              totalCount={rows.length}
              selectedRowId={activeRow?.id || null}
              onSelectRow={setSelectedRowId}
              isTemplate={!isExtracted}
              searchQuery={searchQuery}
              language={explanationLanguage}
              onSearchChange={setSearchQuery}
              activeFilter={activeFilter}
              onFilterChange={setActiveFilter}
              filterCounts={filterCounts}
            />
          </div>
          <div className="min-w-0 lg:col-span-5">
            <ExplanationPanel
              selectedRow={activeRow}
              isTemplate={!isExtracted}
              parameterXai={activeParameterXai}
              parameterExplanation={activeParameterExplanation}
              language={explanationLanguage}
              loadingExplanation={activeParamLoading}
              explanationError={
                localizedExplanationError ||
                (parameterEvidenceMismatch
                  ? copy.parameterEvidenceMismatch
                  : '')
              }
              explanationMeta={activeExplanationMeta}
              onSelectParameterByName={handleSelectParameterByName}
              onRetryExplanation={
                reportId ? handleRetryActiveExplanation : null
              }
            />
          </div>
        </div>
      )}

      {/* F. MICROBIOLOGY & SUSCEPTIBILITY RESULTS */}
      {isExtracted &&
        sensitivityPanels.map((panel, pIdx) => {
          const hasMic = panel.entries.some((e) => e.mic)
          const hasMethod = panel.entries.some((e) => e.method)
          return (
            <section
              key={`${panel.panel_name}-${pIdx}`}
              aria-labelledby={`sensitivity-panel-heading-${pIdx}`}
              className="min-w-0 overflow-hidden rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
            >
              <div className="flex flex-col gap-2 border-b border-[#EFECE5] px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6 dark:border-[#222F2A]">
                <div className="min-w-0">
                  <h2
                    id={`sensitivity-panel-heading-${pIdx}`}
                    className="font-display text-base font-semibold break-words text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {panel.panel_name}
                  </h2>
                  <p className="mt-0.5 text-xs break-words text-[#59615E] dark:text-[#B4BEB9]">
                    {[
                      panel.organism ? `${copy.organism}: ${panel.organism}` : null,
                      panel.sample_type ? `${copy.specimen}: ${panel.sample_type}` : null,
                      copy.susceptibilityNote,
                    ]
                      .filter(Boolean)
                      .join(' · ')}
                  </p>
                </div>
                <span className="shrink-0 self-start rounded-full border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-1 font-mono text-[11px] font-medium whitespace-nowrap text-[#2E7458] sm:self-center dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#8CE7C0]">
                  {panel.reported_count}/{panel.total_count} {copy.reportedEntries} ·{' '}
                  {panel.missing_count} {copy.blankEntries}
                </span>
              </div>

              {/* Desktop / Tablet 7-Column Table (scrolls internally inside overflow-x-auto if constrained) */}
              <div className="hidden w-full overflow-x-auto md:block">
                <table className="w-full border-collapse text-left text-sm">
                  <thead>
                    <tr className="border-b border-[#E3DFD6] bg-[#F7F5F0] font-mono text-[11px] font-semibold tracking-wide text-[#59615E] uppercase dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#A5B0AA]">
                      <th scope="col" className="py-3 pr-3 pl-5">
                        #
                      </th>
                      <th scope="col" className="px-3 py-3">
                        {copy.antibiotic}
                      </th>
                      {hasMic && (
                        <th scope="col" className="px-3 py-3">
                          {copy.mic}
                        </th>
                      )}
                      <th scope="col" className="px-3 py-3">
                        {copy.reportedSensitivity}
                      </th>
                      {hasMethod && (
                        <th scope="col" className="px-3 py-3">
                          {copy.method}
                        </th>
                      )}
                      <th scope="col" className="px-3 py-3">
                        {copy.sourceLocation}
                      </th>
                      <th scope="col" className="py-3 pr-5 pl-3">
                        {copy.extractionStatus}
                      </th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
                    {panel.entries.map((entry, eIdx) => (
                      <tr
                        key={`${entry.antibiotic}-${eIdx}`}
                        className="hover:bg-[#F7F5F0] dark:hover:bg-[#18221E]"
                      >
                        <td className="py-3 pr-3 pl-5 font-mono text-xs text-[#59615E] dark:text-[#A5B0AA]">
                          {entry.serial_number ?? '—'}
                        </td>
                        <td className="px-3 py-3 font-medium text-[#141817] dark:text-[#F2F5F3]">
                          {entry.antibiotic}
                        </td>
                        {hasMic && (
                          <td className="px-3 py-3 font-mono text-xs text-[#141817] dark:text-[#F2F5F3]">
                            {entry.mic ?? '—'}
                          </td>
                        )}
                        <td className="px-3 py-3 font-mono text-xs">
                          {entry.sensitivity ? (
                            <span className="font-semibold text-[#2E7458] dark:text-[#8CE7C0]">
                              {entry.sensitivity}
                            </span>
                          ) : (
                            <span className="text-[#929B94] italic dark:text-[#8E9994]">
                              Blank in report
                            </span>
                          )}
                        </td>
                        {hasMethod && (
                          <td className="px-3 py-3 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                            {entry.method ?? '—'}
                          </td>
                        )}
                        <td className="px-3 py-3 font-mono text-xs text-[#59615E] dark:text-[#B4BEB9]">
                          {formatSourceLocation(
                            entry.source_location?.location_label,
                            explanationLanguage
                          ) || '—'}
                        </td>
                        <td className="py-3 pr-5 pl-3">
                          <span
                            className={[
                              'inline-flex rounded-full border px-2.5 py-0.5 text-xs font-medium',
                              entry.sensitivity || entry.mic
                                ? 'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]'
                                : 'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
                            ].join(' ')}
                          >
                            {entry.sensitivity || entry.mic
                              ? 'Complete'
                              : 'Partial'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              {/* Compact Mobile Stacked Cards preserving S. No., Antibiotic, MIC, Sensitivity, Method & Provenance */}
              <div className="divide-y divide-[#EFECE5] md:hidden dark:divide-[#222F2A]">
                {panel.entries.map((entry, eIdx) => (
                  <div
                    key={`mobile-${entry.antibiotic}-${eIdx}`}
                    className="min-w-0 space-y-2.5 p-4"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <p className="text-sm font-semibold break-words text-[#141817] dark:text-[#F2F5F3]">
                          {entry.serial_number ? `${entry.serial_number}. ` : ''}
                          {entry.antibiotic}
                        </p>
                        {entry.source_location?.location_label && (
                          <p className="mt-0.5 font-mono text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                            {formatSourceLocation(
                              entry.source_location.location_label,
                              explanationLanguage
                            )}
                          </p>
                        )}
                      </div>
                      <span
                        className={[
                          'shrink-0 rounded-full border px-2.5 py-0.5 text-[11px] font-medium whitespace-nowrap',
                          entry.sensitivity || entry.mic
                            ? 'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]'
                            : 'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
                        ].join(' ')}
                      >
                        {entry.sensitivity || entry.mic
                          ? copy.complete
                          : copy.partial}
                      </span>
                    </div>

                    <dl className="grid grid-cols-2 gap-2 rounded-lg border border-[#EFECE5] bg-[#F7F5F0] p-2.5 text-xs sm:grid-cols-3 dark:border-[#24322D] dark:bg-[#0E1513]">
                      <div className="min-w-0">
                        <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">
                          {copy.sensitivity}
                        </dt>
                        <dd className="mt-0.5 font-mono break-words">
                          {entry.sensitivity ? (
                            <span className="font-semibold text-[#2E7458] dark:text-[#8CE7C0]">
                              {entry.sensitivity}
                            </span>
                          ) : (
                            <span className="text-[#929B94] italic dark:text-[#8E9994]">
                              {copy.blankInReport}
                            </span>
                          )}
                        </dd>
                      </div>
                      {hasMic && (
                        <div className="min-w-0">
                          <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.mic}</dt>
                          <dd className="mt-0.5 font-mono break-words text-[#141817] dark:text-[#F2F5F3]">
                            {entry.mic ?? '—'}
                          </dd>
                        </div>
                      )}
                      {hasMethod && (
                        <div className="min-w-0">
                          <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.method}</dt>
                          <dd className="mt-0.5 break-words text-[#59615E] dark:text-[#B4BEB9]">
                            {entry.method ?? '—'}
                          </dd>
                        </div>
                      )}
                    </dl>
                  </div>
                ))}
              </div>
            </section>
          )
        })}

      {/* G. ADDITIONAL REPORT INFORMATION (All Collapsed by Default) */}
      {hasAdditionalSections && (
        <section
          aria-labelledby="additional-info-heading"
          className="overflow-hidden rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
        >
          <div className="border-b border-[#EFECE5] px-5 py-4 sm:px-6 dark:border-[#222F2A]">
            <h2
              id="additional-info-heading"
              className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]"
            >
              {copy.additionalInformation}
            </h2>
            <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
              {copy.supportingDetails}
            </p>
          </div>

          <div>
            {narrativeFindings.length > 0 && (
              <CollapsibleDisclosure
                id="extra-narrative-panel"
                title={copy.narrativeFindings}
                countLabel={formatResultsCount(
                  explanationLanguage,
                  'entries',
                  narrativeFindings.length
                )}
                subtitle={copy.clinicalComments}
                isOpen={openExtra.narrative}
                onToggle={() => toggleExtraSection('narrative')}
              >
                <div className="divide-y divide-[#E3DFD6]/70 dark:divide-[#222F2A]">
                  {narrativeFindings.map((nf, idx) => {
                    const badgeLabel =
                      nf.status === 'reported'
                        ? copy.reported
                        : nf.status === 'uncertain_boilerplate'
                          ? copy.templateText
                          : nf.status === 'template_heading'
                            ? copy.heading
                            : nf.status === 'template_placeholder'
                              ? copy.placeholder
                              : copy.blankInReport
                    return (
                      <div
                        key={`${nf.label || 'finding'}-${idx}`}
                        className="flex flex-col gap-1 py-2.5 first:pt-0 last:pb-0 sm:flex-row sm:items-center sm:justify-between"
                      >
                        <div className="min-w-0">
                          <div className="flex flex-wrap items-center gap-2 text-[11px]">
                            <span className="font-mono font-semibold text-[#2E7458] uppercase dark:text-[#70D0A8]">
                              {nf.label || copy.finding}
                            </span>
                            {nf.section && (
                              <span className="text-[#626B65] dark:text-[#A5B0AA]">· {nf.section}</span>
                            )}
                            {nf.source_location?.location_label && (
                              <span className="font-mono text-[#858E8B] dark:text-[#8E9994]">
                                ·{' '}
                                {formatSourceLocation(
                                  nf.source_location.location_label,
                                  explanationLanguage
                                )}
                              </span>
                            )}
                          </div>
                          <p
                            className={[
                              'mt-0.5 text-xs sm:text-sm',
                              nf.status === 'reported'
                                ? 'font-medium text-[#141817] dark:text-[#F2F5F3]'
                                : 'text-[#59615E] dark:text-[#B4BEB9]',
                            ].join(' ')}
                          >
                            {nf.text ?? copy.blankInReport}
                          </p>
                          {nf.evidence_note && (
                            <p className="mt-0.5 text-xs text-[#8E601D] dark:text-[#F0C27B]">
                              {nf.evidence_note}
                            </p>
                          )}
                        </div>
                        <span className="shrink-0 self-start rounded-full border border-[#E3DFD6] bg-white px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#59615E] sm:self-center dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                          {badgeLabel}
                        </span>
                      </div>
                    )
                  })}
                </div>
              </CollapsibleDisclosure>
            )}

            {metadataEntries.length > 0 && (
              <CollapsibleDisclosure
                id="extra-metadata-panel"
                title={copy.metadata}
                countLabel={formatResultsCount(
                  explanationLanguage,
                  'fields',
                  metadataEntries.length
                )}
                subtitle={copy.metadataSubtitle}
                isOpen={openExtra.metadata}
                onToggle={() => toggleExtraSection('metadata')}
              >
                <dl className="grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
                  {metadataEntries.map(([key, value]) => (
                    <div key={key} className="min-w-0">
                      <dt className="text-[11px] font-medium text-[#626B65] dark:text-[#A5B0AA]">
                        {formatMetadataLabel(explanationLanguage, key)}
                      </dt>
                      <dd className="mt-0.5 font-mono text-xs font-medium break-words text-[#141817] dark:text-[#F2F5F3]">
                        {value}
                      </dd>
                    </div>
                  ))}
                </dl>
              </CollapsibleDisclosure>
            )}

            {allNotices.length > 0 && (
              <CollapsibleDisclosure
                id="extra-warnings-panel"
                title={copy.extractionWarnings}
                countLabel={formatResultsCount(
                  explanationLanguage,
                  'notices',
                  allNotices.length
                )}
                subtitle={copy.parsingAlerts}
                isOpen={openExtra.warnings}
                onToggle={() => toggleExtraSection('warnings')}
              >
                <ul className="list-disc space-y-1.5 pl-4 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                  {allNotices.map((warning) => (
                    <li key={warning}>
                      {formatExtractionNotice(explanationLanguage, warning)}
                    </li>
                  ))}
                </ul>
              </CollapsibleDisclosure>
            )}

            {extractionResult?.extracted_text && (
              <CollapsibleDisclosure
                id="extra-raw-text-panel"
                title={copy.originalText}
                countLabel={(() => {
                  const fmt = (
                    extractionResult?.source_format ||
                    extractionResult?.document_structure?.source_format ||
                    ''
                  ).toLowerCase()
                  if (fmt === 'pdf') return 'PDF'
                  if (fmt === 'txt') return 'TXT'
                  if (fmt === 'rtf') return 'RTF'
                  if (fmt === 'odt') return 'ODT'
                  if (fmt === 'doc') return 'DOC'
                  if (fmt === 'docx') return 'python-docx'
                  return 'Document'
                })()}
                subtitle={copy.preservedText}
                isOpen={openExtra.rawText}
                onToggle={() => toggleExtraSection('rawText')}
              >
                <pre className="max-h-72 overflow-auto rounded-xl border border-[#E3DFD6] bg-white p-4 font-mono text-xs leading-relaxed whitespace-pre-wrap text-[#141817] dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#F2F5F3]">
                  {extractionResult.extracted_text}
                </pre>
              </CollapsibleDisclosure>
            )}
          </div>
        </section>
      )}

      {/* Compact Educational Boundary Footer */}
      <DisclaimerBanner variant="compact" language={explanationLanguage} />
    </div>
  )
}
