import { Suspense, lazy, useMemo, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import AuthBackground from '../components/auth/AuthBackground.jsx'
import AuthIntelligenceScene from '../components/auth/AuthIntelligenceScene.jsx'
import FloatingField from '../components/auth/FloatingField.jsx'
import {
  AlertCircleIcon,
  ArrowRightIcon,
  CheckCircleIcon,
  EyeIcon,
  EyeOffIcon,
  LockIcon,
} from '../components/Icons.jsx'
import { loginAccount, registerAccount } from '../utils/api.js'
import { getAppCopy } from '../utils/workspaceLocalization.js'

const RegisterCharacterStage = lazy(
  () => import('../components/auth/RegisterCharacterStage.jsx')
)

function evaluatePasswordStrength(password, copy) {
  const hasMinLen = password.length >= 8
  const hasLetter = /[A-Za-z]/.test(password)
  const hasNumber = /\d/.test(password)
  const hasBonus = password.length >= 12 || /[^A-Za-z0-9]/.test(password)

  let score = 0
  if (password.length > 0) {
    score = 1
    if (hasMinLen && (hasLetter || hasNumber)) score = 2
    if (hasMinLen && hasLetter && hasNumber) score = 3
    if (hasMinLen && hasLetter && hasNumber && hasBonus) score = 4
  }

  const label =
    score === 0
      ? copy.authPasswordStrengthEnter
      : score <= 1
        ? copy.authPasswordWeak
        : score === 2
          ? copy.authPasswordFair
          : score === 3
            ? copy.authPasswordGood
            : copy.authPasswordStrong

  const barClass =
    score <= 1
      ? 'bg-[#D46A6A]'
      : score === 2
        ? 'bg-[#DCA45A]'
        : 'bg-[#4FA985]'

  return { score, label, barClass, hasMinLen, hasLetter, hasNumber }
}

function CharacterStageFallback({ copy }) {
  return (
    <div className="order-1 flex min-h-[240px] items-center justify-center rounded-3xl border border-white/12 bg-[#080D0B] p-6 text-[#929B94] lg:min-h-[580px] lg:col-span-6">
      <p className="font-mono text-xs uppercase">{copy.authLoadingStage}</p>
    </div>
  )
}

export default function AuthPage({
  mode = 'login',
  language = 'en',
  authNotice = '',
  onModeChange,
  onAuthSuccess,
}) {
  const shouldReduceMotion = useReducedMotion()
  const copy = getAppCopy(language)
  const isRegister = mode === 'register'
  const noticeCopy = {
    sign_in: copy.authNoticeSignIn,
    signed_out: copy.authNoticeSignedOut,
    deleted: copy.authNoticeDeleted,
    server_unavailable: copy.authNoticeBackendUnavailable,
    general: copy.authNoticeGeneral,
  }
  const noticeText = authNotice
    ? noticeCopy[authNotice] || copy.authNoticeGeneral
    : ''

  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [termsAccepted, setTermsAccepted] = useState(false)
  const [showPrivacyNote, setShowPrivacyNote] = useState(false)
  const [focusedField, setFocusedField] = useState(null)
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const [touched, setTouched] = useState({
    fullName: false,
    email: false,
    password: false,
    confirmPassword: false,
    terms: false,
  })
  const [error, setError] = useState('')
  const [errorKind, setErrorKind] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [verifiedSuccess, setVerifiedSuccess] = useState(false)
  const [typingPulse, setTypingPulse] = useState(0)

  const pulseTyping = () => setTypingPulse((n) => (n + 1) % 1000)

  const strength = useMemo(
    () => evaluatePasswordStrength(password, copy),
    [password, copy]
  )

  const isNameValid = fullName.trim().length >= 2
  const isEmailFormatValid = useMemo(
    () => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()),
    [email]
  )
  const isPasswordRuleValid =
    strength.hasMinLen && strength.hasLetter && strength.hasNumber
  const requirementsMetCount =
    (strength.hasMinLen ? 1 : 0) +
    (strength.hasLetter ? 1 : 0) +
    (strength.hasNumber ? 1 : 0)
  const passwordsMatch =
    confirmPassword.length > 0 && password === confirmPassword

  const fieldHints = useMemo(() => {
    const hints = {}
    if (touched.email && (!email.trim() || !isEmailFormatValid)) {
      hints.email = copy.authEnterValidEmail
    }
    if (isRegister && touched.fullName && !isNameValid) {
      hints.fullName = copy.authFullNameRule
    }
    if (isRegister && touched.password && !isPasswordRuleValid) {
      hints.password = copy.authPasswordRule
    }
    if (
      isRegister &&
      touched.confirmPassword &&
      confirmPassword.length > 0 &&
      password !== confirmPassword
    ) {
      hints.confirmPassword = copy.authPasswordsMismatch
    }
    if (isRegister && touched.terms && !termsAccepted) {
      hints.terms = copy.authAcceptTerms
    }
    return hints
  }, [
    email,
    isEmailFormatValid,
    isNameValid,
    password,
    confirmPassword,
    termsAccepted,
    touched,
    isRegister,
    isPasswordRuleValid,
    copy,
  ])

  const completionProgress = useMemo(() => {
    let steps = 0
    if (isNameValid) steps += 1
    if (isEmailFormatValid) steps += 1
    if (isPasswordRuleValid) steps += 1
    if (passwordsMatch && termsAccepted) steps += 1
    return steps
  }, [
    isNameValid,
    isEmailFormatValid,
    isPasswordRuleValid,
    passwordsMatch,
    termsAccepted,
  ])

  // Purely sanitized state tokens passed into animated character stage (zero credentials exposed)
  const sceneState = useMemo(() => {
    if (verifiedSuccess) return 'success'
    if (submitting) return 'submitting'
    if ((error && errorKind !== 'server') || Object.keys(fieldHints).length > 0) {
      return 'form-invalid'
    }

    const hasMismatch = confirmPassword.length > 0 && password !== confirmPassword
    if (focusedField === 'confirmPassword') {
      if (hasMismatch) return 'passwords-mismatch'
      if (passwordsMatch && isPasswordRuleValid) return 'passwords-match'
      return 'password-focus'
    }
    if (focusedField === 'password') {
      if (passwordsMatch && isPasswordRuleValid) return 'passwords-match'
      if (password.length > 0 && !isPasswordRuleValid) return 'weak-password'
      if (isPasswordRuleValid) return 'password-valid'
      return 'password-focus'
    }
    if (focusedField === 'email') return 'email-focus'
    if (focusedField === 'fullName') return 'name-focus'

    if (hasMismatch) return 'passwords-mismatch'
    if (passwordsMatch && isPasswordRuleValid) return 'passwords-match'
    if (password.length > 0 && !isPasswordRuleValid) return 'weak-password'
    if (isPasswordRuleValid) return 'password-valid'
    return 'idle'
  }, [
    verifiedSuccess,
    submitting,
    error,
    errorKind,
    fieldHints,
    focusedField,
    password,
    confirmPassword,
    isPasswordRuleValid,
    passwordsMatch,
  ])

  const switchMode = (nextMode) => {
    if (submitting || nextMode === mode) return
    setError('')
    setErrorKind('')
    setVerifiedSuccess(false)
    setFocusedField(null)
    setTouched({
      fullName: false,
      email: false,
      password: false,
      confirmPassword: false,
      terms: false,
    })
    onModeChange(nextMode)
  }

  const handleSubmit = async (event) => {
    event.preventDefault()
    if (submitting || verifiedSuccess) return
    setError('')
    setErrorKind('form')
    setTouched({
      fullName: true,
      email: true,
      password: true,
      confirmPassword: true,
      terms: true,
    })

    const cleanEmail = email.trim()
    if (!cleanEmail || !isEmailFormatValid) {
      setError(copy.authEnterValidEmail)
      return
    }
    if (isRegister) {
      if (!isNameValid) {
        setError(copy.authFullNameRule)
        return
      }
      if (!isPasswordRuleValid) {
        setError(
          copy.authPasswordRule
        )
        return
      }
      if (password !== confirmPassword) {
        setError(copy.authPasswordsMismatch)
        return
      }
      if (!termsAccepted) {
        setError(copy.authAcceptTerms)
        return
      }
    } else if (!password) {
      setError(copy.authEnterPassword)
      return
    }

    setSubmitting(true)
    try {
      const user = isRegister
        ? await registerAccount({
            fullName: fullName.trim(),
            email: cleanEmail,
            password,
          })
        : await loginAccount({ email: cleanEmail, password })

      setVerifiedSuccess(true)
      if (shouldReduceMotion) {
        onAuthSuccess(user)
      } else {
        setTimeout(() => {
          onAuthSuccess(user)
        }, isRegister ? 1150 : 360)
      }
    } catch (err) {
      const isServerOrNetwork = !err?.status || err.status >= 500
      setErrorKind(isServerOrNetwork ? 'server' : 'form')
      setError(
        err?.status === 401
          ? copy.authInvalidCredentials
          : err?.status === 409
            ? copy.authEmailExists
            : [0, 502, 503, 504].includes(err?.status)
              ? copy.authNoticeBackendUnavailable
              : `${copy.authRequestFailed}${err?.status ? ` (${err.status})` : ''}`
      )
    } finally {
      setSubmitting(false)
    }
  }

  if (isRegister) {
    return (
      <section className="relative min-h-[calc(100lvh-8rem)] overflow-hidden bg-[#F5F3EF] px-4 py-6 sm:px-6 sm:py-8 lg:px-8 dark:bg-[#0B110F]">
        <AuthBackground />

        <div className="relative z-10 mx-auto max-w-6xl">
          <div className="grid gap-8 lg:grid-cols-12 lg:items-stretch">
            {/* LEFT: Interactive Rive-Style Hermeneus Character Stage */}
            <Suspense fallback={<CharacterStageFallback copy={copy} />}>
              <RegisterCharacterStage
                sceneState={sceneState}
                isPasswordVisible={showPassword || showConfirmPassword}
                completionProgress={completionProgress}
                passwordScore={strength.score}
                requirementsMetCount={requirementsMetCount}
                passwordsMatch={passwordsMatch}
                typingPulse={typingPulse}
                language={language}
              />
            </Suspense>

            {/* RIGHT: Redesigned Product-Grade Signup Form */}
            <motion.div
              initial={
                shouldReduceMotion
                  ? false
                  : { opacity: 0, x: 16, scale: 0.99 }
              }
              animate={{ opacity: 1, x: 0, scale: 1 }}
              transition={{ duration: 0.45, ease: [0.2, 0, 0, 1] }}
              className="order-2 flex flex-col justify-between overflow-hidden rounded-3xl border border-[#E3DFD6] bg-white/95 shadow-sm backdrop-blur-xs lg:col-span-6 dark:border-[#24322D] dark:bg-[#131C19]/95"
            >
              <div>
                <div
                  aria-hidden="true"
                  className="h-1 w-full bg-gradient-to-r from-[#2E7458] via-[#70D0A8] to-[#2E7458]"
                />

                <div className="p-6 sm:p-8 lg:p-9">
                  {/* Top Bar: Heading + Sign In Toggle */}
                  <div className="flex flex-wrap items-start justify-between gap-4 border-b border-[#EFECE5] pb-5 dark:border-[#222F2A]">
                    <div>
                      <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#2E7458] uppercase dark:text-[#70D0A8]">
                        {copy.authCreateAccount}
                      </p>
                      <h1 className="font-display mt-1.5 text-2xl font-semibold tracking-tight text-[#141817] sm:text-[1.7rem] dark:text-[#F2F5F3]">
                        {copy.authSetupTitle}
                      </h1>
                      <p className="mt-1.5 max-w-md text-xs leading-relaxed text-[#59615E] sm:text-sm dark:text-[#B4BEB9]">
                        {copy.authRegisterDescription}
                      </p>
                    </div>

                    <button
                      type="button"
                      onClick={() => switchMode('login')}
                      className="shrink-0 rounded-full border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-1.5 text-xs font-semibold text-[#141817] transition-colors hover:border-[#2E7458] hover:bg-[#E6F4ED] dark:border-[#2D3C37] dark:bg-[#18221E] dark:text-[#F2F5F3] dark:hover:border-[#70D0A8] dark:hover:bg-[#1E2B26]"
                    >
                      {copy.navSignIn}
                    </button>
                  </div>

                  {/* Animated Alerts */}
                  <AnimatePresence initial={false}>
                    {authNotice && !error && !verifiedSuccess && (
                      <motion.div
                        key="reg-notice"
                        role="status"
                        initial={
                          shouldReduceMotion ? false : { opacity: 0, y: -6 }
                        }
                        animate={{ opacity: 1, y: 0 }}
                        exit={
                          shouldReduceMotion ? undefined : { opacity: 0, y: -6 }
                        }
                        className="mt-5 flex items-start gap-3 rounded-xl border border-[#DCA45A]/55 bg-[#EFECE5] px-4 py-3 text-xs text-[#171C19] dark:border-[#DCA45A]/45 dark:bg-[#1E1A14] dark:text-[#F2F5F3]"
                      >
                        <AlertCircleIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#9A6A25] dark:text-[#F0C27B]" />
                        <span>{noticeText}</span>
                      </motion.div>
                    )}

                    {error && (
                      <motion.div
                        key="reg-error"
                        role="alert"
                        initial={
                          shouldReduceMotion ? false : { opacity: 0, y: -6 }
                        }
                        animate={{ opacity: 1, y: 0 }}
                        exit={
                          shouldReduceMotion ? undefined : { opacity: 0, y: -6 }
                        }
                        className="mt-5 flex items-start gap-3 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-4 py-3 text-xs text-[#141817] dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
                      >
                        <AlertCircleIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
                        <span>{error}</span>
                      </motion.div>
                    )}

                    {verifiedSuccess && (
                      <motion.div
                        key="reg-success"
                        role="status"
                        initial={
                          shouldReduceMotion ? false : { opacity: 0, scale: 0.97 }
                        }
                        animate={{ opacity: 1, scale: 1 }}
                        className="mt-5 flex items-center gap-3 rounded-xl border border-[#4D9E7A]/45 bg-[#E6F4ED] px-4 py-3 text-xs font-medium text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#12261E] dark:text-[#8CE7C0]"
                      >
                        <CheckCircleIcon className="h-4 w-4 shrink-0" />
                        <span>
                          {copy.authAccountCreated}
                        </span>
                      </motion.div>
                    )}
                  </AnimatePresence>

                  {/* Floating-Label Form */}
                  <form onSubmit={handleSubmit} className="mt-6 space-y-4">
                    <div className="grid gap-4 sm:grid-cols-2">
                      <FloatingField
                        id="auth-full-name"
                        label={copy.fullName}
                        type="text"
                        autoComplete="name"
                        required
                        disabled={submitting}
                        value={fullName}
                        isFocused={focusedField === 'fullName'}
                        isValid={isNameValid}
                        errorText={fieldHints.fullName || ''}
                        onFocus={() => setFocusedField('fullName')}
                        onBlur={() => {
                          setFocusedField((cur) =>
                            cur === 'fullName' ? null : cur
                          )
                          setTouched((prev) => ({ ...prev, fullName: true }))
                        }}
                        onChange={(e) => {
                          setFullName(e.target.value)
                          pulseTyping()
                        }}
                      />

                      <FloatingField
                        id="auth-email"
                        label={copy.email}
                        type="email"
                        autoComplete="email"
                        required
                        disabled={submitting}
                        value={email}
                        isFocused={focusedField === 'email'}
                        isValid={isEmailFormatValid}
                        errorText={fieldHints.email || ''}
                        onFocus={() => setFocusedField('email')}
                        onBlur={() => {
                          setFocusedField((cur) =>
                            cur === 'email' ? null : cur
                          )
                          setTouched((prev) => ({ ...prev, email: true }))
                        }}
                        onChange={(e) => {
                          setEmail(e.target.value)
                          pulseTyping()
                        }}
                      />
                    </div>

                    <div>
                      <FloatingField
                        id="auth-password"
                        label={copy.authPasswordLabel}
                        type={showPassword ? 'text' : 'password'}
                        autoComplete="new-password"
                        required
                        disabled={submitting}
                        value={password}
                        isFocused={focusedField === 'password'}
                        isValid={isPasswordRuleValid}
                        errorText={fieldHints.password || ''}
                        showPasswordToggle
                        isPasswordVisible={showPassword}
                        showPasswordLabel={copy.authShowPassword}
                        hidePasswordLabel={copy.authHidePassword}
                        onTogglePassword={() => setShowPassword((prev) => !prev)}
                        onFocus={() => setFocusedField('password')}
                        onBlur={() => {
                          setFocusedField((cur) =>
                            cur === 'password' ? null : cur
                          )
                          setTouched((prev) => ({ ...prev, password: true }))
                        }}
                        onChange={(e) => {
                          setPassword(e.target.value)
                          pulseTyping()
                        }}
                      />

                      {/* Live Animated Password Strength Meter */}
                      <div className="mt-2.5 space-y-2 px-1">
                        <div className="flex items-center justify-between gap-2">
                          <div className="grid flex-1 grid-cols-4 gap-1.5">
                            {[1, 2, 3, 4].map((step) => {
                              const active = strength.score >= step
                              return (
                                <span
                                  key={step}
                                  className="relative h-1.5 overflow-hidden rounded-full bg-[#E3DFD6] dark:bg-[#222F2A]"
                                >
                                  <motion.span
                                    initial={false}
                                    animate={{
                                      scaleX: active ? 1 : 0,
                                    }}
                                    transition={{
                                      type: 'spring',
                                      stiffness: 260,
                                      damping: 22,
                                    }}
                                    className={[
                                      'block h-full w-full origin-left rounded-full transition-colors duration-200',
                                      strength.barClass,
                                    ].join(' ')}
                                  />
                                </span>
                              )
                            })}
                          </div>
                          <span className="font-mono text-[11px] font-medium text-[#59615E] dark:text-[#B4BEB9]">
                            {strength.label}
                          </span>
                        </div>

                        <div className="flex flex-wrap gap-1.5 text-[11px]">
                          {[
                            { ok: strength.hasMinLen, text: copy.authEightCharacters },
                            { ok: strength.hasLetter, text: copy.authLetter },
                            { ok: strength.hasNumber, text: copy.authNumber },
                          ].map((rule) => (
                            <motion.span
                              key={rule.text}
                              animate={
                                shouldReduceMotion
                                  ? undefined
                                  : { scale: rule.ok ? [1, 1.07, 1] : 1 }
                              }
                              transition={{ duration: 0.24 }}
                              className={[
                                'inline-flex items-center gap-1 rounded-full border px-2 py-0.5 font-mono text-[10px] transition-colors',
                                rule.ok
                                  ? 'border-[#4D9E7A]/50 bg-[#E6F4ED] text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#12261E] dark:text-[#8CE7C0]'
                                  : 'border-[#E3DFD6] bg-[#F7F5F0] text-[#858E8B] dark:border-[#24322D] dark:bg-[#17211D] dark:text-[#8E9994]',
                              ].join(' ')}
                            >
                              <span>{rule.ok ? '✓' : '·'}</span>
                              <span>{rule.text}</span>
                            </motion.span>
                          ))}
                        </div>
                      </div>
                    </div>

                    <FloatingField
                      id="auth-confirm-password"
                      label={copy.authConfirmPassword}
                      type={showConfirmPassword ? 'text' : 'password'}
                      autoComplete="new-password"
                      required
                      disabled={submitting}
                      value={confirmPassword}
                      isFocused={focusedField === 'confirmPassword'}
                      isValid={passwordsMatch}
                      errorText={fieldHints.confirmPassword || ''}
                      successText={passwordsMatch ? `✓ ${copy.authPasswordsMatch}` : ''}
                      showPasswordToggle
                      isPasswordVisible={showConfirmPassword}
                      showPasswordLabel={copy.authShowPassword}
                      hidePasswordLabel={copy.authHidePassword}
                      onTogglePassword={() =>
                        setShowConfirmPassword((prev) => !prev)
                      }
                      onFocus={() => setFocusedField('confirmPassword')}
                      onBlur={() => {
                        setFocusedField((cur) =>
                          cur === 'confirmPassword' ? null : cur
                        )
                        setTouched((prev) => ({
                          ...prev,
                          confirmPassword: true,
                        }))
                      }}
                      onChange={(e) => {
                        setConfirmPassword(e.target.value)
                        pulseTyping()
                      }}
                    />

                    {/* Compact Educational Acknowledgement & Expandable Privacy Note */}
                    <div className="rounded-2xl border border-[#E3DFD6] bg-[#F7F5F0]/85 p-3.5 dark:border-[#24322D] dark:bg-[#0E1513]">
                      <label
                        htmlFor="auth-terms"
                        className="flex cursor-pointer items-start gap-2.5 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]"
                      >
                        <input
                          id="auth-terms"
                          type="checkbox"
                          checked={termsAccepted}
                          disabled={submitting}
                          onChange={(e) => {
                            setTermsAccepted(e.target.checked)
                            setTouched((prev) => ({ ...prev, terms: true }))
                          }}
                          className="mt-0.5 h-4 w-4 shrink-0 rounded border-[#D5CFC2] accent-[#2E7458] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:border-[#2C3B36] dark:accent-[#70D0A8]"
                        />
                        <span>
                          {copy.authTermsLead}{' '}
                          <strong className="font-semibold text-[#141817] dark:text-[#F2F5F3]">
                            {copy.authEducationalTool}
                          </strong>{' '}
                          {copy.authNoAdvice}{' '}
                          <button
                            type="button"
                            onClick={() => setShowPrivacyNote((v) => !v)}
                            className="font-semibold text-[#2E7458] underline-offset-2 hover:underline dark:text-[#70D0A8]"
                          >
                            {copy.authPrivateStorageLink}
                          </button>
                          .
                        </span>
                      </label>

                      <AnimatePresence initial={false}>
                        {showPrivacyNote && (
                          <motion.p
                            key="privacy-note"
                            initial={
                              shouldReduceMotion ? false : { opacity: 0, y: -4 }
                            }
                            animate={{ opacity: 1, y: 0 }}
                            exit={
                              shouldReduceMotion ? undefined : { opacity: 0, y: -4 }
                            }
                            transition={{ duration: 0.18 }}
                            className="mt-2 border-t border-[#E3DFD6] pt-2 pl-6 text-[11px] leading-relaxed text-[#626B65] dark:border-[#222F2A] dark:text-[#A5B0AA]"
                          >
                            {copy.authPrivacyDetails}
                          </motion.p>
                        )}
                      </AnimatePresence>

                      {fieldHints.terms && (
                        <p className="mt-1.5 pl-6 text-[11px] font-medium text-[#B94A4A] dark:text-[#F39C9C]">
                          {fieldHints.terms}
                        </p>
                      )}
                    </div>

                    <motion.button
                      type="submit"
                      disabled={submitting || verifiedSuccess}
                      whileHover={
                        shouldReduceMotion || submitting || verifiedSuccess
                          ? undefined
                          : { y: -1 }
                      }
                      whileTap={
                        shouldReduceMotion || submitting || verifiedSuccess
                          ? undefined
                          : { scale: 0.985 }
                      }
                      className={[
                        'inline-flex w-full items-center justify-center gap-2.5 rounded-full px-5 py-3.5 text-sm font-medium shadow-xs transition-colors duration-200 disabled:cursor-not-allowed focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] focus-visible:ring-offset-2 dark:focus-visible:ring-offset-[#131C19]',
                        verifiedSuccess
                          ? 'bg-[#2E7458] text-white dark:bg-[#4FA985] dark:text-[#080D0B]'
                          : 'bg-[#090C0B] text-[#6FD0A8] hover:bg-[#1B2320] disabled:opacity-65 dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]',
                      ].join(' ')}
                    >
                      {submitting && (
                        <span
                          aria-hidden="true"
                          className="h-4 w-4 animate-spin rounded-full border-2 border-[#6FD0A8]/30 border-t-[#6FD0A8]"
                        />
                      )}
                      {verifiedSuccess && (
                        <CheckCircleIcon className="h-4 w-4 text-white" />
                      )}
                      <span>
                        {verifiedSuccess
                          ? copy.authWorkspaceReady
                          : submitting
                            ? copy.authCreating
                            : copy.authCreateContinue}
                      </span>
                      {!submitting && !verifiedSuccess && (
                        <ArrowRightIcon className="h-4 w-4" />
                      )}
                    </motion.button>

                    <p className="pt-1 text-center text-xs text-[#59615E] dark:text-[#B4BEB9]">
                      {copy.authAlreadyAccount}{' '}
                      <button
                        type="button"
                        onClick={() => switchMode('login')}
                        className="font-semibold text-[#2E7458] underline-offset-2 hover:underline dark:text-[#70D0A8]"
                      >
                        {copy.navSignIn}
                      </button>
                    </p>
                  </form>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>
    )
  }

  // Preserved Sign In Experience (#/login)
  return (
    <section className="relative min-h-[calc(100lvh-8rem)] overflow-hidden bg-[#F5F3EF] px-4 py-10 sm:px-6 sm:py-14 lg:px-8 dark:bg-[#0B110F]">
      <AuthBackground />

      <div className="relative z-10 mx-auto max-w-6xl">
        <div className="grid gap-8 lg:grid-cols-12 lg:items-start">
          <motion.div
            initial={
              shouldReduceMotion
                ? false
                : { opacity: 0, y: 20, scale: 0.985 }
            }
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ duration: 0.45, ease: [0.2, 0, 0, 1] }}
            whileHover={shouldReduceMotion ? undefined : { y: -2 }}
            className="group relative overflow-hidden rounded-2xl border border-[#E3DFD6] bg-white/95 shadow-sm backdrop-blur-xs transition-all duration-200 hover:border-[#70D0A8]/70 hover:shadow-md lg:col-span-6 dark:border-[#24322D] dark:bg-[#131C19]/95 dark:hover:border-[#70D0A8]/55"
          >
            <div
              aria-hidden="true"
              className="h-1 w-full bg-gradient-to-r from-[#2E7458] via-[#70D0A8] to-[#2E7458]"
            />

            <div className="p-6 sm:p-8">
              <div className="flex items-start justify-between gap-4 border-b border-[#EFECE5] pb-5 dark:border-[#222F2A]">
                <div>
                  <p className="font-mono text-xs font-semibold tracking-[0.12em] text-[#2E7458] uppercase dark:text-[#70D0A8]">
                    {copy.authAccountSignIn}
                  </p>
                  <h1 className="font-display mt-1.5 text-2xl font-semibold tracking-tight text-[#141817] dark:text-[#F2F5F3]">
                    {copy.authSignInTitle}
                  </h1>
                </div>

                <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-xl bg-[#090C0B] text-[#6FD0A8] shadow-xs dark:bg-[#12221C]">
                  <LockIcon className="h-5 w-5" />
                </div>
              </div>

              <div
                role="tablist"
                aria-label={copy.authMode}
                className="relative mt-5 inline-flex rounded-full border border-[#E3DFD6] bg-[#F7F5F0] p-1 dark:border-[#24322D] dark:bg-[#0E1513]"
              >
                <button
                  type="button"
                  role="tab"
                  aria-selected
                  onClick={() => switchMode('login')}
                  className="relative z-10 rounded-full bg-[#090C0B] px-4 py-1.5 text-xs font-semibold text-[#6FD0A8] shadow-xs dark:bg-[#70D0A8] dark:text-[#080D0B]"
                >
                  {copy.navSignIn}
                </button>
                <button
                  type="button"
                  role="tab"
                  aria-selected={false}
                  disabled={submitting}
                  onClick={() => switchMode('register')}
                  className="relative z-10 rounded-full px-4 py-1.5 text-xs font-semibold text-[#59615E] transition-colors hover:text-[#141817] dark:text-[#B4BEB9] dark:hover:text-[#F2F5F3]"
                >
                  {copy.authRegister}
                </button>
              </div>

              <AnimatePresence initial={false}>
                {authNotice && !error && !verifiedSuccess && (
                  <motion.div
                    key="login-notice"
                    role="status"
                    initial={
                      shouldReduceMotion ? false : { opacity: 0, y: -6 }
                    }
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-5 flex items-start gap-3 rounded-xl border border-[#DCA45A]/55 bg-[#EFECE5] px-4 py-3 text-xs text-[#171C19] sm:text-sm dark:border-[#DCA45A]/45 dark:bg-[#1E1A14] dark:text-[#F2F5F3]"
                  >
                    <AlertCircleIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#9A6A25] dark:text-[#F0C27B]" />
                    <span>{noticeText}</span>
                  </motion.div>
                )}

                {error && (
                  <motion.div
                    key="login-error"
                    role="alert"
                    initial={
                      shouldReduceMotion ? false : { opacity: 0, y: -6 }
                    }
                    animate={{ opacity: 1, y: 0 }}
                    className="mt-5 flex items-start gap-3 rounded-xl border border-[#D46A6A]/50 bg-[#D46A6A]/10 px-4 py-3 text-xs text-[#141817] sm:text-sm dark:border-[#E17B7B]/50 dark:bg-[#E17B7B]/14 dark:text-[#F2F5F3]"
                  >
                    <AlertCircleIcon className="mt-0.5 h-4 w-4 shrink-0 text-[#B94A4A] dark:text-[#F39C9C]" />
                    <span>{error}</span>
                  </motion.div>
                )}

                {verifiedSuccess && (
                  <motion.div
                    key="login-success"
                    role="status"
                    initial={
                      shouldReduceMotion ? false : { opacity: 0, scale: 0.97 }
                    }
                    animate={{ opacity: 1, scale: 1 }}
                    className="mt-5 flex items-center gap-3 rounded-xl border border-[#4D9E7A]/45 bg-[#E6F4ED] px-4 py-3 text-xs font-medium text-[#2E7458] sm:text-sm dark:border-[#4D9E7A]/45 dark:bg-[#12261E] dark:text-[#8CE7C0]"
                  >
                    <CheckCircleIcon className="h-4 w-4 shrink-0" />
                    <span>{copy.authSessionVerified}</span>
                  </motion.div>
                )}
              </AnimatePresence>

              <form onSubmit={handleSubmit} className="mt-6 space-y-4">
                <div>
                  <label
                    htmlFor="auth-email"
                    className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {copy.email}
                  </label>
                  <input
                    id="auth-email"
                    type="email"
                    autoComplete="email"
                    required
                    disabled={submitting}
                    value={email}
                    onBlur={() =>
                      setTouched((prev) => ({ ...prev, email: true }))
                    }
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder={copy.authEmailPlaceholder}
                    className="mt-1.5 w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] px-3.5 py-2.5 text-sm text-[#141817] transition-all duration-150 focus:border-[#2E7458] focus:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:placeholder-[#85918C] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                  />
                  {fieldHints.email && (
                    <p className="mt-1 text-[11px] font-medium text-[#B94A4A] dark:text-[#F39C9C]">
                      {fieldHints.email}
                    </p>
                  )}
                </div>

                <div>
                  <label
                    htmlFor="auth-password"
                    className="block text-xs font-semibold text-[#141817] dark:text-[#F2F5F3]"
                  >
                    {copy.currentPassword}
                  </label>
                  <div className="relative mt-1.5">
                    <input
                      id="auth-password"
                      type={showPassword ? 'text' : 'password'}
                      autoComplete="current-password"
                      required
                      disabled={submitting}
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder={copy.authPasswordPlaceholder}
                      className="w-full rounded-xl border border-[#D5CFC2] bg-[#F7F5F0] py-2.5 pr-11 pl-3.5 text-sm text-[#141817] transition-all duration-150 focus:border-[#2E7458] focus:bg-white focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:border-[#2C3B36] dark:bg-[#0E1513] dark:text-[#F2F5F3] dark:placeholder-[#85918C] dark:focus:border-[#70D0A8] dark:focus:bg-[#131C19]"
                    />
                    <button
                      type="button"
                      onClick={() => setShowPassword((prev) => !prev)}
                      aria-label={
                        showPassword
                          ? copy.authHidePassword
                          : copy.authShowPassword
                      }
                      className="absolute top-1/2 right-2.5 flex h-7 w-7 -translate-y-1/2 items-center justify-center rounded-lg text-[#626B65] transition-colors hover:bg-[#EFECE5] hover:text-[#141817] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#A5B0AA] dark:hover:bg-[#1E2A26] dark:hover:text-[#F2F5F3]"
                    >
                      {showPassword ? (
                        <EyeOffIcon className="h-4 w-4" />
                      ) : (
                        <EyeIcon className="h-4 w-4" />
                      )}
                    </button>
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={submitting || verifiedSuccess}
                  className="inline-flex w-full items-center justify-center gap-2.5 rounded-full bg-[#090C0B] px-5 py-3 text-sm font-medium text-[#6FD0A8] shadow-xs transition-colors duration-150 hover:bg-[#1B2320] disabled:cursor-not-allowed disabled:opacity-65 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] focus-visible:ring-offset-2 dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0] dark:focus-visible:ring-offset-[#131C19]"
                >
                  {submitting && (
                    <span
                      aria-hidden="true"
                      className="h-4 w-4 animate-spin rounded-full border-2 border-[#6FD0A8]/30 border-t-[#6FD0A8] dark:border-[#080D0B]/30 dark:border-t-[#080D0B]"
                    />
                  )}
                  <span>
                    {verifiedSuccess
                      ? copy.authVerified
                      : submitting
                        ? copy.authSigningIn
                        : copy.navSignIn}
                  </span>
                  {!submitting && !verifiedSuccess && (
                    <ArrowRightIcon className="h-4 w-4" />
                  )}
                </button>

                <p className="pt-1 text-center text-xs text-[#59615E] dark:text-[#B4BEB9]">
                  {copy.authNewToHermeneus}{' '}
                  <button
                    type="button"
                    onClick={() => switchMode('register')}
                    className="font-semibold text-[#2E7458] underline-offset-2 hover:underline dark:text-[#70D0A8]"
                  >
                    {copy.authCreateAccount}
                  </button>
                </p>
              </form>
            </div>
          </motion.div>

          <AuthIntelligenceScene isRegister={false} language={language} />
        </div>
      </div>
    </section>
  )
}
