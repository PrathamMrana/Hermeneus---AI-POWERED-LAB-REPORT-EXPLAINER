import { useState } from 'react'
import DisclaimerBanner from '../components/DisclaimerBanner.jsx'
import DropzoneUploader from '../components/DropzoneUploader.jsx'
import {
  ArrowLeftIcon,
  ArrowRightIcon,
  FileDocxIcon,
} from '../components/Icons.jsx'
import { ApiError, uploadReportFile } from '../utils/api.js'
import { getFileExtension } from '../utils/fileValidation.js'
import { getWorkspaceCopy } from '../utils/workspaceLocalization.js'

function createQueueItem(file) {
  const randomPart = Math.random().toString(36).slice(2, 8)
  return {
    id: `${file.name}-${file.size}-${file.lastModified || 0}-${randomPart}`,
    file,
    name: file.name,
    extension: getFileExtension(file.name),
    sizeBytes: file.size || 0,
    status: 'ready',
    progress: 0,
    result: null,
    error: '',
    errorCode: null,
    duplicateInfo: null,
  }
}

export default function UploadPage({
  language = 'en',
  selectedFile,
  onFileSelect,
  onFileRemove,
  onExtractionSuccess,
  onOpenExistingReport,
  onNavigate,
}) {
  const copy = getWorkspaceCopy(language)
  const [items, setItems] = useState(() =>
    selectedFile ? [createQueueItem(selectedFile)] : []
  )
  const [isUploading, setIsUploading] = useState(false)
  const [queueProgress, setQueueProgress] = useState(null)
  const [globalError, setGlobalError] = useState('')

  const patchItem = (itemId, updates) => {
    setItems((prev) =>
      prev.map((item) => (item.id === itemId ? { ...item, ...updates } : item))
    )
  }

  const handleFilesAdd = (newFiles) => {
    setGlobalError('')
    const addedItems = newFiles.map(createQueueItem)
    const existingSignatures = new Set(
      items.map((entry) => `${entry.name}::${entry.sizeBytes}`)
    )
    const deduped = addedItems.filter(
      (entry) => !existingSignatures.has(`${entry.name}::${entry.sizeBytes}`)
    )
    if (deduped.length === 0) return

    const next = [...items, ...deduped]
    setItems(next)
    if (next.length === 1 && onFileSelect) {
      onFileSelect(next[0].file)
    }
  }

  const handleItemRemove = (itemId) => {
    setGlobalError('')
    const next = items.filter((item) => item.id !== itemId)
    setItems(next)
    if (next.length === 0 && onFileRemove) {
      onFileRemove()
    } else if (next.length === 1 && onFileSelect) {
      onFileSelect(next[0].file)
    }
  }

  const handleClearAll = () => {
    if (isUploading) return
    setItems([])
    setGlobalError('')
    setQueueProgress(null)
    if (onFileRemove) onFileRemove()
  }

  const uploadSingleItem = async (item, { allowDuplicate = false, navigateOnSingleSuccess = false } = {}) => {
    patchItem(item.id, {
      status: 'uploading',
      progress: 5,
      error: '',
      errorCode: null,
      duplicateInfo: null,
    })

    try {
      const result = await uploadReportFile(item.file, {
        allowDuplicate,
        onProgress: (progressState) => {
          if (progressState.phase === 'processing') {
            patchItem(item.id, { status: 'extracting', progress: 100 })
          } else {
            patchItem(item.id, {
              status: 'uploading',
              progress: progressState.percent || 0,
            })
          }
        },
      })

      patchItem(item.id, {
        status: 'completed',
        progress: 100,
        result,
        error: '',
        errorCode: null,
        duplicateInfo: null,
      })

      if (navigateOnSingleSuccess) {
        if (onFileSelect) {
          onFileSelect(item.file)
        }
        if (onExtractionSuccess) {
          onExtractionSuccess(result)
        }
      }
      return { ok: true, result }
    } catch (err) {
      if (err instanceof ApiError && err.code === 'duplicate_report') {
        patchItem(item.id, {
          status: 'duplicate',
          progress: 0,
          duplicateInfo: {
            existingReportId: err.extra?.existing_report_id || null,
            existingFilename: err.extra?.existing_filename || item.name,
            existingCreatedAt: err.extra?.existing_created_at || null,
          },
        })
        return { ok: false, duplicate: true }
      }

      const errorMessage = err?.message || copy.uploadFailed
      patchItem(item.id, {
        status: 'failed',
        progress: 0,
        error: errorMessage,
        errorCode: err?.code || null,
      })
      return { ok: false, error: errorMessage }
    }
  }

  const handleSubmitAll = async () => {
    const readyItems = items.filter((item) => item.status === 'ready')
    if (readyItems.length === 0 || isUploading) return

    const navigateOnSingleSuccess = items.length === 1 && readyItems.length === 1
    setIsUploading(true)
    setGlobalError('')
    setQueueProgress({ completed: 0, total: readyItems.length })

    let completedCount = 0
    for (const item of readyItems) {
      await uploadSingleItem(item, {
        allowDuplicate: false,
        navigateOnSingleSuccess,
      })
      completedCount += 1
      setQueueProgress({ completed: completedCount, total: readyItems.length })
    }

    setIsUploading(false)
    setQueueProgress(null)
  }

  const handleRetryOrDuplicate = async (itemId, allowDuplicate = false) => {
    const target = items.find((entry) => entry.id === itemId)
    if (!target || isUploading) return

    const navigateOnSingleSuccess = items.length === 1
    setIsUploading(true)
    setGlobalError('')
    setQueueProgress({ completed: 0, total: 1 })
    await uploadSingleItem(target, {
      allowDuplicate,
      navigateOnSingleSuccess,
    })
    setIsUploading(false)
    setQueueProgress(null)
  }

  return (
    <div className="mx-auto max-w-6xl px-4 py-10 sm:px-6 sm:py-12 lg:px-8">
      <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
        <button
          type="button"
          onClick={() => onNavigate('dashboard')}
          className="inline-flex items-center gap-1.5 text-sm font-medium text-[#59615E] transition-colors hover:text-[#2E7458] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#B4BEB9] dark:hover:text-[#8CE7C0]"
        >
          <ArrowLeftIcon className="h-4 w-4" />
          {copy.backDashboard}
        </button>
        <button
          type="button"
          onClick={() => onNavigate('reports')}
          className="inline-flex items-center gap-1.5 text-xs font-semibold text-[#2E7458] hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
        >
          <span>{copy.myReports}</span>
          <ArrowRightIcon className="h-3.5 w-3.5" />
        </button>
      </div>

      <div className="grid gap-8 lg:grid-cols-12">
        {/* Main Upload Column */}
        <div className="min-w-0 space-y-6 lg:col-span-8">
          <div className="rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:p-8 dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="border-b border-[#EFECE5] pb-5 dark:border-[#222F2A]">
              <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#2E7458] uppercase dark:text-[#70D0A8]">
                {copy.uploadStep}
              </p>
              <h1 className="font-display mt-1.5 text-2xl font-semibold tracking-tight text-[#141817] dark:text-[#F2F5F3]">
                {copy.uploadTitle}
              </h1>
              <p className="mt-2 text-sm leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
                {copy.uploadDescription}{' '}
                <span className="inline-block rounded bg-[#F7F5F0] px-1.5 py-0.5 font-mono text-[11px] font-medium text-[#141817] dark:bg-[#18221E] dark:text-[#8CE7C0]">
                  {copy.selectedFormatsLabel}
                </span>{' '}
                {copy.privateStorage}
              </p>
            </div>

            <div className="mt-6">
              <DropzoneUploader
                language={language}
                items={items}
                onFilesAdd={handleFilesAdd}
                onItemRemove={handleItemRemove}
                onRetryItem={(itemId) => handleRetryOrDuplicate(itemId, false)}
                onResolveDuplicate={(itemId) =>
                  handleRetryOrDuplicate(itemId, true)
                }
                onOpenExistingReport={onOpenExistingReport}
                onOpenCompletedReport={(result) => {
                  const matched = items.find((entry) => entry.result?.report_id === result?.report_id)
                  if (matched?.file && onFileSelect) {
                    onFileSelect(matched.file)
                  }
                  onExtractionSuccess?.(result)
                }}
                onClearAll={handleClearAll}
                onSubmitAll={handleSubmitAll}
                onNavigate={onNavigate}
                isUploading={isUploading}
                queueProgress={queueProgress}
                globalError={globalError}
              />
            </div>
          </div>

          <DisclaimerBanner language={language} variant="subtle" />
        </div>

        {/* Guidance Sidebar */}
        <aside className="min-w-0 space-y-5 lg:col-span-4">
          <div className="rounded-2xl border border-[#E3DFD6] bg-white p-6 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] dark:bg-[#12221C]">
                <FileDocxIcon className="h-4 w-4" />
              </div>
              <h2 className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                {copy.uploadRequirements}
              </h2>
            </div>

            <dl className="mt-4 space-y-3.5 text-sm">
              <div className="border-b border-[#EFECE5] pb-3 dark:border-[#222F2A]">
                <dt className="text-xs font-medium text-[#59615E] dark:text-[#A5B0AA]">
                  {copy.acceptedFormat}
                </dt>
                <dd className="mt-1 font-mono text-xs font-medium text-[#141817] dark:text-[#F2F5F3]">
                  {copy.docxOnly}
                </dd>
              </div>
              <div className="border-b border-[#EFECE5] pb-3 dark:border-[#222F2A]">
                <dt className="text-xs font-medium text-[#59615E] dark:text-[#A5B0AA]">
                  {copy.maxFileSize}
                </dt>
                <dd className="mt-1 font-mono text-xs font-medium text-[#141817] dark:text-[#F2F5F3]">
                  {copy.tenMb}
                </dd>
              </div>
              <div>
                <dt className="text-xs font-medium text-[#59615E] dark:text-[#A5B0AA]">
                  {copy.processingScope}
                </dt>
                <dd className="mt-1 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
                  {copy.processingScopeText}
                </dd>
                <p className="mt-2 rounded-lg border border-[#E5E1D8] bg-[#FAF9F5] px-2.5 py-2 text-[11px] leading-relaxed text-[#59615E] dark:border-[#23312C] dark:bg-[#0F1714] dark:text-[#A5B0AA]">
                  {copy.scannedPdfHint}
                </p>
              </div>
            </dl>
          </div>

          <div className="rounded-2xl border border-[#DED9CE] bg-[#EFECE5] p-6 shadow-xs dark:border-[#24322D] dark:bg-[#17211D]">
            <h2 className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
              {copy.sourceGrounded}
            </h2>
            <p className="mt-2 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
              {copy.sourceGroundedText}
            </p>
            <button
              type="button"
              onClick={() => onNavigate('reports')}
              className="mt-4 inline-flex items-center gap-1.5 text-xs font-semibold text-[#2E7458] transition-colors hover:text-[#141817] dark:text-[#70D0A8] dark:hover:text-[#8CE7C0]"
            >
              <span>{copy.myReports}</span>
              <ArrowRightIcon className="h-3.5 w-3.5" />
            </button>
          </div>
        </aside>
      </div>
    </div>
  )
}
