import { useId, useRef, useState } from 'react'
import {
  formatFileSize,
  getFormatBadgeLabel,
  MAX_FILE_SIZE_MB,
  SUPPORTED_ACCEPT_ATTR,
  SUPPORTED_EXTENSIONS,
  validateMedicalReportFiles,
} from '../utils/fileValidation.js'
import {
  formatWorkspaceCopy,
  getWorkspaceCopy,
} from '../utils/workspaceLocalization.js'
import {
  AlertCircleIcon,
  ArrowRightIcon,
  CheckCircleIcon,
  FileDocxIcon,
  RefreshIcon,
  ShieldCheckIcon,
  TrashIcon,
  UploadCloudIcon,
} from './Icons.jsx'

const FORMAT_BADGE_STYLES = {
  PDF: 'border-[#C84B31]/25 bg-[#FDF0ED] text-[#8F2D19] dark:border-[#E27B65]/30 dark:bg-[#2C1815] dark:text-[#F6A796]',
  DOCX: 'border-[#2E7458]/25 bg-[#E6F4ED] text-[#1D543D] dark:border-[#6FD0A8]/30 dark:bg-[#12261E] dark:text-[#8CE7C0]',
  DOC: 'border-[#336699]/25 bg-[#EEF4FB] text-[#1F4975] dark:border-[#78B0E8]/30 dark:bg-[#15202E] dark:text-[#9AC9F7]',
  ODT: 'border-[#6D4C9E]/25 bg-[#F3EEF9] text-[#4E3179] dark:border-[#B392E8]/30 dark:bg-[#20192D] dark:text-[#C8B0F3]',
  RTF: 'border-[#9A6A25]/25 bg-[#FBF4E7] text-[#7A5117] dark:border-[#DCA45A]/30 dark:bg-[#261E12] dark:text-[#F0C27B]',
  TXT: 'border-[#59615E]/25 bg-[#F2F4F3] text-[#353C39] dark:border-[#8B9892]/30 dark:bg-[#1C2622] dark:text-[#C9D2CE]',
  JPG: 'border-[#1E7E8C]/25 bg-[#EAF6F8] text-[#145963] dark:border-[#63C8D6]/30 dark:bg-[#112428] dark:text-[#8BE0EC]',
  JPEG: 'border-[#1E7E8C]/25 bg-[#EAF6F8] text-[#145963] dark:border-[#63C8D6]/30 dark:bg-[#112428] dark:text-[#8BE0EC]',
  PNG: 'border-[#1E7E8C]/25 bg-[#EAF6F8] text-[#145963] dark:border-[#63C8D6]/30 dark:bg-[#112428] dark:text-[#8BE0EC]',
}

function getValidationErrorMessage(item, copy) {
  const ext = item.extension || item.detectedType || 'file'
  if (item.errorCode === 'no_file') {
    return copy.noFileSelected
  }
  if (item.errorCode === 'unsupported_type') {
    return formatWorkspaceCopy(copy.unsupportedFileType, { type: ext })
  }
  if (item.errorCode === 'empty_file') {
    return formatWorkspaceCopy(copy.emptyFile, { type: ext })
  }
  if (item.errorCode === 'too_large') {
    return formatWorkspaceCopy(copy.fileTooLarge, {
      limit: MAX_FILE_SIZE_MB,
      size: item.formattedSize || formatFileSize(item.file?.size || 0),
    })
  }
  return item.error || copy.fileSelectionFailed
}

