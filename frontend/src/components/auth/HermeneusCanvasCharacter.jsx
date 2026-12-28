import { useEffect, useRef } from 'react'
import { getAuthVisualCopy } from '../../utils/authVisualLocalization.js'

/**
 * Pure React + HTML5 2D Canvas 60fps procedural character engine with underdamped
 * spring-damper physics, 2.5D perspective parallax, mouse-tracking gaze, natural
 * blinking, articulated floating hands, and reactive form expressions.
 * Note: Original procedural Canvas implementation (no external .riv binary).
 */

function springStep(state, target, stiffness = 170, damping = 18, dt = 1 / 60) {
  const force = (target - state.val) * stiffness
  state.vel = (state.vel + force * dt) * Math.exp(-damping * dt)
  state.val += state.vel * dt
  return state.val
}

function roundedRectPath(ctx, x, y, w, h, r) {
  const radius = Math.min(r, w / 2, h / 2)
  ctx.beginPath()
  ctx.moveTo(x + radius, y)
  ctx.lineTo(x + w - radius, y)
  ctx.quadraticCurveTo(x + w, y, x + w, y + radius)
  ctx.lineTo(x + w, y + h - radius)
  ctx.quadraticCurveTo(x + w, y + h, x + w - radius, y + h)
  ctx.lineTo(x + radius, y + h)
  ctx.quadraticCurveTo(x, y + h, x, y + h - radius)
  ctx.lineTo(x, y + radius)
  ctx.quadraticCurveTo(x, y, x + radius, y)
  ctx.closePath()
}

function createFolioBodyPath(ctx, x, y, w, h, r, fold) {
  ctx.beginPath()
  ctx.moveTo(x + r, y)
  ctx.lineTo(x + w - fold, y)
  ctx.lineTo(x + w, y + fold)
  ctx.lineTo(x + w, y + h - r)
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h)
  ctx.lineTo(x + r, y + h)
  ctx.quadraticCurveTo(x, y + h, x, y + h - r)
  ctx.lineTo(x, y + r)
  ctx.quadraticCurveTo(x, y, x + r, y)
  ctx.closePath()
}

const TARGET_POSES = {
  idle: {
    yaw: 0,
    pitch: 0,
    tilt: 0,
    gazeX: 0,
    gazeY: 0,
    squashY: 1,
    browTilt: 0,
    eyeOpen: 1,
    smile: 0.45,
    shieldHand: 0,
    peekSplit: 0,
    accent: [112, 208, 168],
    happyCrescent: 0,
    scanActive: 0,
    celebrate: 0,
  },
  'name-focus': {
    yaw: 0.42,
    pitch: -0.22,
    tilt: 0.08,
    gazeX: 0.72,
    gazeY: -0.45,
    squashY: 1.03,
    browTilt: -0.22,
    eyeOpen: 1.06,
    smile: 0.65,
    shieldHand: 0.08,
    peekSplit: 0,
    accent: [140, 231, 192],
    happyCrescent: 0,
    scanActive: 0.2,
    celebrate: 0,
  },
  'email-focus': {
    yaw: 0.48,
    pitch: 0.06,
    tilt: 0.06,
    gazeX: 0.85,
    gazeY: 0.08,
    squashY: 1.01,
    browTilt: -0.14,
    eyeOpen: 1.04,
    smile: 0.58,
    shieldHand: 0.12,
    peekSplit: 0,
    accent: [112, 208, 168],
    happyCrescent: 0,
    scanActive: 0.25,
    celebrate: 0,
  },
  'password-focus': {
    yaw: -0.14,
    pitch: 0.1,
    tilt: -0.05,
    gazeX: 0,
    gazeY: 0,
    squashY: 0.97,
    browTilt: 0.05,
    eyeOpen: 0.92,
    smile: 0.05,
    shieldHand: 1,
    peekSplit: 0,
    accent: [112, 208, 168],
    happyCrescent: 0,
    scanActive: 0,
    celebrate: 0,
  },
  'weak-password': {
    yaw: -0.18,
    pitch: 0.25,
    tilt: -0.09,
    gazeX: 0.15,
    gazeY: 0.52,
    squashY: 0.95,
    browTilt: 0.62,
    eyeOpen: 0.78,
    smile: -0.55,
    shieldHand: 0.35,
    peekSplit: 0,
    accent: [220, 164, 90],
    happyCrescent: 0,
    scanActive: 0,
    celebrate: 0,
  },
  'password-valid': {
    yaw: 0.2,
    pitch: -0.1,
    tilt: 0.04,
    gazeX: 0.38,
    gazeY: -0.15,
    squashY: 1.04,
    browTilt: -0.3,
    eyeOpen: 1.08,
    smile: 0.82,
    shieldHand: 0,
    peekSplit: 0,
    accent: [140, 231, 192],
    happyCrescent: 0.35,
    scanActive: 0.35,
    celebrate: 0.2,
  },
  'passwords-mismatch': {
    yaw: -0.24,
    pitch: 0.12,
    tilt: -0.11,
    gazeX: 0.35,
    gazeY: 0.35,
    squashY: 0.96,
    browTilt: 0.72,
    eyeOpen: 0.85,
    smile: -0.75,
    shieldHand: 0.2,
    peekSplit: 0,
    accent: [225, 123, 123],
    happyCrescent: 0,
    scanActive: 0,
    celebrate: 0,
  },
  'passwords-match': {
    yaw: 0.14,
    pitch: -0.14,
    tilt: 0.03,
    gazeX: 0.3,
    gazeY: -0.12,
    squashY: 1.05,
    browTilt: -0.35,
    eyeOpen: 1,
    smile: 1,
    shieldHand: 0,
    peekSplit: 0,
    accent: [140, 231, 192],
    happyCrescent: 0.95,
    scanActive: 0.45,
    celebrate: 0.55,
  },
  'form-invalid': {
    yaw: -0.26,
    pitch: 0.18,
    tilt: -0.12,
    gazeX: 0.55,
    gazeY: 0.25,
    squashY: 0.95,
    browTilt: 0.8,
    eyeOpen: 0.88,
    smile: -0.7,
    shieldHand: 0.15,
    peekSplit: 0,
    accent: [225, 123, 123],
    happyCrescent: 0,
    scanActive: 0,
    celebrate: 0,
  },
  submitting: {
    yaw: 0,
    pitch: -0.18,
    tilt: 0,
    gazeX: 0,
    gazeY: -0.35,
    squashY: 1.03,
    browTilt: -0.2,
    eyeOpen: 1.05,
    smile: 0.4,
    shieldHand: 0,
    peekSplit: 0,
    accent: [140, 231, 192],
    happyCrescent: 0,
    scanActive: 1,
    celebrate: 0.3,
  },
  success: {
    yaw: 0,
    pitch: -0.2,
    tilt: 0,
    gazeX: 0,
    gazeY: -0.15,
    squashY: 1.06,
    browTilt: -0.45,
    eyeOpen: 1,
    smile: 1.15,
    shieldHand: 0,
    peekSplit: 0,
    accent: [140, 231, 192],
    happyCrescent: 1,
    scanActive: 0.6,
    celebrate: 1,
  },
}

