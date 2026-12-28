import Footer from '../components/Footer.jsx'
import Navbar from '../components/Navbar.jsx'

export default function MainLayout({
  currentPage,
  currentUser,
  language = 'en',
  onLanguageChange,
  theme = 'light',
  onToggleTheme,
  onNavigate,
  onLogout,
  children,
}) {
  return (
    <div className="flex min-h-screen flex-col bg-[#F5F3EF] text-[#171C19] transition-colors duration-200 dark:bg-[#0B110F] dark:text-[#F2F5F3]">
      <Navbar
        currentPage={currentPage}
        currentUser={currentUser}
        language={language}
        onLanguageChange={onLanguageChange}
        theme={theme}
        onToggleTheme={onToggleTheme}
        onNavigate={onNavigate}
        onLogout={onLogout}
      />
      <main className="w-full min-w-0 flex-1">{children}</main>
      <Footer language={language} onNavigate={onNavigate} />
    </div>
  )
}
