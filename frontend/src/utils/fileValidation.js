export const MAX_FILE_SIZE_MB = 10
export const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024

export const SUPPORTED_EXTENSIONS = ['.pdf', '.docx', '.doc', '.txt', '.rtf', '.odt', '.jpg', '.jpeg', '.png']

export const SUPPORTED_FORMAT_LABELS = {
  '.pdf': 'PDF Document',
  '.docx': 'Word (.docx)',
  '.doc': 'Word 97-2003 (.doc)',
  '.txt': 'Plain Text (.txt)',
  '.rtf': 'Rich Text (.rtf)',
  '.odt': 'OpenDocument (.odt)',
  '.jpg': 'JPEG Image (.jpg)',
  '.jpeg': 'JPEG Image (.jpeg)',
  '.png': 'PNG Image (.png)',
}

export const SUPPORTED_MIME_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'application/msword',
  'application/vnd.ms-word',
  'text/plain',
  'application/rtf',
  'text/rtf',
  'application/vnd.oasis.opendocument.text',
  'image/jpeg',
  'image/png',
]

export const SUPPORTED_ACCEPT_ATTR = [
  ...SUPPORTED_EXTENSIONS,
  ...SUPPORTED_MIME_TYPES,
].join(',')

export function getFileExtension(fileName = '') {
  const name = String(fileName || '').trim().toLowerCase()
  const dotIdx = name.lastIndexOf('.')
  if (dotIdx <= 0) {
    return ''
  }
  return name.slice(dotIdx)
}

export function getFormatBadgeLabel(fileName = '') {
  const ext = getFileExtension(fileName)
  return ext ? ext.slice(1).toUpperCase() : 'FILE'
}

export function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  if (bytes < 1024) return `${bytes} B`
  const kb = bytes / 1024
  if (kb < 1024) return `${kb.toFixed(1)} KB`
  const mb = kb / 1024
  return `${mb.toFixed(2)} MB`
}

/**
 * Validates that a candidate File object is one of the supported medical report
 * formats (.pdf, .docx, .doc, .txt, .rtf, .odt, .jpg, .jpeg, .png), non-empty, and within 10 MB.
 */
export function validateMedicalReportFile(file) {
  if (!file) {
    return {
      valid: false,
      errorCode: 'no_file',
      extension: '',
      error: 'No file was selected.',
    }
  }

  const fileName = file.name || ''
  const extension = getFileExtension(fileName)

  if (!SUPPORTED_EXTENSIONS.includes(extension)) {
    const detected = fileName.includes('.')
      ? extension
      : file.type || 'unknown file type'
    return {
      valid: false,
      errorCode: 'unsupported_type',
      extension,
      detectedType: detected,
      error: `Unsupported file type (${detected}). Supported formats: ${SUPPORTED_EXTENSIONS.join(', ')}.`,
    }
  }

  if (file.size === 0) {
    return {
      valid: false,
      errorCode: 'empty_file',
      extension,
      error: `The selected ${extension} file is empty (0 bytes). Please choose a non-empty laboratory report.`,
    }
  }

  if (file.size > MAX_FILE_SIZE_BYTES) {
    const formattedSize = formatFileSize(file.size)
    return {
      valid: false,
      errorCode: 'too_large',
      extension,
      formattedSize,
      error: `The file size (${formattedSize}) exceeds the ${MAX_FILE_SIZE_MB} MB upload limit.`,
    }
  }

  return {
    valid: true,
    errorCode: null,
    extension,
    error: null,
  }
}

/**
 * Validates a FileList or Array of File objects for multi-file queueing.
 */
export function validateMedicalReportFiles(fileList) {
  const candidates = Array.from(fileList || [])
  const validFiles = []
  const rejectedFiles = []

  for (const file of candidates) {
    const result = validateMedicalReportFile(file)
    if (result.valid) {
      validFiles.push(file)
    } else {
      rejectedFiles.push({ file, ...result })
    }
  }

  return { validFiles, rejectedFiles }
}

// Backward-compatible alias
export const validateDocxFile = validateMedicalReportFile