const MOTES = Array.from({ length: 18 }, (_, i) => ({
  seed: i * 1.37 + 0.5,
  baseX: ((i * 73) % 100) / 100,
  baseY: ((i * 41 + 17) % 100) / 100,
  radius: 1.4 + (i % 3) * 0.9,
  speed: 0.35 + (i % 5) * 0.12,
  isGold: i % 5 === 0,
}))

export default function HermeneusCanvasCharacter({
  sceneState = 'idle',
  isPasswordVisible = false,
  requirementsMetCount = 0,
  passwordsMatch = false,
  typingPulse = 0,
  compact = false,
  language = 'en',
}) {
  const containerRef = useRef(null)
  const canvasRef = useRef(null)
  const characterCopy = getAuthVisualCopy(language).character

  const propsRef = useRef({
    sceneState,
    isPasswordVisible,
    requirementsMetCount,
    passwordsMatch,
    typingPulse,
    compact,
    characterCopy,
  })

  useEffect(() => {
    propsRef.current = {
      sceneState,
      isPasswordVisible,
      requirementsMetCount,
      passwordsMatch,
      typingPulse,
      compact,
      characterCopy,
    }
  }, [
    sceneState,
    isPasswordVisible,
    requirementsMetCount,
    passwordsMatch,
    typingPulse,
    compact,
    characterCopy,
  ])

  useEffect(() => {
    const canvas = canvasRef.current
    const container = containerRef.current
    if (!canvas || !container) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    const reducedMotionQuery = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    )

    const pointer = { x: 0, y: 0, active: false }
    const handlePointerMove = (event) => {
      const rect = canvas.getBoundingClientRect()
      if (!rect.width || !rect.height) return
      const nx = ((event.clientX - rect.left) / rect.width) * 2 - 1
      const ny = ((event.clientY - rect.top) / rect.height) * 2 - 1
      pointer.x = Math.max(-1.4, Math.min(1.4, nx))
      pointer.y = Math.max(-1.4, Math.min(1.4, ny))
      pointer.active =
        Math.abs(nx) <= 1.8 && Math.abs(ny) <= 1.8
    }
    window.addEventListener('pointermove', handlePointerMove, { passive: true })

    // Dynamic physics springs for smooth organic interpolation
    const springs = {
      yaw: { val: 0, vel: 0 },
      pitch: { val: 0, vel: 0 },
      tilt: { val: 0, vel: 0 },
      gazeX: { val: 0, vel: 0 },
      gazeY: { val: 0, vel: 0 },
      squashY: { val: 1, vel: 0 },
      hopY: { val: 0, vel: 0 },
      shakeX: { val: 0, vel: 0 },
      browTilt: { val: 0, vel: 0 },
      eyeOpen: { val: 1, vel: 0 },
      smile: { val: 0.45, vel: 0 },
      shieldHand: { val: 0, vel: 0 },
      peekSplit: { val: 0, vel: 0 },
      happyCrescent: { val: 0, vel: 0 },
      scanActive: { val: 0, vel: 0 },
      celebrate: { val: 0, vel: 0 },
      accR: { val: 112, vel: 0 },
      accG: { val: 208, vel: 0 },
      accB: { val: 168, vel: 0 },
      bar1: { val: 0, vel: 0 },
      bar2: { val: 0, vel: 0 },
      bar3: { val: 0, vel: 0 },
    }

    let lastScene = propsRef.current.sceneState
    let lastTypingPulse = propsRef.current.typingPulse
    let nextBlinkAt = 1.6
    let blinkProgress = -1
    let lastTime = performance.now()
    let rafId = 0

    let logicalW = 360
    let logicalH = 340

    const resize = () => {
      const rect = container.getBoundingClientRect()
      logicalW = Math.max(240, rect.width || 360)
      logicalH = Math.max(200, rect.height || 340)
      const dpr = Math.min(window.devicePixelRatio || 1, 2)
      canvas.width = Math.round(logicalW * dpr)
      canvas.height = Math.round(logicalH * dpr)
      canvas.style.width = `${logicalW}px`
      canvas.style.height = `${logicalH}px`
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0)
    }

    resize()
    const resizeObserver = new ResizeObserver(resize)
    resizeObserver.observe(container)

    const renderFrame = (now) => {
      const rawDt = (now - lastTime) / 1000
      const dt = Math.min(Math.max(rawDt, 0.004), 0.04)
      lastTime = now
      const t = now / 1000
      const reduced = reducedMotionQuery.matches

      const current = propsRef.current
      const pose = TARGET_POSES[current.sceneState] || TARGET_POSES.idle

      // Trigger responsive anticipation impulses on state transitions
      if (current.sceneState !== lastScene) {
        if (
          current.sceneState === 'form-invalid' ||
          current.sceneState === 'passwords-mismatch'
        ) {
          springs.shakeX.vel = 240
          springs.squashY.vel = -0.55
        } else if (
          current.sceneState === 'passwords-match' ||
          current.sceneState === 'password-valid'
        ) {
          springs.hopY.vel = -95
          springs.squashY.vel = 0.75
        } else if (current.sceneState === 'success') {
          springs.hopY.vel = -150
          springs.squashY.vel = 1.15
        } else {
          springs.squashY.vel = 0.4
        }
        lastScene = current.sceneState
      }

      if (current.typingPulse !== lastTypingPulse && !reduced) {
        springs.hopY.vel -= 26
        springs.squashY.vel += 0.25
        lastTypingPulse = current.typingPulse
      }

      // Natural blinking cadence
      if (!reduced && t >= nextBlinkAt && blinkProgress < 0) {
        blinkProgress = 0
      }
      let blinkFactor = 1
      if (blinkProgress >= 0 && !reduced) {
        blinkProgress += dt / 0.16
        if (blinkProgress >= 1) {
          blinkProgress = -1
          nextBlinkAt = t + 2.4 + ((Math.sin(t * 7.3) + 1) * 1.4)
        } else {
          blinkFactor = Math.abs(Math.cos(blinkProgress * Math.PI))
        }
      }

      // Combine active field target + subtle pointer curiosity in idle/focus
      const idleSwayYaw = reduced ? 0 : Math.sin(t * 1.15) * 0.08
      const idleSwayTilt = reduced ? 0 : Math.sin(t * 0.9) * 0.025
      const ptrInfluenceX =
        pointer.active && current.sceneState === 'idle' && !reduced
          ? pointer.x * 0.24
          : 0
      const ptrInfluenceY =
        pointer.active && current.sceneState === 'idle' && !reduced
          ? pointer.y * 0.18
          : 0

      const targetYaw = pose.yaw + idleSwayYaw + ptrInfluenceX
      const targetPitch = pose.pitch + ptrInfluenceY * 0.5
      const targetTilt = pose.tilt + idleSwayTilt + ptrInfluenceX * 0.08
      const targetGazeX = pose.gazeX + ptrInfluenceX * 1.65
      const targetGazeY = pose.gazeY + ptrInfluenceY * 1.4
      const targetPeekSplit =
        current.sceneState === 'password-focus' && current.isPasswordVisible
          ? 1
          : 0

      if (reduced) {
        springs.yaw.val = pose.yaw
        springs.pitch.val = pose.pitch
        springs.tilt.val = pose.tilt
        springs.gazeX.val = pose.gazeX
        springs.gazeY.val = pose.gazeY
        springs.squashY.val = 1
        springs.hopY.val = 0
        springs.shakeX.val = 0
        springs.browTilt.val = pose.browTilt
        springs.eyeOpen.val = pose.eyeOpen
        springs.smile.val = pose.smile
        springs.shieldHand.val = pose.shieldHand
        springs.peekSplit.val = targetPeekSplit
        springs.happyCrescent.val = pose.happyCrescent
        springs.scanActive.val = pose.scanActive
        springs.celebrate.val = pose.celebrate
        springs.accR.val = pose.accent[0]
        springs.accG.val = pose.accent[1]
        springs.accB.val = pose.accent[2]
      } else {
        springStep(springs.yaw, targetYaw, 140, 15, dt)
        springStep(springs.pitch, targetPitch, 140, 15, dt)
        springStep(springs.tilt, targetTilt, 150, 16, dt)
        springStep(springs.gazeX, targetGazeX, 240, 20, dt)
        springStep(springs.gazeY, targetGazeY, 240, 20, dt)
        springStep(springs.squashY, pose.squashY, 210, 14, dt)
        springStep(springs.hopY, 0, 170, 13, dt)
        springStep(springs.shakeX, 0, 320, 13, dt)
        springStep(springs.browTilt, pose.browTilt, 190, 17, dt)
        springStep(springs.eyeOpen, pose.eyeOpen, 220, 19, dt)
        springStep(springs.smile, pose.smile, 180, 16, dt)
        springStep(springs.shieldHand, pose.shieldHand, 180, 16, dt)
        springStep(springs.peekSplit, targetPeekSplit, 220, 18, dt)
        springStep(springs.happyCrescent, pose.happyCrescent, 160, 16, dt)
        springStep(springs.scanActive, pose.scanActive, 120, 16, dt)
        springStep(springs.celebrate, pose.celebrate, 130, 14, dt)
        springStep(springs.accR, pose.accent[0], 110, 16, dt)
        springStep(springs.accG, pose.accent[1], 110, 16, dt)
        springStep(springs.accB, pose.accent[2], 110, 16, dt)
      }

      const b1Target =
        current.requirementsMetCount >= 1 || current.sceneState === 'success'
          ? 1
          : 0.25
      const b2Target =
        current.requirementsMetCount >= 2 || current.sceneState === 'success'
          ? 1
          : 0.25
      const b3Target =
        current.requirementsMetCount >= 3 || current.sceneState === 'success'
          ? 1
          : 0.25
      springStep(springs.bar1, b1Target, 170, 17, dt)
      springStep(springs.bar2, b2Target, 170, 17, dt)
      springStep(springs.bar3, b3Target, 170, 17, dt)

      const accR = Math.round(springs.accR.val)
      const accG = Math.round(springs.accG.val)
      const accB = Math.round(springs.accB.val)
      const accentHex = `rgb(${accR}, ${accG}, ${accB})`
      const accentSoft = `rgba(${accR}, ${accG}, ${accB}, 0.26)`

      ctx.clearRect(0, 0, logicalW, logicalH)

      const cx = logicalW * 0.5
      const cy = logicalH * 0.5
      const scale = Math.min(logicalW / 360, logicalH / 335)

      // 1. Studio Spotlight Cone + Ground Glow behind Companion
      const spotGrad = ctx.createRadialGradient(
        cx,
        cy - 18 * scale,
        10 * scale,
        cx,
        cy,
        168 * scale
      )
      spotGrad.addColorStop(0, `rgba(${accR}, ${accG}, ${accB}, 0.28)`)
      spotGrad.addColorStop(0.5, `rgba(46, 116, 88, 0.14)`)
      spotGrad.addColorStop(1, 'rgba(8, 13, 11, 0)')
      ctx.fillStyle = spotGrad
      ctx.beginPath()
      ctx.arc(cx, cy, 170 * scale, 0, Math.PI * 2)
      ctx.fill()

      // 2. Ambient Drifting Luminous Bokeh Motes (visible life even in idle!)
      if (!current.compact) {
        for (const mote of MOTES) {
          const driftX = reduced
            ? 0
            : Math.sin(t * mote.speed + mote.seed) * 14 * scale
          const driftY = reduced
            ? 0
            : Math.cos(t * (mote.speed * 0.85) + mote.seed) * 12 * scale
          const mx = mote.baseX * logicalW + driftX
          const my = mote.baseY * logicalH + driftY
          const alpha =
            (0.28 + 0.34 * (0.5 + 0.5 * Math.sin(t * 1.4 + mote.seed))) *
            (0.8 + springs.celebrate.val * 0.4)
          ctx.fillStyle = mote.isGold
            ? `rgba(229, 185, 118, ${alpha.toFixed(3)})`
            : `rgba(${accR}, ${accG}, ${accB}, ${alpha.toFixed(3)})`
          ctx.beginPath()
          ctx.arc(mx, my, mote.radius * scale, 0, Math.PI * 2)
          ctx.fill()
        }
      }

      // 3. Continuous Vertical Float + Ground Shadow Pool
      const breathBob = reduced
        ? 0
        : Math.sin(t * 2.1) * (current.sceneState === 'submitting' ? 4.5 : 8.5)
      const breathSquash = reduced ? 0 : Math.sin(t * 2.1 - 0.5) * 0.018
      const totalBodyY =
        cy - 4 * scale + (breathBob + springs.hopY.val) * scale
      const totalBodyX = cx + springs.shakeX.val * 0.08 * scale

      const liftRatio = Math.max(
        0.72,
        Math.min(1.15, 1 - (breathBob + springs.hopY.val) * 0.012)
      )
      const shadowY = cy + 126 * scale
      const shadowGrad = ctx.createRadialGradient(
        totalBodyX,
        shadowY,
        4 * scale,
        totalBodyX,
        shadowY,
        82 * scale * liftRatio
      )
      shadowGrad.addColorStop(0, `rgba(${accR}, ${accG}, ${accB}, 0.26)`)
      shadowGrad.addColorStop(0.55, 'rgba(0, 0, 0, 0.55)')
      shadowGrad.addColorStop(1, 'rgba(0, 0, 0, 0)')
      ctx.fillStyle = shadowGrad
      ctx.beginPath()
      ctx.ellipse(
        totalBodyX,
        shadowY,
        78 * scale * liftRatio,
        14 * scale * liftRatio,
        0,
        0,
        Math.PI * 2
      )
      ctx.fill()

      // 4. Orbital Extraction Arcs around Character
      if (!current.compact) {
        ctx.save()
        ctx.translate(cx, cy - 4 * scale)
        ctx.rotate(reduced ? 0 : t * (0.18 + springs.scanActive.val * 0.55))
        ctx.strokeStyle = `rgba(${accR}, ${accG}, ${accB}, ${
          0.22 + springs.celebrate.val * 0.25
        })`
        ctx.lineWidth = 1.25 * scale
        ctx.setLineDash([6 * scale, 12 * scale])
        ctx.beginPath()
        ctx.arc(0, 0, 126 * scale, 0, Math.PI * 2)
        ctx.stroke()
        ctx.setLineDash([])

        // Orbiting telemetry nodes
        for (let i = 0; i < 3; i += 1) {
          const ang = (i * Math.PI * 2) / 3
          const ox = Math.cos(ang) * 126 * scale
          const oy = Math.sin(ang) * 126 * scale
          ctx.fillStyle = accentHex
          ctx.beginPath()
          ctx.arc(ox, oy, 3.6 * scale, 0, Math.PI * 2)
          ctx.fill()
          ctx.fillStyle = accentSoft
          ctx.beginPath()
          ctx.arc(ox, oy, 8 * scale, 0, Math.PI * 2)
          ctx.fill()
        }
        ctx.restore()
      }

      // 5. Companion Body Transform (Tilt + 2.5D Scale/Squash)
      ctx.save()
      ctx.translate(totalBodyX, totalBodyY)
      ctx.rotate(springs.tilt.val)
      const sy = springs.squashY.val + breathSquash
      const sx = 2 - sy
      ctx.scale(sx * scale, sy * scale)

      const yawOffset = springs.yaw.val * 16
      const pitchOffset = springs.pitch.val * 10
      const bodyW = 148
      const bodyH = 196
      const bx = -bodyW / 2
      const by = -bodyH / 2
      const foldSize = 36

      // Back Secondary Ivory Sheet (gives layered paper stack depth!)
      ctx.save()
      const backShiftX = -10 - yawOffset * 0.45
      const backShiftY = 6 - pitchOffset * 0.35
      ctx.rotate(-0.07 + (reduced ? 0 : Math.sin(t * 1.4) * 0.015))
      roundedRectPath(
        ctx,
        bx + backShiftX,
        by + backShiftY,
        bodyW - 6,
        bodyH - 4,
        22
      )
      ctx.fillStyle = 'rgba(214, 210, 198, 0.24)'
      ctx.fill()
      ctx.strokeStyle = `rgba(${accR}, ${accG}, ${accB}, 0.28)`
      ctx.lineWidth = 1.2
      ctx.stroke()
      ctx.restore()

      // 2.5D Extruded Side Thickness Bevel (Warm Stone Edge opposite yaw turn)
      const bevelDir = springs.yaw.val >= 0 ? -1 : 1
      const bevelWidth = Math.min(11, Math.abs(springs.yaw.val) * 18 + 3)
      createFolioBodyPath(
        ctx,
        bx + bevelDir * bevelWidth,
        by + 2,
        bodyW,
        bodyH,
        24,
        foldSize
      )
      ctx.fillStyle = '#9EA79F'
      ctx.fill()

      // Main Sculptural Warm-Ivory Folded Folio Body
      const bodyGrad = ctx.createLinearGradient(
        bx - 20,
        by,
        bx + bodyW + 20,
        by + bodyH
      )
      bodyGrad.addColorStop(0, '#FCFBF8')
      bodyGrad.addColorStop(0.55, '#F2EFE6')
      bodyGrad.addColorStop(1, '#DDD7C8')
      createFolioBodyPath(ctx, bx, by, bodyW, bodyH, 24, foldSize)
      ctx.fillStyle = bodyGrad
      ctx.fill()

      // Crisp Top/Rim Lighting Stroke
      ctx.strokeStyle = `rgba(${accR}, ${accG}, ${accB}, 0.65)`
      ctx.lineWidth = 1.8
      ctx.stroke()

      // Realistic Shadow Cast Underneath Folded Corner Tab
      ctx.beginPath()
      ctx.moveTo(bx + bodyW - foldSize, by)
      ctx.lineTo(bx + bodyW, by + foldSize)
      ctx.lineTo(bx + bodyW - foldSize - 4, by + foldSize + 7)
      ctx.closePath()
      ctx.fillStyle = 'rgba(20, 24, 23, 0.14)'
      ctx.fill()

      // Folded Amber-Gold Dog-Ear Tab (Articulated subtle spring flutter)
      ctx.save()
      const foldTipShift = (reduced ? 0 : Math.sin(t * 2.1) * 1.4) + springs.pitch.val * 3
      ctx.beginPath()
      ctx.moveTo(bx + bodyW - foldSize, by)
      ctx.lineTo(bx + bodyW - foldSize, by + foldSize - 7)
      ctx.quadraticCurveTo(
        bx + bodyW - foldSize,
        by + foldSize,
        bx + bodyW - foldSize + 7,
        by + foldSize
      )
      ctx.lineTo(bx + bodyW, by + foldSize + foldTipShift * 0.25)
      ctx.closePath()
      const foldGrad = ctx.createLinearGradient(
        bx + bodyW - foldSize,
        by,
        bx + bodyW,
        by + foldSize
      )
      foldGrad.addColorStop(0, '#F3CA86')
      foldGrad.addColorStop(1, '#D8A24E')
      ctx.fillStyle = foldGrad
      ctx.fill()
      ctx.restore()

      // Subtle Document Header Micro-Rule Above Visor
      roundedRectPath(
        ctx,
        bx + 18 + yawOffset * 0.55,
        by + 20,
        54,
        5.5,
        3
      )
      ctx.fillStyle =
        current.sceneState === 'name-focus' ? '#2E7458' : 'rgba(46, 116, 88, 0.42)'
      ctx.fill()

      // 6. Deep Forest-Obsidian Optical Visor (Parallax Shifted Inside Body)
      const visorW = 114
      const visorH = 56
      const vx = -visorW / 2 + yawOffset * 0.72
      const vy = by + 40 + pitchOffset * 0.6

      // Recessed Inner Rim Shadow
      roundedRectPath(ctx, vx - 2, vy - 2, visorW + 4, visorH + 4, 21)
      ctx.fillStyle = 'rgba(20, 24, 23, 0.12)'
      ctx.fill()

      const visorGrad = ctx.createLinearGradient(vx, vy, vx, vy + visorH)
      visorGrad.addColorStop(0, '#0D1713')
      visorGrad.addColorStop(1, '#060B09')
      roundedRectPath(ctx, vx, vy, visorW, visorH, 19)
      ctx.fillStyle = visorGrad
      ctx.fill()
      ctx.strokeStyle = `rgba(${accR}, ${accG}, ${accB}, 0.55)`
      ctx.lineWidth = 1.6
      ctx.stroke()

      // Eyes, Brows & Smiling/Expressive Bezier Mouth inside Visor
      ctx.save()
      roundedRectPath(ctx, vx, vy, visorW, visorH, 19)
      ctx.clip()

      // Subtle Visor Ambient Inner Glow
      const eyeGlow = ctx.createRadialGradient(
        vx + visorW / 2,
        vy + visorH / 2,
        4,
        vx + visorW / 2,
        vy + visorH / 2,
        58
      )
      eyeGlow.addColorStop(0, `rgba(${accR}, ${accG}, ${accB}, 0.2)`)
      eyeGlow.addColorStop(1, 'rgba(6, 11, 9, 0)')
      ctx.fillStyle = eyeGlow
      ctx.fillRect(vx, vy, visorW, visorH)

      const eyeCenterY = vy + 24 + springs.gazeY.val * 3.5
      const leftEyeX = vx + 31 + springs.gazeX.val * 6.5
      const rightEyeX = vx + visorW - 31 + springs.gazeX.val * 6.5

      const drawEye = (ex, ey, isRight) => {
        const crescent = springs.happyCrescent.val
        if (crescent > 0.55) {
          // Expressive Joyful Crescent Arch
          ctx.strokeStyle = '#8CE7C0'
          ctx.lineWidth = 3.4
          ctx.lineCap = 'round'
          ctx.beginPath()
          ctx.moveTo(ex - 10, ey + 2)
          ctx.quadraticCurveTo(ex, ey - 10 * crescent, ex + 10, ey + 2)
          ctx.stroke()
          return
        }

        const effectiveBlink =
          current.sceneState === 'password-focus' && !current.isPasswordVisible
            ? 0.15
            : blinkFactor
        const openScale = Math.max(0.08, springs.eyeOpen.val * effectiveBlink)
        const eyeRx = 9.5
        const eyeRy = 10.5 * openScale

        // Luminous Mint Iris
        const irisGrad = ctx.createRadialGradient(
          ex - 2,
          ey - 2,
          1,
          ex,
          ey,
          11
        )
        irisGrad.addColorStop(0, '#B9F7DC')
        irisGrad.addColorStop(0.55, accentHex)
        irisGrad.addColorStop(1, `rgba(${accR}, ${accG}, ${accB}, 0.55)`)
        ctx.fillStyle = irisGrad
        ctx.beginPath()
        ctx.ellipse(ex, ey, eyeRx, eyeRy, 0, 0, Math.PI * 2)
        ctx.fill()

        // Specular Catchlight
        if (openScale > 0.35) {
          ctx.fillStyle = '#FFFFFF'
          ctx.beginPath()
          ctx.arc(ex + 2.8, ey - 3.2 * openScale, 2.5, 0, Math.PI * 2)
          ctx.fill()
          ctx.fillStyle = 'rgba(255,255,255,0.6)'
          ctx.beginPath()
          ctx.arc(ex - 2.6, ey + 2.8 * openScale, 1.1, 0, Math.PI * 2)
          ctx.fill()
        }

        // Expressive Eyelid / Slanted Brow Tilt
        const tilt = (isRight ? -1 : 1) * springs.browTilt.val
        if (Math.abs(tilt) > 0.08) {
          ctx.strokeStyle = accentHex
          ctx.lineWidth = 2.2
          ctx.lineCap = 'round'
          ctx.beginPath()
          ctx.moveTo(ex - 11, ey - 12 - tilt * 4)
          ctx.lineTo(ex + 11, ey - 12 + tilt * 4)
          ctx.stroke()
        }
      }

      drawEye(leftEyeX, eyeCenterY, false)
      drawEye(rightEyeX, eyeCenterY, true)

      // Expressive Mouth Curve inside Lower Visor
      const mouthX = vx + visorW / 2 + springs.gazeX.val * 3.5
      const mouthY = vy + 43 + springs.gazeY.val * 2
      ctx.strokeStyle = accentHex
      ctx.lineWidth = 2.2
      ctx.lineCap = 'round'
      ctx.beginPath()
      const curveOffset = springs.smile.val * 7.5
      ctx.moveTo(mouthX - 10, mouthY)
      ctx.quadraticCurveTo(mouthX, mouthY + curveOffset, mouthX + 10, mouthY)
      ctx.stroke()

      // Moving Glossy Glass Reflection Streak Across Visor
      ctx.fillStyle = 'rgba(255, 255, 255, 0.09)'
      ctx.beginPath()
      const glossShift = yawOffset * 0.5
      ctx.moveTo(vx + 12 + glossShift, vy)
      ctx.lineTo(vx + 38 + glossShift, vy)
      ctx.lineTo(vx + 16 + glossShift, vy + visorH)
      ctx.lineTo(vx - 8 + glossShift, vy + visorH)
      ctx.closePath()
      ctx.fill()
      ctx.restore()

      // 7. Progressive Torso Parameter Bars & Check Dots (Crisp Ink on Ivory!)
      const barConfigs = [
        { y: by + 114, fill: springs.bar1.val, label: 'LEN' },
        { y: by + 134, fill: springs.bar2.val, label: 'AZ' },
        { y: by + 154, fill: springs.bar3.val, label: '09' },
      ]
      barConfigs.forEach((bar, idx) => {
        const trackX = bx + 20 + yawOffset * 0.55
        const trackW = 92
        const met =
          current.requirementsMetCount > idx ||
          current.sceneState === 'success' ||
          current.passwordsMatch
        roundedRectPath(ctx, trackX, bar.y, trackW, 11, 5.5)
        ctx.fillStyle = met
          ? 'rgba(112, 208, 168, 0.22)'
          : 'rgba(20, 24, 23, 0.08)'
        ctx.fill()

        const fillW = Math.max(18, trackW * Math.min(1, bar.fill))
        roundedRectPath(ctx, trackX + 2, bar.y + 2.5, fillW - 4, 6, 3)
        ctx.fillStyle = met
          ? '#2E7458'
          : current.sceneState === 'weak-password'
            ? '#DCA45A'
            : '#8E9690'
        ctx.fill()

        // Right Status Pip
        ctx.fillStyle = met ? '#2E7458' : 'rgba(20, 24, 23, 0.18)'
        ctx.beginPath()
        ctx.arc(bx + bodyW - 22 + yawOffset * 0.55, bar.y + 5.5, 4, 0, Math.PI * 2)
        ctx.fill()
      })

      // Bottom Status Crest Tag inside Warm Ivory Body
      const tagW = 82
      const tagX = -tagW / 2 + yawOffset * 0.55
      const tagY = by + 173
      roundedRectPath(ctx, tagX, tagY, tagW, 14, 7)
      ctx.fillStyle =
        current.sceneState === 'passwords-mismatch' ||
        current.sceneState === 'form-invalid'
          ? 'rgba(225, 123, 123, 0.18)'
          : current.passwordsMatch || current.sceneState === 'success'
            ? '#13261E'
            : 'rgba(20, 24, 23, 0.07)'
      ctx.fill()
      ctx.font = '600 7.5px ui-monospace, SFMono-Regular, monospace'
      ctx.textAlign = 'center'
      ctx.textBaseline = 'middle'
      ctx.fillStyle =
        current.sceneState === 'passwords-mismatch' ||
        current.sceneState === 'form-invalid'
          ? '#B94A4A'
          : current.passwordsMatch || current.sceneState === 'success'
            ? '#8CE7C0'
            : '#4A544F'
      const crestLabel =
        current.sceneState === 'success'
          ? current.characterCopy.ready
          : current.sceneState === 'passwords-mismatch'
            ? current.characterCopy.mismatch
            : current.passwordsMatch
              ? current.characterCopy.matched
              : current.sceneState === 'password-focus'
                ? current.characterCopy.guarded
                : current.characterCopy.default
      ctx.fillText(crestLabel, yawOffset * 0.55, tagY + 7.5)

      // 8. Laser Scan Sweep during Submission / Focus
      if (!reduced && springs.scanActive.val > 0.12) {
        const scanCycle = (Math.sin(t * (current.sceneState === 'submitting' ? 4.8 : 2.1)) + 1) / 2
        const scanY = by + 26 + scanCycle * (bodyH - 46)
        const scanGrad = ctx.createLinearGradient(bx, scanY - 8, bx, scanY + 8)
        scanGrad.addColorStop(0, 'rgba(112, 208, 168, 0)')
        scanGrad.addColorStop(
          0.5,
          `rgba(${accR}, ${accG}, ${accB}, ${(0.45 * springs.scanActive.val).toFixed(2)})`
        )
        scanGrad.addColorStop(1, 'rgba(112, 208, 168, 0)')
        ctx.fillStyle = scanGrad
        ctx.fillRect(bx + 8, scanY - 8, bodyW - 16, 16)
      }

      // 9. Articulated Floating Ivory Paper-Tab Hands (Cover Visor on Password Focus & Peek!)
      const handWaveIdle = reduced ? 0 : Math.sin(t * 2.4) * 5
      const shield = springs.shieldHand.val
      const peek = springs.peekSplit.val

      const drawHand = (isRight) => {
        const dir = isRight ? 1 : -1
        const restX = dir * 94 + yawOffset * 0.3
        const restY = 18 + (isRight ? -handWaveIdle : handWaveIdle)
        const coverX = isRight
          ? 24 + peek * 34
          : -24
        const coverY = isRight
          ? by + 66 + peek * 12
          : by + 66

        const clapOffset =
          current.passwordsMatch || current.sceneState === 'success'
            ? -26
            : 0

        const hx = restX + (coverX - restX) * shield
        const hy =
          restY +
          (coverY - restY) * shield +
          clapOffset * (1 - shield)
        const rot =
          dir * (-0.18 + (reduced ? 0 : Math.sin(t * 2.4 + (isRight ? 1 : 0)) * 0.08)) *
            (1 - shield) +
          dir * (isRight && peek > 0.2 ? 0.35 : -0.14) * shield

        ctx.save()
        ctx.translate(hx, hy)
        ctx.rotate(rot)

        roundedRectPath(ctx, -15, -24, 30, 48, 13)
        const hGrad = ctx.createLinearGradient(-15, -24, 15, 24)
        hGrad.addColorStop(0, '#FCFBF8')
        hGrad.addColorStop(1, '#DCD6C6')
        ctx.fillStyle = hGrad
        ctx.fill()
        ctx.strokeStyle = `rgba(${accR}, ${accG}, ${accB}, 0.78)`
        ctx.lineWidth = 1.6
        ctx.stroke()

        // Crisp Mint Cuff / Document Lines on Hand
        roundedRectPath(ctx, -8, -8, 16, 4, 2)
        ctx.fillStyle = '#2E7458'
        ctx.fill()
        roundedRectPath(ctx, -8, 2, 12, 3.5, 1.8)
        ctx.fillStyle = 'rgba(46, 116, 88, 0.45)'
        ctx.fill()
        ctx.restore()
      }

      drawHand(false)
      drawHand(true)

      // 10. Floating Structured Data Cards Emerging on Valid/Success
      if (springs.celebrate.val > 0.25 && !current.compact) {
        const cardPop = Math.min(1, springs.celebrate.val)
        ctx.save()
        ctx.globalAlpha = cardPop

        // Top-right card
        ctx.translate(92, -88 - (1 - cardPop) * 14)
        roundedRectPath(ctx, -46, -18, 92, 34, 10)
        ctx.fillStyle = '#111C17'
        ctx.fill()
        ctx.strokeStyle = '#8CE7C0'
        ctx.lineWidth = 1.4
        ctx.stroke()
        ctx.font = '600 9px ui-monospace, SFMono-Regular, monospace'
        ctx.fillStyle = '#8CE7C0'
        ctx.textAlign = 'center'
        ctx.fillText(
          current.sceneState === 'success'
            ? current.characterCopy.accountReady
            : current.characterCopy.keysSynced,
          0,
          0
        )
        ctx.restore()
      }

      ctx.restore()

      if (!reduced) {
        rafId = requestAnimationFrame(renderFrame)
      }
    }

    rafId = requestAnimationFrame(renderFrame)

    return () => {
      cancelAnimationFrame(rafId)
      resizeObserver.disconnect()
      window.removeEventListener('pointermove', handlePointerMove)
    }
  }, [])

  return (
    <div
      ref={containerRef}
      className={[
        'relative mx-auto w-full select-none',
        compact ? 'h-48 max-w-[280px]' : 'h-64 max-w-[380px] sm:h-[310px]',
      ].join(' ')}
    >
      <canvas
        ref={canvasRef}
        role="img"
        aria-label={characterCopy.alt}
        className="block h-full w-full"
      />
    </div>
  )
}
