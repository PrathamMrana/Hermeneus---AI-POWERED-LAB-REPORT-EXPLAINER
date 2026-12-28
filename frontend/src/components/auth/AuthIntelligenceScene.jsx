import { useEffect, useState } from 'react'
import { motion, useReducedMotion } from 'motion/react'
import { BookOpenIcon, FileDocxIcon, ShieldCheckIcon, TableIcon } from '../Icons.jsx'
import { getAuthVisualCopy } from '../../utils/authVisualLocalization.js'

export default function AuthIntelligenceScene({ isRegister, language = 'en' }) {
  const shouldReduceMotion = useReducedMotion()
  const [activeStage, setActiveStage] = useState(0)
  const copy = getAuthVisualCopy(language).intelligence
  const sourceTags = [
    'document.xml',
    copy.parserLabel,
    copy.accountAccess,
  ]

  useEffect(() => {
    if (shouldReduceMotion) return undefined
    const timer = setInterval(() => {
      setActiveStage((prev) => (prev + 1) % copy.stages.length)
    }, 3200)
    return () => clearInterval(timer)
  }, [shouldReduceMotion, copy.stages.length])

  const currentStage = copy.stages[activeStage]

  return (
    <motion.aside
      initial={shouldReduceMotion ? false : { opacity: 0, y: 18 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.55, delay: 0.12, ease: [0.2, 0, 0, 1] }}
      className="space-y-4 lg:col-span-6"
    >
      {/* Signature Dark Obsidian Document Intelligence Visualization */}
      <div className="relative overflow-hidden rounded-2xl border border-white/12 bg-[#090C0B] p-5 text-[#F5F7F5] shadow-md sm:p-6">
        <div
          aria-hidden="true"
          className="auth-scene-grid pointer-events-none absolute inset-0 opacity-60"
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -top-16 right-0 h-48 w-48 rounded-full blur-2xl"
          style={{
            background:
              'radial-gradient(circle, rgba(112,208,168,0.18) 0%, rgba(112,208,168,0) 70%)',
          }}
        />

        <div className="relative z-10 space-y-4">
          {/* Top Pipeline Status Pill */}
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3.5">
            <div className="inline-flex items-center gap-2 rounded-full border border-white/14 bg-[#111A17] px-3 py-1 font-mono text-[11px] font-medium text-[#8CE7C0]">
              <span
                className={[
                  'h-2 w-2 rounded-full bg-[#70D0A8]',
                  shouldReduceMotion ? '' : 'animate-pulse',
                ].join(' ')}
              />
              <span>{copy.pipeline}</span>
            </div>
            <span className="font-mono text-[11px] text-[#929B94]">
              {isRegister ? copy.newPrivateVault : copy.docxJson}
            </span>
          </div>

          {/* Animated Source Document + Scan Line -> Structured Cards */}
          <div className="grid gap-3.5 sm:grid-cols-12 sm:items-center">
            {/* Document Frame */}
            <div className="relative overflow-hidden rounded-xl border border-white/12 bg-[#111A17] p-3.5 sm:col-span-7">
              {!shouldReduceMotion && (
                <motion.div
                  aria-hidden="true"
                  animate={{ y: [0, 92, 0] }}
                  transition={{
                    duration: 4.5,
                    repeat: Infinity,
                    ease: 'easeInOut',
                  }}
                  className="pointer-events-none absolute inset-x-0 top-2 h-6 bg-gradient-to-b from-[#70D0A8]/0 via-[#70D0A8]/18 to-[#70D0A8]/0"
                />
              )}

              <div className="flex items-center justify-between border-b border-white/10 pb-2">
                <div className="flex items-center gap-2">
                  <FileDocxIcon className="h-4 w-4 text-[#70D0A8]" />
                  <span className="font-mono text-[11px] font-medium text-[#F5F7F5]">
                    {currentStage.title}
                  </span>
                </div>
                <span className="font-mono text-[10px] text-[#929B94]">
                  {sourceTags[activeStage]}
                </span>
              </div>

              <div className="mt-2.5 space-y-2">
                {currentStage.rows.map(([label, value], idx) => (
                  <motion.div
                    key={`${currentStage.title}-${label}`}
                    initial={shouldReduceMotion ? false : { opacity: 0, x: -6 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{
                      duration: 0.28,
                      delay: shouldReduceMotion ? 0 : idx * 0.06,
                    }}
                    className="flex items-center justify-between rounded-lg border border-white/8 bg-[#090C0B]/80 px-2.5 py-1.5 text-[11px]"
                  >
                    <span className="text-[#929B94]">{label}</span>
                    <span className="font-mono text-[#8CE7C0]">{value}</span>
                  </motion.div>
                ))}
              </div>
            </div>

            {/* Connecting Flow Nodes */}
            <div className="hidden flex-col items-center justify-center sm:col-span-1 sm:flex">
              <svg
                viewBox="0 0 36 80"
                className="h-20 w-7"
                aria-hidden="true"
              >
                <path
                  d="M2 16 C 18 16, 18 40, 34 40"
                  fill="none"
                  stroke="#70D0A8"
                  strokeOpacity="0.55"
                  strokeWidth="1.5"
                  className={shouldReduceMotion ? '' : 'auth-flow-path'}
                />
                <path
                  d="M2 40 L 34 40"
                  fill="none"
                  stroke="#70D0A8"
                  strokeOpacity="0.8"
                  strokeWidth="1.5"
                  className={shouldReduceMotion ? '' : 'auth-flow-path'}
                />
                <path
                  d="M2 64 C 18 64, 18 40, 34 40"
                  fill="none"
                  stroke="#70D0A8"
                  strokeOpacity="0.55"
                  strokeWidth="1.5"
                  className={shouldReduceMotion ? '' : 'auth-flow-path'}
                />
              </svg>
            </div>

            {/* Structured Output Column */}
            <div className="space-y-2 sm:col-span-4">
              {copy.cards.map(([label, value, badge], idx) => {
                const isLit = idx === activeStage
                return (
                  <div
                    key={label}
                    className={[
                      'rounded-xl border px-3 py-2 transition-all duration-300',
                      isLit
                        ? 'border-[#70D0A8]/65 bg-[#151E1A] shadow-xs'
                        : 'border-white/10 bg-[#111A17]/80',
                    ].join(' ')}
                  >
                    <div className="flex items-center justify-between gap-1.5">
                      <span className="font-mono text-[10px] text-[#929B94] uppercase">
                        {label}
                      </span>
                      <span
                        className={[
                          'rounded-full px-1.5 py-0.5 font-mono text-[9px] font-semibold',
                          isLit
                            ? 'bg-[#70D0A8]/20 text-[#8CE7C0]'
                            : 'bg-white/6 text-[#929B94]',
                        ].join(' ')}
                      >
                        {badge}
                      </span>
                    </div>
                    <p className="mt-0.5 text-[11px] font-medium text-[#F5F7F5]">
                      {value}
                    </p>
                  </div>
                )
              })}
            </div>
          </div>

          {/* Interactive Stage Switcher Pills */}
          <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
            <div className="flex items-center gap-1.5">
              {copy.stages.map((stage, idx) => (
                <button
                  key={stage.title}
                  type="button"
                  onClick={() => setActiveStage(idx)}
                  aria-label={`${copy.previewStage} ${idx + 1}: ${stage.title}`}
                  className={[
                    'h-1.5 rounded-full transition-all duration-200',
                    idx === activeStage
                      ? 'w-7 bg-[#70D0A8]'
                      : 'w-2.5 bg-white/20 hover:bg-white/40',
                  ].join(' ')}
                />
              ))}
            </div>
            <div className="flex items-center gap-1.5 font-mono text-[10px] text-[#929B94]">
              <TableIcon className="h-3.5 w-3.5 text-[#70D0A8]" />
              <span>{copy.workflowSummary}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Upgraded Privacy & Educational Guarantee Cards (Preserved Content, Interactive Polish) */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-1">
        <motion.div
          whileHover={shouldReduceMotion ? undefined : { y: -2 }}
          transition={{ duration: 0.2 }}
          className="group rounded-2xl border border-[#E3DFD6] bg-white p-5 shadow-xs transition-colors hover:border-[#70D0A8]/65 dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/55"
        >
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2.5">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[#090C0B] text-[#6FD0A8] transition-transform duration-200 group-hover:scale-105 dark:bg-[#12221C]">
                <ShieldCheckIcon className="h-4 w-4" />
              </div>
              <h2 className="font-display text-sm font-semibold text-[#141817] dark:text-[#F2F5F3]">
                {copy.privacyTitle}
              </h2>
            </div>
            <span className="rounded-full border border-[#4D9E7A]/40 bg-[#4D9E7A]/10 px-2 py-0.5 font-mono text-[10px] font-medium text-[#2E7458] dark:border-[#4D9E7A]/45 dark:bg-[#4D9E7A]/18 dark:text-[#8CE7C0]">
              {copy.privacyBadge}
            </span>
          </div>
          <ul className="mt-3.5 space-y-2 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
            {copy.privacyDetails.map((detail) => (
              <li key={detail}>{detail}</li>
            ))}
          </ul>
        </motion.div>

        <motion.div
          whileHover={shouldReduceMotion ? undefined : { y: -2 }}
          transition={{ duration: 0.2 }}
          className="rounded-2xl border border-[#DED9CE] bg-[#EFECE5] p-5 shadow-xs transition-colors hover:border-[#DCA45A]/55 dark:border-[#24322D] dark:bg-[#17211D] dark:hover:border-[#DCA45A]/45"
        >
          <div className="flex items-center gap-2">
            <BookOpenIcon className="h-4 w-4 text-[#8E601D] dark:text-[#F0C27B]" />
            <p className="font-mono text-[11px] font-semibold tracking-wider text-[#8E601D] uppercase dark:text-[#F0C27B]">
              {copy.educationTitle}
            </p>
          </div>
          <p className="mt-2 text-xs leading-relaxed text-[#59615E] dark:text-[#B4BEB9]">
            {copy.educationDetails}
          </p>
        </motion.div>
      </div>
    </motion.aside>
  )
}
