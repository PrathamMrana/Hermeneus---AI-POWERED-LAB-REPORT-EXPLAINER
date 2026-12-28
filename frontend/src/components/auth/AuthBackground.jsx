import { motion, useReducedMotion } from 'motion/react'

const NETWORK_NODES = [
  { id: 'n1', cx: 140, cy: 130, r: 4, dur: 9 },
  { id: 'n2', cx: 310, cy: 90, r: 3.5, dur: 11 },
  { id: 'n3', cx: 520, cy: 185, r: 4.5, dur: 10 },
  { id: 'n4', cx: 880, cy: 120, r: 4, dur: 12 },
  { id: 'n5', cx: 1080, cy: 210, r: 3.5, dur: 9.5 },
  { id: 'n6', cx: 190, cy: 480, r: 4, dur: 10.5 },
  { id: 'n7', cx: 430, cy: 560, r: 3.5, dur: 12.5 },
  { id: 'n8', cx: 970, cy: 520, r: 4.5, dur: 11 },
  { id: 'n9', cx: 1130, cy: 430, r: 3.5, dur: 9 },
]

const NETWORK_EDGES = [
  { from: [140, 130], to: [310, 90] },
  { from: [310, 90], to: [520, 185] },
  { from: [880, 120], to: [1080, 210] },
  { from: [1080, 210], to: [1130, 430] },
  { from: [190, 480], to: [430, 560] },
  { from: [880, 120], to: [970, 520] },
  { from: [970, 520], to: [1130, 430] },
]

export default function AuthBackground() {
  const shouldReduceMotion = useReducedMotion()

  return (
    <div
      aria-hidden="true"
      className="pointer-events-none absolute inset-0 overflow-hidden"
    >
      {/* Subtle coordinate grid on warm ivory */}
      <div className="auth-grid-surface absolute inset-0 opacity-75" />

      {/* Top and corner soft radial mint ambient highlights */}
      <div
        className="auth-ambient-glow absolute -top-28 -left-24 h-96 w-96 rounded-full blur-3xl"
        style={{
          background:
            'radial-gradient(circle, rgba(112,208,168,0.18) 0%, rgba(112,208,168,0) 70%)',
        }}
      />
      <div
        className="auth-ambient-glow hidden sm:block absolute -right-24 bottom-0 h-[28rem] w-[28rem] rounded-full blur-3xl"
        style={{
          animationDelay: '-6s',
          background:
            'radial-gradient(circle, rgba(46,116,88,0.13) 0%, rgba(46,116,88,0) 72%)',
        }}
      />

      {/* Abstract document-intelligence lattice (desktop/tablet) */}
      <svg
        viewBox="0 0 1280 680"
        preserveAspectRatio="xMidYMid slice"
        className="hidden h-full w-full opacity-55 sm:block"
      >
        {NETWORK_EDGES.map((edge, idx) => (
          <line
            key={idx}
            x1={edge.from[0]}
            y1={edge.from[1]}
            x2={edge.to[0]}
            y2={edge.to[1]}
            strokeOpacity="0.16"
            strokeWidth="1.25"
            className={[
              'stroke-[#2E7458] dark:stroke-[#70D0A8]',
              shouldReduceMotion ? '' : 'auth-flow-path',
            ].join(' ')}
          />
        ))}

        {NETWORK_NODES.map((node, idx) => (
          <motion.g
            key={node.id}
            animate={
              shouldReduceMotion
                ? undefined
                : {
                    y: idx % 2 === 0 ? [0, -7, 0] : [0, 7, 0],
                    opacity: [0.45, 0.9, 0.45],
                  }
            }
            transition={
              shouldReduceMotion
                ? undefined
                : {
                    duration: node.dur,
                    repeat: Infinity,
                    ease: 'easeInOut',
                  }
            }
          >
            <circle
              cx={node.cx}
              cy={node.cy}
              r={node.r * 2.4}
              fill="#70D0A8"
              fillOpacity="0.12"
            />
            <circle
              cx={node.cx}
              cy={node.cy}
              r={node.r}
              fillOpacity="0.45"
              className="fill-[#2E7458] dark:fill-[#70D0A8]"
            />
          </motion.g>
        ))}
      </svg>
    </div>
  )
}
