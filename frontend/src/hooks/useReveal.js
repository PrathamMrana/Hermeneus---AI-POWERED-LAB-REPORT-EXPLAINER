import { useEffect, useRef, useState } from 'react'

/**
 * Observes when a section enters the viewport so scroll-triggered transitions
 * reveal smoothly once, while honoring prefers-reduced-motion.
 */
export function useReveal({ threshold = 0.14 } = {}) {
  const ref = useRef(null)
  const [isVisible, setIsVisible] = useState(() => {
    if (typeof window === 'undefined') return true
    return window.matchMedia('(prefers-reduced-motion: reduce)').matches
  })

  useEffect(() => {
    if (isVisible) return undefined
    const node = ref.current
    if (!node || typeof IntersectionObserver === 'undefined') {
      setIsVisible(true)
      return undefined
    }

    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            setIsVisible(true)
            observer.disconnect()
            break
          }
        }
      },
      { threshold, rootMargin: '0px 0px -40px 0px' }
    )

    observer.observe(node)
    return () => observer.disconnect()
  }, [isVisible, threshold])

  return { ref, isVisible }
}
