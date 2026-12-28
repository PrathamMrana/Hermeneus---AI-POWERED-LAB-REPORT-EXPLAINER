import { useCallback, useEffect, useRef, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import Lenis from 'lenis'
import MainLayout from './layouts/MainLayout.jsx'
import AuthPage from './pages/AuthPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'
import HealthTimelinePage from './pages/HealthTimelinePage.jsx'
import LandingPage from './pages/LandingPage.jsx'
import ProfileSettingsPage from './pages/ProfileSettingsPage.jsx'
import ReportsHistoryPage from './pages/ReportsHistoryPage.jsx'
import ResultsPage from './pages/ResultsPage.jsx'
import UploadPage from './pages/UploadPage.jsx'
import {
  fetchCurrentUser,
  fetchReportById,
  logoutAccount,
  setUnauthorizedHandler,
} from './utils/api.js'
import { readLanguagePreference, writeLanguagePreference } from './utils/languagePreference.js'
import {
  applyThemeToDocument,
  readExplicitThemePreference,
  readThemePreference,
  writeThemePreference,
} from './utils/themePreference.js'
import { getAppCopy } from './utils/workspaceLocalization.js'

const PROTECTED_PAGES = new Set([
  'dashboard',
  'reports',
  'timeline',
  'upload',
  'results',
  'profile',
])

const PAGE_TO_HASH = {
  landing: '#/',
  login: '#/login',
  register: '#/register',
  dashboard: '#/dashboard',
  reports: '#/reports',
  timeline: '#/timeline',
  upload: '#/upload',
  results: '#/results',
  profile: '#/profile',
}

function parseRouteFromHash() {
  const hash = window.location.hash || ''
  if (hash.startsWith('#/results/')) {
    const reportId = decodeURIComponent(hash.slice('#/results/'.length)).trim()
    return { page: 'results', reportId: reportId || null }
  }
  switch (hash) {
    case '#/login':
      return { page: 'login', reportId: null }
    case '#/register':
      return { page: 'register', reportId: null }
    case '#/dashboard':
      return { page: 'dashboard', reportId: null }
    case '#/reports':
      return { page: 'reports', reportId: null }
    case '#/timeline':
      return { page: 'timeline', reportId: null }
    case '#/upload':
      return { page: 'upload', reportId: null }
    case '#/results':
      return { page: 'results', reportId: null }
    case '#/profile':
      return { page: 'profile', reportId: null }
    default:
      return { page: 'landing', reportId: null }
  }
}

export default function App() {
  const initialRoute = parseRouteFromHash()
  const [currentPage, setCurrentPage] = useState(initialRoute.page)
  const [routeReportId, setRouteReportId] = useState(initialRoute.reportId)
  const [currentUser, setCurrentUser] = useState(null)
  const [authChecked, setAuthChecked] = useState(false)
  const [authNotice, setAuthNotice] = useState('')
  const [pendingPage, setPendingPage] = useState(null)

  const [selectedFile, setSelectedFile] = useState(null)
  const [extractionResult, setExtractionResult] = useState(null)
  const [resultsLanguage, setResultsLanguage] = useState(readLanguagePreference)
  const [theme, setTheme] = useState(readThemePreference)
  const [reportError, setReportError] = useState(null)

  const lenisRef = useRef(null)
  const authStateRef = useRef({ currentUser: null, authChecked: false })
  const shouldReduceMotion = useReducedMotion()
  const copy = getAppCopy(resultsLanguage)

  useEffect(() => {
    authStateRef.current = { currentUser, authChecked }
  }, [currentUser, authChecked])

  useEffect(() => {
    document.documentElement.lang = resultsLanguage
    document.title = getAppCopy(resultsLanguage).brandFull
  }, [resultsLanguage])

  useEffect(() => {
    if (!authChecked) return
    writeLanguagePreference(resultsLanguage, undefined, currentUser?.id || null)
  }, [authChecked, currentUser?.id, resultsLanguage])

  useEffect(() => {
    applyThemeToDocument(theme)
  }, [theme])

  useEffect(() => {
    if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') {
      return undefined
    }
    const mq = window.matchMedia('(prefers-color-scheme: dark)')
    const handleOsThemeChange = (event) => {
      if (readExplicitThemePreference() !== null) return
      setTheme(event.matches ? 'dark' : 'light')
    }
    mq.addEventListener('change', handleOsThemeChange)
    return () => mq.removeEventListener('change', handleOsThemeChange)
  }, [])

  const handleThemeChange = useCallback((nextTheme) => {
    const resolved = nextTheme === 'dark' ? 'dark' : 'light'
    writeThemePreference(resolved)
    setTheme(resolved)
  }, [])

  const handleToggleTheme = useCallback(() => {
    setTheme((prev) => {
      const next = prev === 'dark' ? 'light' : 'dark'
      writeThemePreference(next)
      return next
    })
  }, [])

  const scrollToTop = useCallback(() => {
    if (lenisRef.current) {
      lenisRef.current.scrollTo(0, { immediate: true })
    } else {
      window.scrollTo({ top: 0 })
    }
  }, [])

  const navigate = useCallback(
    (pageId, options = {}) => {
      const targetReportId = options.reportId || null
      if (!currentUser && PROTECTED_PAGES.has(pageId) && authChecked) {
        setPendingPage({ page: pageId, reportId: targetReportId })
        setAuthNotice('sign_in')
        if (window.location.hash !== '#/login') {
          window.location.hash = '#/login'
        }
        setCurrentPage('login')
        setRouteReportId(null)
        scrollToTop()
        return
      }

      const nextHash =
        pageId === 'results' && targetReportId
          ? `#/results/${encodeURIComponent(targetReportId)}`
          : PAGE_TO_HASH[pageId] || '#/'

      if (window.location.hash !== nextHash) {
        window.location.hash = nextHash
      }
      setCurrentPage(pageId)
      setRouteReportId(targetReportId)
      scrollToTop()
    },
    [currentUser, authChecked, scrollToTop]
  )

  useEffect(() => {
    setUnauthorizedHandler(() => {
      authStateRef.current = {
        currentUser: null,
        authChecked: authStateRef.current.authChecked,
      }
      setCurrentUser(null)
      setSelectedFile(null)
      setExtractionResult(null)
      setAuthNotice('sign_in')
      if (window.location.hash !== '#/login') {
        window.location.hash = '#/login'
      }
      setCurrentPage('login')
      setRouteReportId(null)
    })
    return () => setUnauthorizedHandler(null)
  }, [])

  useEffect(() => {
    let active = true
    fetchCurrentUser()
      .then((user) => {
        if (!active) return
        authStateRef.current = { currentUser: user, authChecked: true }
        setCurrentUser(user)
        setResultsLanguage(
          readLanguagePreference(
            undefined,
            user?.id || null,
            readLanguagePreference()
          )
        )
      })
      .catch((error) => {
        if (!active) return
        authStateRef.current = { currentUser: null, authChecked: true }
        setCurrentUser(null)
        setResultsLanguage(readLanguagePreference())
        const curr = parseRouteFromHash()
        const backendUnavailable =
          error?.status === 0 || (error?.status >= 500 && error?.status <= 599)
        if (backendUnavailable) setAuthNotice('server_unavailable')
        if (PROTECTED_PAGES.has(curr.page)) {
          setPendingPage({ page: curr.page, reportId: curr.reportId })
          if (!backendUnavailable) setAuthNotice('sign_in')
          window.location.hash = '#/login'
          setCurrentPage('login')
          setRouteReportId(null)
        }
      })
      .finally(() => {
        if (active) setAuthChecked(true)
      })
    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    const reducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    ).matches
    if (reducedMotion) return undefined

    const lenis = new Lenis({ smoothWheel: true })
    lenisRef.current = lenis

    let rafId = 0
    function raf(time) {
      lenis.raf(time)
      rafId = requestAnimationFrame(raf)
    }
    rafId = requestAnimationFrame(raf)

    return () => {
      cancelAnimationFrame(rafId)
      lenis.destroy()
      lenisRef.current = null
    }
  }, [])

  useEffect(() => {
    const handleHashChange = () => {
      const next = parseRouteFromHash()
      const { currentUser: userNow, authChecked: checkedNow } =
        authStateRef.current
      if (checkedNow && !userNow && PROTECTED_PAGES.has(next.page)) {
        setPendingPage({ page: next.page, reportId: next.reportId })
        setAuthNotice('sign_in')
        window.location.hash = '#/login'
        setCurrentPage('login')
        setRouteReportId(null)
        return
      }
      setCurrentPage(next.page)
      setRouteReportId(next.reportId)
    }
    window.addEventListener('hashchange', handleHashChange)
    return () => window.removeEventListener('hashchange', handleHashChange)
  }, [])

  // Fetch persisted report by ID when opening #/results/:reportId
  useEffect(() => {
    if (!authChecked || !currentUser || currentPage !== 'results' || !routeReportId) {
      return
    }
    if (extractionResult && extractionResult.report_id === routeReportId) {
      return
    }
    let active = true
    fetchReportById(routeReportId)
      .then((payload) => {
        if (!active) return
        setSelectedFile(null)
        setExtractionResult(payload)
        setReportError(null)
      })
      .catch((err) => {
        if (!active) return
        setExtractionResult(null)
        setReportError({ status: err?.status || 0, reportId: routeReportId })
      })

    return () => {
      active = false
    }
  }, [authChecked, currentUser, currentPage, routeReportId, extractionResult])

  const handleAuthSuccess = (user) => {
    authStateRef.current = { currentUser: user, authChecked: true }
    setCurrentUser(user)
    setResultsLanguage(
      readLanguagePreference(
        undefined,
        user?.id || null,
        readLanguagePreference()
      )
    )
    setAuthNotice('')
    const target = pendingPage || { page: 'dashboard', reportId: null }
    setPendingPage(null)
    const nextHash =
      target.page === 'results' && target.reportId
        ? `#/results/${encodeURIComponent(target.reportId)}`
        : PAGE_TO_HASH[target.page] || '#/dashboard'
    window.location.hash = nextHash
    setCurrentPage(target.page)
    setRouteReportId(target.reportId || null)
    scrollToTop()
  }

  const handleLogout = async () => {
    try {
      await logoutAccount()
    } catch {
      // Best-effort cookie clear even if network drops
    }
    authStateRef.current = { currentUser: null, authChecked: true }
    setCurrentUser(null)
    setResultsLanguage(readLanguagePreference())
    setSelectedFile(null)
    setExtractionResult(null)
    setReportError(null)
    setAuthNotice('signed_out')
    window.location.hash = '#/login'
    setCurrentPage('login')
    setRouteReportId(null)
    scrollToTop()
  }

  const handleAccountDeleted = () => {
    authStateRef.current = { currentUser: null, authChecked: true }
    setCurrentUser(null)
    setResultsLanguage(readLanguagePreference())
    setSelectedFile(null)
    setExtractionResult(null)
    setReportError(null)
    setAuthNotice('deleted')
    window.location.hash = '#/register'
    setCurrentPage('register')
    setRouteReportId(null)
    scrollToTop()
  }

  const handleFileSelect = (file) => {
    setSelectedFile(file)
    setExtractionResult(null)
    setReportError(null)
  }

  const handleFileRemove = () => {
    setSelectedFile(null)
    setExtractionResult(null)
    setReportError(null)
  }

  const handleExtractionSuccess = (result) => {
    setExtractionResult(result)
    setReportError(null)
    navigate('results', { reportId: result.report_id || null })
  }

  const handleOpenReport = (reportId) => {
    setReportError(null)
    navigate('results', { reportId })
  }

  const effectivePage =
    authChecked && !currentUser && PROTECTED_PAGES.has(currentPage)
      ? 'login'
      : currentPage

  const effectiveLandingNavigate = (pageId) => {
    if (pageId === 'upload' && !currentUser) {
      navigate('upload')
      return
    }
    navigate(pageId)
  }

  return (
    <MainLayout
      currentPage={effectivePage}
      currentUser={currentUser}
      language={resultsLanguage}
      onLanguageChange={setResultsLanguage}
      theme={theme}
      onToggleTheme={handleToggleTheme}
      onNavigate={navigate}
      onLogout={handleLogout}
    >
      {!authChecked && PROTECTED_PAGES.has(currentPage) ? (
        <div className="mx-auto max-w-6xl px-4 py-14 text-center sm:px-6 lg:px-8">
          <div className="rounded-2xl border border-[#E3DFD6] bg-white p-8 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <p className="font-mono text-xs font-semibold tracking-wider text-[#2E7458] uppercase dark:text-[#70D0A8]">
              {copy.authVerifyingSession}
            </p>
            <p className="mt-2 text-sm text-[#59615E] dark:text-[#B4BEB9]">
              {copy.authCheckingSessionStatus}
            </p>
          </div>
        </div>
      ) : (
        <>
          <AnimatePresence mode="wait" initial={false}>
            {effectivePage === 'landing' && (
              <motion.div
                key="page-landing"
                initial={shouldReduceMotion ? false : { opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0 }}
                transition={{ duration: 0.2 }}
              >
                <LandingPage
                  onNavigate={effectiveLandingNavigate}
                  lenisRef={lenisRef}
                  language={resultsLanguage}
                />
              </motion.div>
            )}
            {(effectivePage === 'login' || effectivePage === 'register') && (
              <motion.div
                key="page-auth"
                initial={shouldReduceMotion ? false : { opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0, y: -8 }}
                transition={{ duration: 0.22 }}
              >
                <AuthPage
                  mode={effectivePage}
                  language={resultsLanguage}
                  authNotice={authNotice}
                  onModeChange={(nextMode) => navigate(nextMode)}
                  onAuthSuccess={handleAuthSuccess}
                />
              </motion.div>
            )}
          </AnimatePresence>
          {effectivePage === 'dashboard' && currentUser && (
            <DashboardPage
              currentUser={currentUser}
              language={resultsLanguage}
              onNavigate={navigate}
              onOpenReport={handleOpenReport}
            />
          )}
          {effectivePage === 'reports' && currentUser && (
            <ReportsHistoryPage
              language={resultsLanguage}
              onNavigate={navigate}
              onOpenReport={handleOpenReport}
            />
          )}
          {effectivePage === 'timeline' && currentUser && (
            <HealthTimelinePage
              language={resultsLanguage}
              onNavigate={navigate}
            />
          )}
          {effectivePage === 'upload' && currentUser && (
            <UploadPage
              language={resultsLanguage}
              selectedFile={selectedFile}
              onFileSelect={handleFileSelect}
              onFileRemove={handleFileRemove}
              onExtractionSuccess={handleExtractionSuccess}
              onOpenExistingReport={handleOpenReport}
              onNavigate={navigate}
            />
          )}
          {effectivePage === 'results' && currentUser && (() => {
            const activeReportError =
              routeReportId && reportError?.reportId === routeReportId
                ? reportError
                : null
            return (
              <ResultsPage
                selectedFile={selectedFile}
                extractionResult={extractionResult}
                loadingReport={Boolean(
                  routeReportId &&
                    extractionResult?.report_id !== routeReportId &&
                    !activeReportError
                )}
                reportError={activeReportError}
                language={resultsLanguage}
                onNavigate={navigate}
              />
            )
          })()}
          {effectivePage === 'profile' && currentUser && (
            <ProfileSettingsPage
              language={resultsLanguage}
              onLanguageChange={setResultsLanguage}
              theme={theme}
              onThemeChange={handleThemeChange}
              currentUser={currentUser}
              onUserUpdated={setCurrentUser}
              onLogout={handleLogout}
              onAccountDeleted={handleAccountDeleted}
            />
          )}
        </>
      )}
    </MainLayout>
  )
}
