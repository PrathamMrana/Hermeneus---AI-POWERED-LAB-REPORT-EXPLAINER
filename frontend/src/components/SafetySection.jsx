import { motion, useReducedMotion } from 'motion/react'
import DisclaimerBanner from './DisclaimerBanner.jsx'
import { AlertCircleIcon, CheckCircleIcon } from './Icons.jsx'
import { getLandingCopy } from '../utils/landingLocalization.js'

export default function SafetySection({ language = 'en' }) {
  const shouldReduceMotion = useReducedMotion()
  const copy = getLandingCopy(language).safety

  return (
    <section
      aria-labelledby="safety-heading"
      className="bg-white py-20 sm:py-24 dark:bg-[#0B110F]"
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={shouldReduceMotion ? false : { opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.5, ease: [0.2, 0, 0, 1] }}
          className="max-w-2xl"
        >
          <p className="font-mono text-xs font-semibold tracking-[0.14em] text-[#4FA985] uppercase dark:text-[#70D0A8]">
            {copy.label}
          </p>
          <h2
            id="safety-heading"
            className="font-display mt-2.5 text-3xl font-semibold tracking-[-0.02em] text-[#171C19] sm:text-4xl dark:text-[#F2F5F3]"
          >
            {copy.heading}
          </h2>
          <p className="mt-3 text-base leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
            {copy.description}
          </p>
        </motion.div>

        <div className="mt-10 grid gap-6 md:grid-cols-2">
          {/* Left Card: Permitted Scope */}
          <motion.div
            initial={shouldReduceMotion ? false : { opacity: 0, y: 16 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{ duration: 0.5, ease: [0.2, 0, 0, 1] }}
            className="group rounded-2xl border border-[#E3DFD6] bg-[#F5F3EF] p-6 transition-colors duration-200 hover:border-[#4FA985]/45 sm:p-7 dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/50"
          >
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E6F4ED] text-[#4FA985] transition-transform duration-200 group-hover:scale-105 dark:bg-[#12221C] dark:text-[#70D0A8]">
                <CheckCircleIcon className="h-5 w-5" />
              </div>
              <div>
                <p className="font-mono text-[10px] font-semibold tracking-wider text-[#4FA985] uppercase dark:text-[#70D0A8]">
                  {copy.permittedScope}
                </p>
                <h3 className="font-display text-lg font-semibold text-[#171C19] dark:text-[#F2F5F3]">
                  {copy.whatItDoes}
                </h3>
              </div>
            </div>

            <ul className="mt-5 space-y-3.5">
              {copy.permitted.map((item) => (
                <li
                  key={item}
                  className="flex items-start gap-3 text-sm leading-relaxed text-[#171C19]/90 dark:text-[#E2E8E5]"
                >
                  <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#4FA985] dark:bg-[#70D0A8]" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </motion.div>

          {/* Right Card: Hard Boundaries */}
          <motion.div
            initial={shouldReduceMotion ? false : { opacity: 0, y: 16 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, amount: 0.2 }}
            transition={{
              duration: 0.5,
              delay: shouldReduceMotion ? 0 : 0.08,
              ease: [0.2, 0, 0, 1],
            }}
            className="group rounded-2xl border border-[#151E1A] bg-[#080D0B] p-6 text-[#F5F7F5] transition-colors duration-200 hover:border-[#E17B7B]/40 sm:p-7 dark:border-[#24322D] dark:bg-[#101815]"
          >
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E17B7B]/15 text-[#E17B7B] transition-transform duration-200 group-hover:scale-105">
                <AlertCircleIcon className="h-5 w-5" />
              </div>
              <div>
                <p className="font-mono text-[10px] font-semibold tracking-wider text-[#E17B7B] uppercase">
                  {copy.hardBoundaries}
                </p>
                <h3 className="font-display text-lg font-semibold text-[#F5F7F5]">
                  {copy.whatItNeverDoes}
                </h3>
              </div>
            </div>

            <ul className="mt-5 space-y-3.5">
              {copy.boundaries.map((item) => (
                <li
                  key={item}
                  className="flex items-start gap-3 text-sm leading-relaxed text-[#F5F7F5]/85"
                >
                  <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#E17B7B]" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </motion.div>
        </div>

        <motion.div
          initial={shouldReduceMotion ? false : { opacity: 0, y: 14 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.2 }}
          transition={{
            duration: 0.5,
            delay: shouldReduceMotion ? 0 : 0.12,
            ease: [0.2, 0, 0, 1],
          }}
        >
          <DisclaimerBanner
            variant="prominent"
            className="mt-8"
            language={language}
          />
        </motion.div>
      </div>
    </section>
  )
}
