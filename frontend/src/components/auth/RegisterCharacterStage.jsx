import { useEffect, useState } from 'react'
import { AnimatePresence, motion, useReducedMotion } from 'motion/react'
import { ShieldCheckIcon } from '../Icons.jsx'
import HermeneusCanvasCharacter from './HermeneusCanvasCharacter.jsx'
import { getAuthVisualCopy } from '../../utils/authVisualLocalization.js'

function useIsCompactViewport() {
  const [isCompact, setIsCompact] = useState(() =>
    typeof window !== 'undefined' ? window.innerWidth < 640 : false
  )

  useEffect(() => {
    const mq = window.matchMedia('(max-width: 639px)')
    const onChange = (event) => setIsCompact(event.matches)
    onChange(mq)
    mq.addEventListener('change', onChange)
    return () => mq.removeEventListener('change', onChange)
  }, [])

  return isCompact
}

export default function RegisterCharacterStage({
  sceneState = 'idle',
  isPasswordVisible = false,
  completionProgress = 0,
  passwordScore = 0,
  requirementsMetCount = 0,
  passwordsMatch = false,
  typingPulse = 0,
  language = 'en',
}) {
  const shouldReduceMotion = useReducedMotion()
  const isCompact = useIsCompactViewport()
  const copy = getAuthVisualCopy(language).registration
  const caption = copy.captions[sceneState] || copy.captions.idle
  const isAmber = sceneState === 'weak-password'
  const isCoral = ['passwords-mismatch', 'form-invalid'].includes(sceneState)

  return (
    <motion.div
      initial={shouldReduceMotion ? false : { opacity: 0, x: -16 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.45, ease: [0.2, 0, 0, 1] }}
      className="order-1 flex flex-col justify-between overflow-hidden rounded-3xl border border-white/14 bg-gradient-to-b from-[#0A1410] via-[#080F0C] to-[#060B09] p-5 text-[#F5F7F5] shadow-[0_24px_70px_-24px_rgba(4,9,7,0.9)] sm:p-6 lg:min-h-[580px] lg:col-span-6"
    >
      {/* Layered Background Grid + Soft Ambient Lighting */}
      <div className="relative flex flex-1 flex-col justify-between">
        <div
          aria-hidden="true"
          className={[
            'auth-scene-grid pointer-events-none absolute -inset-8 opacity-60',
            !shouldReduceMotion ? 'auth-stage-grid-drift' : '',
          ].join(' ')}
        />

        {/* Deep Forest-Green & Mint Radial Ambient Lighting Layers */}
        <motion.div
          aria-hidden="true"
          animate={
            shouldReduceMotion
              ? undefined
              : {
                  scale: [1, 1.08, 1],
                  opacity: [0.75, 1, 0.75],
                }
          }
          transition={
            shouldReduceMotion
              ? undefined
              : { duration: 7.5, repeat: Infinity, ease: 'easeInOut' }
          }
          className="pointer-events-none absolute -top-14 -right-14 h-64 w-64 rounded-full blur-3xl"
          style={{
            background: isCoral
              ? 'radial-gradient(circle, rgba(225,123,123,0.22) 0%, transparent 72%)'
              : isAmber
                ? 'radial-gradient(circle, rgba(220,164,90,0.22) 0%, transparent 72%)'
                : 'radial-gradient(circle, rgba(112,208,168,0.24) 0%, transparent 72%)',
          }}
        />
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -bottom-16 -left-12 hidden h-56 w-56 rounded-full blur-3xl sm:block"
          style={{
            background:
              'radial-gradient(circle, rgba(46,116,88,0.24) 0%, transparent 74%)',
          }}
        />

        {/* Subtle Vertical Stage Depth Sweep on Desktop */}
        {!shouldReduceMotion && (
          <motion.div
            aria-hidden="true"
            animate={{ y: ['-10%', '105%', '-10%'] }}
            transition={{
              duration: sceneState === 'submitting' ? 2.4 : 9.5,
              repeat: Infinity,
              ease: 'easeInOut',
            }}
            className="pointer-events-none absolute inset-x-0 top-0 hidden h-20 bg-gradient-to-b from-transparent via-[#70D0A8]/[0.06] to-transparent sm:block"
          />
        )}

        {/* Top Bar: State Indicator + Completion Dots */}
        <div className="relative z-10 flex flex-wrap items-center justify-between gap-2 border-b border-white/10 pb-3.5">
          <div className="inline-flex items-center gap-2 rounded-full border border-white/14 bg-[#111A17] px-3 py-1 font-mono text-[11px] font-medium">
            <span
              className={[
                'h-2 w-2 rounded-full transition-colors duration-200',
                isCoral
                  ? 'bg-[#E17B7B]'
                  : isAmber
                    ? 'bg-[#DCA45A]'
                    : 'bg-[#70D0A8]',
                !shouldReduceMotion && sceneState === 'submitting'
                  ? 'animate-ping'
                  : '',
              ].join(' ')}
            />
            <span
              className={
                isCoral
                  ? 'text-[#E17B7B]'
                  : isAmber
                    ? 'text-[#DCA45A]'
                    : 'text-[#8CE7C0]'
              }
            >
              {caption.pill}
            </span>
          </div>

          <div className="flex items-center gap-1.5 font-mono text-[10px] text-[#B8C2BC]">
            <span>{copy.steps}</span>
            <div className="flex gap-1">
              {[1, 2, 3, 4].map((step) => {
                const active = completionProgress >= step
                return (
                  <motion.span
                    key={step}
                    animate={{
                      scale: active ? [1, 1.18, 1] : 1,
                      backgroundColor: active
                        ? '#8CE7C0'
                        : 'rgba(255,255,255,0.28)',
                    }}
                    transition={{ duration: 0.25 }}
                    className="h-1.5 w-4 rounded-full"
                  />
                )
              })}
            </div>
          </div>
        </div>

        {/* Interactive 60fps Canvas Companion Centerpiece */}
        <div className="relative z-10 my-1 flex flex-1 flex-col items-center justify-center sm:my-2">
          <div className="w-full">
            <HermeneusCanvasCharacter
              sceneState={sceneState}
              isPasswordVisible={isPasswordVisible}
              passwordScore={passwordScore}
              requirementsMetCount={requirementsMetCount}
              passwordsMatch={passwordsMatch}
              typingPulse={typingPulse}
              compact={isCompact}
              language={language}
            />
          </div>
        </div>

        {/* Bottom Caption + Compact Security Strip */}
        <div className="relative z-10 space-y-3">
          <div className="rounded-2xl border border-white/14 bg-[#101B16]/92 p-3.5 backdrop-blur-xs sm:p-4">
            <AnimatePresence mode="wait" initial={false}>
              <motion.div
                key={sceneState}
                initial={shouldReduceMotion ? false : { opacity: 0, y: 4 }}
                animate={{ opacity: 1, y: 0 }}
                exit={shouldReduceMotion ? undefined : { opacity: 0, y: -4 }}
                transition={{ duration: 0.2 }}
              >
                <p className="font-display text-sm font-semibold text-white sm:text-base">
                  {caption.title}
                </p>
                <p className="mt-1 text-xs leading-relaxed text-[#B6C0BA]">
                  {caption.desc}
                </p>
              </motion.div>
            </AnimatePresence>
          </div>

          {/* Workflow & Security Footer Strip */}
          <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-[#B6C0BA]">
            <div className="inline-flex items-center gap-1.5 font-mono text-[#8CE7C0]">
              <ShieldCheckIcon className="h-3.5 w-3.5" />
              <span>{copy.securityLine}</span>
            </div>
            <span className="font-mono text-[10px] text-[#9AA6A0]">
              {copy.workflowLine}
            </span>
          </div>
        </div>
      </div>
    </motion.div>
  )
}
