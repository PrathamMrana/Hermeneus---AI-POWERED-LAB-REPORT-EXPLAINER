import { motion, useReducedMotion } from 'motion/react'
import { BrandMark } from './Icons.jsx'
import { getAppCopy } from '../utils/workspaceLocalization.js'

export default function Footer({ onNavigate, language = 'en' }) {
  const shouldReduceMotion = useReducedMotion()
  const copy = getAppCopy(language)

  return (
    <footer className="border-t border-white/10 bg-[#080D0B] text-[#F5F7F5]">
      <motion.div
        initial={shouldReduceMotion ? false : { opacity: 0, y: 12 }}
        whileInView={{ opacity: 1, y: 0 }}
        viewport={{ once: true, amount: 0.2 }}
        transition={{ duration: 0.45, ease: [0.2, 0, 0, 1] }}
        className="mx-auto max-w-6xl px-4 py-12 sm:px-6 lg:px-8"
      >
        <div className="grid gap-10 sm:grid-cols-2 lg:grid-cols-4">
          <div className="sm:col-span-2">
            <div className="flex items-center gap-3">
              <BrandMark className="h-7 w-7" />
              <span className="font-display text-sm font-semibold tracking-tight text-[#F5F7F5]">
                {copy.brandFull}
              </span>
            </div>
            <p className="mt-3.5 max-w-md text-sm leading-relaxed text-[#929B94]">
              {copy.footerDescription}
            </p>
          </div>

          <div>
            <h2 className="font-mono text-[11px] font-semibold tracking-wider text-[#70D0A8] uppercase">
              {copy.footerNavigation}
            </h2>
            <ul className="mt-3.5 space-y-2.5 text-sm">
              <li>
                <button
                  type="button"
                  onClick={() => onNavigate('landing')}
                  className="text-[#929B94] transition-colors hover:text-[#8CE7C0]"
                >
                  {copy.navOverview}
                </button>
              </li>
              <li>
                <button
                  type="button"
                  onClick={() => onNavigate('upload')}
                  className="text-[#929B94] transition-colors hover:text-[#8CE7C0]"
                >
                  {copy.navUpload}
                </button>
              </li>
              <li>
                <button
                  type="button"
                  onClick={() => onNavigate('results')}
                  className="text-[#929B94] transition-colors hover:text-[#8CE7C0]"
                >
                  {copy.resultsLayout}
                </button>
              </li>
            </ul>
          </div>

          <div>
            <h2 className="font-mono text-[11px] font-semibold tracking-wider text-[#70D0A8] uppercase">
              {copy.footerScope}
            </h2>
            <ul className="mt-3.5 space-y-2.5 text-sm text-[#929B94]">
              <li>{copy.docxOnly}</li>
              <li>{copy.educationalExplanations}</li>
              <li>{copy.noDiagnosis}</li>
              <li>{copy.noTreatment}</li>
            </ul>
          </div>
        </div>

        <div className="mt-10 flex flex-col gap-2 border-t border-white/10 pt-6 text-xs text-[#929B94] sm:flex-row sm:items-center sm:justify-between">
          <p>
            {copy.academicDisclaimer}
          </p>
          <p className="font-mono text-[11px] text-[#70D0A8]/85">
            {copy.supportedFormat}
          </p>
        </div>
      </motion.div>
    </footer>
  )
}
