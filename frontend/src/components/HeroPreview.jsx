import { useState } from 'react'
import { BookOpenIcon, FileDocxIcon, ShieldCheckIcon } from './Icons.jsx'

const PREVIEW_SLOTS = [
  {
    id: 'slot-a',
    tabLabel: 'Slot 01',
    docxRow: '[Sample Parameter A]  |  [Reported Value]  |  [Unit]',
    parameterName: '[Sample Parameter A]',
    reportedValue: '[Reported Value]',
    unit: '[Unit]',
    range: '[Lab-provided range]',
    statusLabel: 'Within Lab Range (Illustrative)',
    statusColor: '#4FA985',
    explanation:
      '[Illustrative explanation: Plain-language summary describing what this reported parameter measures and how it relates to the laboratory-supplied interval.]',
  },
  {
    id: 'slot-b',
    tabLabel: 'Slot 02',
    docxRow: '[Sample Parameter B]  |  [Reported Value]  |  [Unit]',
    parameterName: '[Sample Parameter B]',
    reportedValue: '[Reported Value]',
    unit: '[Unit]',
    range: '[Lab-provided range]',
    statusLabel: 'Outside Lab Range (Illustrative)',
    statusColor: '#E8B65C',
    explanation:
      '[Illustrative explanation: Neutral educational context noting the reported difference relative to the laboratory interval, without diagnosis or treatment advice.]',
  },
  {
    id: 'slot-c',
    tabLabel: 'Slot 03',
    docxRow: '[Sample Parameter C]  |  [Reported Value]  |  [Unit]',
    parameterName: '[Sample Parameter C]',
    reportedValue: '[Reported Value]',
    unit: '[Unit]',
    range: '[Range not listed]',
    statusLabel: 'Needs Context (Illustrative)',
    statusColor: '#DE7777',
    explanation:
      '[Illustrative explanation: Clear terminology breakdown explaining the test name and unit when a reference interval is omitted from the source document.]',
  },
]

