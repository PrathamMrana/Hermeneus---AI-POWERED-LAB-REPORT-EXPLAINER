import { useState } from 'react'
import {
  AlertCircleIcon,
  BookOpenIcon,
  ChevronDownIcon,
  RefreshIcon,
} from './Icons.jsx'
import {
  getMedicalEducationList,
  isParameterExplanationLocalized,
} from '../utils/explanationLocalization.js'
import {
  formatBoundaryMarginLabel,
  formatXaiAppliedRule,
  formatXaiCalculation,
  formatXaiClassification,
  formatXaiInputEvidence,
  formatSourceLocation,
  formatSourceFlag,
  formatXaiEvidenceItem,
  formatXaiSummary,
  getResultsCopy,
} from '../utils/resultsLocalization.js'
import {
  formatValueUnitParts,
  formatValueWithUnit,
  hasDisplayableUnit,
} from '../utils/unitFormatting.js'

function hasDistinctProse(primary, secondary) {
  if (!secondary || !String(secondary).trim()) return false
  const normalize = (text) =>
    String(text || '')
      .toLowerCase()
      .replace(/[\s.,;:!?()[\]'"-]+/g, ' ')
      .trim()
  const normA = normalize(primary)
  const normB = normalize(secondary)
  if (!normB || normA === normB) return false
  if (normA.includes(normB)) return false
  return true
}

const EXPLANATION_STATUS_BADGES = {
  within_range: {
    labelKey: 'withinLabRange',
    classes:
      'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]',
  },
  below_range: {
    labelKey: 'belowRange',
    classes:
      'border-[#D46A6A]/55 bg-[#D46A6A]/12 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]',
  },
  above_range: {
    labelKey: 'aboveRange',
    classes:
      'border-[#D46A6A]/55 bg-[#D46A6A]/12 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]',
  },
  flagged: {
    labelKey: 'flaggedInReport',
    classes:
      'border-[#DCA45A]/60 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
  },
  qualitative_reported: {
    labelKey: 'qualitative',
    classes:
      'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]',
  },
  missing_value: {
    labelKey: 'blankValues',
    classes:
      'border-[#D5CFC2] bg-[#F7F5F0] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#192420] dark:text-[#B4BEB9]',
  },
  range_unavailable: {
    labelKey: 'noPrintedInterval',
    classes:
      'border-[#D5CFC2] bg-[#F7F5F0] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#192420] dark:text-[#B4BEB9]',
  },
  uncertain: {
    labelKey: 'needsContext',
    classes:
      'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
  },
}

function VisualRangeGauge({ indicator, referenceRange, unit, language, statusLabel }) {
  const copy = getResultsCopy(language)
  if (indicator?.kind === 'observed_interval') {
    return (
      <div className="mt-3 rounded-lg border border-dashed border-[#D5CFC2] bg-white/70 px-3 py-2 text-[11px] text-[#626B65] dark:border-[#2C3B36] dark:bg-[#131C19]/75 dark:text-[#A5B0AA]">
        {copy.intervalGaugeUnavailable}
      </div>
    )
  }
  if (!indicator || indicator.kind === 'unavailable') {
    return (
      <div className="mt-3 rounded-lg border border-dashed border-[#D5CFC2] bg-white/70 px-3 py-2 text-[11px] text-[#626B65] dark:border-[#2C3B36] dark:bg-[#131C19]/75 dark:text-[#A5B0AA]">
        {copy.referenceGaugeUnavailable}:{' '}
        {language === 'en'
          ? indicator?.distance_label || copy.noNumericBounds
          : copy.noNumericBounds}
      </div>
    )
  }
  const distanceLabel =
    language === 'en' ? indicator.distance_label : statusLabel

  // Map marker position [-20..120] onto visual bar [0%..100%] cleanly
  const rawPct = indicator.marker_position_pct ?? 50
  const clampedPct =
    rawPct < 0
      ? Math.max(4, 15 + rawPct * 0.5)
      : rawPct > 100
        ? Math.min(96, 85 + (rawPct - 100) * 0.5)
        : 18 + rawPct * 0.64

  const dotColor =
    indicator.zone === 'within'
      ? 'bg-[#2E7458] ring-[#2E7458]/25 dark:bg-[#70D0A8] dark:ring-[#70D0A8]/30'
      : 'bg-[#B94A4A] ring-[#B94A4A]/25 dark:bg-[#E17B7B] dark:ring-[#E17B7B]/30'

  return (
    <div className="mt-3 rounded-lg border border-[#E3DFD6] bg-white p-3 dark:border-[#24322D] dark:bg-[#131C19]">
      <div className="flex items-center justify-between gap-2 text-[10px] font-mono text-[#626B65] dark:text-[#A5B0AA]">
        <span>
          {indicator.kind === 'upper_bound'
            ? `0 / ${copy.lower}`
            : indicator.lower_limit != null
              ? formatValueWithUnit(indicator.lower_limit, unit)
              : copy.lower}
        </span>
        <span className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
          {copy.printedRange} ({referenceRange})
        </span>
        <span>
          {indicator.kind === 'lower_bound'
            ? `${copy.higher} →`
            : indicator.upper_limit != null
              ? formatValueWithUnit(indicator.upper_limit, unit)
              : copy.higher}
        </span>
      </div>

      {/* 3-Zone Visual Bar */}
      <div className="relative mt-2 flex h-2.5 w-full overflow-visible rounded-full bg-[#EFECE5] dark:bg-[#1D2924]">
        <div className="h-full w-[18%] rounded-l-full bg-[#D46A6A]/22 dark:bg-[#E17B7B]/28" />
        <div className="h-full w-[64%] border-x border-white bg-[#4D9E7A]/28 dark:border-[#131C19] dark:bg-[#4D9E7A]/35" />
        <div className="h-full w-[18%] rounded-r-full bg-[#D46A6A]/22 dark:bg-[#E17B7B]/28" />
        <span
          aria-label={`${copy.observedValue}: ${distanceLabel}`}
          style={{ left: `${clampedPct}%` }}
          className={[
            'absolute top-1/2 h-3.5 w-3.5 -translate-x-1/2 -translate-y-1/2 rounded-full border-2 border-white ring-4 transition-all duration-200 dark:border-[#131C19]',
            dotColor,
          ].join(' ')}
        />
      </div>

      <p className="mt-2 font-mono text-[11px] font-medium text-[#141817] dark:text-[#F2F5F3]">
        {distanceLabel}
      </p>
    </div>
  )
}

export default function ExplanationPanel({
  selectedRow,
  isTemplate = true,
  parameterXai = null,
  parameterExplanation = null,
  loadingExplanation = false,
  explanationError = '',
  explanationMeta = null,
  language = 'en',
  onSelectParameterByName = null,
  onRetryExplanation = null,
}) {
  const [traceOpen, setTraceOpen] = useState(false)
  const [rawOpen, setRawOpen] = useState(false)
  const copy = getResultsCopy(language)

  if (!selectedRow) {
    return (
      <section
        aria-labelledby="explanation-panel-heading"
        className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:p-6 dark:border-[#24322D] dark:bg-[#131C19]"
      >
        <div className="flex items-start gap-3">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] dark:bg-[#12221C]">
            <BookOpenIcon className="h-4 w-4" />
          </div>
          <div>
            <p className="font-mono text-[11px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#70D0A8]">
              {copy.resultExplanation}
            </p>
            <h2
              id="explanation-panel-heading"
              className="font-display mt-0.5 text-base font-semibold text-[#141817] dark:text-[#F2F5F3]"
            >
              {copy.noParameterSelected}
            </h2>
          </div>
        </div>
        <p className="mt-4 text-sm leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
          {copy.noRowsDetected}
        </p>
      </section>
    )
  }

  const xai = parameterExplanation?.xai || parameterXai || null
  const medicalEducation = parameterExplanation?.medical_education || null
  const medicalEducationSources =
    medicalEducation?.sources?.length > 0
      ? medicalEducation.sources
      : xai?.medical_education_sources || []
  const translatedEducation =
    parameterExplanation?.medical_education_translation || null
  const translationComplete = isParameterExplanationLocalized(
    language,
    parameterExplanation
  )
  const activeStatus =
    parameterExplanation?.status || xai?.classification || null
  const statusBadge = activeStatus
    ? EXPLANATION_STATUS_BADGES[activeStatus] || EXPLANATION_STATUS_BADGES.uncertain
    : null
  const statusLabel = statusBadge
    ? copy[statusBadge.labelKey] || copy.needsContext
    : null

  const extractionStatusText =
    selectedRow.statusVariant === 'partial' && selectedRow.missingFields?.length > 0
      ? `${copy.partial} (${selectedRow.missingFields
          .map((field) => copy.missingFieldLabels[field] || copy.unknownMetadataField)
          .join(', ')})`
      : selectedRow.statusVariant
        ? copy.extractionStatusLabels[selectedRow.statusVariant] ||
          copy.extractionStatusLabels.failed
        : copy.complete

  const calc = xai?.calculation || null
  const hasBoundaryMath = Boolean(
    calc && calc.compared_boundary && calc.compared_boundary !== 'unavailable'
  )
  const educationText = (key, fallback) =>
    language === 'en'
      ? fallback
      : translationComplete
        ? translatedEducation?.[key] || ''
        : ''
  const educationList = (key, fallback = []) =>
    getMedicalEducationList(
      language,
      translationComplete,
      translatedEducation,
      key,
      fallback
    )
  const associationGroups = medicalEducation
    ? [
        {
          title: copy.possibleLowerAssociations,
          associations: medicalEducation.possible_lower_associations || [],
          translations: educationList(
            'possible_lower_associations',
            (medicalEducation.possible_lower_associations || []).map(
              (association) => association.statement
            )
          ),
        },
        {
          title: copy.possibleHigherAssociations,
          associations: medicalEducation.possible_higher_associations || [],
          translations: educationList(
            'possible_higher_associations',
            (medicalEducation.possible_higher_associations || []).map(
              (association) => association.statement
            )
          ),
        },
        {
          title: copy.symptoms,
          associations: medicalEducation.associated_symptoms || [],
          translations: educationList(
            'associated_symptoms',
            (medicalEducation.associated_symptoms || []).map(
              (association) => association.statement
            )
          ),
        },
      ].filter((group) => group.associations.length > 0)
    : []
  const influencingFactors = medicalEducation
    ? educationList(
        'influencing_factors',
        medicalEducation.influencing_factors || []
      )
    : []
  const thresholdContexts = medicalEducation
    ? educationList(
        'threshold_contexts',
        (medicalEducation.thresholds || []).map(
          (threshold) => threshold.population_context
        )
      )
    : []
  const sourceContexts = medicalEducation
    ? educationList(
        'source_contexts',
        (medicalEducation.sources || []).map((source) =>
          [source.section, source.population_context]
            .filter(Boolean)
            .join(' · ')
        )
      )
    : []
  const evidenceStatusLabel = {
    verified: copy.evidenceVerified,
    partially_verified: copy.evidencePartial,
    unavailable: copy.evidenceNotVerified,
  }[medicalEducation?.verification_status] || copy.evidenceNotVerified

  return (
    <section
      aria-labelledby="explanation-panel-heading"
      className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:p-6 lg:sticky lg:top-20 dark:border-[#24322D] dark:bg-[#131C19]"
    >
      {/* 1. Parameter Overview Header */}
      <div className="flex items-start justify-between gap-3 border-b border-[#EFECE5] pb-4 dark:border-[#222F2A]">
        <div className="min-w-0">
          <p className="font-mono text-[11px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#70D0A8]">
            {isTemplate ? copy.previewExplanation : copy.resultExplanation}
          </p>
          <h2
            id="explanation-panel-heading"
            className="font-display mt-0.5 text-lg font-semibold break-words text-[#141817] dark:text-[#F2F5F3]"
          >
            {selectedRow.parameter}
          </h2>
          {!isTemplate &&
            selectedRow.normalizedParameter &&
            selectedRow.normalizedParameter.toLowerCase() !==
              selectedRow.parameter.toLowerCase() && (
              <p className="mt-0.5 text-xs text-[#626B65] dark:text-[#A5B0AA]">
                {copy.standardizedAs}: {selectedRow.normalizedParameter}
              </p>
            )}
        </div>
        {!isTemplate && statusBadge && (
          <span
            className={[
              'shrink-0 rounded-full border px-2.5 py-0.5 font-mono text-[11px] font-medium whitespace-nowrap',
              statusBadge.classes,
            ].join(' ')}
          >
            {statusLabel}
          </span>
        )}
      </div>

      {/* 2. Observed Result + Visual Range Indicator */}
      <div className="mt-4 rounded-xl border border-[#E3DFD6] bg-[#F7F5F0] p-4 dark:border-[#24322D] dark:bg-[#0E1513]">
        <div className="flex flex-wrap items-baseline justify-between gap-2">
          <div>
            <p className="text-[11px] font-medium text-[#626B65] dark:text-[#A5B0AA]">
              {copy.observedValue}
            </p>
            <p
              className={[
                'mt-0.5 font-mono text-2xl font-semibold tracking-tight',
                selectedRow.isMissingValue
                  ? 'text-base text-[#929B94] italic dark:text-[#8E9994]'
                  : selectedRow.isAbnormal
                    ? 'text-[#B94A4A] dark:text-[#F39C9C]'
                    : 'text-[#141817] dark:text-[#F2F5F3]',
              ].join(' ')}
            >
              {(() => {
                if (selectedRow.isMissingValue) return selectedRow.value
                const parts = formatValueUnitParts(
                  selectedRow.value,
                  selectedRow.unit
                )
                return (
                  <>
                    <span>{parts.valueText}</span>
                    {parts.unitText ? (
                      <>
                        {parts.separator}
                        <span
                          className={[
                            parts.separator ? 'ml-0.5' : 'ml-0.5',
                            'text-sm font-normal text-[#59615E] dark:text-[#B4BEB9]',
                          ].join(' ')}
                        >
                          {parts.unitText}
                        </span>
                      </>
                    ) : null}
                  </>
                )
              })()}
            </p>
          </div>
          {selectedRow.resultFlag && (
            <span className="inline-flex rounded-full border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-2.5 py-0.5 font-mono text-xs font-semibold text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]">
              {copy.labFlag}: {formatSourceFlag(language, selectedRow.resultFlag)}
            </span>
          )}
        </div>

        <dl className="mt-3 grid grid-cols-2 gap-3 border-t border-[#E3DFD6] pt-3 text-xs dark:border-[#222F2A]">
          <div>
            <dt className="text-[11px] text-[#626B65] dark:text-[#A5B0AA]">{copy.printedInterval}</dt>
            <dd className="mt-0.5 font-mono font-medium break-words text-[#141817] dark:text-[#F2F5F3]">
              {selectedRow.referenceRange}
            </dd>
          </div>
          <div>
            <dt className="text-[11px] text-[#626B65] dark:text-[#A5B0AA]">{copy.completeness}</dt>
            <dd className="mt-0.5 font-medium text-[#141817] dark:text-[#F2F5F3]">
              {extractionStatusText}
            </dd>
          </div>
        </dl>

        {!isTemplate && xai && (
          <VisualRangeGauge
            indicator={xai.range_indicator}
            referenceRange={selectedRow.referenceRange}
            unit={selectedRow.unit}
            language={language}
            statusLabel={statusLabel}
          />
        )}
      </div>

      {!isTemplate && parameterExplanation && (
        <div
          data-testid="citizen-explanation"
          className="mt-4 space-y-3 rounded-xl border border-[#4D9E7A]/30 bg-[#F4FAF7] p-4 dark:border-[#4D9E7A]/35 dark:bg-[#12221C]"
        >
          <div>
            <p className="font-mono text-[10px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#8CE7C0]">
              {copy.level2Heading}
            </p>
            {translationComplete ? (
              <div className="mt-1.5 space-y-2.5">
                <p className="text-sm leading-relaxed text-[#141817] dark:text-[#F2F5F3]">
                  {parameterExplanation.level_2_report ||
                    parameterExplanation.simple_explanation}
                </p>

                {parameterExplanation.level_2_report &&
                  hasDistinctProse(
                    parameterExplanation.level_2_report,
                    parameterExplanation.simple_explanation
                  ) && (
                    <p className="text-xs leading-relaxed text-[#59615E] sm:text-sm dark:text-[#C5D1CB]">
                      {parameterExplanation.simple_explanation}
                    </p>
                  )}

                {hasDistinctProse(
                  parameterExplanation.level_2_report ||
                    parameterExplanation.simple_explanation,
                  parameterExplanation.personalized_summary
                ) && (
                  <p className="border-t border-[#4D9E7A]/15 pt-2 text-xs leading-relaxed text-[#59615E] sm:text-sm dark:border-[#4D9E7A]/25 dark:text-[#C5D1CB]">
                    <strong className="text-[#141817] dark:text-[#F2F5F3]">
                      {copy.personalizedSummary}:
                    </strong>{' '}
                    {parameterExplanation.personalized_summary}
                  </p>
                )}

                {parameterExplanation.unit_explanation && (
                  <div className="rounded-lg border border-[#E3DFD6] bg-white/90 px-3 py-2 text-xs leading-relaxed text-[#59615E] dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#C5D1CB]">
                    <span className="font-mono text-[10px] font-semibold tracking-wide text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                      {copy.unitExplainedLabel}:
                    </span>{' '}
                    {parameterExplanation.unit_explanation}
                  </div>
                )}

                {parameterExplanation.related_context_summary &&
                  hasDistinctProse(
                    parameterExplanation.level_2_report ||
                      parameterExplanation.simple_explanation,
                    parameterExplanation.related_context_summary
                  ) && (
                    <div className="rounded-lg border border-[#E3DFD6] bg-white/90 px-3 py-2 text-xs leading-relaxed text-[#59615E] dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#C5D1CB]">
                      <span className="font-mono text-[10px] font-semibold tracking-wide text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                        {copy.connectedResultsLabel}:
                      </span>{' '}
                      {parameterExplanation.related_context_summary}
                    </div>
                  )}

                {parameterExplanation.level_1_simple &&
                  hasDistinctProse(
                    parameterExplanation.level_2_report ||
                      parameterExplanation.simple_explanation,
                    parameterExplanation.level_1_simple
                  ) && (
                    <div className="rounded-lg border border-[#4D9E7A]/25 bg-white/85 p-3 dark:border-[#4D9E7A]/30 dark:bg-[#0F1B17]">
                      <p className="font-mono text-[10px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                        {copy.level1Heading}
                      </p>
                      <p className="mt-1 text-xs leading-relaxed text-[#141817] sm:text-sm dark:text-[#F2F5F3]">
                        {parameterExplanation.level_1_simple}
                      </p>
                    </div>
                  )}
              </div>
            ) : (
              <p
                role="status"
                className="mt-2 rounded-md bg-[#FFF8E8] p-2 text-xs leading-relaxed text-[#76551F] dark:bg-[#241E12] dark:text-[#F0C27B]"
              >
                {copy.translationUnavailable}
              </p>
            )}
          </div>
        </div>
      )}

      {isTemplate ? (
        <div className="mt-4 rounded-xl border border-[#E3DFD6] bg-[#F7F5F0] p-4 text-sm leading-relaxed text-[#59615E] dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#B4BEB9]">
          <h3 className="font-semibold text-[#141817] dark:text-[#F2F5F3]">{copy.plainMeaning}</h3>
          <p className="mt-1">{selectedRow.explanationTemplate}</p>
          <p className="mt-2 text-xs">{selectedRow.rangeContextTemplate}</p>
        </div>
      ) : (
        <div className="mt-4 space-y-4">
          {/* Flag conflict callout if source flag disagrees with numeric range */}
          {xai?.flag_conflict && (
            <div
              role="note"
              className="rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 p-3 text-xs text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
            >
              <div className="flex items-center gap-1.5 font-semibold text-[#B94A4A] dark:text-[#F39C9C]">
                <AlertCircleIcon className="h-3.5 w-3.5" />
                <span>{copy.sourceFlagConflict}</span>
              </div>
              <p className="mt-1 text-[#59615E] dark:text-[#B4BEB9]">
                {copy.flagConflictBody}{' '}
                <strong>
                  {formatSourceFlag(language, selectedRow.resultFlag)}
                </strong>{' '}
                · <code>{selectedRow.referenceRange}</code>
              </p>
            </div>
          )}

          {/* 3 & 4. Why Classified + Step-by-Step Calculation (Instant Deterministic Layer 1) */}
          {xai && (
            <details className="rounded-xl border border-[#E3DFD6] bg-[#FAF9F6] p-4 dark:border-[#24322D] dark:bg-[#101815]">
              <summary className="flex cursor-pointer items-center justify-between gap-2 text-sm font-semibold text-[#2E7458] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#8CE7C0]">
                {copy.technicalEvidence}
                <ChevronDownIcon className="h-4 w-4 shrink-0" />
              </summary>
              <div className="mt-3">
              <div className="flex items-center justify-between gap-2">
                <h3 className="font-mono text-[11px] font-semibold tracking-wide text-[#141817] uppercase dark:text-[#F2F5F3]">
                  {copy.xaiReason}
                </h3>
                <span className="rounded-full border border-[#D5CFC2] bg-white px-2 py-0.5 font-mono text-[10px] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {copy.deterministicMath}
                </span>
              </div>

              <p className="mt-2 text-xs leading-relaxed font-medium text-[#141817] sm:text-sm dark:text-[#F2F5F3]">
                {language === 'en'
                  ? xai.why_classified_summary
                  : formatXaiSummary(language, xai.classification, {
                      parameter: selectedRow.parameter,
                      result: selectedRow.isMissingValue
                        ? copy.missingInReport
                        : formatValueWithUnit(
                            selectedRow.value,
                            selectedRow.unit
                          ),
                      interval: selectedRow.referenceRange,
                      flag: formatSourceFlag(
                        language,
                        selectedRow.resultFlag || copy.sourceFlagNone
                      ),
                    })}
              </p>

              {hasBoundaryMath && (
                <div className="mt-3 space-y-2.5">
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div className="rounded-lg border border-[#E3DFD6] bg-white p-2.5 dark:border-[#24322D] dark:bg-[#131C19]">
                      <p className="text-[10px] font-medium text-[#626B65] uppercase dark:text-[#A5B0AA]">
                        {calc.compared_boundary === 'lower_limit'
                          ? copy.lowerLimit
                          : calc.compared_boundary === 'upper_limit'
                            ? copy.upperLimit
                            : calc.compared_boundary === 'both_limits'
                              ? copy.printedInterval
                              : copy.thresholds}
                      </p>
                      <p className="mt-0.5 font-mono text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                        {formatValueWithUnit(calc.limit_value, calc.unit)}
                      </p>
                    </div>
                    <div className="rounded-lg border border-[#E3DFD6] bg-white p-2.5 dark:border-[#24322D] dark:bg-[#131C19]">
                      <p className="text-[10px] font-medium text-[#626B65] uppercase dark:text-[#A5B0AA]">
                        {copy.observedValue}
                      </p>
                      <p className="mt-0.5 font-mono text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                        {formatValueWithUnit(calc.observed_value, calc.unit)}
                      </p>
                    </div>
                    {activeStatus === 'within_range' &&
                    (calc.boundary_margin_label || calc.boundary_margin) ? (
                      <div className="col-span-2 rounded-lg border border-[#E3DFD6] bg-white p-2.5 dark:border-[#24322D] dark:bg-[#131C19]">
                        <p className="text-[10px] font-medium text-[#626B65] uppercase dark:text-[#A5B0AA]">
                          {copy.boundaryMargin}
                        </p>
                        <p className="mt-0.5 font-mono text-sm font-semibold text-[#2E7458] dark:text-[#8CE7C0]">
                          {formatBoundaryMarginLabel(language, calc)}
                        </p>
                      </div>
                    ) : (
                      calc.compared_boundary !== 'both_limits' &&
                      calc.difference != null && (
                        <>
                          <div className="rounded-lg border border-[#E3DFD6] bg-white p-2.5 dark:border-[#24322D] dark:bg-[#131C19]">
                            <p className="text-[10px] font-medium text-[#626B65] uppercase dark:text-[#A5B0AA]">
                              {copy.difference}
                            </p>
                            <p className="mt-0.5 font-mono text-sm font-semibold text-[#B94A4A] dark:text-[#F39C9C]">
                              {formatValueWithUnit(calc.difference, calc.unit)}
                            </p>
                          </div>
                          <div className="rounded-lg border border-[#E3DFD6] bg-white p-2.5 dark:border-[#24322D] dark:bg-[#131C19]">
                            <p className="text-[10px] font-medium text-[#626B65] uppercase dark:text-[#A5B0AA]">
                              {copy.deviation}
                            </p>
                            <p className="mt-0.5 font-mono text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                              {calc.percentage_deviation_label ||
                                copy.notApplicableZeroLimit}
                            </p>
                          </div>
                        </>
                      )
                    )}
                  </div>

                  {calc.formula && (
                    <p className="rounded-lg border border-[#E3DFD6] bg-white px-3 py-2 font-mono text-[11px] break-words text-[#2E7458] dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#8CE7C0]">
                      {copy.calculation}: {formatXaiCalculation(language, calc.formula)}
                    </p>
                  )}
                </div>
              )}

              {/* Step-by-step trace bullets */}
              {language === 'en' && calc?.step_by_step?.length > 0 && (
                <ol className="mt-3 list-decimal space-y-1 pl-4 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                  {calc.step_by_step.map((step) => (
                    <li key={step}>{step}</li>
                  ))}
                </ol>
              )}
              </div>
            </details>
          )}

          {/* 5. Evidence Supporting the Conclusion */}
          {xai?.evidence?.length > 0 && (
            <details className="rounded-xl border border-[#E3DFD6] bg-white p-4 dark:border-[#24322D] dark:bg-[#101815]">
              <summary className="cursor-pointer font-mono text-[11px] font-semibold tracking-wide text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                {copy.evidenceSupporting}
              </summary>
              <dl className="mt-2.5 divide-y divide-[#EFECE5] text-xs dark:divide-[#222F2A]">
                {xai.evidence.map((ev) => {
                  const localizedEvidence = formatXaiEvidenceItem(
                    language,
                    ev,
                    xai
                  )
                  return (
                    <div
                      key={ev.label}
                      className="flex flex-wrap items-baseline justify-between gap-2 py-1.5 first:pt-0 last:pb-0"
                    >
                      <dt className="text-[#626B65] dark:text-[#A5B0AA]">
                        {localizedEvidence.label}
                      </dt>
                      <dd className="font-mono font-medium break-words text-right text-[#141817] dark:text-[#F2F5F3]">
                        {localizedEvidence.value}
                      </dd>
                    </div>
                  )
                })}
              </dl>
            </details>
          )}

          {/* 6. Educational Significance (Layer 2 Progressive AI + Deterministic Fallback) */}
          <div className="rounded-xl border border-[#4D9E7A]/30 bg-[#F4FAF7] p-4 dark:border-[#4D9E7A]/35 dark:bg-[#12221C]">
            <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#4D9E7A]/15 pb-2.5 dark:border-[#4D9E7A]/25">
              <h3 className="font-mono text-[11px] font-semibold tracking-wide text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                {copy.testContext}
              </h3>
              {explanationMeta?.badgeText && (
                <span
                  className={[
                    'rounded-full border px-2 py-0.5 font-mono text-[10px] font-medium',
                    explanationMeta.isFallback
                      ? 'border-[#DCA45A]/55 bg-[#EFECE5] text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#1E1A14] dark:text-[#F0C27B]'
                      : 'border-[#4D9E7A]/35 bg-white text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#18221E] dark:text-[#8CE7C0]',
                  ].join(' ')}
                >
                  {explanationMeta.badgeText}
                </span>
              )}
            </div>

            {loadingExplanation && !parameterExplanation ? (
              <div className="mt-3 flex items-center gap-2.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                <span
                  aria-hidden="true"
                  className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-[#2E7458]/25 border-t-[#2E7458] dark:border-[#70D0A8]/25 dark:border-t-[#70D0A8]"
                />
                <span>
                  {copy.loadingEducation}
                </span>
              </div>
            ) : explanationError && !parameterExplanation ? (
              <div className="mt-3 space-y-2 text-xs">
                <p className="font-medium text-[#B94A4A] dark:text-[#F39C9C]">
                  {copy.generationFailed} ({explanationError})
                </p>
                {medicalEducationSources.length > 0 ? (
                  <div className="rounded-lg border border-[#E3DFD6] bg-white p-3 dark:border-[#24322D] dark:bg-[#131C19]">
                    <p className="font-semibold text-[#2E7458] dark:text-[#8CE7C0]">
                      {copy.verifiedSources}
                    </p>
                    <ul className="mt-2 space-y-2">
                      {medicalEducationSources.map((source) => (
                        <li key={source.url} className="min-w-0">
                          <a
                            href={source.url}
                            target="_blank"
                            rel="noreferrer"
                            className="font-medium text-[#2E7458] underline dark:text-[#70D0A8]"
                          >
                            {source.title}
                          </a>
                          <span className="block break-all text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                            {source.url}
                          </span>
                          {source.population_context && (
                            <span className="mt-1 block text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                              {copy.population}: {source.population_context}
                            </span>
                          )}
                          {source.publication_or_update?.match(
                            /\d{4}-\d{2}-\d{2}/
                          )?.[0] && (
                            <span className="block text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                              {copy.updated}:{' '}
                              {
                                source.publication_or_update.match(
                                  /\d{4}-\d{2}-\d{2}/
                                )[0]
                              }
                            </span>
                          )}
                        </li>
                      ))}
                    </ul>
                  </div>
                ) : (
                  <p className="dark:text-[#B4BEB9]">{copy.sourceUnavailable}</p>
                )}
                {onRetryExplanation && (
                  <button
                    type="button"
                    onClick={onRetryExplanation}
                    className="inline-flex items-center gap-1.5 rounded-full border border-[#D46A6A]/55 bg-white px-3 py-1 font-medium text-[#141817] hover:bg-[#FFFBFB] dark:border-[#E17B7B]/50 dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:bg-[#231618]"
                  >
                    <RefreshIcon className="h-3 w-3" />
                    {copy.retryExplanation}
                  </button>
                )}
              </div>
            ) : parameterExplanation && translationComplete ? (
              <div className="mt-3 space-y-3 text-xs leading-relaxed sm:text-sm">
                <div>
                  <p className="font-mono text-[10px] font-semibold tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
                    {copy.whatMeasures}
                  </p>
                  <p className="mt-0.5 text-[#141817] dark:text-[#F2F5F3]">
                    {educationText('purpose', parameterExplanation.what_it_measures)}
                  </p>
                  {(medicalEducation?.specimen_context || selectedRow?.specimenContext) && (
                    <p className="mt-1 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                      <span className="font-medium">{copy.testSpecimen}:</span>{' '}
                      {copy.specimenContextLabels[
                        medicalEducation?.specimen_context || selectedRow.specimenContext
                      ] || copy.specimenContextLabels.unknown}
                    </p>
                  )}
                </div>
                {(medicalEducation?.why_tested ||
                  parameterExplanation.educational_significance) && (
                  <div>
                    <p className="font-mono text-[10px] font-semibold tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
                      {copy.whyTested}
                    </p>
                    <p className="mt-0.5 text-[#59615E] dark:text-[#C5D1CB]">
                      {educationText(
                        'why_tested',
                        medicalEducation?.why_tested ||
                          parameterExplanation.educational_significance
                      )}
                    </p>
                  </div>
                )}
                {medicalEducation ? (
                  <details className="rounded-lg border border-[#E3DFD6] bg-white dark:border-[#24322D] dark:bg-[#131C19]">
                    <summary className="cursor-pointer px-3 py-2.5 text-xs font-semibold text-[#2E7458] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#8CE7C0]">
                      {copy.level3Heading} · {copy.possibleMeanings}
                    </summary>
                    <div className="space-y-3 border-t border-[#EFECE5] p-3 text-xs leading-relaxed text-[#59615E] dark:border-[#222F2A] dark:text-[#C5D1CB]">
                      {parameterExplanation.level_3_scientific && (
                        <div className="rounded-md border border-[#4D9E7A]/25 bg-[#F4FAF7]/70 p-2.5 text-[#141817] dark:border-[#4D9E7A]/30 dark:bg-[#12221C] dark:text-[#F2F5F3]">
                          <p className="font-mono text-[10px] font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#8CE7C0]">
                            {copy.physiologyMechanismLabel}
                          </p>
                          <p className="mt-1">
                            {parameterExplanation.level_3_scientific}
                          </p>
                        </div>
                      )}
                      <p className="rounded-md bg-[#F7F5F0] p-2 text-[#141817] dark:bg-[#0E1513] dark:text-[#F2F5F3]">
                        {evidenceStatusLabel}
                      </p>
                      <p>
                        <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.whyTested}:</strong>{' '}
                        {educationText('why_tested', medicalEducation.why_tested)}
                      </p>
                      <p>
                        <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.lowerLevels}:</strong>{' '}
                        {educationText('lower_levels', medicalEducation.lower_levels)}
                      </p>
                      <p>
                        <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.higherLevels}:</strong>{' '}
                        {educationText('higher_levels', medicalEducation.higher_levels)}
                      </p>
                      {influencingFactors.length > 0 && (
                        <p>
                          <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.factors}:</strong>{' '}
                          {influencingFactors.join(', ')}.
                        </p>
                      )}
                      {(medicalEducation.thresholds?.length || 0) > 0 && (
                        <div>
                          <p className="font-semibold text-[#141817] dark:text-[#F2F5F3]">{copy.thresholds}</p>
                          <ul className="mt-1 list-disc space-y-1 pl-4">
                            {medicalEducation.thresholds.map((threshold, index) => (
                              <li key={`${threshold.label}-${threshold.value}-${threshold.population_context}`}>
                                {thresholdContexts[index]}:{' '}
                                <span className="font-mono">
                                  {formatValueWithUnit(
                                    threshold.value,
                                    threshold.unit
                                  )}
                                </span>
                                {' '}(
                                {copy.thresholdTypeLabels[threshold.threshold_type] ||
                                  copy.thresholdTypeLabels.other}
                                ).{' '}
                                <a
                                  href={threshold.source_url}
                                  target="_blank"
                                  rel="noreferrer"
                                  className="font-medium text-[#2E7458] underline dark:text-[#70D0A8]"
                                >
                                  {threshold.source_title}
                                </a>
                                {threshold.publication_or_update
                                  ? ` · ${threshold.publication_or_update}`
                                  : ''}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                      {associationGroups.map((group) => (
                        <div key={group.title}>
                          <h4 className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                            {group.title}
                          </h4>
                          <ul className="mt-1 list-disc space-y-2 pl-4">
                            {group.associations.map((association, index) => (
                              <li key={`${association.statement}-${index}`}>
                                <p>
                                  {group.translations[index]}
                                </p>
                                {association.sources.length > 0 && (
                                  <p className="mt-0.5">
                                    {association.sources.map((source) => (
                                      <a
                                        key={source.url}
                                        href={source.url}
                                        target="_blank"
                                        rel="noreferrer"
                                        className="font-medium text-[#2E7458] underline dark:text-[#70D0A8]"
                                      >
                                        {source.title}
                                      </a>
                                    ))}
                                  </p>
                                )}
                              </li>
                            ))}
                          </ul>
                        </div>
                      ))}
                      <p className="rounded-md bg-[#F7F5F0] p-2 text-[#141817] dark:bg-[#0E1513] dark:text-[#F2F5F3]">
                        <strong>{copy.cannotEstablish}: </strong>
                        {educationText(
                          'cannot_establish',
                          medicalEducation.cannot_establish
                        )}
                      </p>
                      {(medicalEducation.sources?.length || 0) > 0 ? (
                        <div className="border-t border-[#EFECE5] pt-2 dark:border-[#222F2A]">
                          <h4 className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                            {copy.verifiedSources}
                          </h4>
                          <ul className="mt-1 space-y-2">
                            {medicalEducation.sources.map((source, index) => (
                            <li key={source.url} className="min-w-0">
                              <a
                                href={source.url}
                                target="_blank"
                                rel="noreferrer"
                                className="font-medium text-[#2E7458] underline dark:text-[#70D0A8]"
                              >
                                {source.title}
                              </a>
                              <span className="block break-all text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                                {source.url}
                              </span>
                              {sourceContexts[index] && (
                                <span className="block text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                                  {sourceContexts[index]}
                                </span>
                              )}
                              <span className="block text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                                {source.publication_or_update?.match(
                                  /\d{4}-\d{2}-\d{2}/
                                )?.[0]
                                  ? `${copy.updated}: ${source.publication_or_update.match(/\d{4}-\d{2}-\d{2}/)[0]}`
                                  : ''}
                              </span>
                            </li>
                            ))}
                          </ul>
                        </div>
                      ) : (
                        <p>{copy.sourceUnavailable}</p>
                      )}
                    </div>
                  </details>
                ) : (
                  <p className="rounded-lg border border-[#E3DFD6] bg-white p-3 text-xs text-[#76551F] dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#F0C27B]">
                    {copy.sourceUnavailable}
                  </p>
                )}
                {parameterExplanation.what_this_does_not_tell_us && (
                  <div className="rounded-lg border border-[#4D9E7A]/20 bg-white/80 p-2.5 dark:border-[#4D9E7A]/30 dark:bg-[#131C19]">
                    <p className="font-mono text-[10px] font-semibold tracking-wider text-[#626B65] uppercase dark:text-[#A5B0AA]">
                      {copy.cannotEstablish}
                    </p>
                    <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#C5D1CB]">
                      {parameterExplanation.what_this_does_not_tell_us}
                    </p>
                  </div>
                )}
              </div>
            ) : parameterExplanation ? (
              <div className="mt-3 space-y-2 rounded-lg border border-[#E3DFD6] bg-white p-3 text-xs dark:border-[#24322D] dark:bg-[#131C19]">
                <p role="status" className="text-[#76551F] dark:text-[#F0C27B]">
                  {copy.translationUnavailable}
                </p>
                {(medicalEducation?.sources?.length || 0) > 0 ? (
                  <ul className="space-y-2">
                    {medicalEducation.sources.map((source) => (
                      <li key={source.url} className="min-w-0">
                        <a
                          href={source.url}
                          target="_blank"
                          rel="noreferrer"
                          className="font-medium text-[#2E7458] underline dark:text-[#70D0A8]"
                        >
                          {source.title}
                        </a>
                        <span className="block break-all text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                          {source.url}
                        </span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="dark:text-[#B4BEB9]">{copy.sourceUnavailable}</p>
                )}
              </div>
            ) : null}
          </div>

          {/* 7. Related Co-Occurring Report Parameters */}
          {xai?.related_parameters?.length > 0 && (
            <div className="rounded-xl border border-[#E3DFD6] bg-white p-4 dark:border-[#24322D] dark:bg-[#101815]">
              <div className="flex items-center justify-between gap-2">
                <h3 className="font-mono text-[11px] font-semibold tracking-wide text-[#141817] uppercase dark:text-[#F2F5F3]">
                  {copy.relatedParameters}
                </h3>
                <span className="font-mono text-[10px] text-[#626B65] dark:text-[#A5B0AA]">
                  {copy.parameterGroupLabels[xai.related_parameters[0].group] ||
                    copy.otherParameterGroup}
                </span>
              </div>
              <p className="mt-1 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                {copy.alongside}
              </p>
              <div className="mt-2.5 flex flex-wrap gap-1.5">
                {xai.related_parameters.map((rp) => (
                  <button
                    key={rp.parameter}
                    type="button"
                    onClick={() => onSelectParameterByName?.(rp.parameter)}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-1 text-left text-[11px] text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
                  >
                    <span className="font-medium">{rp.parameter}:</span>
                    <span className="font-mono font-semibold">
                      {rp.value != null
                        ? formatValueWithUnit(rp.value, rp.unit)
                        : hasDisplayableUnit(rp.unit)
                          ? `${copy.blankInReport} (${rp.unit})`
                          : copy.blankInReport}
                    </span>
                    {rp.result_flag && (
                      <span className="font-mono text-[10px] font-semibold text-[#B94A4A] dark:text-[#F39C9C]">
                        ({formatSourceFlag(language, rp.result_flag)})
                      </span>
                    )}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* 8. Limitations & Uncertainty */}
          {((language === 'en' && (xai?.limitations?.length || 0) > 0) ||
            (translationComplete &&
              (parameterExplanation?.limitations?.length || 0) > 0)) && (
            <div className="rounded-xl border border-[#DCA45A]/50 bg-[#EFECE5] p-3 text-xs text-[#171C19] dark:border-[#DCA45A]/45 dark:bg-[#1E1A14] dark:text-[#F2F5F3]">
              <div className="flex items-center gap-1.5 font-semibold text-[#8E601D] dark:text-[#F0C27B]">
                <AlertCircleIcon className="h-3.5 w-3.5" />
                <span>{copy.limitations}</span>
              </div>
              <ul className="mt-1 list-disc space-y-1 pl-4 text-[#626B65] dark:text-[#C5BDB0]">
                {Array.from(
                  new Set([
                    ...(language === 'en' ? xai?.limitations || [] : []),
                    ...(translationComplete
                      ? parameterExplanation?.limitations || []
                      : []),
                  ])
                ).map((lim) => (
                  <li key={lim}>{lim}</li>
                ))}
              </ul>
            </div>
          )}

          {/* 9. Expandable Deterministic Reasoning Trace + Source Provenance */}
          <div className="space-y-2 border-t border-[#EFECE5] pt-3 dark:border-[#222F2A]">
            {language === 'en' && xai?.reasoning_trace && (
              <div>
                <button
                  type="button"
                  aria-expanded={traceOpen}
                  onClick={() => setTraceOpen((prev) => !prev)}
                  className="flex w-full items-center justify-between gap-2 text-left font-mono text-[11px] font-medium text-[#2E7458] hover:text-[#141817] focus:outline-none focus-visible:underline dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
                >
                  <span>{copy.reasoningTrace}</span>
                  <ChevronDownIcon
                    className={[
                      'h-3.5 w-3.5 transition-transform duration-150',
                      traceOpen ? 'rotate-180' : '',
                    ].join(' ')}
                  />
                </button>
                {traceOpen && (
                  <div className="mt-2 space-y-1.5 rounded-lg border border-[#E3DFD6] bg-[#FAF9F6] p-3 text-[11px] text-[#59615E] dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#B4BEB9]">
                    <p>
                      <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.ruleApplied}:</strong>{' '}
                      {formatXaiAppliedRule(
                        language,
                        xai.reasoning_trace.applied_rule
                      )}
                    </p>
                    <p>
                      <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.inputs}:</strong>{' '}
                      <span className="font-mono">
                        {xai.reasoning_trace.input_evidence
                          .map((item) =>
                            formatXaiInputEvidence(language, item)
                          )
                          .join(' | ')}
                      </span>
                    </p>
                    <p>
                      <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.math}:</strong>{' '}
                      <span className="font-mono">
                        {formatXaiCalculation(
                          language,
                          xai.reasoning_trace.mathematical_calculation
                        )}
                      </span>
                    </p>
                    <p>
                      <strong className="text-[#141817] dark:text-[#F2F5F3]">{copy.outcome}:</strong>{' '}
                      <span className="font-mono">
                        {formatXaiClassification(
                          language,
                          xai.reasoning_trace.classification_outcome
                        )}
                      </span>
                    </p>
                  </div>
                )}
              </div>
            )}

            <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-[#626B65] dark:text-[#A5B0AA]">
              <span className="font-mono text-[11px]">
                {[
                  selectedRow.locationLabel
                    ? `${copy.source}: ${formatSourceLocation(selectedRow.locationLabel, language)}`
                    : null,
                  selectedRow.confidence
                    ? `${copy.confidence}: ${
                        language === 'en'
                          ? selectedRow.confidence
                          : copy.confidenceLevels[selectedRow.confidence] ||
                            copy.confidenceLevels.unknown
                      }`
                    : null,
                ]
                  .filter(Boolean)
                  .join(' · ')}
              </span>
              {selectedRow.rawText && (
                <button
                  type="button"
                  aria-expanded={rawOpen}
                  onClick={() => setRawOpen((prev) => !prev)}
                  className="inline-flex items-center gap-1 font-mono text-[11px] font-medium text-[#2E7458] hover:text-[#141817] focus:outline-none focus-visible:underline dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
                >
                  <span>
                    {rawOpen ? copy.hideSourceText : copy.originalSourceText}
                  </span>
                  <ChevronDownIcon
                    className={[
                      'h-3.5 w-3.5 transition-transform duration-150',
                      rawOpen ? 'rotate-180' : '',
                    ].join(' ')}
                  />
                </button>
              )}
            </div>

            {rawOpen && selectedRow.rawText && (
              <p className="rounded-lg border border-[#E3DFD6] bg-[#F7F5F0] px-3 py-2 font-mono text-xs break-words text-[#141817] dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#F2F5F3]">
                {selectedRow.rawText}
              </p>
            )}
          </div>
        </div>
      )}

      <p className="mt-4 text-[11px] leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
        {copy.resultsFooter}
      </p>
    </section>
  )
}
