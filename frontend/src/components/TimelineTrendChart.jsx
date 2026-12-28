import { useId, useMemo, useState } from 'react'
import { computeTimelineChartGeometry } from '../utils/timelineHelpers.js'
import { formatUnitToken, formatValueWithUnit } from '../utils/unitFormatting.js'
import {
  AlertCircleIcon,
  CheckCircleIcon,
  InfoCircleIcon,
  RefreshIcon,
} from './Icons.jsx'

export default function TimelineTrendChart({
  comparison,
  parameters = [],
  onSelectParameter,
  onResetSelection,
  copy,
  formatCopy,
}) {
  const [hoveredIndex, setHoveredIndex] = useState(null)
  const [pinnedIndex, setPinnedIndex] = useState(null)
  const gradientId = useId()

  const geometry = useMemo(
    () => computeTimelineChartGeometry(comparison),
    [comparison]
  )

  if (!comparison) return null

  const fallbackIndex =
    geometry.points.length > 0 ? geometry.points.length - 1 : null
  const activeIdx =
    hoveredIndex !== null && geometry.points[hoveredIndex]
      ? hoveredIndex
      : pinnedIndex !== null && geometry.points[pinnedIndex]
        ? pinnedIndex
        : fallbackIndex

  const activePoint =
    activeIdx !== null ? geometry.points[activeIdx] : null

  const missingOrUnverifiedCount = (comparison.observations || []).filter(
    (obs) => obs.missing_in_report || !obs.is_plottable
  ).length

  const reportIntervals = (comparison.observations || []).filter(
    (obs) => !obs.missing_in_report
  )

  return (
    <div className="space-y-4">
      {/* Parameter Quick Switcher Pills */}
      {parameters.length > 1 && (
        <div className="flex flex-wrap items-center gap-1.5">
          {parameters.slice(0, 8).map((param) => {
            const active = param.comparison_id === comparison.comparison_id
            return (
              <button
                key={param.comparison_id}
                type="button"
                onClick={() => {
                  setPinnedIndex(null)
                  setHoveredIndex(null)
                  onSelectParameter?.(param.comparison_id)
                }}
                className={[
                  'rounded-full border px-3 py-1 text-xs font-medium transition-colors motion-reduce:transition-none',
                  active
                    ? 'border-[#090C0B] bg-[#090C0B] text-[#6FD0A8] dark:border-[#70D0A8] dark:bg-[#70D0A8] dark:text-[#080D0B]'
                    : 'border-[#E3DFD6] bg-[#F7F5F0] text-[#59615E] hover:border-[#2E7458]/50 hover:text-[#141817] dark:border-[#24322D] dark:bg-[#18221E] dark:text-[#B4BEB9] dark:hover:border-[#70D0A8]/50 dark:hover:text-[#F2F5F3]',
                ].join(' ')}
              >
                {param.parameter_name}
              </button>
            )
          })}
          {onResetSelection && (
            <button
              type="button"
              onClick={() => {
                setPinnedIndex(null)
                setHoveredIndex(null)
                onResetSelection()
              }}
              className="inline-flex items-center gap-1 rounded-full border border-transparent px-2.5 py-1 text-xs font-medium text-[#59615E] hover:text-[#141817] dark:text-[#A5B0AA] dark:hover:text-[#F2F5F3]"
            >
              <RefreshIcon className="h-3 w-3" />
              <span>{copy.timelineResetChart}</span>
            </button>
          )}
        </div>
      )}

      {/* Header Metadata & Verified Reference Band Status */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex flex-wrap items-center gap-2">
          <h3 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
            {comparison.parameter_name}
          </h3>
          {formatUnitToken(comparison.unit) && (
            <span className="inline-flex items-center rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#141817] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#E2EAE6]">
              {formatUnitToken(comparison.unit)}
            </span>
          )}
          {comparison.panel_group && (
            <span className="text-xs text-[#59615E] dark:text-[#A5B0AA]">
              · {comparison.panel_group}
            </span>
          )}
        </div>

        {comparison.reference_intervals_compatible &&
        comparison.verified_reference_band ? (
          <span className="inline-flex items-center gap-1.5 rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/12 px-3 py-1 text-xs font-medium text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
            <CheckCircleIcon className="h-3.5 w-3.5 shrink-0" />
            <span>
              {formatCopy(copy.timelineVerifiedBandLabel, {
                range: comparison.verified_reference_band.reference_range_text,
              })}
            </span>
          </span>
        ) : (
          <span className="inline-flex items-center gap-1.5 rounded-full border border-[#DCA45A]/45 bg-[#DCA45A]/12 px-3 py-1 text-xs font-medium text-[#8E601D] dark:border-[#DCA45A]/45 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]">
            <InfoCircleIcon className="h-3.5 w-3.5 shrink-0" />
            <span>{copy.timelineUnverifiedBandNotice}</span>
          </span>
        )}
      </div>

      {!geometry.isRenderable ? (
        <div className="rounded-2xl border border-[#E3DFD6] bg-[#F7F5F0] p-6 text-center text-sm text-[#59615E] dark:border-[#24322D] dark:bg-[#18221E] dark:text-[#B4BEB9]">
          <AlertCircleIcon className="mx-auto mb-2 h-6 w-6 text-[#DCA45A]" />
          <p>{copy.timelineChartNotEnoughPlottable}</p>
        </div>
      ) : (
        <div className="rounded-2xl border border-[#E3DFD6] bg-[#FAF9F6] p-3.5 sm:p-5 dark:border-[#24322D] dark:bg-[#0E1613]">
          {/* Active Point Inspection Card */}
          {activePoint && (
            <div
              role="status"
              aria-live="polite"
              className="mb-4 flex flex-wrap items-center justify-between gap-2.5 rounded-xl border border-[#E3DFD6] bg-white px-3.5 py-2.5 text-xs shadow-2xs transition-opacity duration-200 motion-reduce:transition-none dark:border-[#222F2A] dark:bg-[#151E1A]"
            >
              <div className="flex flex-wrap items-center gap-2.5">
                <span className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                  {activePoint.report_date_display || activePoint.filename}
                </span>
                <span className="rounded-md bg-[#E6F4ED] px-2 py-0.5 font-mono font-semibold text-[#2E7458] dark:bg-[#12221C] dark:text-[#8CE7C0]">
                  {formatValueWithUnit(activePoint.raw_value, activePoint.unit)}
                </span>
                {activePoint.abnormal_flag && (
                  <span className="rounded-full border border-[#DCA45A]/50 bg-[#DCA45A]/15 px-2 py-0.5 font-mono text-[11px] font-semibold text-[#8E601D] dark:text-[#F0C27B]">
                    {activePoint.abnormal_flag}
                  </span>
                )}
              </div>
              <span className="text-[#59615E] dark:text-[#B4BEB9] truncate max-w-full">
                {activePoint.filename}
                {activePoint.reference_range
                  ? ` · ${copy.timelineRefPrefix}: ${activePoint.reference_range}`
                  : ''}
              </span>
            </div>
          )}

          {/* Responsive SVG Chart */}
          <div className="w-full overflow-x-auto pb-1">
            <svg
              viewBox={`0 0 ${geometry.width} ${geometry.height}`}
              className="w-full h-auto select-none"
              role="img"
              aria-label={`${comparison.parameter_name} ${copy.timelineChartTitle}`}
            >
              <defs>
                <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
                  <stop
                    offset="0%"
                    className="[stop-color:#2E7458] dark:[stop-color:#70D0A8]"
                    stopOpacity="0.22"
                  />
                  <stop
                    offset="100%"
                    className="[stop-color:#2E7458] dark:[stop-color:#70D0A8]"
                    stopOpacity="0.0"
                  />
                </linearGradient>
              </defs>

              {/* Verified Reference Band */}
              {geometry.band && geometry.band.kind === 'two_sided' && (
                <g>
                  <rect
                    x={geometry.plotLeft}
                    y={geometry.band.yTop}
                    width={geometry.plotRight - geometry.plotLeft}
                    height={geometry.band.rectHeight}
                    className="fill-[#4D9E7A]/12 dark:fill-[#70D0A8]/14"
                  />
                  <line
                    x1={geometry.plotLeft}
                    x2={geometry.plotRight}
                    y1={geometry.band.upperY}
                    y2={geometry.band.upperY}
                    strokeDasharray="4 4"
                    className="stroke-[#4D9E7A]/60 dark:stroke-[#70D0A8]/55"
                    strokeWidth="1"
                  />
                  <line
                    x1={geometry.plotLeft}
                    x2={geometry.plotRight}
                    y1={geometry.band.lowerY}
                    y2={geometry.band.lowerY}
                    strokeDasharray="4 4"
                    className="stroke-[#4D9E7A]/60 dark:stroke-[#70D0A8]/55"
                    strokeWidth="1"
                  />
                </g>
              )}

              {geometry.band && geometry.band.kind === 'upper_bound' && (
                <line
                  x1={geometry.plotLeft}
                  x2={geometry.plotRight}
                  y1={geometry.band.upperY}
                  y2={geometry.band.upperY}
                  strokeDasharray="4 4"
                  className="stroke-[#4D9E7A]/70 dark:stroke-[#70D0A8]/65"
                  strokeWidth="1.25"
                />
              )}

              {geometry.band && geometry.band.kind === 'lower_bound' && (
                <line
                  x1={geometry.plotLeft}
                  x2={geometry.plotRight}
                  y1={geometry.band.lowerY}
                  y2={geometry.band.lowerY}
                  strokeDasharray="4 4"
                  className="stroke-[#4D9E7A]/70 dark:stroke-[#70D0A8]/65"
                  strokeWidth="1.25"
                />
              )}

              {/* Subtle Horizontal Gridlines */}
              {geometry.yTicks.map((tick, idx) => (
                <g key={`${tick.label}-${idx}`}>
                  <line
                    x1={geometry.plotLeft}
                    x2={geometry.plotRight}
                    y1={tick.y}
                    y2={tick.y}
                    className="stroke-[#E3DFD6] dark:stroke-[#222F2A]"
                    strokeWidth="1"
                  />
                  <text
                    x={geometry.plotLeft - 10}
                    y={tick.y + 4}
                    textAnchor="end"
                    className="fill-[#626B65] dark:fill-[#9BA7A0] text-[11px] font-mono"
                  >
                    {tick.label}
                  </text>
                </g>
              ))}

              {/* Soft Translucent Area Fill + Smooth Contiguous Trend Lines */}
              {geometry.segments.map((segment, segIdx) => {
                if (segment.length < 2) return null
                const linePath = segment
                  .map((pt, i) => `${i === 0 ? 'M' : 'L'} ${pt.x} ${pt.y}`)
                  .join(' ')
                const first = segment[0]
                const last = segment[segment.length - 1]
                const areaPath = `${linePath} L ${last.x} ${geometry.plotBottom} L ${first.x} ${geometry.plotBottom} Z`
                return (
                  <g key={`seg-${segIdx}`}>
                    <path d={areaPath} fill={`url(#${gradientId})`} />
                    <path
                      d={linePath}
                      fill="none"
                      className="stroke-[#2E7458] dark:stroke-[#70D0A8]"
                      strokeWidth="2.5"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  </g>
                )
              })}

              {/* Vertical Hover Drop-Guide */}
              {activePoint && (
                <line
                  x1={activePoint.x}
                  x2={activePoint.x}
                  y1={activePoint.y + 8}
                  y2={geometry.plotBottom}
                  strokeDasharray="3 3"
                  className="stroke-[#929B94]/60 dark:stroke-[#70D0A8]/35"
                  strokeWidth="1"
                />
              )}

              {/* Observation Markers, Value Callouts & Date Labels */}
              {geometry.points.map((pt, idx) => {
                const isSelected = activePoint && activePoint.report_id === pt.report_id
                const isAbnormal =
                  ['below_range', 'above_range', 'flagged', 'high', 'low'].includes(
                    pt.classification
                  ) || Boolean(pt.abnormal_flag)
                return (
                  <g
                    key={pt.report_id}
                    className="cursor-pointer focus:outline-none"
                    tabIndex={0}
                    role="button"
                    aria-label={`${pt.report_date_display}: ${pt.raw_value} ${pt.unit || ''}`}
                    onMouseEnter={() => setHoveredIndex(idx)}
                    onMouseLeave={() => setHoveredIndex(null)}
                    onFocus={() => setHoveredIndex(idx)}
                    onClick={() => setPinnedIndex(idx)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' || e.key === ' ') {
                        e.preventDefault()
                        setPinnedIndex(idx)
                      }
                    }}
                  >
                    {isSelected && (
                      <circle
                        cx={pt.x}
                        cy={pt.y}
                        r={11}
                        className="fill-[#2E7458]/15 dark:fill-[#70D0A8]/20"
                      />
                    )}
                    <circle
                      cx={pt.x}
                      cy={pt.y}
                      r={isSelected ? 6.5 : 5}
                      className={
                        isAbnormal
                          ? 'fill-[#DCA45A] stroke-white dark:stroke-[#0E1613]'
                          : 'fill-[#2E7458] dark:fill-[#70D0A8] stroke-white dark:stroke-[#0E1613]'
                      }
                      strokeWidth="2.25"
                    />
                    <text
                      x={pt.x}
                      y={Math.max(14, pt.y - 12)}
                      textAnchor="middle"
                      className="fill-[#141817] dark:fill-[#E8EFEA] text-[10.5px] font-mono font-semibold"
                    >
                      {pt.raw_value}
                    </text>
                    <text
                      x={pt.x}
                      y={geometry.plotBottom + 20}
                      textAnchor="middle"
                      className="fill-[#59615E] dark:fill-[#B4BEB9] text-[10.5px] font-medium"
                    >
                      {pt.report_date_display || pt.report_date_iso}
                    </text>
                  </g>
                )
              })}
            </svg>
          </div>

          {missingOrUnverifiedCount > 0 && (
            <p className="mt-2.5 text-xs text-[#8E601D] dark:text-[#F0C27B]">
              {formatCopy(copy.timelineSkippedMissingReports, {
                count: missingOrUnverifiedCount,
              })}
            </p>
          )}

          {/* Per-Report Reference Interval Chips */}
          {reportIntervals.length > 0 && (
            <div className="mt-3 pt-3 border-t border-[#E3DFD6] dark:border-[#222F2A]">
              <p className="text-[11px] font-semibold uppercase tracking-wider text-[#59615E] dark:text-[#A5B0AA] mb-2">
                {copy.timelineReportRangesTitle}
              </p>
              <div className="flex flex-wrap gap-2">
                {reportIntervals.map((obs) => (
                  <span
                    key={obs.report_id}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-[#E3DFD6] bg-white px-2.5 py-1 text-xs text-[#141817] dark:border-[#24322D] dark:bg-[#151E1A] dark:text-[#E2EAE6]"
                  >
                    <span className="font-medium">
                      {obs.report_date_display || obs.filename}:
                    </span>
                    <span className="font-mono text-[#59615E] dark:text-[#B4BEB9]">
                      {obs.reference_range || '—'}
                    </span>
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