function renderStatusBadge(item, copy) {
  if (item.status === 'uploading') {
    return (
      <span className="inline-flex items-center rounded-full bg-[#E6F4ED] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#1D543D] dark:bg-[#152B22] dark:text-[#8CE7C0]">
        {copy.uploadingStatus} {item.progress}%
      </span>
    )
  }
  if (item.status === 'extracting') {
    return (
      <span className="inline-flex items-center rounded-full bg-[#E6F4ED] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#1D543D] dark:bg-[#152B22] dark:text-[#8CE7C0]">
        {copy.extractingStatus}
      </span>
    )
  }
  if (item.status === 'completed') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-[#E6F4ED] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#1D543D] dark:bg-[#152B22] dark:text-[#8CE7C0]">
        <CheckCircleIcon className="h-3 w-3" />
        {copy.completedStatus}
      </span>
    )
  }
  if (item.status === 'duplicate') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-[#FBF4E7] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#8C5B16] dark:bg-[#2B2214] dark:text-[#F0C27B]">
        <AlertCircleIcon className="h-3 w-3" />
        {copy.duplicateStatus}
      </span>
    )
  }
  if (item.status === 'failed') {
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-[#FDF0ED] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#B53D26] dark:bg-[#2E1815] dark:text-[#F49A87]">
        <AlertCircleIcon className="h-3 w-3" />
        {copy.failedStatus}
      </span>
    )
  }
  return (
    <span className="inline-flex items-center rounded-full border border-[#E3DFD6] bg-[#F7F5F0] px-2.5 py-0.5 font-mono text-[11px] font-medium text-[#4D5652] dark:border-[#2C3B35] dark:bg-[#18221E] dark:text-[#A5B0AA]">
      {copy.queuedStatus}
    </span>
  )
}