export default function HeroPreview() {
  const [activeSlotId, setActiveSlotId] = useState(PREVIEW_SLOTS[0].id)
  const activeSlot =
    PREVIEW_SLOTS.find((slot) => slot.id === activeSlotId) || PREVIEW_SLOTS[0]

  return (
    <div className="relative">
      {/* Subtle atmospheric lighting behind the interactive preview */}
      <div
        aria-hidden="true"
        className="animate-ambient-glow pointer-events-none absolute -inset-6 rounded-3xl bg-radial from-[#7775F6]/25 via-[#243B72]/20 to-transparent blur-2xl"
      />
      <div
        aria-hidden="true"
        className="pointer-events-none absolute -right-4 -bottom-6 h-48 w-48 rounded-full bg-[#35E0D0]/15 blur-3xl"
      />

      {/* Main Layered Preview Shell */}
      <div className="relative rounded-2xl border border-[#243B72] bg-[#141D36]/95 p-4 shadow-2xl shadow-black/40 backdrop-blur-md sm:p-5">
        {/* Top Chrome & Interactive Slot Switcher */}
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#243B72]/80 pb-3.5">
          <div className="flex items-center gap-2">
            <span className="h-2.5 w-2.5 rounded-full bg-[#DE7777]/80" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#E8B65C]/80" />
            <span className="h-2.5 w-2.5 rounded-full bg-[#4FA985]/80" />
            <span className="ml-1.5 font-mono text-[11px] text-[#98A2B3]">
              interface-preview.tsx
            </span>
          </div>

          <div
            role="tablist"
            aria-label="Illustrative parameter slots"
            className="flex items-center gap-1 rounded-lg border border-[#243B72] bg-[#10172A] p-0.5"
          >
            {PREVIEW_SLOTS.map((slot) => {
              const selected = slot.id === activeSlot.id
              return (
                <button
                  key={slot.id}
                  type="button"
                  role="tab"
                  aria-selected={selected}
                  onClick={() => setActiveSlotId(slot.id)}
                  className={[
                    'rounded-md px-2.5 py-1 font-mono text-[11px] font-medium transition-all duration-150 focus:outline-none focus-visible:ring-1 focus-visible:ring-[#35E0D0]',
                    selected
                      ? 'bg-[#243B72] text-[#35E0D0] shadow-xs'
                      : 'text-[#98A2B3] hover:text-[#F8FAFC]',
                  ].join(' ')}
                >
                  {slot.tabLabel}
                </button>
              )
            })}
          </div>
        </div>

        {/* Layer 1: Floating Source .DOCX Snippet */}
        <div className="animate-float-slow mt-4 rounded-xl border border-[#7775F6]/35 bg-[#10172A]/95 p-3.5 shadow-lg">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="flex h-7 w-7 items-center justify-center rounded-lg border border-[#7775F6]/40 bg-[#7775F6]/15 text-[#7775F6]">
                <FileDocxIcon className="h-3.5 w-3.5" />
              </div>
              <div>
                <p className="font-mono text-[11px] font-medium text-[#F8FAFC]">
                  [lab_report_input].docx
                </p>
                <p className="text-[10px] text-[#98A2B3]">
                  Source document table row (illustrative)
                </p>
              </div>
            </div>
            <span className="rounded border border-[#35E0D0]/30 bg-[#35E0D0]/10 px-2 py-0.5 font-mono text-[10px] text-[#35E0D0]">
              DOCX
            </span>
          </div>

          <div className="mt-2.5 rounded-lg border border-[#243B72]/80 bg-[#17223F]/75 px-3 py-2 font-mono text-[11px] text-[#F8FAFC]/85">
            {activeSlot.docxRow}
          </div>
        </div>

        {/* Animated Connector Bridge */}
        <div
          aria-hidden="true"
          className="flex items-center justify-center py-1.5"
        >
          <svg className="h-7 w-40" viewBox="0 0 160 28" fill="none">
            <path
              d="M80 2 L80 26"
              stroke="#35E0D0"
              strokeWidth="1.5"
              className="animate-dash-flow"
            />
            <path
              d="M24 14 L136 14"
              stroke="#7775F6"
              strokeOpacity="0.45"
              strokeWidth="1"
            />
            <circle cx="80" cy="14" r="3" fill="#35E0D0" />
          </svg>
        </div>

        {/* Layer 2: Structured Parameter Card */}
        <div className="rounded-xl border border-[#243B72] bg-[#1B2748]/90 p-4 shadow-md">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <span className="font-mono text-[10px] tracking-wider text-[#98A2B3] uppercase">
                Structured Parameter
              </span>
              <p className="mt-0.5 text-sm font-semibold text-[#F8FAFC]">
                {activeSlot.parameterName}
              </p>
            </div>
            <span
              className="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-[11px] font-medium"
              style={{
                borderColor: `${activeSlot.statusColor}55`,
                backgroundColor: `${activeSlot.statusColor}1A`,
                color: activeSlot.statusColor,
              }}
            >
              <span
                className="h-1.5 w-1.5 rounded-full"
                style={{ backgroundColor: activeSlot.statusColor }}
              />
              {activeSlot.statusLabel}
            </span>
          </div>

          <div className="mt-3.5 grid grid-cols-3 gap-2.5 border-t border-[#243B72]/80 pt-3">
            <div className="rounded-lg bg-[#10172A]/80 p-2.5">
              <span className="block text-[10px] text-[#98A2B3]">
                Observed Value
              </span>
              <span className="mt-1 block font-mono text-xs font-medium text-[#35E0D0]">
                {activeSlot.reportedValue}
              </span>
            </div>
            <div className="rounded-lg bg-[#10172A]/80 p-2.5">
              <span className="block text-[10px] text-[#98A2B3]">Unit</span>
              <span className="mt-1 block font-mono text-xs font-medium text-[#F8FAFC]">
                {activeSlot.unit}
              </span>
            </div>
            <div className="rounded-lg bg-[#10172A]/80 p-2.5">
              <span className="block text-[10px] text-[#98A2B3]">
                Lab Range
              </span>
              <span className="mt-1 block font-mono text-xs font-medium text-[#F8FAFC]/90">
                {activeSlot.range}
              </span>
            </div>
          </div>
        </div>

        {/* Layer 3: Plain-Language Explanation Card */}
        <div className="animate-float-delayed mt-3 rounded-xl border border-[#35E0D0]/30 bg-white p-4 text-[#10172A] shadow-lg">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded-md bg-[#243B72]/10 text-[#243B72]">
                <BookOpenIcon className="h-3.5 w-3.5" />
              </div>
              <span className="text-xs font-semibold text-[#10172A]">
                Plain-Language Explanation
              </span>
            </div>
            <span className="inline-flex items-center gap-1 rounded-full border border-[#4FA985]/30 bg-[#4FA985]/10 px-2 py-0.5 text-[10px] font-medium text-[#2E7458]">
              <ShieldCheckIcon className="h-3 w-3" />
              Informational only
            </span>
          </div>

          <p className="mt-2 text-xs leading-relaxed text-[#667085]">
            {activeSlot.explanation}
          </p>
        </div>

        {/* Honest Illustrative Caption */}
        <p className="mt-3.5 text-center font-mono text-[10px] leading-relaxed text-[#98A2B3]">
          Illustrative interface preview · Placeholder template only — not
          actual patient data or fabricated clinical ranges.
        </p>
      </div>
    </div>
  )
}
