/**
 * Orbital Element 3: Laboratory-Provided Reference Range card (no invented ranges).
 */
export default function ReferenceRangeCard({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-slate-200 bg-[#F7F8FC] text-[#10172A] shadow-xl shadow-black/30',
        compact ? 'w-full p-3' : 'w-[166px] p-3',
      ].join(' ')}
    >
      <div className="flex items-center justify-between gap-1">
        <span className="font-mono text-[9px] font-semibold tracking-wider text-[#243B72] uppercase">
          Ref. Range
        </span>
        <span className="h-2 w-2 rounded-full bg-[#4FA985]" />
      </div>

      <p className="mt-1.5 font-mono text-[11px] font-semibold text-[#10172A]">
        [Lab-provided range]
      </p>

      {/* Minimal range indicator bar */}
      <div className="mt-2 flex h-1.5 overflow-hidden rounded-full bg-slate-200">
        <span className="w-1/4 bg-[#E8B65C]/80" />
        <span className="w-2/4 bg-[#4FA985]" />
        <span className="w-1/4 bg-[#DE7777]/80" />
      </div>

      <p className="mt-1.5 text-[9px] leading-tight text-[#667085]">
        Sourced from uploaded report
      </p>
    </div>
  )
}
