const API_BASE_URL = (import.meta.env?.VITE_API_BASE_URL || '').replace(
  /\/+$/,
  ''
)

export class ApiError extends Error {
  constructor(message, { status = 0, code = null, extra = null } = {}) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.code = code
    this.extra = extra
  }
}

let unauthorizedHandler = null
let currentUserRequest = null

export function setUnauthorizedHandler(handler) {
  unauthorizedHandler = handler
}

function _extractErrorDetail(payload, fallbackStatus) {
  if (payload && typeof payload.detail === 'string') {
    return { message: payload.detail, code: null, extra: null }
  }
  if (payload && typeof payload.detail === 'object' && payload.detail !== null) {
    return {
      message: payload.detail.message || `Request failed with status ${fallbackStatus}.`,
      code: payload.detail.code || null,
      extra: payload.detail,
    }
  }
  if (Array.isArray(payload?.detail) && payload.detail.length > 0) {
    const firstMsg = payload.detail[0]?.msg
    if (firstMsg) {
      return { message: firstMsg, code: null, extra: null }
    }
  }
  return {
    message: `Request failed with status ${fallbackStatus}.`,
    code: null,
    extra: null,
  }
}

async function apiRequest(path, { method = 'GET', body = null, notifyUnauthorized = true } = {}) {
  const headers = {}
  const init = {
    method,
    credentials: 'include',
    headers,
  }
  if (body !== null) {
    headers['Content-Type'] = 'application/json'
    init.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch(`${API_BASE_URL}${path}`, init)
  } catch {
    throw new ApiError(
      'Unable to reach the Hermeneus server. Ensure the FastAPI backend is running on port 8000.',
      { status: 0 }
    )
  }

  let payload
  try {
    payload = await response.json()
  } catch {
    payload = null
  }

  if (!response.ok) {
    const { message, code, extra } = _extractErrorDetail(payload, response.status)
    if (response.status === 401 && notifyUnauthorized && unauthorizedHandler) {
      unauthorizedHandler(message)
    }
    throw new ApiError(message, { status: response.status, code, extra })
  }

  return payload
}

// --- Authentication & Profile ---

export function fetchCurrentUser() {
  if (!currentUserRequest) {
    currentUserRequest = apiRequest('/api/auth/me', {
      notifyUnauthorized: false,
    }).finally(() => {
      currentUserRequest = null
    })
  }
  return currentUserRequest
}

export function registerAccount({ fullName, email, password }) {
  return apiRequest('/api/auth/register', {
    method: 'POST',
    body: { full_name: fullName, email, password },
    notifyUnauthorized: false,
  })
}

export function loginAccount({ email, password }) {
  return apiRequest('/api/auth/login', {
    method: 'POST',
    body: { email, password },
    notifyUnauthorized: false,
  })
}

export function logoutAccount() {
  return apiRequest('/api/auth/logout', {
    method: 'POST',
    notifyUnauthorized: false,
  })
}

export function updateProfile({ fullName, email }) {
  return apiRequest('/api/auth/profile', {
    method: 'PATCH',
    body: { full_name: fullName, email },
  })
}

export function changePassword({ currentPassword, newPassword }) {
  return apiRequest('/api/auth/change-password', {
    method: 'POST',
    body: { current_password: currentPassword, new_password: newPassword },
  })
}

export function deleteAccount({ password }) {
  return apiRequest('/api/auth/account', {
    method: 'DELETE',
    body: { password },
  })
}

// --- Dashboard & Report History ---

export function fetchDashboard() {
  return apiRequest('/api/dashboard')
}

export function fetchReportHistory({
  q = '',
  status = 'all',
  sortBy = 'created_at',
  sortDir = 'desc',
  page = 1,
  pageSize = 10,
} = {}) {
  const params = new URLSearchParams()
  if (q.trim()) params.set('q', q.trim())
  if (status && status !== 'all') params.set('status', status)
  if (sortBy) params.set('sort_by', sortBy)
  if (sortDir) params.set('sort_dir', sortDir)
  params.set('page', String(page))
  params.set('page_size', String(pageSize))
  return apiRequest(`/api/reports?${params.toString()}`)
}

export function fetchReportById(reportId) {
  return apiRequest(`/api/reports/${encodeURIComponent(reportId)}`)
}

export function deleteReportById(reportId) {
  return apiRequest(`/api/reports/${encodeURIComponent(reportId)}`, {
    method: 'DELETE',
  })
}

// --- AI Educational Explanations & Deterministic XAI ---

const _INFLIGHT_XAI_REQUESTS = new Map()

export function fetchReportXai(reportId, { language = 'en' } = {}) {
  const key = `${reportId}:${language}`
  if (_INFLIGHT_XAI_REQUESTS.has(key)) {
    return _INFLIGHT_XAI_REQUESTS.get(key)
  }
  const reqPromise = apiRequest(
    `/api/reports/${encodeURIComponent(reportId)}/xai?language=${encodeURIComponent(language)}`
  ).finally(() => {
    _INFLIGHT_XAI_REQUESTS.delete(key)
  })
  _INFLIGHT_XAI_REQUESTS.set(key, reqPromise)
  return reqPromise
}

export function fetchCachedExplanation(reportId, { parameter = null, language = 'en' } = {}) {
  const params = new URLSearchParams()
  if (parameter) params.set('parameter', parameter)
  params.set('language', language)
  const query = `?${params.toString()}`
  return apiRequest(
    `/api/reports/${encodeURIComponent(reportId)}/explanation${query}`
  )
}

