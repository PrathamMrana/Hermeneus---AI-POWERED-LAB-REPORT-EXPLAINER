import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { CheckCircleIcon, EyeIcon, EyeOffIcon } from '../Icons.jsx'

export default function FloatingField({
  id,
  label,
  type = 'text',
  autoComplete,
  value,
  onChange,
  onFocus,
  onBlur,
  disabled = false,
  required = false,
  isFocused = false,
  isValid = false,
  errorText = '',
  successText = '',
  showPasswordToggle = false,
  isPasswordVisible = false,
  showPasswordLabel = 'Show password',
  hidePasswordLabel = 'Hide password',
  onTogglePassword = null,
}) {
  const shouldReduceMotion = useReducedMotion()
  const isFloating = isFocused || Boolean(value)

  return (
    <div>
      <div
        className={[
          'relative overflow-hidden rounded-2xl border transition-all duration-200',
          errorText
            ? 'border-[#D46A6A]/80 bg-[#FFFBFB] shadow-[0_0_0_3px_rgba(212,106,106,0.12)] dark:border-[#E17B7B]/75 dark:bg-[#231416]'
            : isFocused
              ? 'border-[#2E7458] bg-white shadow-[0_6px_22px_-12px_rgba(46,116,88,0.45),0_0_0_3px_rgba(112,208,168,0.2)] dark:border-[#70D0A8] dark:bg-[#131C19] dark:shadow-[0_6px_22px_-12px_rgba(112,208,168,0.35),0_0_0_3px_rgba(112,208,168,0.16)]'
              : isValid
                ? 'border-[#70D0A8]/65 bg-white/95 hover:border-[#2E7458] dark:border-[#70D0A8]/55 dark:bg-[#131C19] dark:hover:border-[#70D0A8]'
                : 'border-[#D5CFC2] bg-[#F7F5F0]/85 hover:border-[#929B94] dark:border-[#2C3B36] dark:bg-[#0E1513] dark:hover:border-[#496159]',
        ].join(' ')}
      >
        <label
          htmlFor={id}
          className={[
            'pointer-events-none absolute left-4 origin-left transition-all duration-200 ease-out select-none',
            isFloating
              ? 'top-2 font-mono text-[10px] font-semibold tracking-wider uppercase ' +
                (errorText
                  ? 'text-[#B94A4A] dark:text-[#F39C9C]'
                  : isFocused || isValid
                    ? 'text-[#2E7458] dark:text-[#70D0A8]'
                    : 'text-[#626B65] dark:text-[#A5B0AA]')
              : 'top-1/2 -translate-y-1/2 text-sm text-[#626B65] dark:text-[#A5B0AA]',
          ].join(' ')}
        >
          {label}
        </label>

        <input
          id={id}
          type={type}
          autoComplete={autoComplete}
          required={required}
          disabled={disabled}
          value={value}
          onFocus={onFocus}
          onBlur={onBlur}
          onChange={onChange}
          className={[
            'w-full bg-transparent pt-6 pb-2 pl-4 text-sm font-medium text-[#141817] focus:outline-none disabled:cursor-not-allowed disabled:opacity-60 dark:text-[#F2F5F3]',
            showPasswordToggle || isValid ? 'pr-12' : 'pr-4',
          ].join(' ')}
        />

        {/* Animated Mint Focus Beam Along Bottom Edge */}
        <motion.span
          aria-hidden="true"
          initial={false}
          animate={{
            scaleX: isFocused ? 1 : 0,
            opacity: isFocused ? 1 : 0,
          }}
          transition={{ duration: 0.22, ease: [0.2, 0, 0, 1] }}
          className={[
            'pointer-events-none absolute inset-x-3 bottom-0 h-[2px] origin-center rounded-full',
            errorText ? 'bg-[#D46A6A] dark:bg-[#E17B7B]' : 'bg-[#2E7458] dark:bg-[#70D0A8]',
          ].join(' ')}
        />

        {showPasswordToggle ? (
          <motion.button
            type="button"
            whileTap={shouldReduceMotion ? undefined : { scale: 0.9 }}
            onClick={onTogglePassword}
            aria-label={isPasswordVisible ? hidePasswordLabel : showPasswordLabel}
            className="absolute top-1/2 right-3 flex h-8 w-8 -translate-y-1/2 items-center justify-center rounded-xl text-[#626B65] transition-colors hover:bg-[#EFECE5] hover:text-[#141817] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#6FD0A8] dark:text-[#A5B0AA] dark:hover:bg-[#1E2A26] dark:hover:text-[#F2F5F3]"
          >
            <AnimatePresence mode="wait" initial={false}>
              <motion.span
                key={isPasswordVisible ? 'visible' : 'hidden'}
                initial={
                  shouldReduceMotion ? false : { opacity: 0, scale: 0.75, rotate: -10 }
                }
                animate={{ opacity: 1, scale: 1, rotate: 0 }}
                exit={
                  shouldReduceMotion ? undefined : { opacity: 0, scale: 0.75, rotate: 10 }
                }
                transition={{ duration: 0.14 }}
                className="inline-flex"
              >
                {isPasswordVisible ? (
                  <EyeOffIcon className="h-4 w-4" />
                ) : (
                  <EyeIcon className="h-4 w-4" />
                )}
              </motion.span>
            </AnimatePresence>
          </motion.button>
        ) : (
          <AnimatePresence>
            {isValid && !errorText && (
              <motion.span
                aria-hidden="true"
                initial={
                  shouldReduceMotion ? false : { opacity: 0, scale: 0.5 }
                }
                animate={{ opacity: 1, scale: 1 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0, scale: 0.5 }}
                transition={{ type: 'spring', stiffness: 320, damping: 20 }}
                className="pointer-events-none absolute top-1/2 right-3.5 -translate-y-1/2 text-[#2E7458] dark:text-[#70D0A8]"
              >
                <CheckCircleIcon className="h-4 w-4" />
              </motion.span>
            )}
          </AnimatePresence>
        )}
      </div>

      <AnimatePresence initial={false}>
        {errorText && (
          <motion.p
            key="err"
            initial={shouldReduceMotion ? false : { opacity: 0, y: -3 }}
            animate={{ opacity: 1, y: 0 }}
            exit={shouldReduceMotion ? undefined : { opacity: 0, y: -3 }}
            transition={{ duration: 0.16 }}
            className="mt-1.5 pl-1 text-[11px] font-medium text-[#B94A4A] dark:text-[#F39C9C]"
          >
            {errorText}
          </motion.p>
        )}
        {!errorText && successText && (
          <motion.p
            key="ok"
            initial={shouldReduceMotion ? false : { opacity: 0, y: -3 }}
            animate={{ opacity: 1, y: 0 }}
            exit={shouldReduceMotion ? undefined : { opacity: 0, y: -3 }}
            transition={{ duration: 0.16 }}
            className="mt-1.5 pl-1 font-mono text-[11px] text-[#2E7458] dark:text-[#70D0A8]"
          >
            {successText}
          </motion.p>
        )}
      </AnimatePresence>
    </div>
  )
}
