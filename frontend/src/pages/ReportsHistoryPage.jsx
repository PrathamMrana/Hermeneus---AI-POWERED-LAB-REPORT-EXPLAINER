import { useEffect, useState } from 'react'
import {
  AlertCircleIcon,
  ArrowRightIcon,
  FileDocxIcon,
  HistoryIcon,
  SearchIcon,
  TrashIcon,
  UploadCloudIcon,
} from '../components/Icons.jsx'
import { deleteReportById, fetchReportHistory } from '../utils/api.js'
import { formatFileSize } from '../utils/fileValidation.js'
import {
  formatWorkspaceCopy,
  getWorkspaceCopy,
} from '../utils/workspaceLocalization.js'

const STATUS_BADGES = {
  processed: {
    copyKey: 'statusProcessed',
    classes:
      'border-[#4D9E7A]/45 bg-[#4D9E7A]/12 text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]',
  },
  partial: {
    copyKey: 'statusPartial',
    classes:
      'border-[#DCA45A]/55 bg-[#DCA45A]/16 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
  },
  failed: {
    copyKey: 'statusFailed',
    classes:
      'border-[#E17B7B]/60 bg-[#E17B7B]/14 text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/16 dark:text-[#F39C9C]',
  },
  attention: {
    copyKey: 'statusReview',
    classes:
      'border-[#DCA45A]/55 bg-[#DCA45A]/16 text-[#8E601D] dark:border-[#DCA45A]/50 dark:bg-[#DCA45A]/16 dark:text-[#F0C27B]',
  },
}

