import { useEffect, useState } from 'react'
import {
  AlertCircleIcon,
  ArrowRightIcon,
  FileDocxIcon,
  HistoryIcon,
  LayoutGridIcon,
  RefreshIcon,
  UploadCloudIcon,
} from '../components/Icons.jsx'
import { fetchDashboard } from '../utils/api.js'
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

const ACTIVITY_COPY_KEYS = {
  account_registered: 'activityAccountRegistered',
  login: 'activityLogin',
  logout: 'activityLogout',
  profile_updated: 'activityProfileUpdated',
  password_changed: 'activityPasswordChanged',
  report_uploaded: 'activityReportUploaded',
  report_deleted: 'activityReportDeleted',
  explanation_generated: 'activityExplanationGenerated',
}

function formatDateTime(iso, language) {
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

export default function DashboardPage({
  currentUser,
  language = 'en',
  onNavigate,
  onOpenReport,
}) {
  const copy = getWorkspaceCopy(language)
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refreshTick, setRefreshTick] = useState(0)

  useEffect(() => {
    let active = true
    fetchDashboard()
      .then((payload) => {
        if (!active) return
        setData(payload)
        setError('')
      })
      .catch((err) => {
        if (!active) return
        setError(
          `${copy.dashboardLoadError}${err?.status ? ` (${err.status})` : ''}`
        )
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [refreshTick, copy.dashboardLoadError])

  const reloadDashboard = () => {
    setLoading(true)
    setError('')
    setRefreshTick((n) => n + 1)
  }

  const summary = data?.summary || {
    total_reports: 0,
    processed_reports: 0,
    failed_or_pending_reports: 0,
    total_parameters_extracted: 0,
  }
  const recentReports = data?.recent_reports || []
  const recentActivity = data?.recent_activity || []

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-10 sm:px-6 sm:py-12 lg:px-8">
      {/* Welcome Banner */}
      <section className="rounded-2xl border border-white/10 bg-[#090C0B] p-6 text-[#F2F4F3] sm:p-7 dark:border-[#24322D] dark:bg-[#111916]">
        <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#6FD0A8] uppercase">
              {copy.dashboardTitle}
            </p>
            <h1 className="font-display mt-1.5 text-2xl font-semibold tracking-tight text-white">
              {formatWorkspaceCopy(copy.dashboardWelcome, {
                name: currentUser?.full_name || 'User',
              })}
            </h1>
            <p className="mt-1.5 text-sm text-[#B6BEB9]">
              {formatWorkspaceCopy(copy.dashboardDescription, {
                email: currentUser?.email || '',
              })}
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2.5 sm:justify-end">
            <button
              type="button"
              onClick={() => onNavigate('upload')}
              className="inline-flex items-center gap-2 rounded-full bg-white px-4.5 py-2.5 text-sm font-medium text-[#171C19] shadow-xs transition-all hover:bg-[#E6F4ED] active:scale-[0.98]"
            >
              <UploadCloudIcon className="h-4 w-4 text-[#2E7458]" />
              <span>{copy.uploadDocx}</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="inline-flex items-center gap-2 rounded-full border border-white/16 bg-white/8 px-4 py-2.5 text-sm font-medium text-[#F2F4F3] transition-colors hover:bg-white/14"
            >
              <HistoryIcon className="h-4 w-4 text-[#6FD0A8]" />
              <span>{copy.myReports}</span>
            </button>
            <button
              type="button"
              onClick={() => onNavigate('timeline')}
              className="inline-flex items-center gap-2 rounded-full border border-emerald-400/35 bg-emerald-500/15 px-4 py-2.5 text-sm font-medium text-[#AEE8CE] transition-colors hover:bg-emerald-500/25"
            >
              <span>{copy.navTimeline}</span>
            </button>
          </div>
        </div>
      </section>

      {error && (
        <div
          role="alert"
          className="flex items-center justify-between gap-3 rounded-2xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 p-4 text-sm text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
        >
          <div className="flex items-center gap-2.5">
            <AlertCircleIcon className="h-5 w-5 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
            <span>{error}</span>
          </div>
          <button
            type="button"
            onClick={reloadDashboard}
            className="inline-flex shrink-0 items-center gap-1.5 rounded-full border border-[#D5CFC2] bg-white px-3.5 py-1.5 text-xs font-medium text-[#141817] hover:border-[#2E7458] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8]"
          >
            <RefreshIcon className="h-3.5 w-3.5" />
            {copy.retry}
          </button>
        </div>
      )}

      {/* 4 Key Stat Cards */}
      <section aria-label={copy.reportSummaryMetrics} className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <p className="text-xs font-medium text-[#59615E] dark:text-[#B4BEB9]">{copy.totalReports}</p>
          <p className="mt-2 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
            {loading ? '—' : summary.total_reports}
          </p>
          <p className="mt-1 text-xs text-[#59615E] dark:text-[#A5B0AA]">{copy.savedHistory}</p>
        </div>
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <p className="text-xs font-medium text-[#59615E] dark:text-[#B4BEB9]">{copy.processedReports}</p>
          <p className="mt-2 font-mono text-2xl font-semibold text-[#2E7458] dark:text-[#8CE7C0]">
            {loading ? '—' : summary.processed_reports}
          </p>
          <p className="mt-1 text-xs text-[#59615E] dark:text-[#A5B0AA]">{copy.completeOrPartial}</p>
        </div>
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <p className="text-xs font-medium text-[#59615E] dark:text-[#B4BEB9]">{copy.failedPending}</p>
          <p className="mt-2 font-mono text-2xl font-semibold text-[#8E601D] dark:text-[#F0C27B]">
            {loading ? '—' : summary.failed_or_pending_reports}
          </p>
          <p className="mt-1 text-xs text-[#59615E] dark:text-[#A5B0AA]">{copy.reportsNeedingReview}</p>
        </div>
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
          <p className="text-xs font-medium text-[#59615E] dark:text-[#B4BEB9]">{copy.parametersExtracted}</p>
          <p className="mt-2 font-mono text-2xl font-semibold text-[#141817] dark:text-[#F2F5F3]">
            {loading ? '—' : summary.total_parameters_extracted}
          </p>
          <p className="mt-1 text-xs text-[#59615E] dark:text-[#A5B0AA]">{copy.acrossReports}</p>
        </div>
      </section>

      <div className="grid gap-6 lg:grid-cols-12">
        {/* Recently Uploaded Reports */}
        <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs lg:col-span-7 dark:border-[#24322D] dark:bg-[#131C19]">
          <div className="flex items-center justify-between border-b border-[#EFECE5] px-5 py-4 sm:px-6 dark:border-[#222F2A]">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] dark:bg-[#12221C]">
                <LayoutGridIcon className="h-4 w-4" />
              </div>
              <div>
                <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                  {copy.recentReports}
                </h2>
                <p className="text-xs text-[#59615E] dark:text-[#A5B0AA]">
                  {copy.openStored}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="text-xs font-semibold text-[#2E7458] hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
            >
              {copy.viewAll} →
            </button>
          </div>

          {loading ? (
            <div className="p-6 text-sm text-[#59615E] dark:text-[#B4BEB9]">{copy.loadingReports}</div>
          ) : recentReports.length === 0 ? (
            <div className="p-8 text-center">
              <div className="mx-auto flex h-11 w-11 items-center justify-center rounded-xl bg-[#F7F5F0] text-[#2E7458] dark:bg-[#18221E] dark:text-[#70D0A8]">
                <FileDocxIcon className="h-5 w-5" />
              </div>
              <p className="mt-3 text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                {copy.noReports}
              </p>
              <p className="mx-auto mt-1 max-w-sm text-xs text-[#59615E] dark:text-[#A5B0AA]">
                {copy.uploadFirstHelp}
              </p>
              <button
                type="button"
                onClick={() => onNavigate('upload')}
                className="mt-4 inline-flex items-center gap-2 rounded-full bg-[#090C0B] px-4 py-2 text-xs font-medium text-[#6FD0A8] hover:bg-[#1B2320] dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
              >
                <UploadCloudIcon className="h-3.5 w-3.5" />
                {copy.uploadFirst}
              </button>
            </div>
          ) : (
            <div className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
              {recentReports.map((item) => {
                const badge =
                  STATUS_BADGES[item.processing_status] || STATUS_BADGES.processed
                return (
                  <div
                    key={item.id}
                    className="flex flex-col gap-3 px-5 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6"
                  >
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <p className="truncate text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                          {item.filename}
                        </p>
                        <span
                          className={[
                            'inline-flex rounded-full border px-2 py-0.5 text-[11px] font-medium',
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
                        })} · {formatFileSize(item.file_size_bytes)} · {copy.uploadedAt}{' '}
                        {formatDateTime(item.created_at, language)}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => onOpenReport(item.id)}
                      className="inline-flex shrink-0 items-center gap-1.5 self-start rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-1.5 text-xs font-semibold text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] sm:self-center dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
                    >
                      <span>{copy.openReport}</span>
                      <ArrowRightIcon className="h-3.5 w-3.5" />
                    </button>
                  </div>
                )
              })}
            </div>
          )}
        </section>

        {/* Recent Activity */}
        <section className="rounded-2xl border border-[#E3DFD6] bg-white shadow-xs lg:col-span-5 dark:border-[#24322D] dark:bg-[#131C19]">
          <div className="border-b border-[#EFECE5] px-5 py-4 sm:px-6 dark:border-[#222F2A]">
            <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {copy.recentActivity}
            </h2>
            <p className="mt-0.5 text-xs text-[#59615E] dark:text-[#A5B0AA]">
              {copy.activityPrivacy}
            </p>
          </div>
          {loading ? (
            <div className="p-6 text-sm text-[#59615E] dark:text-[#B4BEB9]">{copy.loadingActivity}</div>
          ) : recentActivity.length === 0 ? (
            <div className="p-6 text-xs text-[#59615E] dark:text-[#A5B0AA]">{copy.noActivity}</div>
          ) : (
            <ul className="divide-y divide-[#EFECE5] dark:divide-[#222F2A]">
              {recentActivity.map((act) => (
                <li key={act.id} className="px-5 py-3.5 sm:px-6">
                  <p className="text-xs font-medium text-[#141817] dark:text-[#F2F5F3]">
                    {copy[ACTIVITY_COPY_KEYS[act.action]] || copy.activityRecorded}
                  </p>
                  <p className="mt-1 font-mono text-[11px] text-[#858E8B] dark:text-[#8E9994]">
                    {formatDateTime(act.created_at, language)}
                  </p>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </div>
  )
}
