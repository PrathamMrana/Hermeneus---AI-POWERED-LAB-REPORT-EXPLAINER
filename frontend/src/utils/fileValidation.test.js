import assert from 'node:assert/strict'
import test from 'node:test'
import {
  formatFileSize,
  getFileExtension,
  getFormatBadgeLabel,
  MAX_FILE_SIZE_BYTES,
  SUPPORTED_EXTENSIONS,
  validateDocxFile,
  validateMedicalReportFile,
  validateMedicalReportFiles,
} from './fileValidation.js'

function mockFile(name, size = 1024, type = '') {
  return { name, size, type }
}

test('validates all supported medical report extensions cleanly', () => {
  for (const ext of SUPPORTED_EXTENSIONS) {
    const file = mockFile(`lab_report${ext}`, 2048)
    const result = validateMedicalReportFile(file)
    assert.equal(result.valid, true, `Expected ${ext} to be valid`)
    assert.equal(result.errorCode, null)
    assert.equal(result.extension, ext)
  }
})

test('rejects unsupported, empty, and oversized files with structured error codes', () => {
  const unsupported = validateMedicalReportFile(mockFile('scan.png', 2048, 'image/png'))
  assert.equal(unsupported.valid, false)
  assert.equal(unsupported.errorCode, 'unsupported_type')
  assert.equal(unsupported.detectedType, '.png')

  const empty = validateMedicalReportFile(mockFile('empty.pdf', 0))
  assert.equal(empty.valid, false)
  assert.equal(empty.errorCode, 'empty_file')

  const oversized = validateMedicalReportFile(
    mockFile('huge.pdf', MAX_FILE_SIZE_BYTES + 1024)
  )
  assert.equal(oversized.valid, false)
  assert.equal(oversized.errorCode, 'too_large')
  assert.ok(oversized.formattedSize)

  const missing = validateMedicalReportFile(null)
  assert.equal(missing.valid, false)
  assert.equal(missing.errorCode, 'no_file')
})

test('partitions multi-file selection into valid and rejected batches', () => {
  const { validFiles, rejectedFiles } = validateMedicalReportFiles([
    mockFile('cbc.pdf', 1500),
    mockFile('lipids.txt', 800),
    mockFile('legacy.doc', 2500),
    mockFile('bad.exe', 1000),
    mockFile('empty.odt', 0),
  ])

  assert.equal(validFiles.length, 3)
  assert.deepEqual(
    validFiles.map((f) => f.name),
    ['cbc.pdf', 'lipids.txt', 'legacy.doc']
  )
  assert.equal(rejectedFiles.length, 2)
  assert.equal(rejectedFiles[0].errorCode, 'unsupported_type')
  assert.equal(rejectedFiles[1].errorCode, 'empty_file')
})

test('helpers format extensions, badges, and sizes accurately and preserve validateDocxFile alias', () => {
  assert.equal(getFileExtension('Report.Final.RTF'), '.rtf')
  assert.equal(getFileExtension('README'), '')
  assert.equal(getFormatBadgeLabel('report.odt'), 'ODT')
  assert.equal(getFormatBadgeLabel('README'), 'FILE')
  assert.equal(formatFileSize(512), '512 B')
  assert.equal(formatFileSize(2048), '2.0 KB')
  assert.equal(validateDocxFile(mockFile('sample.docx', 512)).valid, true)
})