function formatTimestamp(iso, language) {
  if (!iso) return '—'
  try {
    const locale = { en: 'en', hi: 'hi-IN', gu: 'gu-IN' }[language] || 'en'
    return new Date(iso).toLocaleString(locale, {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  } catch {
    return iso
  }
}

export default function ReportsHistoryPage({
  language = 'en',
  onNavigate,
  onOpenReport,
}) {
  const copy = getWorkspaceCopy(language)
  const [searchQuery, setSearchQuery] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [sortDir, setSortDir] = useState('desc')
  const [page, setPage] = useState(1)
  const [data, setData] = useState({ items: [], total: 0, page: 1, total_pages: 1 })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [confirmDeleteId, setConfirmDeleteId] = useState(null)
  const [deletingId, setDeletingId] = useState(null)

  const [refreshTick, setRefreshTick] = useState(0)

  useEffect(() => {
    let active = true
    fetchReportHistory({
      q: searchQuery,
      status: statusFilter,
      sortBy: 'created_at',
      sortDir,
      page,
      pageSize: 8,
    })
      .then((payload) => {
        if (!active) return
        if (payload.items.length === 0 && page > 1 && payload.total_pages < page) {
          setPage(Math.max(1, payload.total_pages))
          return
        }
        setData(payload)
        setError('')
      })
      .catch((err) => {
        if (!active) return
        setError(
          `${copy.historyLoadError}${err?.status ? ` (${err.status})` : ''}`
        )
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [searchQuery, statusFilter, sortDir, page, refreshTick, copy.historyLoadError])

  const handleConfirmDelete = async (reportId) => {
    if (deletingId) return
    setDeletingId(reportId)
    setError('')
    try {
      await deleteReportById(reportId)
      setConfirmDeleteId(null)
      setLoading(true)
      setRefreshTick((n) => n + 1)
    } catch (err) {
      setError(
        `${copy.deleteReportFailed}${err?.status ? ` (${err.status})` : ''}`
      )
    } finally {
      setDeletingId(null)
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-10 sm:px-6 sm:py-12 lg:px-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#2E7458] uppercase dark:text-[#70D0A8]">
            {copy.myReports}
          </p>
          <h1 className="font-display mt-1 text-2xl font-semibold tracking-tight text-[#141817] dark:text-[#F2F5F3]">
            {copy.reportsHeading}
          </h1>
          <p className="mt-1 text-sm text-[#59615E] dark:text-[#B4BEB9]">
            {copy.reportsDescription}
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2.5 self-start sm:self-auto">
          <button
            type="button"
            onClick={() => onNavigate('timeline')}
            className="inline-flex shrink-0 items-center gap-2 rounded-full border border-[#D4CFC4] bg-white px-4 py-2.5 text-xs font-medium text-[#171C19] shadow-xs transition-colors hover:bg-[#F3F0EA] dark:border-[#2B3D36] dark:bg-[#131C19] dark:text-[#F2F5F3] dark:hover:bg-[#1A2621]"
          >
            <HistoryIcon className="h-4 w-4 text-[#2E7458] dark:text-[#70D0A8]" />
            <span>{copy.navTimeline}</span>
          </button>
          <button
            type="button"
            onClick={() => onNavigate('upload')}
            className="inline-flex shrink-0 items-center gap-2 rounded-full bg-[#090C0B] px-4.5 py-2.5 text-xs font-medium text-[#6FD0A8] shadow-xs transition-colors hover:bg-[#1B2320] dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
          >
            <UploadCloudIcon className="h-4 w-4" />
            <span>{copy.uploadNew}</span>
          </button>
        </div>
      </div>

      {/* Controls Bar */}
      <div className="grid gap-3 rounded-2xl border border-[#E3DFD6] bg-white p-3 shadow-xs sm:grid-cols-12 sm:p-4 dark:border-[#24322D] dark:bg-[#131C19]">
        <div className="relative min-w-0 sm:col-span-6">
          <SearchIcon className="pointer-events-none absolute top-1/2 left-3 h-4 w-4 -translate-y-1/2 text-[#858E8B] sm:left-3.5 dark:text-[#8E9994]" />
          <input
            type="search"
            aria-label={copy.searchReportsLabel}
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value)
              setPage(1)
            }}
            placeholder={copy.searchReports}
            className="w-full min-w-0 rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] py-2 pr-2.5 pl-8 text-sm text-[#141817] placeholder:text-xs placeholder:text-[#626B65] focus:border-[#2E7458] focus:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] sm:pr-3 sm:pl-9 sm:placeholder:text-sm dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:placeholder:text-[#85918C] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
          />
        </div>
        <div className="sm:col-span-3">
          <select
            aria-label={copy.filterStatus}
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value)
              setPage(1)
            }}
            className="w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-2 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
          >
            <option value="all">{copy.allStatuses}</option>
            <option value="processed">{copy.processedComplete}</option>
            <option value="partial">{copy.partialFields}</option>
            <option value="failed">{copy.failed}</option>
          </select>
        </div>
        <div className="sm:col-span-3">
          <select
            aria-label={copy.sortReports}
            value={sortDir}
            onChange={(e) => {
              setSortDir(e.target.value)
              setPage(1)
            }}
            className="w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-2 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
          >
            <option value="desc">{copy.newestFirst}</option>
            <option value="asc">{copy.oldestFirst}</option>
          </select>
        </div>
      </div>

      {error && (
        <div
          role="alert"
          className="flex items-center gap-2.5 rounded-2xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 p-4 text-sm text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
        >
          <AlertCircleIcon className="h-5 w-5 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
          <span>{error}</span>
        </div>
      )}

      {/* List */}
      <div className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
        {loading ? (
          <div className="p-8 text-center text-sm text-[#59615E] dark:text-[#B4BEB9]">{copy.loadingHistory}</div>
        ) : data.items.length === 0 ? (
          <div className="p-10 text-center">
            <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-xl bg-[#F7F5F0] text-[#2E7458] dark:bg-[#18221E] dark:text-[#70D0A8]">
              <FileDocxIcon className="h-5 w-5" />
            </div>
            <p className="mt-3 text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {searchQuery || statusFilter !== 'all'
                ? copy.noSearchMatches
                : copy.noHistory}
            </p>
            <p className="mt-1 text-xs text-[#59615E] dark:text-[#A5B0AA]">
              {searchQuery || statusFilter !== 'all'
                ? copy.clearSearchHelp
                : copy.uploadHistoryHelp}
            </p>
          </div>
        ) : (
          <div className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
            {data.items.map((item) => {
              const badge =
                STATUS_BADGES[item.processing_status] || STATUS_BADGES.processed
              const isConfirming = confirmDeleteId === item.id

              return (
                <div key={item.id} className="p-5 sm:px-6">
                  <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="truncate text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                          {item.filename}
                        </p>
                        <span
                          className={[
                            'inline-flex rounded-full border px-2.5 py-0.5 text-[11px] font-medium',
                            badge.classes,
                          ].join(' ')}
                        >
                          {copy[badge.copyKey]}
                        </span>
                      </div>
                      <p className="mt-1 font-mono text-xs text-[#59615E] dark:text-[#A5B0AA]">
                        {formatWorkspaceCopy(copy.reportCounts, {
                          count: item.parameter_count,
                          complete: item.complete_count,
                          partial: item.partial_count,
                        })} ·{' '}
                        {formatFileSize(item.file_size_bytes)}
                      </p>
                      <p className="mt-1 font-mono text-[11px] text-[#858E8B] dark:text-[#8E9994]">
                        {copy.uploadedAt}: {formatTimestamp(item.created_at, language)} · {copy.processedAt}:{' '}
                        {formatTimestamp(item.updated_at, language)}
                      </p>
                    </div>

                    <div className="flex shrink-0 flex-wrap items-center gap-2">
                      <button
                        type="button"
                        onClick={() => onOpenReport(item.id)}
                        className="inline-flex items-center gap-1.5 rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-4 py-2 text-xs font-semibold text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
                      >
                        <span>{copy.openResults}</span>
                        <ArrowRightIcon className="h-3.5 w-3.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() =>
                          setConfirmDeleteId(isConfirming ? null : item.id)
                        }
                        className="inline-flex items-center gap-1.5 rounded-full border border-[#E3DFD6] bg-white px-3.5 py-2 text-xs font-medium text-[#B94A4A] transition-colors hover:border-[#D46A6A]/60 hover:bg-[#D46A6A]/10 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F39C9C] dark:hover:border-[#E17B7B]/60 dark:hover:bg-[#E17B7B]/15"
                      >
                        <TrashIcon className="h-3.5 w-3.5" />
                        <span>{copy.delete}</span>
                      </button>
                    </div>
                  </div>

                  {isConfirming && (
                    <div className="mt-4 flex flex-col gap-3 rounded-xl border border-[#D46A6A]/45 bg-[#D46A6A]/8 p-4 sm:flex-row sm:items-center sm:justify-between dark:border-[#E17B7B]/45 dark:bg-[#E17B7B]/12">
                      <p className="text-xs text-[#141817] dark:text-[#F2F5F3]">
                        {formatWorkspaceCopy(copy.confirmDelete, {
                          filename: item.filename,
                        })}
                      </p>
                      <div className="flex shrink-0 items-center gap-2">
                        <button
                          type="button"
                          onClick={() => setConfirmDeleteId(null)}
                          disabled={deletingId === item.id}
                          className="rounded-full border border-[#D5CFC2] bg-white px-3.5 py-1.5 text-xs font-medium text-[#141817] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
                        >
                          {copy.cancel}
                        </button>
                        <button
                          type="button"
                          onClick={() => handleConfirmDelete(item.id)}
                          disabled={deletingId === item.id}
                          className="rounded-full bg-[#B94A4A] px-3.5 py-1.5 text-xs font-semibold text-white hover:bg-[#9E3535] disabled:opacity-60"
                        >
                          {deletingId === item.id
                            ? copy.deleting
                            : copy.confirmDeleteButton}
                        </button>
                      </div>
                    </div>
                  )}
                </div>
              )
            })}
          </div>
        )}

        {/* Pagination */}
        {data.total > 0 && (
          <div className="flex items-center justify-between border-t border-[#EFECE5] px-5 py-3.5 text-xs text-[#59615E] sm:px-6 dark:border-[#222F2A] dark:text-[#B4BEB9]">
            <span>
              {formatWorkspaceCopy(copy.pageOf, {
                page: data.page,
                totalPages: data.total_pages,
                total: data.total,
              })}
            </span>
            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
                className="rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-1 font-medium text-[#141817] disabled:opacity-45 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
              >
                {copy.previous}
              </button>
              <button
                type="button"
                disabled={page >= data.total_pages}
                onClick={() => setPage((p) => p + 1)}
                className="rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-1 font-medium text-[#141817] disabled:opacity-45 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
              >
                {copy.next}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
