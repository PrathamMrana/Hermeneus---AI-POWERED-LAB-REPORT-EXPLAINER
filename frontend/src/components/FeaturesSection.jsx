import { motion, useReducedMotion } from 'motion/react'
import {
  ArrowRightIcon,
  BookOpenIcon,
  SlidersIcon,
  TableIcon,
} from './Icons.jsx'
import { getLandingCopy } from '../utils/landingLocalization.js'

export default function FeaturesSection({ onNavigate, language = 'en' }) {
  const shouldReduceMotion = useReducedMotion()
  const copy = getLandingCopy(language).features

  const cardMotion = (delay) => ({
    initial: shouldReduceMotion ? false : { opacity: 0, y: 18 },
    whileInView: { opacity: 1, y: 0 },
    viewport: { once: true, amount: 0.2 },
    transition: {
      duration: 0.5,
      delay: shouldReduceMotion ? 0 : delay,
      ease: [0.2, 0, 0, 1],
    },
  })

  return (
    <section
      aria-labelledby="features-heading"
      className="border-b border-[#E3DFD6] bg-[#EFECE5] py-20 sm:py-24 dark:border-[#1E2A26] dark:bg-[#0F1714]"
    >
      <div className="mx-auto max-w-6xl px-4 sm:px-6 lg:px-8">
        <motion.div
          initial={shouldReduceMotion ? false : { opacity: 0, y: 16 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true, amount: 0.25 }}
          transition={{ duration: 0.5, ease: [0.2, 0, 0, 1] }}
          className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between"
        >
          <div className="max-w-2xl">
            <p className="font-mono text-xs font-semibold tracking-[0.14em] text-[#4FA985] uppercase dark:text-[#70D0A8]">
              {copy.label}
            </p>
            <h2
              id="features-heading"
              className="font-display mt-2.5 text-3xl font-semibold tracking-[-0.02em] text-[#171C19] sm:text-4xl dark:text-[#F2F5F3]"
            >
              {copy.heading}
            </h2>
          </div>
          <p className="max-w-md text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
            {copy.description}
          </p>
        </motion.div>

        {/* Asymmetric 12-Column Bento Grid */}
        <div className="mt-12 grid gap-6 lg:grid-cols-12">
          {/* Card 01 (Wide, 7 cols) — Structured Report Information */}
          <motion.article
            {...cardMotion(0)}
            className="group flex flex-col justify-between rounded-2xl border border-[#DED9CE] bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-0.5 hover:border-[#70D0A8]/65 hover:shadow-md sm:p-7 lg:col-span-7 dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/55"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E6F4ED] text-[#4FA985] transition-transform duration-200 group-hover:scale-105 dark:bg-[#12221C] dark:text-[#70D0A8]">
                  <TableIcon className="h-5 w-5" />
                </div>
                <span className="rounded-full border border-[#E3DFD6] bg-[#F5F3EF] px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#626B65] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {copy.recordsBadge}
                </span>
              </div>

              <h3 className="font-display mt-5 text-xl font-semibold text-[#171C19] dark:text-[#F2F5F3]">
                {copy.recordsTitle}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
                {copy.recordsDescription}
              </p>
            </div>

            <div className="mt-6 overflow-hidden rounded-xl border border-[#E3DFD6] bg-[#F5F3EF] dark:border-[#24322D] dark:bg-[#0E1513]">
              <div className="grid grid-cols-3 gap-2 border-b border-[#E3DFD6] bg-[#EFECE5]/60 px-4 py-2.5 font-mono text-[10px] font-semibold tracking-wide text-[#626B65] uppercase dark:border-[#24322D] dark:bg-[#151E1A] dark:text-[#A5B0AA]">
                <span>{copy.parameter}</span>
                <span>{copy.value}</span>
                <span>{copy.unit}</span>
              </div>
              <div className="divide-y divide-[#EFECE5] bg-white font-mono text-xs dark:divide-[#222F2A] dark:bg-[#131C19]">
                <div className="grid grid-cols-3 gap-2 px-4 py-2.5 text-[#171C19] transition-colors group-hover:bg-[#E6F4ED]/30 dark:text-[#F2F5F3] dark:group-hover:bg-[#182D25]/60">
                  <span className="truncate">{copy.parameterOne}</span>
                  <span className="text-[#4FA985] dark:text-[#70D0A8]">{copy.valuePlaceholder}</span>
                  <span className="text-[#626B65] dark:text-[#A5B0AA]">{copy.unitPlaceholder}</span>
                </div>
                <div className="grid grid-cols-3 gap-2 px-4 py-2.5 text-[#171C19] dark:text-[#F2F5F3]">
                  <span className="truncate">{copy.parameterTwo}</span>
                  <span className="text-[#4FA985] dark:text-[#70D0A8]">{copy.valuePlaceholder}</span>
                  <span className="text-[#626B65] dark:text-[#A5B0AA]">{copy.unitPlaceholder}</span>
                </div>
              </div>
            </div>
          </motion.article>

          {/* Card 02 (Narrow, 5 cols) — Laboratory Reference Ranges */}
          <motion.article
            {...cardMotion(0.08)}
            className="group flex flex-col justify-between rounded-2xl border border-[#DED9CE] bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-0.5 hover:border-[#70D0A8]/65 hover:shadow-md sm:p-7 lg:col-span-5 dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/55"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#DCA45A]/15 text-[#9A6A25] transition-transform duration-200 group-hover:scale-105 dark:bg-[#DCA45A]/18 dark:text-[#F0C27B]">
                  <SlidersIcon className="h-5 w-5" />
                </div>
                <span className="rounded-full border border-[#E3DFD6] bg-[#F5F3EF] px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#626B65] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {copy.labRangesBadge}
                </span>
              </div>

              <h3 className="font-display mt-5 text-xl font-semibold text-[#171C19] dark:text-[#F2F5F3]">
                {copy.labRangesTitle}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
                {copy.labRangesDescription}
              </p>
            </div>

            <div className="mt-6 rounded-xl border border-[#E3DFD6] bg-[#F5F3EF] p-4 dark:border-[#24322D] dark:bg-[#0E1513]">
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="font-mono text-[11px] font-medium text-[#171C19] dark:text-[#F2F5F3]">
                  {copy.labInterval}
                </span>
              </div>
              <div className="mt-3 flex h-2.5 overflow-hidden rounded-full bg-[#DED9CE] dark:bg-[#1E2A26]">
                <div className="w-1/4 bg-[#DCA45A]" />
                <div className="w-2/4 bg-[#4FA985]" />
                <div className="w-1/4 bg-[#E17B7B]" />
              </div>
              <div className="mt-3 flex flex-wrap items-center gap-3 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-2 w-2 rounded-full bg-[#4FA985]" />
                  {copy.withinRange}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-2 w-2 rounded-full bg-[#DCA45A]" />
                  {copy.neutralHighlight}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <span className="h-2 w-2 rounded-full bg-[#E17B7B]" />
                  {copy.outsideRange}
                </span>
              </div>
            </div>
          </motion.article>

          {/* Card 03 (Narrow Dark Anchor, 5 cols) — Plain-Language Explanations */}
          <motion.article
            {...cardMotion(0.16)}
            className="group flex flex-col justify-between rounded-2xl border border-[#151E1A] bg-[#111A17] p-6 text-[#F5F7F5] shadow-sm transition-all duration-200 hover:-translate-y-0.5 hover:border-[#70D0A8]/45 hover:shadow-md sm:p-7 lg:col-span-5"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/10 bg-[#151E1A] text-[#70D0A8] transition-transform duration-200 group-hover:scale-105">
                  <BookOpenIcon className="h-5 w-5" />
                </div>
                <span className="rounded-full border border-white/12 bg-[#151E1A] px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#8CE7C0]">
                  {copy.educationBadge}
                </span>
              </div>

              <h3 className="font-display mt-5 text-xl font-semibold text-[#F5F7F5]">
                {copy.educationTitle}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-[#929B94]">
                {copy.educationDescription}
              </p>
            </div>

            <div className="mt-6 rounded-xl border border-white/10 bg-[#151E1A] p-4">
              <div className="flex items-center justify-between gap-2 font-mono text-[11px]">
                <span className="text-[#8CE7C0]">{copy.clinicalParameter}</span>
                <span className="rounded-full bg-[#70D0A8]/12 px-2 py-0.5 text-[10px] text-[#70D0A8]">
                  {copy.illustrative}
                </span>
              </div>
              <p className="mt-2.5 text-xs leading-relaxed text-[#F5F7F5]/80">
                {copy.educationalExample}
              </p>
            </div>
          </motion.article>

          {/* Card 04 (Wide, 7 cols) — Clear Parameter Presentation */}
          <motion.article
            {...cardMotion(0.24)}
            className="group flex flex-col justify-between rounded-2xl border border-[#DED9CE] bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-0.5 hover:border-[#70D0A8]/65 hover:shadow-md sm:p-7 lg:col-span-7 dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/55"
          >
            <div>
              <div className="flex items-center justify-between gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#E6F4ED] text-[#171C19] transition-transform duration-200 group-hover:scale-105 dark:bg-[#12221C] dark:text-[#70D0A8]">
                  <ArrowRightIcon className="h-5 w-5" />
                </div>
                <span className="rounded-full border border-[#E3DFD6] bg-[#F5F3EF] px-2.5 py-0.5 font-mono text-[10px] font-medium text-[#626B65] dark:border-[#2C3B36] dark:bg-[#18221E] dark:text-[#B4BEB9]">
                  {copy.presentationBadge}
                </span>
              </div>

              <h3 className="font-display mt-5 text-xl font-semibold text-[#171C19] dark:text-[#F2F5F3]">
                {copy.presentationTitle}
              </h3>
              <p className="mt-1.5 text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
                {copy.presentationDescription}
              </p>
            </div>

            {/* Compact Report / Results Interface Preview */}
            <div className="mt-6 rounded-xl border border-[#E3DFD6] bg-[#F5F3EF] p-4 dark:border-[#24322D] dark:bg-[#0E1513]">
              <div className="grid gap-3 sm:grid-cols-12">
                <div className="space-y-1.5 rounded-lg border border-[#E3DFD6] bg-white p-2.5 sm:col-span-5 dark:border-[#24322D] dark:bg-[#131C19]">
                  <div className="flex items-center justify-between rounded bg-[#E6F4ED] px-2 py-1 font-mono text-[10px] text-[#171C19] dark:bg-[#182D25] dark:text-[#F2F5F3]">
                    <span>{copy.parameterOne}</span>
                    <span className="text-[#4FA985] dark:text-[#70D0A8]">{copy.missingPlaceholder}</span>
                  </div>
                  <div className="flex items-center justify-between px-2 py-1 font-mono text-[10px] text-[#626B65] dark:text-[#A5B0AA]">
                    <span>{copy.parameterTwo}</span>
                    <span>{copy.missingPlaceholder}</span>
                  </div>
                </div>

                <div className="flex flex-col justify-between rounded-lg border border-[#E3DFD6] bg-white p-3 sm:col-span-7 dark:border-[#24322D] dark:bg-[#131C19]">
                  <div>
                    <p className="font-mono text-[10px] font-semibold text-[#4FA985] uppercase dark:text-[#70D0A8]">
                      {copy.readingPane}
                    </p>
                    <p className="mt-1 text-xs text-[#626B65] dark:text-[#A5B0AA]">
                      {copy.selectParameter}
                    </p>
                  </div>
                  <div className="mt-3 flex justify-end">
                    <button
                      type="button"
                      onClick={() => onNavigate('results')}
                      className="inline-flex items-center gap-1.5 rounded-full bg-[#080D0B] px-3.5 py-1.5 text-xs font-medium text-[#8CE7C0] transition-colors hover:bg-[#151E1A] dark:bg-[#70D0A8] dark:text-[#080D0B] dark:hover:bg-[#8CE7C0]"
                    >
                      <span>{copy.openResults}</span>
                      <ArrowRightIcon className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </motion.article>
        </div>
      </div>
    </section>
  )
}
