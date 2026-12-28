/**
 * Orbital Element 2: Illustrative Parameter Extraction card.
 */
export default function ParameterCard({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-[#35E0D0]/40 bg-[#15203B]/95 text-[#F8FAFC] shadow-xl shadow-black/35 backdrop-blur-sm',
        compact ? 'w-full p-3' : 'w-[166px] p-3',
      ].join(' ')}
    >
      <div className="flex items-center justify-between gap-1">
        <span className="font-mono text-[9px] font-semibold tracking-wider text-[#35E0D0] uppercase">
          Extracted
        </span>
        <span className="rounded-full border border-[#7775F6]/40 bg-[#7775F6]/15 px-1.5 py-0.5 font-mono text-[8px] text-[#F8FAFC]/85">
          Illustrative
        </span>
      </div>

      <p className="mt-1.5 truncate text-xs font-semibold text-[#F8FAFC]">
        [Sample Parameter]
      </p>

      <div className="mt-2 flex items-baseline justify-between gap-1 rounded-lg border border-[#243B72] bg-[#10172A]/90 px-2 py-1.5 font-mono">
        <span className="text-[11px] font-semibold text-[#35E0D0]">
          [Reported Value]
        </span>
        <span className="text-[10px] text-[#98A2B3]">[Unit]</span>
      </div>
    </div>
  )
}
