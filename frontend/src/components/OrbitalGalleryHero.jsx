import { useEffect, useState } from 'react'
import { motion, useReducedMotion } from 'motion/react'
import {
  ArrowRightIcon,
  BrandMark,
  FileDocxIcon,
  UploadCloudIcon,
} from './Icons.jsx'
import DocumentPreview from './orbital/DocumentPreview.jsx'
import ExplanationPreview from './orbital/ExplanationPreview.jsx'
import ParameterCard from './orbital/ParameterCard.jsx'
import ProcessingFlowCard from './orbital/ProcessingFlowCard.jsx'
import ReferenceRangeCard from './orbital/ReferenceRangeCard.jsx'
import StructuredDataCard from './orbital/StructuredDataCard.jsx'

const ORBITAL_ITEMS = [
  { id: 'docx', label: 'DOCX Report Preview', Component: DocumentPreview },
  {
    id: 'parameter',
    label: 'Parameter Extraction Card',
    Component: ParameterCard,
  },
  {
    id: 'range',
    label: 'Reference Range Card',
    Component: ReferenceRangeCard,
  },
  {
    id: 'structured',
    label: 'Structured Data Card',
    Component: StructuredDataCard,
  },
  {
    id: 'explanation',
    label: 'Explanation Preview Card',
    Component: ExplanationPreview,
  },
  {
    id: 'flow',
    label: 'Conceptual Processing Flow',
    Component: ProcessingFlowCard,
  },
]

const ORBIT_DURATION_SECONDS = 48

function useIsDesktop() {
  const [isDesktop, setIsDesktop] = useState(() => {
    if (typeof window === 'undefined') return true
    return window.matchMedia('(min-width: 1024px)').matches
  })

  useEffect(() => {
    const media = window.matchMedia('(min-width: 1024px)')
    const onChange = (event) => setIsDesktop(event.matches)
    media.addEventListener('change', onChange)
    return () => media.removeEventListener('change', onChange)
  }, [])

  return isDesktop
}

