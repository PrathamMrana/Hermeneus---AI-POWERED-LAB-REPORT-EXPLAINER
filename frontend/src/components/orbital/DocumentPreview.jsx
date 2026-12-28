import { FileDocxIcon } from '../Icons.jsx'

/**
 * Orbital Element 1: DOCX Laboratory Report Preview card.
 */
export default function DocumentPreview({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-[#7775F6]/35 bg-white text-[#10172A] shadow-xl shadow-black/30',
        compact ? 'w-full p-3' : 'w-[166px] p-3',
      ].join(' ')}
    >
      <div className="flex items-center justify-between gap-1.5">
        <div className="flex h-6 w-6 shrink-0 items-center justify-center rounded-md bg-[#243B72] text-[#35E0D0]">
          <FileDocxIcon className="h-3.5 w-3.5" />
        </div>
        <span className="rounded bg-[#243B72]/10 px-1.5 py-0.5 font-mono text-[9px] font-semibold text-[#243B72]">
          .DOCX
        </span>
      </div>

      <p className="mt-2 truncate font-mono text-[10px] font-semibold text-[#10172A]">
        laboratory-report.docx
      </p>

      {/* Abstract document & table representation */}
      <div className="mt-2 space-y-1 rounded-md border border-slate-200 bg-[#F7F8FC] p-1.5">
        <div className="grid grid-cols-3 gap-1">
          <span className="h-1 rounded-full bg-[#243B72]/35" />
          <span className="h-1 rounded-full bg-[#35E0D0]/70" />
          <span className="h-1 rounded-full bg-[#98A2B3]/50" />
        </div>
        <div className="grid grid-cols-3 gap-1">
          <span className="h-1 rounded-full bg-[#98A2B3]/45" />
          <span className="h-1 rounded-full bg-[#7775F6]/45" />
          <span className="h-1 rounded-full bg-[#98A2B3]/40" />
        </div>
      </div>
    </div>
  )
}
