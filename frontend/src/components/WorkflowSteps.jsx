import { motion, useReducedMotion } from 'motion/react'
import {
  BookOpenIcon,
  FileDocxIcon,
  TableIcon,
  UploadCloudIcon,
} from './Icons.jsx'
import { getLandingCopy } from '../utils/landingLocalization.js'

function StageUploadPreview({ copy }) {
  return (
    <div className="rounded-xl border border-dashed border-[#70D0A8]/55 bg-[#E6F4ED]/45 p-3 dark:border-[#70D0A8]/40 dark:bg-[#12221C]">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="flex h-7 w-7 items-center justify-center rounded-lg bg-[#080D0B] text-[#70D0A8] dark:bg-[#0B110F]">
            <FileDocxIcon className="h-3.5 w-3.5" />
          </div>
          <span className="font-mono text-[11px] font-medium text-[#171C19] dark:text-[#F2F5F3]">
            lab-report.docx
          </span>
        </div>
        <span className="rounded-full border border-[#70D0A8]/50 bg-white px-2 py-0.5 font-mono text-[10px] font-medium text-[#171C19] dark:border-[#70D0A8]/40 dark:bg-[#18231F] dark:text-[#8CE7C0]">
          .docx
        </span>
      </div>
      <p className="mt-2 text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
        {copy.dragDrop}
      </p>
    </div>
  )
}

function StageExtractPreview({ copy }) {
  return (
    <div className="rounded-xl border border-[#E3DFD6] bg-[#F5F3EF] p-3 dark:border-[#24322D] dark:bg-[#0E1513]">
      <div className="grid grid-cols-4 gap-1.5 border-b border-[#E3DFD6] pb-1.5 font-mono text-[9px] font-semibold tracking-wide text-[#929B94] uppercase dark:border-[#24322D] dark:text-[#8E9994]">
        <span>{copy.parameter}</span>
        <span>{copy.value}</span>
        <span>{copy.unit}</span>
        <span>{copy.range}</span>
      </div>
      <div className="mt-2 grid grid-cols-4 gap-1.5 rounded-lg bg-white px-2 py-1.5 font-mono text-[10px] text-[#171C19] dark:bg-[#151F1B] dark:text-[#F2F5F3]">
        <span className="truncate">{copy.sampleName}</span>
        <span className="text-[#4FA985] dark:text-[#70D0A8]">{copy.sampleValue}</span>
        <span className="text-[#626B65] dark:text-[#A5B0AA]">{copy.sampleUnit}</span>
        <span className="truncate text-[#626B65] dark:text-[#A5B0AA]">{copy.sampleRange}</span>
      </div>
    </div>
  )
}

function StageUnderstandPreview({ copy }) {
  return (
    <div className="rounded-xl border border-[#151E1A] bg-[#151E1A] p-3 text-[#F5F7F5]">
      <div className="flex items-center justify-between gap-2">
        <span className="font-mono text-[10px] font-medium text-[#8CE7C0]">
          {copy.reportedParameter}
        </span>
        <span className="rounded-full bg-[#70D0A8]/15 px-2 py-0.5 font-mono text-[9px] text-[#8CE7C0]">
          {copy.educational}
        </span>
      </div>
      <p className="mt-1.5 text-[11px] leading-snug text-[#F5F7F5]/80">
        {copy.plainSummary}
      </p>
    </div>
  )
}