export function OrbitalGalleryHero({ onNavigate, onScrollToWorkflow }) {
  const shouldReduceMotion = useReducedMotion()
  const isDesktop = useIsDesktop()

  const radiusX = isDesktop ? 226 : 182
  const radiusY = isDesktop ? 216 : 174

  const enterInitial = shouldReduceMotion ? false : { opacity: 0, y: 16 }

  return (
    <section className="relative overflow-hidden border-b border-[#243B72]/70 bg-[#10172A] text-[#F8FAFC]">
      {/* Subtle geometric grid + deep royal/periwinkle ambient lighting */}
      <div
        aria-hidden="true"
        className="hero-grid-bg pointer-events-none absolute inset-0 opacity-55"
      />
      <motion.div
        aria-hidden="true"
        animate={
          shouldReduceMotion
            ? undefined
            : { scale: [1, 1.06, 1], opacity: [0.55, 0.78, 0.55] }
        }
        transition={{ duration: 12, repeat: Infinity, ease: 'easeInOut' }}
        className="pointer-events-none absolute -top-28 -left-24 h-96 w-96 rounded-full bg-[#243B72]/65 blur-3xl"
      />
      <motion.div
        aria-hidden="true"
        animate={
          shouldReduceMotion
            ? undefined
            : { scale: [1, 1.08, 1], opacity: [0.35, 0.55, 0.35] }
        }
        transition={{
          duration: 14,
          repeat: Infinity,
          ease: 'easeInOut',
          delay: 1.5,
        }}
        className="pointer-events-none absolute top-10 right-6 h-96 w-96 rounded-full bg-[#7775F6]/20 blur-3xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute right-24 bottom-8 h-64 w-64 rounded-full bg-[#35E0D0]/12 blur-3xl"
      />

      <div className="relative mx-auto max-w-7xl px-4 py-14 sm:px-6 sm:py-16 lg:px-8 lg:py-20">
        <div className="grid items-center gap-12 lg:grid-cols-12 lg:gap-6">
          {/* Left Column: Hermeneus Editorial Hero Content */}
          <div className="relative z-20 lg:col-span-5">
            <motion.div
              initial={enterInitial}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }}
              className="inline-flex items-center gap-2 rounded-full border border-[#243B72] bg-[#243B72]/45 px-3.5 py-1.5 backdrop-blur-xs"
            >
              <span
                className={[
                  'h-2 w-2 rounded-full bg-[#35E0D0]',
                  shouldReduceMotion ? '' : 'animate-beacon',
                ].join(' ')}
              />
              <span className="font-mono text-[11px] font-semibold tracking-[0.14em] text-[#35E0D0] uppercase">
                AI-POWERED LAB REPORT EXPLAINER
              </span>
            </motion.div>

            <motion.h1
              initial={enterInitial}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.55,
                delay: shouldReduceMotion ? 0 : 0.08,
                ease: [0.22, 1, 0.36, 1],
              }}
              className="font-display mt-6 text-4xl font-bold tracking-[-0.03em] text-[#F8FAFC] sm:text-5xl lg:text-[3.3rem] lg:leading-[1.08]"
            >
              Your Lab Report.
              <span className="mt-1.5 block bg-linear-to-r from-[#35E0D0] via-[#7CEEE4] to-[#7775F6] bg-clip-text text-transparent">
                Finally, Easy to Understand.
              </span>
            </motion.h1>

            <motion.p
              initial={enterInitial}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.55,
                delay: shouldReduceMotion ? 0 : 0.16,
                ease: [0.22, 1, 0.36, 1],
              }}
              className="mt-5 max-w-lg text-base leading-relaxed text-[#F8FAFC]/80 sm:text-lg"
            >
              Turn complex laboratory terminology into clear, simple
              explanations.
            </motion.p>

            <motion.div
              initial={enterInitial}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.55,
                delay: shouldReduceMotion ? 0 : 0.24,
                ease: [0.22, 1, 0.36, 1],
              }}
              className="mt-8 flex flex-wrap items-center gap-3.5"
            >
              <motion.button
                type="button"
                onClick={() => onNavigate('upload')}
                whileHover={shouldReduceMotion ? undefined : { y: -1 }}
                whileTap={shouldReduceMotion ? undefined : { scale: 0.97 }}
                className="inline-flex items-center gap-2 rounded-xl bg-[#35E0D0] px-6 py-3.5 text-sm font-semibold text-[#10172A] shadow-lg shadow-[#35E0D0]/20 transition-colors duration-150 hover:bg-[#52eadc] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#35E0D0] focus-visible:ring-offset-2 focus-visible:ring-offset-[#10172A]"
              >
                <UploadCloudIcon className="h-4 w-4" />
                Upload Report
              </motion.button>

              <motion.button
                type="button"
                onClick={onScrollToWorkflow}
                whileHover={shouldReduceMotion ? undefined : { y: -1 }}
                whileTap={shouldReduceMotion ? undefined : { scale: 0.97 }}
                className="inline-flex items-center gap-2 rounded-xl border border-[#243B72] bg-[#243B72]/40 px-5 py-3.5 text-sm font-medium text-[#F8FAFC] transition-colors duration-150 hover:border-[#7775F6]/65 hover:bg-[#243B72]/65 focus:outline-none focus-visible:ring-2 focus-visible:ring-[#35E0D0] focus-visible:ring-offset-2 focus-visible:ring-offset-[#10172A]"
              >
                <span>See How It Works</span>
                <ArrowRightIcon className="h-4 w-4 text-[#35E0D0]" />
              </motion.button>
            </motion.div>

            <motion.div
              initial={enterInitial}
              animate={{ opacity: 1, y: 0 }}
              transition={{
                duration: 0.55,
                delay: shouldReduceMotion ? 0 : 0.32,
                ease: [0.22, 1, 0.36, 1],
              }}
              className="mt-6 flex flex-wrap items-center gap-3 text-xs text-[#98A2B3]"
            >
              <span className="inline-flex items-center gap-1.5 rounded-md border border-[#7775F6]/45 bg-[#243B72]/40 px-2.5 py-1 font-mono text-[11px] font-medium text-[#F8FAFC]">
                <FileDocxIcon className="h-3.5 w-3.5 text-[#35E0D0]" />
                .DOCX ONLY
              </span>
              <span>
                Frontend foundation — backend extraction and Gemini integration
                pending.
              </span>
            </motion.div>
          </div>

          {/* Right Column: Tablet/Desktop Elliptical Orbital Gallery */}
          <div className="lg:col-span-7">
            {/* Tablet & Desktop Orbital Composition */}
            <div
              aria-label="Illustrative orbital preview of Hermeneus laboratory report workflow"
              className="relative mx-auto hidden h-[490px] w-full max-w-[660px] items-center justify-center md:flex lg:h-[580px]"
            >
              {/* Decorative Elliptical Orbit Rings (Cyan & Periwinkle) */}
              <svg
                aria-hidden="true"
                viewBox="0 0 640 580"
                className="pointer-events-none absolute inset-0 h-full w-full"
                fill="none"
              >
                <ellipse
                  cx="320"
                  cy="290"
                  rx="226"
                  ry="216"
                  stroke="#35E0D0"
                  strokeOpacity="0.22"
                  strokeWidth="1.25"
                  strokeDasharray="6 8"
                />
                <ellipse
                  cx="320"
                  cy="290"
                  rx="168"
                  ry="158"
                  stroke="#7775F6"
                  strokeOpacity="0.25"
                  strokeWidth="1"
                />
                <ellipse
                  cx="320"
                  cy="290"
                  rx="270"
                  ry="254"
                  stroke="#243B72"
                  strokeOpacity="0.45"
                  strokeWidth="1"
                />
              </svg>

              {/* Calm Central Hub */}
              <div className="relative z-10 flex flex-col items-center justify-center rounded-2xl border border-[#35E0D0]/30 bg-[#141D36]/90 px-5 py-4 text-center shadow-2xl shadow-black/50 backdrop-blur-md">
                <div className="flex items-center gap-2">
                  <BrandMark className="h-7 w-7" />
                  <span className="font-display text-sm font-bold tracking-tight text-[#F8FAFC]">
                    Hermeneus
                  </span>
                </div>
                <p className="mt-1.5 font-mono text-[10px] tracking-wider text-[#35E0D0] uppercase">
                  DOCX → Clarity
                </p>
                <p className="mt-1 text-[10px] text-[#98A2B3]">
                  Illustrative Preview
                </p>
              </div>

              {/* Rotating Orbital Track (adapted from 21st.dev orbital-gallery-hero) */}
              <motion.div
                className="absolute inset-0"
                animate={shouldReduceMotion ? undefined : { rotate: 360 }}
                transition={{
                  duration: ORBIT_DURATION_SECONDS,
                  repeat: Infinity,
                  ease: 'linear',
                }}
              >
                {ORBITAL_ITEMS.map((item, index) => {
                  const angle = (index * 360) / ORBITAL_ITEMS.length - 90
                  const x = Math.cos((angle * Math.PI) / 180) * radiusX
                  const y = Math.sin((angle * Math.PI) / 180) * radiusY
                  const CardComponent = item.Component

                  return (
                    <div
                      key={item.id}
                      className="absolute top-1/2 left-1/2"
                      style={{
                        transform: `translate(-50%, -50%) translate(${x}px, ${y}px)`,
                      }}
                    >
                      {/* Counter-rotation keeps each card upright & readable */}
                      <motion.div
                        animate={
                          shouldReduceMotion ? undefined : { rotate: -360 }
                        }
                        transition={{
                          duration: ORBIT_DURATION_SECONDS,
                          repeat: Infinity,
                          ease: 'linear',
                        }}
                      >
                        <motion.div
                          animate={
                            shouldReduceMotion
                              ? undefined
                              : { y: [0, -4, 0] }
                          }
                          transition={{
                            duration: 5.5 + (index % 3) * 0.8,
                            repeat: Infinity,
                            ease: 'easeInOut',
                            delay: index * 0.45,
                          }}
                          className="scale-[0.84] lg:scale-100"
                        >
                          <CardComponent />
                        </motion.div>
                      </motion.div>
                    </div>
                  )
                })}
              </motion.div>

              <p className="pointer-events-none absolute right-0 -bottom-2 left-0 text-center font-mono text-[10px] text-[#98A2B3]">
                Illustrative orbital preview · Placeholder cards only — not
                patient data or clinical ranges.
              </p>
            </div>

            {/* Mobile Responsive Orbital Showcase (zero horizontal overflow) */}
            <div
              aria-label="Mobile illustrative preview of Hermeneus laboratory report workflow"
              className="md:hidden"
            >
              <div className="relative rounded-2xl border border-[#243B72] bg-[#141D36]/85 p-4 shadow-xl">
                <div className="flex items-center justify-between border-b border-[#243B72]/80 pb-3">
                  <div className="flex items-center gap-2">
                    <BrandMark className="h-6 w-6" />
                    <div>
                      <p className="font-display text-xs font-semibold text-[#F8FAFC]">
                        Hermeneus Workflow Preview
                      </p>
                      <p className="font-mono text-[10px] text-[#35E0D0]">
                        DOCX → Parameters → Plain Language
                      </p>
                    </div>
                  </div>
                  <span className="rounded border border-[#7775F6]/40 bg-[#243B72]/50 px-2 py-0.5 font-mono text-[9px] text-[#98A2B3]">
                    Illustrative
                  </span>
                </div>

                <div className="mt-4 grid grid-cols-1 gap-3 min-[420px]:grid-cols-2">
                  {ORBITAL_ITEMS.map((item, index) => {
                    const CardComponent = item.Component
                    return (
                      <motion.div
                        key={item.id}
                        initial={
                          shouldReduceMotion ? false : { opacity: 0, y: 12 }
                        }
                        animate={{ opacity: 1, y: 0 }}
                        transition={{
                          duration: 0.45,
                          delay: shouldReduceMotion ? 0 : 0.1 + index * 0.06,
                        }}
                      >
                        <CardComponent compact />
                      </motion.div>
                    )
                  })}
                </div>

                <p className="mt-3.5 text-center font-mono text-[10px] leading-relaxed text-[#98A2B3]">
                  Illustrative preview · Placeholder cards only — not patient
                  data.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}

export default OrbitalGalleryHero
