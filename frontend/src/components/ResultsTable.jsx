import { SearchIcon } from './Icons.jsx'
import {
  formatSourceFlag,
  getResultsCopy,
} from '../utils/resultsLocalization.js'

const STATUS_STYLES = {
  complete: {
    label: 'Complete',
    classes:
      'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]',
  },
  partial: {
    label: 'Partial',
    classes:
      'border-[#DCA45A]/55 bg-[#DCA45A]/14 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
  },
  ambiguous: {
    label: 'Ambiguous',
    classes:
      'border-[#D46A6A]/55 bg-[#D46A6A]/12 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]',
  },
  failed: {
    label: 'Failed',
    classes:
      'border-[#D46A6A]/65 bg-[#D46A6A]/15 text-[#9E3535] dark:border-[#E17B7B]/55 dark:bg-[#E17B7B]/20 dark:text-[#F5B0B0]',
  },
  in_range: {
    label: 'Within Lab Range',
    classes:
      'border-[#4D9E7A]/40 bg-[#4D9E7A]/10 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]',
  },
  out_of_range: {
    label: 'Outside Lab Range',
    classes:
      'border-[#D46A6A]/55 bg-[#D46A6A]/12 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]',
  },
  unlisted: {
    label: 'Range Not Listed',
    classes:
      'border-[#D5CFC2] bg-[#F7F5F0] text-[#59615E] dark:border-[#2C3B36] dark:bg-[#192420] dark:text-[#B4BEB9]',
  },
}

const FILTER_OPTIONS = [
  { id: 'all', labelKey: 'all' },
  { id: 'abnormal', labelKey: 'abnormal' },
  { id: 'partial', labelKey: 'partialFilter' },
]

const STATUS_COPY_KEYS = {
  complete: 'complete',
  partial: 'partial',
  ambiguous: 'ambiguousStatus',
  failed: 'failedStatus',
  in_range: 'withinLabRange',
  out_of_range: 'outsideLabRange',
  unlisted: 'rangeNotListed',
}