export default function DropzoneUploader({
  language = 'en',
  items = [],
  onFilesAdd,
  onItemRemove,
  onRetryItem,
  onResolveDuplicate,
  onOpenExistingReport,
  onOpenCompletedReport,
  onClearAll,
  onSubmitAll,
  onNavigate,
  isUploading = false,
  queueProgress = null,
  globalError = '',
}) {
  const inputId = useId()
  const fileInputRef = useRef(null)
  const [isDragging, setIsDragging] = useState(false)
  const [validationErrors, setValidationErrors] = useState([])
  const copy = getWorkspaceCopy(language)

  const handleCandidateFiles = (fileList) => {
    if (!fileList || fileList.length === 0) {
      setValidationErrors([copy.noFileSelected])
      return
    }

    const { validFiles, rejectedFiles } = validateMedicalReportFiles(fileList)
    if (rejectedFiles.length > 0) {
      setValidationErrors(
        rejectedFiles.map((item) => {
          const msg = getValidationErrorMessage(item, copy)
          return item.file?.name ? `${item.file.name}: ${msg}` : msg
        })
      )
    } else {
      setValidationErrors([])
    }

    if (validFiles.length > 0 && onFilesAdd) {
      onFilesAdd(validFiles)
    }
  }

  const handleDrop = (event) => {
    event.preventDefault()
    event.stopPropagation()
    setIsDragging(false)
    if (isUploading) return
    handleCandidateFiles(event.dataTransfer?.files)
  }

  const handleInputChange = (event) => {
    handleCandidateFiles(event.target.files)
    event.target.value = ''
  }

  const readyCount = items.filter((item) => item.status === 'ready').length
  const completedItems = items.filter((item) => item.status === 'completed')
  const hasItems = items.length > 0

  return (
    <div className="space-y-4">
      <input
        id={inputId}
        ref={fileInputRef}
        type="file"
        multiple
        accept={SUPPORTED_ACCEPT_ATTR}
        onChange={handleInputChange}
        className="sr-only"
      />

      {/* Drop Zone */}
      <div
        role="button"
        tabIndex={0}
        aria-label={copy.dragDrop}
        onClick={() => {
          if (!isUploading) fileInputRef.current?.click()
        }}
        onKeyDown={(event) => {
          if (isUploading) return
          if (event.key === 'Enter' || event.key === ' ') {
            event.preventDefault()
            fileInputRef.current?.click()
          }
        }}
        onDragEnter={(event) => {
          event.preventDefault()
          event.stopPropagation()
          if (!isUploading) setIsDragging(true)
        }}
        onDragOver={(event) => {
          event.preventDefault()
          event.stopPropagation()
          if (!isUploading) setIsDragging(true)
        }}
        onDragLeave={(event) => {
          event.preventDefault()
          event.stopPropagation()
          setIsDragging(false)
        }}
        onDrop={handleDrop}
        className={`group relative rounded-2xl border-2 border-dashed text-center transition-all duration-150 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] ${
          hasItems ? 'p-5 sm:p-6' : 'p-7 sm:p-10'
        } ${
          isUploading
            ? 'cursor-not-allowed border-[#D5CFC2] bg-[#F7F5F0]/80 opacity-80 dark:border-[#24322D] dark:bg-[#101815]/80'
            : isDragging
              ? 'cursor-pointer border-[#2E7458] bg-[#E6F4ED]/65 dark:border-[#6FD0A8] dark:bg-[#12261E]/75'
              : validationErrors.length > 0
                ? 'cursor-pointer border-[#C84B31]/60 bg-[#FDF7F5] dark:border-[#E27B65]/50 dark:bg-[#221412]'
                : 'cursor-pointer border-[#D5CFC2] bg-[#FAF9F5] hover:border-[#2E7458] hover:bg-[#F3EFE6] dark:border-[#2A3A34] dark:bg-[#101815] dark:hover:border-[#6FD0A8] dark:hover:bg-[#15211C]'
        }`}
      >
        <div
          className={`mx-auto flex items-center justify-center rounded-xl transition-colors ${
            hasItems ? 'h-10 w-10' : 'h-12 w-12'
          } ${
            isDragging
              ? 'bg-[#2E7458] text-white dark:bg-[#6FD0A8] dark:text-[#080D0B]'
              : 'bg-[#090C0B] text-[#6FD0A8] dark:bg-[#162721] dark:text-[#8CE7C0]'
          }`}
        >
          <UploadCloudIcon className={hasItems ? 'h-5 w-5' : 'h-6 w-6'} />
        </div>

        <h3 className="font-display mt-3.5 text-base font-semibold text-[#141817] sm:text-lg dark:text-[#F2F5F3]">
          {isDragging ? copy.fileDrop : copy.dragDrop}
        </h3>
        <p className="mx-auto mt-1.5 max-w-lg text-xs leading-relaxed text-[#59615E] sm:text-sm dark:text-[#B4BEB9]">
          {copy.acceptedLimit}
        </p>

        {/* Format pills */}
        <div className="mt-4 flex flex-wrap items-center justify-center gap-1.5">
          {SUPPORTED_EXTENSIONS.map((ext) => {
            const label = ext.slice(1).toUpperCase()
            return (
              <span
                key={ext}
                className={`rounded-md border px-2 py-0.5 font-mono text-[11px] font-semibold ${
                  FORMAT_BADGE_STYLES[label] || FORMAT_BADGE_STYLES.TXT
                }`}
              >
                {ext}
              </span>
            )
          })}
        </div>

        <div className="mt-5 flex flex-wrap items-center justify-center gap-2.5">
          <button
            type="button"
            disabled={isUploading}
            onClick={(event) => {
              event.stopPropagation()
              fileInputRef.current?.click()
            }}
            className="inline-flex items-center gap-2 rounded-full bg-[#090C0B] px-5 py-2.5 text-xs font-semibold text-[#6FD0A8] transition-colors hover:bg-[#18221E] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] disabled:opacity-50 sm:text-sm dark:bg-[#6FD0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
          >
            <FileDocxIcon className="h-4 w-4 shrink-0" />
            <span>{hasItems ? copy.addMoreFiles : copy.browseFiles}</span>
          </button>
        </div>

        <p className="mt-3 text-[11px] text-[#6B736E] dark:text-[#96A29C]">
          {copy.multiFileHint}
        </p>
      </div>

      {/* Client Validation Messages */}
      {validationErrors.length > 0 && (
        <div
          role="alert"
          className="rounded-xl border border-[#C84B31]/35 bg-[#FDF7F5] px-4 py-3 text-sm text-[#171C19] dark:border-[#E27B65]/40 dark:bg-[#241614] dark:text-[#F2F5F3]"
        >
          <div className="flex items-start gap-2.5">
            <AlertCircleIcon className="mt-0.5 h-5 w-5 shrink-0 text-[#C84B31] dark:text-[#F49A87]" />
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-[#8F2D19] dark:text-[#F49A87]">
                {copy.fileSelectionFailed}
              </p>
              <ul className="mt-1 space-y-1 text-xs leading-relaxed text-[#59615E] dark:text-[#D1D8D4]">
                {validationErrors.map((err, idx) => (
                  <li key={idx} className="break-words">
                    {err}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      {/* Global Server Error */}
      {globalError && (
        <div
          role="alert"
          className="rounded-xl border border-[#C84B31]/35 bg-[#FDF7F5] px-4 py-3 text-sm text-[#171C19] dark:border-[#E27B65]/40 dark:bg-[#241614] dark:text-[#F2F5F3]"
        >
          <div className="flex items-start gap-2.5">
            <AlertCircleIcon className="mt-0.5 h-5 w-5 shrink-0 text-[#C84B31] dark:text-[#F49A87]" />
            <div className="min-w-0 flex-1">
              <p className="text-xs font-semibold text-[#8F2D19] dark:text-[#F49A87]">
                {copy.extractionFailed}
              </p>
              <p className="mt-0.5 text-xs leading-relaxed break-words text-[#59615E] dark:text-[#D1D8D4]">
                {globalError}
              </p>
            </div>
          </div>
        </div>
      )}

      {/* Queued / Active Files List */}
      {hasItems && (
        <div className="rounded-2xl border border-[#E3DFD6] bg-white p-4 shadow-xs sm:p-5 dark:border-[#24322D] dark:bg-[#131C19]">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#EFECE5] pb-3 dark:border-[#222F2A]">
            <p className="font-mono text-xs font-medium text-[#59615E] dark:text-[#A5B0AA]">
              {formatWorkspaceCopy(copy.queueSummary, {
                total: items.length,
                ready: readyCount,
                completed: completedItems.length,
              })}
            </p>
            {!isUploading && (
              <button
                type="button"
                onClick={onClearAll}
                className="text-xs font-medium text-[#59615E] transition-colors hover:text-[#C84B31] dark:text-[#A5B0AA] dark:hover:text-[#F49A87]"
              >
                {copy.clearQueue}
              </button>
            )}
          </div>

          <ul className="mt-3 space-y-3">
            {items.map((item) => {
              const badgeLabel = getFormatBadgeLabel(item.name)
              const badgeClass =
                FORMAT_BADGE_STYLES[badgeLabel] || FORMAT_BADGE_STYLES.TXT
              const isItemActive =
                item.status === 'uploading' || item.status === 'extracting'

              return (
                <li
                  key={item.id}
                  className="rounded-xl border border-[#E5E1D8] bg-[#FAF9F5] p-3.5 transition-colors dark:border-[#23312C] dark:bg-[#0F1714]"
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="flex min-w-0 flex-1 items-start gap-3">
                      <span
                        className={`mt-0.5 inline-flex shrink-0 items-center justify-center rounded-lg border px-2 py-1 font-mono text-[11px] font-bold tracking-wide ${badgeClass}`}
                      >
                        {badgeLabel}
                      </span>

                      <div className="min-w-0 flex-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <p
                            title={item.name}
                            className="truncate text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]"
                          >
                            {item.name}
                          </p>
                          {renderStatusBadge(item, copy)}
                        </div>
                        <p className="mt-1 font-mono text-xs text-[#59615E] dark:text-[#A5B0AA]">
                          {formatWorkspaceCopy(copy.fileSize, {
                            size: formatFileSize(item.sizeBytes),
                            bytes: item.sizeBytes.toLocaleString(),
                          })}
                        </p>

                        {item.status === 'ready' && (
                          <div className="mt-1.5 inline-flex items-center gap-1.5 text-[11px] text-[#2E7458] dark:text-[#70D0A8]">
                            <ShieldCheckIcon className="h-3.5 w-3.5 shrink-0" />
                            <span>
                              {formatWorkspaceCopy(copy.docxValidated, {
                                format: badgeLabel,
                              })}
                            </span>
                          </div>
                        )}
                      </div>
                    </div>

                    <div className="flex shrink-0 items-center gap-1.5">
                      {item.status === 'completed' && item.result?.report_id && (
                        <button
                          type="button"
                          onClick={() => onOpenCompletedReport?.(item.result)}
                          className="inline-flex items-center gap-1 rounded-full bg-[#090C0B] px-3 py-1.5 text-xs font-semibold text-[#6FD0A8] transition-colors hover:bg-[#18221E] dark:bg-[#6FD0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
                        >
                          <span>{copy.openResults}</span>
                          <ArrowRightIcon className="h-3 w-3" />
                        </button>
                      )}

                      {item.status === 'failed' && !isUploading && (
                        <button
                          type="button"
                          onClick={() => onRetryItem?.(item.id)}
                          className="inline-flex items-center gap-1 rounded-full border border-[#D5CFC2] bg-white px-3 py-1.5 text-xs font-semibold text-[#141817] transition-colors hover:border-[#2E7458] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#6FD0A8]"
                        >
                          <RefreshIcon className="h-3 w-3" />
                          <span>{copy.retryUpload}</span>
                        </button>
                      )}

                      {!isItemActive && (
                        <button
                          type="button"
                          aria-label={`${copy.remove} ${item.name}`}
                          onClick={() => onItemRemove?.(item.id)}
                          className="inline-flex items-center justify-center rounded-lg border border-transparent p-1.5 text-[#626B65] transition-colors hover:border-[#C84B31]/30 hover:bg-[#FDF0ED] hover:text-[#C84B31] dark:text-[#A5B0AA] dark:hover:border-[#E27B65]/30 dark:hover:bg-[#2E1815] dark:hover:text-[#F49A87]"
                        >
                          <TrashIcon className="h-4 w-4" />
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Progress Bar during upload / extraction */}
                  {isItemActive && (
                    <div className="mt-3">
                      <div className="flex items-center justify-between text-[11px] font-medium text-[#59615E] dark:text-[#A5B0AA]">
                        <span>
                          {item.status === 'uploading'
                            ? copy.uploading
                            : copy.runningValidation}
                        </span>
                        <span className="font-mono">{item.progress}%</span>
                      </div>
                      <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-[#E3DFD6] dark:bg-[#1F2C27]">
                        <div
                          className={`h-full rounded-full transition-all duration-200 ${
                            item.status === 'extracting'
                              ? 'w-full animate-pulse bg-[#2E7458] dark:bg-[#6FD0A8]'
                              : 'bg-[#2E7458] dark:bg-[#6FD0A8]'
                          }`}
                          style={
                            item.status === 'uploading'
                              ? { width: `${Math.max(item.progress, 8)}%` }
                              : undefined
                          }
                        />
                      </div>
                    </div>
                  )}

                  {/* Per-item Error */}
                  {item.status === 'failed' && item.error && (
                    <div className="mt-3 rounded-lg border border-[#C84B31]/25 bg-[#FDF0ED]/80 px-3 py-2 text-xs leading-relaxed break-words text-[#8F2D19] dark:border-[#E27B65]/30 dark:bg-[#241614] dark:text-[#F49A87]">
                      {item.error}
                    </div>
                  )}

                  {/* Per-item Duplicate Conflict */}
                  {item.status === 'duplicate' && (
                    <div className="mt-3 rounded-lg border border-[#DCA45A]/45 bg-[#FBF4E7]/85 px-3 py-2.5 text-xs text-[#171C19] dark:border-[#DCA45A]/35 dark:bg-[#231D13] dark:text-[#F2F5F3]">
                      <p className="font-semibold">{copy.duplicateTitle}</p>
                      <p className="mt-0.5 leading-relaxed text-[#626B65] dark:text-[#B4BEB9]">
                        {copy.duplicateDetails}
                      </p>
                      <div className="mt-2.5 flex flex-wrap gap-2">
                        {item.duplicateInfo?.existingReportId && (
                          <button
                            type="button"
                            onClick={() =>
                              onOpenExistingReport?.(
                                item.duplicateInfo.existingReportId
                              )
                            }
                            className="inline-flex items-center gap-1 rounded-full bg-[#090C0B] px-3 py-1 text-xs font-semibold text-[#6FD0A8] dark:bg-[#6FD0A8] dark:text-[#080D0B]"
                          >
                            {copy.openExisting}
                          </button>
                        )}
                        <button
                          type="button"
                          disabled={isUploading}
                          onClick={() => onResolveDuplicate?.(item.id)}
                          className="inline-flex items-center gap-1 rounded-full border border-[#D5CFC2] bg-white px-3 py-1 text-xs font-semibold text-[#141817] hover:border-[#2E7458] disabled:opacity-50 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#6FD0A8]"
                        >
                          {copy.uploadCopy}
                        </button>
                      </div>
                    </div>
                  )}

                  {/* Per-item Completion Summary */}
                  {item.status === 'completed' && item.result && (
                    <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      <span className="font-mono">
                        {formatWorkspaceCopy(copy.reportCounts, {
                          count: item.result.parameters?.length || 0,
                          complete:
                            item.result.parameters?.filter(
                              (p) => !p.missing_fields?.length
                            ).length || 0,
                          partial:
                            item.result.parameters?.filter(
                              (p) => (p.missing_fields?.length || 0) > 0
                            ).length || 0,
                        })}
                      </span>
                      {item.result.document_structure?.warnings?.length > 0 && (
                        <span className="text-[11px] font-medium text-[#9A6A25] dark:text-[#F0C27B]">
                          · {item.result.document_structure.warnings[0]}
                        </span>
                      )}
                    </div>
                  )}
                </li>
              )
            })}
          </ul>

          {/* Primary Batch Action Footer */}
          <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-[#EFECE5] pt-4 dark:border-[#222F2A]">
            <p className="text-xs text-[#59615E] dark:text-[#A5B0AA]">
              {isUploading && queueProgress
                ? formatWorkspaceCopy(copy.extractingQueue, queueProgress)
                : copy.privateValidation}
            </p>

            <div className="flex flex-wrap items-center gap-2.5">
              {completedItems.length >= 2 && onNavigate && !isUploading && (
                <button
                  type="button"
                  onClick={() => onNavigate('timeline')}
                  className="inline-flex items-center gap-1.5 rounded-full border border-[#2E7458] bg-[#E6F4ED] px-4 py-2 text-xs font-semibold text-[#1D543D] transition-colors hover:bg-[#D4ECDF] dark:border-[#6FD0A8]/50 dark:bg-[#142920] dark:text-[#8CE7C0] dark:hover:bg-[#1B352A]"
                >
                  <span>{copy.compareCompletedInTimeline}</span>
                  <ArrowRightIcon className="h-3.5 w-3.5" />
                </button>
              )}

              {readyCount > 0 && (
                <button
                  type="button"
                  disabled={isUploading}
                  onClick={onSubmitAll}
                  className="inline-flex items-center gap-2 rounded-full bg-[#090C0B] px-5 py-2.5 text-xs font-semibold text-[#6FD0A8] shadow-xs transition-all hover:bg-[#18221E] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] disabled:cursor-not-allowed disabled:opacity-60 sm:text-sm dark:bg-[#6FD0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
                >
                  <span>
                    {isUploading
                      ? copy.extractingReport
                      : readyCount === 1 && items.length === 1
                        ? copy.extractReport
                        : formatWorkspaceCopy(copy.extractAllReports, {
                            count: readyCount,
                          })}
                  </span>
                  <ArrowRightIcon className="h-4 w-4" />
                </button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
