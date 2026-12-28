import { ShieldCheckIcon } from './Icons.jsx'
import { getResultsCopy } from '../utils/resultsLocalization.js'

/**
 * Displays the mandatory medical safety boundary: informational explanations only,
 * with no diagnosis, prescriptions, or treatment recommendations.
 */
export default function DisclaimerBanner({
  variant = 'subtle',
  className = '',
  language = 'en',
}) {
  const isProminent = variant === 'prominent'
  const copy = getResultsCopy(language)

  return (
    <aside
      aria-label={copy.medicalDisclaimerTitle}
      className={[
        'rounded-2xl border p-4 sm:p-5',
        isProminent
          ? 'border-[#DCA45A]/50 bg-[#EFECE5] text-[#171C19] dark:border-[#DCA45A]/45 dark:bg-[#191D1A] dark:text-[#F2F5F3]'
          : 'border-[#E3DFD6] bg-white text-[#171C19] shadow-xs dark:border-[#24322D] dark:bg-[#131C19] dark:text-[#F2F5F3]',
        className,
      ].join(' ')}
    >
      <div className="flex items-start gap-3.5">
        <div
          className={[
            'mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg border',
            isProminent
              ? 'border-[#DCA45A]/55 bg-[#DCA45A]/20 text-[#9A6A25] dark:border-[#DCA45A]/45 dark:bg-[#DCA45A]/15 dark:text-[#F0C27B]'
              : 'border-[#70D0A8]/45 bg-[#E6F4ED] text-[#4FA985] dark:border-[#70D0A8]/40 dark:bg-[#12221C] dark:text-[#70D0A8]',
          ].join(' ')}
        >
          <ShieldCheckIcon className="h-5 w-5" />
        </div>
        <div className="space-y-1 text-sm leading-relaxed">
          <p className="font-semibold text-[#171C19] dark:text-[#F2F5F3]">
            {copy.medicalDisclaimerTitle}
          </p>
          <p className="text-[#626B65] dark:text-[#A5B0AA]">
            {copy.medicalDisclaimerBody}
          </p>
        </div>
      </div>
    </aside>
  )
}