export default function ResultsTable({
  rows,
  totalCount = 0,
  selectedRowId,
  onSelectRow,
  isTemplate = true,
  searchQuery = '',
  onSearchChange = null,
  activeFilter = 'all',
  onFilterChange = null,
  filterCounts = null,
  language = 'en',
}) {
  const copy = getResultsCopy(language)
  const counts = filterCounts || {
    all: totalCount || rows.length,
    abnormal: 0,
    partial: 0,
  }

  return (
    <section
      aria-labelledby="laboratory-results-heading"
      className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]"
    >
      {/* Header + Search / Filters Toolbar */}
      <div className="space-y-3 border-b border-[#EFECE5] px-4 py-4 sm:px-5 dark:border-[#222F2A]">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2
              id="laboratory-results-heading"
              className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]"
            >
              {copy.laboratoryResults}
            </h2>
            <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#B4BEB9]">
              {isTemplate
                ? copy.templatePreviewDescription
                : copy.selectRow}
            </p>
          </div>
          <span className="shrink-0 rounded-full border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-1 font-mono text-[11px] font-medium whitespace-nowrap text-[#2E7458] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#8CE7C0]">
            {isTemplate
              ? copy.templatePreview
              : rows.length === counts.all
                ? `${counts.all} ${copy.parameters}`
                : `${rows.length} / ${counts.all}`}
          </span>
        </div>

        {!isTemplate && counts.all > 0 && (
          <div className="flex flex-col gap-2.5 sm:flex-row sm:items-center sm:justify-between">
            {onSearchChange && (
              <div className="relative flex-1 sm:max-w-xs">
                <SearchIcon className="pointer-events-none absolute top-1/2 left-3 h-3.5 w-3.5 -translate-y-1/2 text-[#858E8B] dark:text-[#8E9994]" />
                <input
                  type="search"
                  value={searchQuery}
                  onChange={(e) => onSearchChange(e.target.value)}
                  placeholder={copy.searchParameters}
                  aria-label={copy.searchParameters}
                  className="w-full rounded-xl border border-[#E3DFD6] bg-[#F7F5F0] py-1.5 pr-3 pl-8 text-xs text-[#141817] placeholder-[#858E8B] transition-colors focus:border-[#2E7458] focus:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:placeholder-[#85918C] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                />
              </div>
            )}

            {onFilterChange && (
              <div
                role="group"
                aria-label={copy.filterResults}
                className="flex flex-wrap items-center gap-1.5"
              >
                {FILTER_OPTIONS.map((opt) => {
                  const selected = activeFilter === opt.id
                  const optCount = counts[opt.id] ?? 0
                  return (
                    <button
                      key={opt.id}
                      type="button"
                      onClick={() => onFilterChange(opt.id)}
                      aria-pressed={selected}
                      className={[
                        'inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8]',
                        selected
                          ? 'border-[#141817] bg-[#141817] text-white dark:border-[#70D0A8] dark:bg-[#70D0A8] dark:text-[#080D0B]'
                          : 'border-[#E3DFD6] bg-[#F7F5F0] text-[#59615E] hover:border-[#2E7458] hover:text-[#141817] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9] dark:hover:border-[#70D0A8] dark:hover:text-[#F2F5F3]',
                      ].join(' ')}
                    >
                      <span>{copy[opt.labelKey]}</span>
                      <span
                        className={[
                          'font-mono text-[10px]',
                          selected ? 'text-[#8CE7C0] dark:text-[#080D0B]/80' : 'text-[#858E8B] dark:text-[#8E9994]',
                        ].join(' ')}
                      >
                        {optCount}
                      </span>
                    </button>
                  )
                })}
              </div>
            )}
          </div>
        )}
      </div>

      {rows.length === 0 ? (
        <div className="p-6 text-center text-sm text-[#59615E] dark:text-[#B4BEB9]">
          {counts.all > 0 ? (
            <>
              <p className="font-medium text-[#141817] dark:text-[#F2F5F3]">
                {copy.noMatches}
              </p>
              <button
                type="button"
                onClick={() => {
                  onSearchChange?.('')
                  onFilterChange?.('all')
                }}
                className="mt-2.5 inline-flex rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-1 text-xs font-medium text-[#141817] hover:border-[#2E7458] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8]"
              >
                {copy.resetFilters}
              </button>
            </>
          ) : (
            <>
              <p className="font-medium text-[#141817] dark:text-[#F2F5F3]">
                {copy.noStructuredParameters}
              </p>
              <p className="mt-1 text-xs">
                {copy.seeAdditionalInfo}
              </p>
            </>
          )}
        </div>
      ) : (
        <>
          {/* Desktop / Tablet Table (spacious 6-column view, no column clipping) */}
          <div className="hidden overflow-x-auto md:block">
            <table className="w-full border-collapse text-left text-sm">
              <thead>
                <tr className="border-b border-[#E3DFD6] bg-[#F7F5F0] font-mono text-[11px] font-semibold tracking-wide text-[#59615E] uppercase dark:border-[#24322D] dark:bg-[#0E1513] dark:text-[#A5B0AA]">
                  <th scope="col" className="py-3 pr-3 pl-5">
                    {copy.parameters}
                  </th>
                  <th scope="col" className="px-3 py-3 text-right">
                    {copy.observedValue}
                  </th>
                  <th scope="col" className="px-3 py-3">
                    {copy.unit}
                  </th>
                  <th scope="col" className="px-3 py-3">
                    {copy.labRange}
                  </th>
                  <th scope="col" className="px-3 py-3">
                    {copy.flag}
                  </th>
                  <th scope="col" className="py-3 pr-5 pl-3">
                    {copy.extractionStatus}
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
                {rows.map((row) => {
                  const isSelected = row.id === selectedRowId
                  const statusStyle =
                    STATUS_STYLES[row.statusVariant] || STATUS_STYLES.complete
                  const statusLabel =
                    copy[STATUS_COPY_KEYS[row.statusVariant]] || copy.complete
                  const hasAlertFlag = Boolean(row.isAbnormal)

                  return (
                    <tr
                      key={row.id}
                      onClick={() => onSelectRow(row.id)}
                      onKeyDown={(event) => {
                        if (event.key === 'Enter' || event.key === ' ') {
                          event.preventDefault()
                          onSelectRow(row.id)
                        }
                      }}
                      tabIndex={0}
                      aria-selected={isSelected}
                      className={[
                        'cursor-pointer transition-colors focus:outline-none focus-visible:bg-[#6FD0A8]/15',
                        isSelected
                          ? 'bg-[#E6F4ED]/80 shadow-[inset_3px_0_0_#2E7458] dark:bg-[#172B23] dark:shadow-[inset_3px_0_0_#70D0A8]'
                          : 'hover:bg-[#F7F5F0] dark:hover:bg-[#18221E]',
                      ].join(' ')}
                    >
                      <td className="py-3 pr-3 pl-5 align-top">
                        <div className="font-medium break-words text-[#141817] dark:text-[#F2F5F3]">
                          {row.parameter}
                        </div>
                        {row.remarks && (
                          <div className="mt-0.5 text-xs text-[#626B65] dark:text-[#A5B0AA]">
                            {row.remarks}
                          </div>
                        )}
                      </td>
                      <td className="px-3 py-3 text-right align-top font-mono text-xs tabular-nums">
                        <span
                          className={
                            row.isMissingValue
                              ? 'text-[#929B94] italic dark:text-[#8E9994]'
                              : hasAlertFlag
                                ? 'font-semibold text-[#B94A4A] dark:text-[#F39C9C]'
                                : 'font-semibold text-[#141817] dark:text-[#F2F5F3]'
                          }
                        >
                          {row.value}
                        </span>
                      </td>
                      <td className="px-3 py-3 align-top font-mono text-xs text-[#59615E] dark:text-[#B4BEB9]">
                        {row.unit}
                      </td>
                      <td className="px-3 py-3 align-top font-mono text-xs break-words text-[#59615E] dark:text-[#B4BEB9]">
                        {row.referenceRange}
                      </td>
                      <td className="px-3 py-3 align-top text-xs">
                        {row.resultFlag ? (
                          <span className="inline-flex rounded-full border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-2 py-0.5 font-mono text-[11px] font-semibold text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]">
                            {formatSourceFlag(language, row.resultFlag)}
                          </span>
                        ) : row.deviationSource === 'calculated' ? (
                          <span className="inline-flex rounded-full border border-[#DCA45A]/55 bg-[#DCA45A]/14 px-2 py-0.5 font-mono text-[10px] font-medium whitespace-nowrap text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]">
                            {copy.outOfRange}
                          </span>
                        ) : (
                          <span className="font-mono text-[#929B94] dark:text-[#6E7A75]">—</span>
                        )}
                      </td>
                      <td className="py-3 pr-5 pl-3 align-top">
                        <span
                          className={[
                            'inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-medium whitespace-nowrap',
                            statusStyle.classes,
                          ].join(' ')}
                        >
                          {statusLabel}
                        </span>
                        {row.statusVariant === 'partial' &&
                          row.missingFields?.length > 0 && (
                            <div className="mt-1 font-mono text-[10px] text-[#8E601D] dark:text-[#F0C27B]">
                              {row.missingFields
                                .map(
                                  (field) =>
                                    copy.missingFieldLabels[field] ||
                                    copy.unknownMetadataField
                                )
                                .join(' · ')}
                            </div>
                          )}
                      </td>
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>

          {/* Mobile Stacked Cards */}
          <div className="divide-y divide-[#EFECE5] md:hidden dark:divide-[#222F2A]">
            {rows.map((row) => {
              const isSelected = row.id === selectedRowId
              const statusStyle =
                STATUS_STYLES[row.statusVariant] || STATUS_STYLES.complete
              const statusLabel =
                copy[STATUS_COPY_KEYS[row.statusVariant]] || copy.complete
              return (
                <button
                  key={row.id}
                  type="button"
                  onClick={() => onSelectRow(row.id)}
                  className={[
                    'block min-w-0 w-full p-4 text-left transition-colors',
                    isSelected
                      ? 'bg-[#E6F4ED]/80 shadow-[inset_3px_0_0_#2E7458] dark:bg-[#172B23] dark:shadow-[inset_3px_0_0_#70D0A8]'
                      : 'hover:bg-[#F7F5F0] dark:hover:bg-[#18221E]',
                  ].join(' ')}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="min-w-0">
                      <p className="text-sm font-semibold break-words text-[#141817] dark:text-[#F2F5F3]">
                        {row.parameter}
                      </p>
                      {row.remarks && (
                        <p className="mt-0.5 text-xs text-[#626B65] dark:text-[#A5B0AA]">
                          {row.remarks}
                        </p>
                      )}
                    </div>
                    <div className="shrink-0 text-right">
                      <span
                        className={[
                          'inline-block rounded-full border px-2.5 py-0.5 text-[11px] font-medium whitespace-nowrap',
                          statusStyle.classes,
                        ].join(' ')}
                      >
                        {statusLabel}
                      </span>
                      {row.statusVariant === 'partial' &&
                        row.missingFields?.length > 0 && (
                          <div className="mt-1 font-mono text-[10px] text-[#8E601D] dark:text-[#F0C27B]">
                            {row.missingFields
                              .map(
                                (field) =>
                                  copy.missingFieldLabels[field] ||
                                  copy.unknownMetadataField
                              )
                              .join(' · ')}
                          </div>
                        )}
                    </div>
                  </div>
                  <dl className="mt-3 grid grid-cols-2 gap-2 rounded-lg border border-[#EFECE5] bg-[#F7F5F0] p-2.5 text-xs sm:grid-cols-3 dark:border-[#24322D] dark:bg-[#0E1513]">
                    <div className="min-w-0">
                      <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.observed}</dt>
                      <dd
                        className={[
                          'mt-0.5 font-mono break-words',
                          row.isMissingValue
                            ? 'text-[#929B94] italic dark:text-[#8E9994]'
                            : row.isAbnormal
                              ? 'font-semibold text-[#B94A4A] dark:text-[#F39C9C]'
                              : 'font-semibold text-[#141817] dark:text-[#F2F5F3]',
                        ].join(' ')}
                      >
                        {row.value}
                      </dd>
                    </div>
                    <div className="min-w-0">
                      <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.unit}</dt>
                      <dd className="mt-0.5 font-mono break-words text-[#59615E] dark:text-[#B4BEB9]">
                        {row.unit}
                      </dd>
                    </div>
                    <div className="min-w-0">
                      <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.labRange}</dt>
                      <dd className="mt-0.5 font-mono break-words text-[#59615E] dark:text-[#B4BEB9]">
                        {row.referenceRange}
                      </dd>
                    </div>
                    {(row.resultFlag || row.deviationSource === 'calculated') && (
                      <div className="col-span-2 border-t border-[#E3DFD6] pt-2 sm:col-span-3 dark:border-[#222F2A]">
                        <dt className="text-[11px] text-[#858E8B] dark:text-[#8E9994]">{copy.flag}</dt>
                        <dd className="mt-0.5 flex flex-wrap items-center gap-1.5 text-xs">
                          {row.resultFlag ? (
                            <span className="inline-flex rounded-full border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-2 py-0.5 font-mono text-[10px] font-semibold text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]">
                              {formatSourceFlag(language, row.resultFlag)}
                            </span>
                          ) : (
                            <span className="inline-flex rounded-full border border-[#DCA45A]/55 bg-[#DCA45A]/14 px-2 py-0.5 font-mono text-[10px] font-medium text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]">
                              {copy.outOfPrintedRange}
                            </span>
                          )}
                        </dd>
                      </div>
                    )}
                  </dl>
                </button>
              )
            })}
          </div>
        </>
      )}
    </section>
  )
}
