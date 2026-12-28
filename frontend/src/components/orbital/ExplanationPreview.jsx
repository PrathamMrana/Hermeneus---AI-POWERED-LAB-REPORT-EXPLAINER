import { BookOpenIcon } from '../Icons.jsx'

/**
 * Orbital Element 5: Plain-Language Explanation preview card.
 */
export default function ExplanationPreview({ compact = false }) {
  return (
    <div
      className={[
        'rounded-xl border border-[#35E0D0]/45 bg-white text-[#10172A] shadow-xl shadow-black/30',
        compact ? 'w-full p-3' : 'w-[166px] p-2.5',
      ].join(' ')}
    >
      <div className="flex items-center gap-1.5">
        <div className="flex h-5 w-5 shrink-0 items-center justify-center rounded-md bg-[#10172A] text-[#35E0D0]">
          <BookOpenIcon className="h-3 w-3" />
        </div>
        <p className="text-[10px] font-semibold leading-tight text-[#10172A]">
          Plain-language explanation
        </p>
      </div>

      <p className="mt-1.5 rounded-md border border-slate-200 bg-[#F5F3EF] px-2 py-1 text-[10px] leading-snug text-[#667085]">
        [Illustrative explanation preview]
      </p>

      <p className="mt-1 font-mono text-[8px] font-medium text-[#243B72]">
        Informational only · No diagnosis
      </p>
    </div>
  )
}
