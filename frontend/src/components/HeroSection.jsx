import { useEffect, useRef, useState } from 'react'
import { fluidSimulation } from '../utils/fluidSimulation.js'
import { getLandingCopy } from '../utils/landingLocalization.js'
import {
  ArrowRightIcon,
  BookOpenIcon,
  FileDocxIcon,
  TableIcon,
  UploadCloudIcon,
} from './Icons.jsx'

export default function HeroSection({
  onNavigate,
  onScrollToWorkflow,
  language = 'en',
}) {
  const copy = getLandingCopy(language).hero
  const canvasRef = useRef(null)
  const [ready, setReady] = useState(() => {
    if (typeof window === 'undefined') return true
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches
  })
  let wordIndex = 0
  const headingLines = [
    { text: copy.title, highlight: false },
    { text: copy.titleHighlight, highlight: true },
  ].map((line) => ({
    ...line,
    words: line.text.split(' ').map((word) => {
      const delay = 480 + wordIndex * 85
      wordIndex += 1
      return { word, delay }
    }),
  }))
  const sublineWords = copy.subtitle.split(' ')

  useEffect(() => {
    const reducedMotion = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    ).matches

    let cleanupFluid = () => {}
    try {
      if (canvasRef.current) {
        cleanupFluid = fluidSimulation(canvasRef.current, { reducedMotion })
      }
    } catch {
      // Fallback to CSS dark obsidian surface if WebGL is unavailable
    }

    const frame = requestAnimationFrame(() => setReady(true))
    return () => {
      cancelAnimationFrame(frame)
      cleanupFluid()
    }
  }, [])

  return (
    <section className="relative flex min-h-[calc(100lvh-4rem)] w-full flex-col items-center justify-center overflow-hidden bg-[#080D0B] px-5 py-14 text-center sm:px-10 sm:py-16">
      {/* 1. Full-bleed WebGL fluid ink simulation (z-0) */}
      <canvas
        ref={canvasRef}
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 z-0 h-full w-full"
      />

      {/* Subtle fallback atmospheric glow */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 z-0 bg-radial from-[#70D0A8]/10 via-transparent to-transparent"
      />

      {/* 2. Radial Scrim for crisp centered text legibility (z-1) */}
      <div
        aria-hidden="true"
        className="pointer-events-none absolute inset-0 z-1"
        style={{
          background:
            'radial-gradient(115% 95% at 50% 44%, var(--scrim-strong) 0%, var(--scrim-strong) 26%, var(--scrim) 54%, var(--scrim-soft) 100%)',
        }}
      />

      {/* 3. Centered Editorial Column (z-10) */}
      <div className="relative z-10 flex w-full max-w-[22rem] flex-col items-center sm:max-w-[40rem] lg:max-w-[54rem]">
        {/* Glass Badge Pill */}
        <p
          data-ready={ready}
          style={{ '--reveal-delay': '320ms', '--from-y': '1.25rem' }}
          className="hero-reveal-block inline-flex items-center gap-2 rounded-full border border-white/14 bg-[#111A17]/80 px-3.5 py-1.5 text-xs font-medium text-[#929B94] backdrop-blur-md sm:text-[0.8rem]"
        >
          <span className="h-2 w-2 rounded-full bg-[#70D0A8]" />
          <span>{copy.badge}</span>
          <span className="text-white/25">·</span>
          <span className="font-mono text-[11px] text-[#8CE7C0]">
            {copy.docxBadge}
          </span>
        </p>

        {/* Word-by-Word Heading */}
        <h1 className="font-display mt-5 max-w-[22rem] text-center text-[2.25rem] font-medium leading-[1.1] tracking-[-0.02em] text-[#F5F7F5] sm:mt-7 sm:max-w-[36rem] sm:text-[3.5rem] lg:max-w-[48rem] lg:text-[4.6rem]">
          {headingLines.map((line, lineIdx) => (
            <span
              key={line.text}
              className={line.highlight ? 'mt-1 block text-[#8CE7C0]' : 'block'}
            >
              {line.words.map(({ word, delay }, wIdx) => (
                <span
                  key={`${lineIdx}-${wIdx}-${word}`}
                  data-ready={ready}
                  style={{
                    '--word-delay': `${delay}ms`,
                    '--word-dur': '720ms',
                    '--word-from-y': '26px',
                  }}
                  className="hero-word"
                >
                  {word}
                  {wIdx < line.words.length - 1 ? '\u00A0' : ''}
                </span>
              ))}
            </span>
          ))}
        </h1>

        {/* Word-by-Word Sub-line */}
        <p className="mt-4 max-w-[20rem] text-base leading-relaxed text-[#F5F7F5]/75 sm:mt-5 sm:max-w-[34rem] sm:text-[1.1rem] lg:max-w-none lg:text-[1.2rem]">
          {sublineWords.map((word, idx) => (
            <span
              key={`${idx}-${word}`}
              data-ready={ready}
              style={{
                '--word-delay': `${1150 + idx * 22}ms`,
                '--word-dur': '600ms',
                '--word-from-y': '14px',
              }}
              className="hero-word"
            >
              {word}
              {idx < sublineWords.length - 1 ? '\u00A0' : ''}
            </span>
          ))}
        </p>

        {/* Glass Action Capsule Bar */}
        <div
          data-ready={ready}
          style={{ '--reveal-delay': '1450ms', '--from-y': '1.25rem' }}
          className="hero-reveal-block mt-7 flex w-full justify-center sm:mt-9"
        >
          <div className="flex h-14 w-full max-w-[37rem] items-center justify-between gap-2 rounded-full border border-white/14 bg-[#111A17]/80 pr-1.5 pl-4 shadow-xs backdrop-blur-md sm:h-16 sm:pr-2 sm:pl-6">
            <div className="flex min-w-0 items-center gap-2.5 text-left">
              <FileDocxIcon className="h-4 w-4 shrink-0 text-[#70D0A8]" />
              <span className="truncate text-sm text-[#929B94] sm:text-[0.95rem]">
                {copy.reportFormat}
              </span>
            </div>

            <button
              type="button"
              onClick={() => onNavigate('upload')}
              className="inline-flex h-10 shrink-0 items-center justify-center gap-2 rounded-full bg-white px-4.5 text-sm font-medium text-[#171C19] shadow-xs transition-colors duration-150 hover:bg-[#E6F4ED] active:scale-[0.98] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#8CE7C0] sm:h-11 sm:px-5.5 sm:text-[0.95rem]"
            >
              <UploadCloudIcon className="h-4 w-4" />
              <span>{copy.upload}</span>
            </button>
          </div>
        </div>

        {/* Secondary CTA */}
        <div
          data-ready={ready}
          style={{ '--reveal-delay': '1600ms', '--from-y': '1.25rem' }}
          className="hero-reveal-block mt-5 flex flex-col items-center gap-2.5 sm:flex-row sm:gap-4"
        >
          <button
            type="button"
            onClick={onScrollToWorkflow}
            className="inline-flex items-center gap-2 rounded-full border border-white/16 bg-[#111A17]/80 px-4 py-2 text-xs font-medium text-[#F5F7F5] backdrop-blur-md transition-colors duration-150 hover:border-[#70D0A8]/55 hover:bg-[#151E1A] focus:outline-none focus-visible:ring-2 focus-visible:ring-[#70D0A8]"
          >
            <span>{copy.howItWorks}</span>
            <ArrowRightIcon className="h-3.5 w-3.5 text-[#70D0A8]" />
          </button>

          <span className="text-xs text-[#929B94]">
            {copy.scope}
          </span>
        </div>

        {/* Subtle Laboratory Document → Structured Data → Plain Explanation Visual Strip */}
        <div
          data-ready={ready}
          style={{ '--reveal-delay': '1780ms', '--from-y': '1rem' }}
          aria-label={copy.conceptLabel}
          className="hero-reveal-block mt-8 hidden w-full max-w-[44rem] items-center justify-center gap-2.5 rounded-2xl border border-white/10 bg-[#111A17]/72 px-4 py-3 backdrop-blur-md sm:flex"
        >
          <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-[#151E1A]/90 px-3 py-2 text-left">
            <FileDocxIcon className="h-4 w-4 shrink-0 text-[#70D0A8]" />
            <div>
              <p className="font-mono text-[10px] font-medium text-[#F5F7F5]">
                report.docx
              </p>
              <p className="text-[10px] text-[#929B94]">{copy.sourceFile}</p>
            </div>
          </div>

          <div
            aria-hidden="true"
            className="hero-connector-pulse flex items-center gap-1"
          >
            <span className="h-px w-6 bg-linear-to-r from-[#70D0A8]/30 to-[#70D0A8]" />
            <span className="h-1.5 w-1.5 rounded-full bg-[#70D0A8]" />
          </div>

          <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-[#151E1A]/90 px-3 py-2 text-left">
            <TableIcon className="h-4 w-4 shrink-0 text-[#DCA45A]" />
            <div>
              <p className="font-mono text-[10px] font-medium text-[#F5F7F5]">
                {copy.parameter} | {copy.value} | {copy.range}
              </p>
              <p className="text-[10px] text-[#929B94]">
                {copy.illustrativeStructure}
              </p>
            </div>
          </div>

          <div
            aria-hidden="true"
            className="hero-connector-pulse flex items-center gap-1"
          >
            <span className="h-px w-6 bg-linear-to-r from-[#70D0A8] to-[#8CE7C0]" />
            <span className="h-1.5 w-1.5 rounded-full bg-[#8CE7C0]" />
          </div>

          <div className="flex items-center gap-2 rounded-xl border border-[#70D0A8]/30 bg-[#151E1A]/95 px-3 py-2 text-left">
            <BookOpenIcon className="h-4 w-4 shrink-0 text-[#8CE7C0]" />
            <div>
              <p className="font-mono text-[10px] font-medium text-[#8CE7C0]">
                {copy.plainExplanation}
              </p>
              <p className="text-[10px] text-[#929B94]">
                {copy.educationalOnly}
              </p>
            </div>
          </div>
        </div>
      </div>
    </section>
  )
}
