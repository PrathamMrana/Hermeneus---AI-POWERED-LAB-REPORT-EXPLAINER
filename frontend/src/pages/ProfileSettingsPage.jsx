import { useState } from 'react'
import {
  AlertCircleIcon,
  CheckCircleIcon,
  LogOutIcon,
  MoonIcon,
  ShieldCheckIcon,
  SunIcon,
  TrashIcon,
  UserIcon,
} from '../components/Icons.jsx'
import {
  changePassword,
  deleteAccount,
  updateProfile,
} from '../utils/api.js'
import { getWorkspaceCopy } from '../utils/workspaceLocalization.js'

export default function ProfileSettingsPage({
  language = 'en',
  onLanguageChange,
  theme = 'light',
  onThemeChange,
  currentUser,
  onUserUpdated,
  onLogout,
  onAccountDeleted,
}) {
  const copy = getWorkspaceCopy(language)
  const [fullName, setFullName] = useState(currentUser?.full_name || '')
  const [email, setEmail] = useState(currentUser?.email || '')
  const [profileSaving, setProfileSaving] = useState(false)
  const [profileNotice, setProfileNotice] = useState('')
  const [profileError, setProfileError] = useState('')

  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmNewPassword, setConfirmNewPassword] = useState('')
  const [pwSaving, setPwSaving] = useState(false)
  const [pwNotice, setPwNotice] = useState('')
  const [pwError, setPwError] = useState('')

  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false)
  const [deletePassword, setDeletePassword] = useState('')
  const [deletingAccount, setDeletingAccount] = useState(false)
  const [deleteError, setDeleteError] = useState('')

  const handleProfileSubmit = async (e) => {
    e.preventDefault()
    if (profileSaving) return
    setProfileNotice('')
    setProfileError('')
    setProfileSaving(true)
    try {
      const updated = await updateProfile({
        fullName: fullName.trim(),
        email: email.trim(),
      })
      onUserUpdated(updated)
      setProfileNotice(copy.profileSaved)
    } catch (err) {
      setProfileError(
        `${copy.profileSaveFailed}${err?.status ? ` (${err.status})` : ''}`
      )
    } finally {
      setProfileSaving(false)
    }
  }

  const handlePasswordSubmit = async (e) => {
    e.preventDefault()
    if (pwSaving) return
    setPwNotice('')
    setPwError('')
    if (newPassword.length < 8 || !/[A-Za-z]/.test(newPassword) || !/\d/.test(newPassword)) {
      setPwError(copy.passwordRule)
      return
    }
    if (newPassword !== confirmNewPassword) {
      setPwError(copy.passwordMismatch)
      return
    }
    setPwSaving(true)
    try {
      await changePassword({ currentPassword, newPassword })
      setCurrentPassword('')
      setNewPassword('')
      setConfirmNewPassword('')
      setPwNotice(copy.passwordUpdated)
    } catch (err) {
      setPwError(
        `${copy.passwordSaveFailed}${err?.status ? ` (${err.status})` : ''}`
      )
    } finally {
      setPwSaving(false)
    }
  }

  const handleDeleteAccount = async (e) => {
    e.preventDefault()
    if (deletingAccount) return
    setDeleteError('')
    setDeletingAccount(true)
    try {
      await deleteAccount({ password: deletePassword })
      onAccountDeleted()
    } catch (err) {
      setDeleteError(
        `${copy.deleteFailed}${err?.status ? ` (${err.status})` : ''}`
      )
      setDeletingAccount(false)
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-10 sm:px-6 sm:py-12 lg:px-8">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#2E7458] uppercase dark:text-[#70D0A8]">
            {copy.profileSecurity}
          </p>
          <h1 className="font-display mt-1 text-2xl font-semibold tracking-tight text-[#141817] dark:text-[#F2F5F3]">
            {copy.profileTitle}
          </h1>
        </div>
        <button
          type="button"
          onClick={onLogout}
          className="inline-flex items-center gap-2 self-start rounded-full border border-[#D5CFC2] bg-white px-4 py-2 text-xs font-semibold text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#F7F5F0] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
        >
          <LogOutIcon className="h-3.5 w-3.5" />
          <span>{copy.signOut}</span>
        </button>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <section className="flex flex-col gap-3 rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:flex-row sm:items-center sm:justify-between dark:border-[#24322D] dark:bg-[#131C19]">
          <label
            htmlFor="profile-language"
            className="text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]"
          >
            {copy.languageLabel}
          </label>
          <select
            id="profile-language"
            value={language}
            onChange={(event) => onLanguageChange?.(event.target.value)}
            className="rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-2 text-sm text-[#141817] focus:border-[#2E7458] focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8]"
          >
            <option value="en">English</option>
            <option value="hi">हिन्दी</option>
            <option value="gu">ગુજરાતી</option>
          </select>
        </section>

        <section className="flex flex-col gap-3 rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs sm:flex-row sm:items-center sm:justify-between dark:border-[#24322D] dark:bg-[#131C19]">
          <span className="text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
            {copy.themeLabel}
          </span>
          <div
            role="group"
            aria-label={copy.themeLabel}
            className="inline-flex self-start rounded-full border border-[#D5CFC2] bg-[#F7F5F0] p-1 sm:self-auto dark:border-[#2C3B36] dark:bg-[#0E1513]"
          >
            <button
              type="button"
              onClick={() => onThemeChange?.('light')}
              aria-pressed={theme !== 'dark'}
              className={[
                'inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold transition-colors',
                theme !== 'dark'
                  ? 'bg-[#090C0B] text-[#6FD0A8] shadow-xs'
                  : 'text-[#59615E] hover:text-[#141817] dark:text-[#B4BEB9] dark:hover:text-[#F2F5F3]',
              ].join(' ')}
            >
              <SunIcon className="h-3.5 w-3.5" />
              <span>{copy.themeLight}</span>
            </button>
            <button
              type="button"
              onClick={() => onThemeChange?.('dark')}
              aria-pressed={theme === 'dark'}
              className={[
                'inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold transition-colors',
                theme === 'dark'
                  ? 'bg-[#70D0A8] text-[#080D0B] shadow-xs'
                  : 'text-[#59615E] hover:text-[#141817] dark:text-[#B4BEB9] dark:hover:text-[#F2F5F3]',
              ].join(' ')}
            >
              <MoonIcon className="h-3.5 w-3.5" />
              <span>{copy.themeDark}</span>
            </button>
          </div>
        </section>
      </div>

      <div className="grid gap-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-7">
          {/* Profile Form */}
          <section className="rounded-2xl border border-[#E3DFD6] bg-white p-6 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="flex items-center gap-2.5 border-b border-[#EFECE5] pb-4 dark:border-[#222F2A]">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] dark:bg-[#12221C]">
                <UserIcon className="h-4 w-4" />
              </div>
              <div>
                <h2 className="font-display text-base font-semibold text-[#141817] dark:text-[#F2F5F3]">
                  {copy.accountDetails}
                </h2>
                <p className="text-xs text-[#59615E] dark:text-[#A5B0AA]">
                  {copy.memberSince}{' '}
                  {currentUser?.created_at
                    ? new Date(currentUser.created_at).toLocaleDateString(
                        { en: 'en', hi: 'hi-IN', gu: 'gu-IN' }[language] || 'en'
                      )
                    : '—'}
                </p>
              </div>
            </div>

            {profileNotice && (
              <div className="mt-4 flex items-center gap-2 rounded-xl border border-[#4D9E7A]/45 bg-[#4D9E7A]/12 px-3.5 py-2.5 text-xs text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
                <CheckCircleIcon className="h-4 w-4 shrink-0" />
                <span>{profileNotice}</span>
              </div>
            )}
            {profileError && (
              <div className="mt-4 flex items-center gap-2 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-3.5 py-2.5 text-xs text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F39C9C]">
                <AlertCircleIcon className="h-4 w-4 shrink-0" />
                <span>{profileError}</span>
              </div>
            )}

            <form onSubmit={handleProfileSubmit} className="mt-5 space-y-4">
              <div>
                <label
                  htmlFor="profile-name"
                  className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                >
                  {copy.fullName}
                </label>
                <input
                  id="profile-name"
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                />
              </div>
              <div>
                <label
                  htmlFor="profile-email"
                  className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                >
                  {copy.email}
                </label>
                <input
                  id="profile-email"
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                />
              </div>
              <button
                type="submit"
                disabled={profileSaving}
                className="inline-flex rounded-full bg-[#090C0B] px-5 py-2.5 text-xs font-semibold text-[#6FD0A8] hover:bg-[#1B2320] disabled:opacity-60 dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
              >
                {profileSaving ? copy.saving : copy.saveProfile}
              </button>
            </form>
          </section>

          {/* Change Password */}
          <section className="rounded-2xl border border-[#E3DFD6] bg-white p-6 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <h2 className="font-display border-b border-[#EFECE5] pb-4 text-base font-semibold text-[#141817] dark:border-[#222F2A] dark:text-[#F2F5F3]">
              {copy.changePassword}
            </h2>

            {pwNotice && (
              <div className="mt-4 flex items-center gap-2 rounded-xl border border-[#4D9E7A]/45 bg-[#4D9E7A]/12 px-3.5 py-2.5 text-xs text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
                <CheckCircleIcon className="h-4 w-4 shrink-0" />
                <span>{pwNotice}</span>
              </div>
            )}
            {pwError && (
              <div className="mt-4 flex items-center gap-2 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-3.5 py-2.5 text-xs text-[#B94A4A] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F39C9C]">
                <AlertCircleIcon className="h-4 w-4 shrink-0" />
                <span>{pwError}</span>
              </div>
            )}

            <form onSubmit={handlePasswordSubmit} className="mt-5 space-y-4">
              <div>
                <label
                  htmlFor="current-password"
                  className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                >
                  {copy.currentPassword}
                </label>
                <input
                  id="current-password"
                  type="password"
                  required
                  value={currentPassword}
                  onChange={(e) => setCurrentPassword(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                />
              </div>
              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label
                    htmlFor="new-password"
                    className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {copy.newPassword}
                  </label>
                  <input
                    id="new-password"
                    type="password"
                    required
                    value={newPassword}
                    onChange={(e) => setNewPassword(e.target.value)}
                    className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                  />
                </div>
                <div>
                  <label
                    htmlFor="confirm-new-password"
                    className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {copy.confirmNewPassword}
                  </label>
                  <input
                    id="confirm-new-password"
                    type="password"
                    required
                    value={confirmNewPassword}
                    onChange={(e) => setConfirmNewPassword(e.target.value)}
                    className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] focus:border-[#2E7458] focus:bg-white focus:outline-none dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                  />
                </div>
              </div>
              <button
                type="submit"
                disabled={pwSaving}
                className="inline-flex rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-5 py-2.5 text-xs font-semibold text-[#141817] hover:border-[#2E7458] hover:bg-[#E6F4ED] disabled:opacity-60 dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
              >
                {pwSaving ? copy.saving : copy.updatePassword}
              </button>
            </form>
          </section>
        </div>

        {/* Privacy Info & Account Deletion */}
        <aside className="space-y-6 lg:col-span-5">
          <section className="rounded-2xl border border-[#E3DFD6] bg-white p-6 shadow-xs dark:border-[#24322D] dark:bg-[#131C19]">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] dark:bg-[#12221C]">
                <ShieldCheckIcon className="h-4 w-4" />
              </div>
              <h2 className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                {copy.privacyControls}
              </h2>
            </div>
            <ul className="mt-4 space-y-2.5 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
              <li>
                {copy.privacyText}
              </li>
              <li>
                {copy.privateStorage}
              </li>
              <li>
                {copy.noMedicalBrowserStorage}
              </li>
            </ul>
          </section>

          <section className="rounded-2xl border border-[#D46A6A]/45 bg-white p-6 shadow-xs dark:border-[#E17B7B]/45 dark:bg-[#131C19]">
            <h2 className="font-display text-sm font-semibold text-[#B94A4A] dark:text-[#F39C9C]">
              {copy.deleteAccount}
            </h2>
            <p className="mt-2 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
              {copy.deleteAccountText}
            </p>

            {!showDeleteConfirm ? (
              <button
                type="button"
                onClick={() => setShowDeleteConfirm(true)}
                className="mt-4 inline-flex items-center gap-1.5 rounded-full border border-[#D46A6A]/60 bg-[#D46A6A]/10 px-4 py-2 text-xs font-semibold text-[#B94A4A] hover:bg-[#D46A6A]/18 dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/15 dark:text-[#F39C9C] dark:hover:bg-[#E17B7B]/25"
              >
                <TrashIcon className="h-3.5 w-3.5" />
                {copy.requestDeletion}
              </button>
            ) : (
              <form onSubmit={handleDeleteAccount} className="mt-4 space-y-3 border-t border-[#EFECE5] pt-4 dark:border-[#222F2A]">
                {deleteError && (
                  <p className="text-xs font-medium text-[#B94A4A] dark:text-[#F39C9C]">
                    {deleteError}
                  </p>
                )}
                <div>
                  <label
                    htmlFor="delete-account-pw"
                    className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {copy.confirmDeletion}
                  </label>
                  <input
                    id="delete-account-pw"
                    type="password"
                    required
                    value={deletePassword}
                    onChange={(e) => setDeletePassword(e.target.value)}
                    placeholder={copy.currentPassword}
                    className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3 py-2 text-sm text-[#141817] focus:border-[#B94A4A] focus:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-[#D46A6A]/45 dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:placeholder-[#85918C] dark:focus:border-[#E17B7B] dark:focus:bg-[#131C19]"
                  />
                </div>
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setShowDeleteConfirm(false)
                      setDeletePassword('')
                      setDeleteError('')
                    }}
                    className="rounded-full border border-[#D5CFC2] bg-white px-3.5 py-1.5 text-xs font-medium text-[#141817] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3]"
                  >
                    {copy.cancelAccountDeletion}
                  </button>
                  <button
                    type="submit"
                    disabled={deletingAccount}
                    className="rounded-full bg-[#B94A4A] px-4 py-1.5 text-xs font-semibold text-white hover:bg-[#9E3535] disabled:opacity-60"
                  >
                    {deletingAccount
                      ? copy.deletingAccount
                      : copy.confirmDeleteAccount}
                  </button>
                </div>
              </form>
            )}
          </section>
        </aside>
      </div>
    </div>
  )
}