export default function WorkflowSteps({ language = 'en' }) {
  const shouldReduceMotion = useReducedMotion()
  const copy = getLandingCopy(language).workflow
  const stages = [
    {
      number: '01',
      title: copy.uploadTitle,
      description: copy.uploadDescription,
      icon: UploadCloudIcon,
      badge: copy.uploadStatus,
      dotColor: '#4FA985',
      Preview: StageUploadPreview,
    },
    {
      number: '02',
      title: copy.extractTitle,
      description: copy.extractDescription,
      icon: TableIcon,
      badge: copy.extractStatus,
      dotColor: '#DCA45A',
      Preview: StageExtractPreview,
    },
    {
      number: '03',
      title: copy.understandTitle,
      description: copy.understandDescription,
      icon: BookOpenIcon,
      badge: copy.understandStatus,
      dotColor: '#70D0A8',
      Preview: StageUnderstandPreview,
    },
  ]

  return (
    <section
      id="how-it-works"
      aria-labelledby="workflow-heading"
      className="border-b border-[#E3DFD6] bg-[#F5F3EF] py-20 sm:py-24 dark:border-[#1E2A26] dark:bg-[#0B110F]"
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
              id="workflow-heading"
              className="font-display mt-2.5 text-3xl font-semibold tracking-[-0.02em] text-[#171C19] sm:text-4xl dark:text-[#F2F5F3]"
            >
              {copy.heading}
            </h2>
          </div>
          <p className="max-w-md text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
            {copy.description}
          </p>
        </motion.div>

        <div className="relative mt-12">
          {/* Animated Left-to-Right Connecting Track (Desktop) */}
          <div
            aria-hidden="true"
            className="pointer-events-none absolute top-11 right-[16%] left-[16%] hidden md:block"
          >
            <div className="h-px w-full bg-[#DCD7CC] dark:bg-[#24322D]" />
            <motion.div
              initial={shouldReduceMotion ? { scaleX: 1 } : { scaleX: 0 }}
              whileInView={{ scaleX: 1 }}
              viewport={{ once: true, amount: 0.35 }}
              transition={{ duration: 0.75, ease: [0.2, 0, 0, 1], delay: 0.15 }}
              style={{ originX: 0 }}
              className="-mt-px h-px w-full bg-linear-to-r from-[#70D0A8] via-[#DCA45A] to-[#70D0A8]"
            />
          </div>

          <div className="grid gap-6 md:grid-cols-3 md:gap-7">
            {stages.map((stage, index) => {
              const Icon = stage.icon
              const Preview = stage.Preview
              return (
                <motion.article
                  key={stage.number}
                  initial={shouldReduceMotion ? false : { opacity: 0, y: 18 }}
                  whileInView={{ opacity: 1, y: 0 }}
                  viewport={{ once: true, amount: 0.2 }}
                  transition={{
                    duration: 0.5,
                    delay: shouldReduceMotion ? 0 : index * 0.12,
                    ease: [0.2, 0, 0, 1],
                  }}
                  className="group relative flex h-full flex-col justify-between rounded-2xl border border-[#E3DFD6] bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-0.5 hover:border-[#70D0A8]/60 hover:shadow-md dark:border-[#24322D] dark:bg-[#131C19] dark:hover:border-[#70D0A8]/55"
                >
                  <div>
                    <div className="flex items-center justify-between gap-3">
                      <div className="relative z-10 flex h-11 w-11 items-center justify-center rounded-xl border border-[#151E1A] bg-[#080D0B] text-[#70D0A8] shadow-xs transition-transform duration-200 group-hover:scale-105 group-hover:text-[#8CE7C0] dark:border-[#263630]">
                        <Icon className="h-5 w-5" />
                      </div>
                      <span className="font-mono text-[11px] font-semibold tracking-wider text-[#626B65] dark:text-[#A5B0AA]">
                        {stage.number} · {stage.title}
                      </span>
                    </div>

                    <h3 className="font-display mt-5 text-xl font-semibold text-[#171C19] dark:text-[#F2F5F3]">
                      {stage.title}
                    </h3>
                    <p className="mt-1.5 text-sm leading-relaxed text-[#626B65] dark:text-[#A5B0AA]">
                      {stage.description}
                    </p>

                    <div className="mt-5">
                      <Preview copy={copy} />
                    </div>
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-[#EFECE5] pt-4 dark:border-[#222F2A]">
                    <span className="inline-flex items-center gap-1.5 font-mono text-[11px] text-[#626B65] dark:text-[#A5B0AA]">
                      <span
                        className="h-2 w-2 rounded-full"
                        style={{ backgroundColor: stage.dotColor }}
                      />
                      {stage.badge}
                    </span>
                    <span className="font-mono text-[11px] text-[#929B94] dark:text-[#8E9994]">
                      {stage.number}/03
                    </span>
                  </div>
                </motion.article>
              )
            })}
          </div>
        </div>
      </div>
    </section>
  )
}
