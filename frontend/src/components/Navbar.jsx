import { useEffect, useState } from 'react'
import {
  BrandMark,
  CloseIcon,
  LogOutIcon,
  MenuIcon,
  MoonIcon,
  SunIcon,
  UploadCloudIcon,
  UserIcon,
} from './Icons.jsx'
import { getAppCopy } from '../utils/workspaceLocalization.js'

export default function Navbar({
  currentPage,
  currentUser = null,
  language = 'en',
  onLanguageChange,
  theme = 'light',
  onToggleTheme,
  onNavigate,
  onLogout,
}) {
  const [mobileOpen, setMobileOpen] = useState(false)
  const [scrolled, setScrolled] = useState(false)
  const [ready, setReady] = useState(() => {
    if (typeof window === 'undefined') return true
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches
  })

  useEffect(() => {
    const frame = requestAnimationFrame(() => setReady(true))
    const handleScroll = () => setScrolled(window.scrollY > 12)
    handleScroll()
    window.addEventListener('scroll', handleScroll, { passive: true })
    return () => {
      cancelAnimationFrame(frame)
      window.removeEventListener('scroll', handleScroll)
    }
  }, [])

  const copy = getAppCopy(language)
  const isDark = theme === 'dark'
  const themeToggleLabel = isDark
    ? copy.switchToLightMode
    : copy.switchToDarkMode
  const navItems = currentUser
    ? [
        { id: 'landing', label: copy.navOverview },
        { id: 'dashboard', label: copy.navDashboard },
        { id: 'reports', label: copy.navReports },
        { id: 'timeline', label: copy.navTimeline },
        { id: 'profile', label: copy.navSettings },
      ]
    : [
        { id: 'landing', label: copy.navOverview },
        { id: 'login', label: copy.navSignIn },
        { id: 'register', label: copy.navGetStarted },
      ]

  const handleNav = (pageId) => {
    setMobileOpen(false)
    onNavigate(pageId)
  }

  return (
    <header
      className={[
        'sticky top-0 z-40 border-b transition-colors duration-200',
        scrolled
          ? 'border-white/12 bg-[#080D0B]/86 backdrop-blur-md'
          : 'border-white/8 bg-[#080D0B]',
      ].join(' ')}
    >
      <div
        data-ready={ready}
        style={{ '--reveal-delay': '150ms', '--from-y': '-0.75rem' }}
        className="hero-reveal-block relative mx-auto flex h-16 max-w-6xl items-center justify-between gap-3 px-4 sm:px-6 lg:gap-4 lg:px-8"
      >
        {/* Left: Brand */}
        <button
          type="button"
          onClick={() => handleNav('landing')}
          className="group flex min-w-0 items-center gap-2.5 rounded-lg text-left focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8] focus-visible:ring-offset-2 focus-visible:ring-offset-[#080D0B] sm:shrink-0"
        >
          <BrandMark className="h-8 w-8 shrink-0 transition-transform duration-200 group-hover:scale-[1.04]" />
          <div className="min-w-0">
            <span className="font-display block text-sm font-semibold tracking-tight text-[#F5F7F5]">
              Hermeneus
            </span>
            <span className="block truncate text-[11px] font-medium text-[#929B94]">
              {copy.brandSubtitle}
            </span>
          </div>
        </button>

        {/* Center: Glass Link Pill */}
        <nav
          aria-label={copy.primaryNavigation}
          className="hidden h-10 shrink-0 items-center gap-4 rounded-full border border-white/14 bg-white/6 px-4 backdrop-blur-md lg:flex xl:gap-5 xl:px-5"
        >
          {navItems.map((item) => {
            const isActive = currentPage === item.id
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => handleNav(item.id)}
                aria-current={isActive ? 'page' : undefined}
                className={[
                  'text-sm font-medium whitespace-nowrap transition-colors duration-150 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]',
                  isActive
                    ? 'text-[#8CE7C0]'
                    : 'text-[#929B94] hover:text-[#F5F7F5]',
                ].join(' ')}
              >
                {item.label}
              </button>
            )
          })}
        </nav>

        {/* Right: Context Actions */}
        <div className="hidden shrink-0 items-center gap-2 lg:flex xl:gap-2.5">
          <label className="sr-only" htmlFor="app-language-desktop">
            {copy.languageLabel}
          </label>
          <select
            id="app-language-desktop"
            aria-label={copy.languageLabel}
            value={language}
            onChange={(event) => onLanguageChange?.(event.target.value)}
            className="h-9 max-w-32 shrink-0 rounded-full border border-white/14 bg-[#111815] px-3 text-xs font-medium text-[#F5F7F5] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="gu">ગુજરાતી</option>
          </select>
          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={themeToggleLabel}
            aria-pressed={isDark}
            title={themeToggleLabel}
            className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-white/14 bg-[#111815] text-[#F5F7F5] transition-colors hover:border-[#70D0A8]/55 hover:bg-white/10 hover:text-[#8CE7C0] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
          >
            {isDark ? (
              <SunIcon className="h-4 w-4 text-[#DCA45A]" />
            ) : (
              <MoonIcon className="h-4 w-4 text-[#8CE7C0]" />
            )}
          </button>
          {currentUser ? (
            <>
              <button
                type="button"
                onClick={() => handleNav('upload')}
                className="inline-flex h-10 shrink-0 items-center justify-center gap-2 rounded-full bg-white px-4 text-sm font-medium whitespace-nowrap text-[#171C19] shadow-xs transition-all duration-150 hover:bg-[#E6F4ED] active:scale-[0.98] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#8CE7C0]"
              >
                <UploadCloudIcon className="h-4 w-4 shrink-0" />
                <span>{copy.navUpload}</span>
              </button>
              <button
                type="button"
                onClick={onLogout}
                title={copy.signOut}
                aria-label={copy.signOut}
                className="inline-flex h-10 shrink-0 items-center justify-center gap-1.5 rounded-full border border-white/14 bg-white/6 px-3 text-xs font-medium whitespace-nowrap text-[#929B94] transition-colors hover:bg-white/12 hover:text-[#F5F7F5]"
              >
                <LogOutIcon className="h-3.5 w-3.5 shrink-0" />
                <span className="hidden xl:inline">{copy.navSignOut}</span>
              </button>
            </>
          ) : (
            <>
              <span className="hidden shrink-0 rounded-full border border-white/14 bg-white/6 px-2.5 py-1 font-mono text-[11px] font-medium whitespace-nowrap text-[#929B94] xl:inline-flex">
                {copy.docxOnly}
              </span>
              <button
                type="button"
                onClick={() => handleNav('register')}
                className="inline-flex h-10 shrink-0 items-center justify-center gap-2 rounded-full bg-white px-4.5 text-sm font-medium whitespace-nowrap text-[#171C19] shadow-xs transition-all duration-150 hover:bg-[#E6F4ED] active:scale-[0.98] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#8CE7C0]"
              >
                <UserIcon className="h-4 w-4 shrink-0" />
                <span>{copy.navGetStarted}</span>
              </button>
            </>
          )}
        </div>

        {/* Mobile Controls: Theme Toggle + Menu Trigger */}
        <div className="flex shrink-0 items-center gap-2 lg:hidden">
          <button
            type="button"
            onClick={onToggleTheme}
            aria-label={themeToggleLabel}
            aria-pressed={isDark}
            title={themeToggleLabel}
            className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-white/14 bg-white/6 text-[#F5F7F5] transition-colors hover:bg-white/12 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
          >
            {isDark ? (
              <SunIcon className="h-4 w-4 text-[#DCA45A]" />
            ) : (
              <MoonIcon className="h-4 w-4 text-[#8CE7C0]" />
            )}
          </button>
          <button
            type="button"
            onClick={() => setMobileOpen((prev) => !prev)}
            aria-expanded={mobileOpen}
            aria-label={
              mobileOpen ? copy.closeMenu : copy.openMenu
            }
            className="inline-flex h-10 w-10 shrink-0 items-center justify-center rounded-full border border-white/14 bg-white/6 text-[#F5F7F5] transition-colors hover:bg-white/12 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
          >
            {mobileOpen ? (
              <CloseIcon className="h-5 w-5" />
            ) : (
              <MenuIcon className="h-5 w-5" />
            )}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-white/10 bg-[#080D0B] px-4 py-3.5 lg:hidden">
          <nav
            className="flex flex-col gap-1.5"
            aria-label={copy.mobileNavigation}
          >
            <label
              htmlFor="app-language-mobile"
              className="px-3.5 pt-1 text-xs font-medium text-[#929B94]"
            >
              {copy.languageLabel}
            </label>
            <select
              id="app-language-mobile"
              aria-label={copy.languageLabel}
              value={language}
              onChange={(event) => onLanguageChange?.(event.target.value)}
              className="mb-2 h-10 rounded-xl border border-white/14 bg-[#111815] px-3 text-sm text-[#F5F7F5] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
            >
              <option value="en">English</option>
              <option value="hi">हिन्दी</option>
              <option value="gu">ગુજરાતી</option>
            </select>
            {navItems.map((item) => {
              const isActive = currentPage === item.id
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => handleNav(item.id)}
                  aria-current={isActive ? 'page' : undefined}
                  className={[
                    'flex items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium transition-colors',
                    isActive
                      ? 'bg-[#151E1A] text-[#8CE7C0]'
                      : 'text-[#F5F7F5]/85 hover:bg-white/6',
                  ].join(' ')}
                >
                  <span>{item.label}</span>
                </button>
              )
            })}
            {currentUser && (
              <>
                <button
                  type="button"
                  onClick={() => handleNav('upload')}
                  className="flex items-center justify-between rounded-xl px-3.5 py-2.5 text-left text-sm font-medium text-[#8CE7C0] hover:bg-white/6"
                >
                  <span>{copy.navUpload}</span>
                  <span className="rounded-full border border-white/14 bg-white/6 px-2 py-0.5 font-mono text-[10px] text-[#70D0A8]">
                    PDF · DOC+
                  </span>
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setMobileOpen(false)
                    onLogout()
                  }}
                  className="flex items-center gap-2 rounded-xl px-3.5 py-2.5 text-left text-sm font-medium text-[#929B94] hover:bg-white/6 hover:text-[#F5F7F5]"
                >
                  <LogOutIcon className="h-4 w-4" />
                  <span>{copy.navSignOut}</span>
                </button>
              </>
            )}
          </nav>
        </div>
      )}
    </header>
  )
}
