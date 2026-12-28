/**
 * Orbital Element 6: Conceptual Document Processing Flow card.
 */
export default function ProcessingFlowCard({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-[#7775F6]/45 bg-[#192546]/95 text-[#F8FAFC] shadow-xl shadow-black/35',
        compact ? 'w-full p-3' : 'w-[166px] p-2.5',
      ].join(' ')}
    >
      <span className="block font-mono text-[8px] font-semibold tracking-wider text-[#98A2B3] uppercase">
        Conceptual Flow
      </span>

      <div className="mt-1.5 flex flex-wrap items-center gap-1 font-mono text-[9px] font-medium">
        <span className="rounded bg-[#243B72] px-1.5 py-0.5 text-[#35E0D0]">
          DOCX
        </span>
        <span className="text-[#7775F6]">→</span>
        <span className="rounded bg-[#10172A] px-1.5 py-0.5 text-[#F8FAFC]">
          Structured Data
        </span>
        <span className="text-[#7775F6]">→</span>
        <span className="rounded bg-[#7775F6]/25 px-1.5 py-0.5 text-[#F8FAFC]">
          Explanation
        </span>
      </div>

      <p className="mt-1 text-[9px] text-[#98A2B3]">
        Preview only · Backend pending
      </p>
    </div>
  )
}