const _INFLIGHT_EXPLAIN_REQUESTS = new Map()

export function explainReport(
  reportId,
  { parameter = null, regenerate = false, language = 'en' } = {}
) {
  const key = `${reportId}:${parameter || 'full'}:${language}:${Boolean(regenerate)}`
  if (!regenerate && _INFLIGHT_EXPLAIN_REQUESTS.has(key)) {
    return _INFLIGHT_EXPLAIN_REQUESTS.get(key)
  }

  const reqPromise = apiRequest(
    `/api/reports/${encodeURIComponent(reportId)}/explain`,
    {
      method: 'POST',
      body: {
        parameter: parameter || null,
        regenerate: Boolean(regenerate),
        language,
      },
    }
  ).finally(() => {
    _INFLIGHT_EXPLAIN_REQUESTS.delete(key)
  })

  if (!regenerate) {
    _INFLIGHT_EXPLAIN_REQUESTS.set(key, reqPromise)
  }
  return reqPromise
}

// --- Health Timeline & Report Comparison ---

const _INFLIGHT_TIMELINE_LIST = new Map()
const _INFLIGHT_TIMELINE_COMPARE = new Map()
const _INFLIGHT_TIMELINE_EXPLAIN = new Map()

function _normalizeIds(reportIds = []) {
  return [
    ...new Set(
      (reportIds || [])
        .filter((id) => typeof id === 'string' || typeof id === 'number')
        .map((id) => String(id).trim())
        .filter(Boolean)
    ),
  ]
}

function _canonicalReportIdsKey(reportIds = []) {
  return _normalizeIds(reportIds).sort().join(',')
}

export function fetchTimelineReports() {
  const key = 'timeline_reports'
  if (_INFLIGHT_TIMELINE_LIST.has(key)) {
    return _INFLIGHT_TIMELINE_LIST.get(key)
  }
  const reqPromise = apiRequest('/api/reports/timeline/reports').finally(() => {
    _INFLIGHT_TIMELINE_LIST.delete(key)
  })
  _INFLIGHT_TIMELINE_LIST.set(key, reqPromise)
  return reqPromise
}

export function compareTimelineReports(reportIds, language = 'en') {
  const normalizedIds = [...new Set((reportIds || []).map((id) => String(id).trim()).filter(Boolean))]
  const key = `${_canonicalReportIdsKey(normalizedIds)}:${language}`
  if (_INFLIGHT_TIMELINE_COMPARE.has(key)) {
    return _INFLIGHT_TIMELINE_COMPARE.get(key)
  }
  const reqPromise = apiRequest('/api/reports/timeline/compare', {
    method: 'POST',
    body: { report_ids: normalizedIds, language },
  }).finally(() => {
    _INFLIGHT_TIMELINE_COMPARE.delete(key)
  })
  _INFLIGHT_TIMELINE_COMPARE.set(key, reqPromise)
  return reqPromise
}

export function explainTimelineComparison(reportIds, language = 'en') {
  const normalizedIds = [...new Set((reportIds || []).map((id) => String(id).trim()).filter(Boolean))]
  const key = `${_canonicalReportIdsKey(normalizedIds)}:${language}`
  if (_INFLIGHT_TIMELINE_EXPLAIN.has(key)) {
    return _INFLIGHT_TIMELINE_EXPLAIN.get(key)
  }
  const reqPromise = apiRequest('/api/reports/timeline/explain', {
    method: 'POST',
    body: { report_ids: normalizedIds, language },
  }).finally(() => {
    _INFLIGHT_TIMELINE_EXPLAIN.delete(key)
  })
  _INFLIGHT_TIMELINE_EXPLAIN.set(key, reqPromise)
  return reqPromise
}

// --- Authenticated Multi-Format Report Upload with Real Upload Progress ---

export function uploadReportFile(file, { allowDuplicate = false, onProgress = null } = {}) {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest()
    const query = allowDuplicate ? '?allow_duplicate=true' : ''
    xhr.open('POST', `${API_BASE_URL}/api/reports/upload${query}`)
    xhr.withCredentials = true

    xhr.upload.onprogress = (event) => {
      if (onProgress && event.lengthComputable) {
        const percent = Math.round((event.loaded / event.total) * 100)
        onProgress({ phase: percent < 100 ? 'uploading' : 'processing', percent })
      }
    }

    xhr.upload.onload = () => {
      if (onProgress) {
        onProgress({ phase: 'processing', percent: 100 })
      }
    }

    xhr.onload = () => {
      let payload
      try {
        payload = JSON.parse(xhr.responseText || 'null')
      } catch {
        payload = null
      }

      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(payload)
        return
      }

      const { message, code, extra } = _extractErrorDetail(payload, xhr.status)
      if (xhr.status === 401 && unauthorizedHandler) {
        unauthorizedHandler(message)
      }
      reject(new ApiError(message, { status: xhr.status, code, extra }))
    }

    xhr.onerror = () => {
      reject(
        new ApiError(
          'Unable to reach the Hermeneus extraction server. Ensure the FastAPI backend is running on port 8000.',
          { status: 0 }
        )
      )
    }

    const formData = new FormData()
    formData.append('file', file)
    if (onProgress) {
      onProgress({ phase: 'uploading', percent: 0 })
    }
    xhr.send(formData)
  })
}

export const uploadReportDocx = uploadReportFile
