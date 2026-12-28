/**
 * Orbital Element 4: Compact Structured Data representation card.
 */
export default function StructuredDataCard({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-[#243B72] bg-[#141E38]/95 text-[#F8FAFC] shadow-xl shadow-black/35',
        compact ? 'w-full p-3' : 'w-[166px] p-3',
      ].join(' ')}
    >
      <div className="flex items-center justify-between gap-1 border-b border-[#243B72]/80 pb-1.5">
        <span className="font-mono text-[9px] font-semibold tracking-wider text-[#7775F6] uppercase">
          Structured Row
        </span>
        <span className="font-mono text-[8px] text-[#98A2B3]">Template</span>
      </div>

      <dl className="mt-1.5 grid grid-cols-2 gap-x-2 gap-y-1 font-mono text-[9px]">
        <div>
          <dt className="text-[#98A2B3]">Param</dt>
          <dd className="truncate text-[#F8FAFC]">[Name]</dd>
        </div>
        <div>
          <dt className="text-[#98A2B3]">Value</dt>
          <dd className="truncate text-[#35E0D0]">[Val]</dd>
        </div>
        <div>
          <dt className="text-[#98A2B3]">Unit</dt>
          <dd className="truncate text-[#F8FAFC]">[Unit]</dd>
        </div>
        <div>
          <dt className="text-[#98A2B3]">Range</dt>
          <dd className="truncate text-[#F8FAFC]/85">[Lab]</dd>
        </div>
      </dl>
    </div>
  )
}
