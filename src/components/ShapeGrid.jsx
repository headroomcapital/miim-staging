import { useState, useEffect, useRef, useCallback, useMemo } from 'react'

/* ── 8 MIIM brand shapes (360×360 viewBox paths) ─────── */
const SHAPES = [
  // miima — vertical split clover
  [
    "M181.681 360C131.505 360 90.8406 319.712 90.8406 270C90.8406 220.288 131.505 180 181.681 180C131.505 180 90.8406 139.712 90.8406 90C90.8406 40.2883 131.505 0 181.681 0M181.681 0C81.3479 0 0 80.5767 0 179.982C0 279.387 81.3479 359.982 181.681 359.982",
    "M360 180C360 80.5951 278.671 0 178.319 0C228.495 0 269.159 40.2883 269.159 90C269.159 139.712 228.495 180 178.319 180C228.495 180 269.159 220.288 269.159 270C269.159 319.712 228.495 360 178.319 360C278.652 360 360 279.405 360 180.018",
  ],
  // miimb — outward semicircles
  [
    "M179.991 180.009C179.991 80.5992 99.41 0 0 0C49.7142 0 90.0046 40.2904 90.0046 90.0046C90.0046 139.719 49.7142 180.009 0 180.009C49.7142 180.009 90.0046 220.3 90.0046 270.014C90.0046 319.728 49.7142 360.018 0 360.018C99.41 360.018 179.991 279.419 179.991 180.028",
    "M360 0.0184326C310.286 0.0184326 269.995 40.3089 269.995 90.0231C269.995 139.737 310.286 180.028 360 180.028C310.286 180.028 269.995 220.318 269.995 270.032C269.995 319.746 310.286 360.037 360 360.037M360 360.037C260.59 360.037 180.009 279.456 180.009 180.046C180.009 80.6361 260.59 0.0368564 360 0.0368564",
  ],
  // miimc — 2x2 four-pointed stars
  [
    "M180 270C229.712 270 270 310.288 270 360C270 310.307 310.288 270 360 270C310.288 270 270 229.712 270 180C270 229.712 229.712 270 180 270ZM0 270C49.7117 270 89.9999 310.288 89.9999 360C89.9999 310.307 130.288 270 180 270C130.288 270 89.9999 229.712 89.9999 180C89.9999 229.712 49.7117 270 0 270ZM180 90C130.288 90 89.9999 49.7117 89.9999 0C89.9999 49.6933 49.7117 90 0 90C49.7117 90 89.9999 130.288 89.9999 180C89.9999 130.288 130.288 90 180 90ZM359.982 90C310.27 90 269.982 49.7117 269.982 0C269.982 49.6933 229.693 90 179.982 90C229.693 90 269.982 130.288 269.982 180C269.982 130.288 310.27 90 359.982 90Z",
  ],
  // miimd — stacked semicircle waves
  [
    "M180 359.963C279.405 359.963 360 279.387 360 179.982C360 229.693 319.712 269.982 270 269.982C220.288 269.982 180 229.693 180 179.982C180 229.693 139.712 269.982 90.0001 269.982C40.2884 269.982 0 229.693 0 179.982C0 279.387 80.5951 359.963 180 359.963Z",
    "M180 179.982C279.405 179.982 360 99.4049 360 0C360 49.6933 319.712 90 270 90C220.288 90 180 49.7117 180 0C180 49.6933 139.712 90 90.0001 90C40.2884 90 0 49.7117 0 0C0 99.4049 80.5951 179.982 180 179.982Z",
  ],
  // miime — concentric circles
  [
    "M234.619 179.991C234.619 149.768 210.121 125.27 179.899 125.27C149.676 125.27 125.178 149.768 125.178 179.991C125.178 210.213 149.676 234.711 179.899 234.711C210.121 234.711 234.619 210.213 234.619 179.991ZM270.014 179.991C270.014 229.76 229.668 270.106 179.899 270.106C130.129 270.106 89.7837 229.76 89.7837 179.991C89.7837 130.221 130.129 89.8758 179.899 89.8758C229.668 89.8758 270.014 130.221 270.014 179.991ZM360 179.991C360 80.5808 279.419 0 179.991 0C80.5624 0 0 80.5808 0 179.991C0 279.401 80.5808 359.982 179.991 359.982C279.401 359.982 360 279.401 360 179.991Z",
  ],
  // miimf — cross with circular transitions
  [
    "M180.147 89.5674C180.147 43.2191 215.139 5.04346 260.143 0H100.151C145.156 5.04346 180.147 43.2191 180.147 89.5674ZM89.5674 179.172C43.2191 179.172 5.04346 144.18 0 99.1758V259.168C5.04346 214.163 43.2191 179.172 89.5674 179.172ZM180.147 269.862C180.147 319.652 139.781 360.018 89.9908 360.018H270.285C220.495 360.018 180.129 319.652 180.129 269.862M263.401 179.429C265.536 179.282 267.69 179.172 269.862 179.172C240.521 179.172 214.457 165.146 197.983 143.426C186.774 128.406 180.129 109.76 180.129 89.5674C180.129 91.4449 180.055 93.304 179.945 95.1631C179.816 93.1383 179.705 91.0952 179.705 89.0336C179.705 138.824 139.339 179.19 89.5491 179.19C91.8683 179.19 94.1507 179.301 96.4332 179.485C94.298 179.632 92.1444 179.742 89.9724 179.742C119.331 179.742 145.395 193.768 161.851 215.488C173.061 230.508 179.705 249.154 179.705 269.347C179.705 267.469 179.779 265.61 179.89 263.751C180.037 265.776 180.11 267.819 180.11 269.88C180.11 220.09 220.477 179.724 270.267 179.724C267.948 179.724 265.665 179.613 263.383 179.429M360 269.328V89.0152C360 138.806 319.634 179.172 269.843 179.172C319.634 179.172 360 219.538 360 269.328Z",
  ],
  // miimg — quarter-circle pinwheel
  [
    "M269.995 269.995H179.991C179.991 319.71 220.281 360 269.995 360C319.71 360 360 319.71 360 269.995C360 220.281 319.71 179.991 269.995 179.991V269.995ZM90.0046 269.995V179.991C40.2904 179.991 0 220.281 0 269.995C0 319.71 40.2904 360 90.0046 360C139.719 360 180.009 319.71 180.009 269.995H90.0046ZM90.0046 90.0046H180.009C180.009 40.2904 139.719 0 90.0046 0C40.2904 0 0 40.2904 0 90.0046C0 139.719 40.2904 180.009 90.0046 180.009V90.0046ZM360 90.0046C360 40.2904 319.71 0 269.995 0C220.281 0 179.991 40.2904 179.991 90.0046H269.995V180.009C319.71 180.009 360 139.719 360 90.0046Z",
  ],
  // miimh — 4 rings
  [
    "M90.2394 0C40.6933 0 0.368164 40.3067 0.368164 89.8712C0.368164 139.436 40.6749 179.742 90.2394 179.742C139.804 179.742 180.11 139.436 180.11 89.8712C180.11 40.3067 139.804 0 90.2394 0ZM90.2394 145.914C59.3375 145.914 34.1964 120.773 34.1964 89.8712C34.1964 58.9693 59.3375 33.8282 90.2394 33.8282C121.141 33.8282 146.282 58.9693 146.282 89.8712C146.282 120.773 121.141 145.914 90.2394 145.914Z",
    "M269.779 180.239C220.233 180.239 179.908 220.546 179.908 270.111C179.908 319.675 220.215 359.982 269.779 359.982C319.343 359.982 359.65 319.675 359.65 270.111C359.65 220.546 319.343 180.239 269.779 180.239ZM269.779 326.154C238.877 326.154 213.736 301.012 213.736 270.111C213.736 239.209 238.877 214.068 269.779 214.068C300.681 214.068 325.822 239.209 325.822 270.111C325.822 301.012 300.681 326.154 269.779 326.154Z",
    "M89.8711 179.89C40.3251 179.89 0 220.215 0 269.761C0 319.307 40.3067 359.632 89.8711 359.632C139.436 359.632 179.742 319.325 179.742 269.761C179.742 220.196 139.436 179.89 89.8711 179.89ZM89.8711 325.804C58.9693 325.804 33.8282 300.663 33.8282 269.761C33.8282 238.859 58.9693 213.699 89.8711 213.699C120.773 213.699 145.914 238.84 145.914 269.761C145.914 300.681 120.773 325.804 89.8711 325.804Z",
    "M270.129 0.349609C220.583 0.349609 180.258 40.6564 180.258 90.2208C180.258 139.785 220.564 180.092 270.129 180.092C319.693 180.092 360 139.785 360 90.2208C360 40.6564 319.693 0.349609 270.129 0.349609ZM270.129 146.264C239.227 146.264 214.086 121.123 214.086 90.2208C214.086 59.3189 239.227 34.1778 270.129 34.1778C301.031 34.1778 326.172 59.3189 326.172 90.2208C326.172 121.123 301.031 146.264 270.129 146.264Z",
  ],
]

const SHAPE_COUNT = SHAPES.length
const SHAPE = 160
export const GAP = 72
export const CELL = SHAPE + GAP

function seededRandom(x, y) {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453
  return n - Math.floor(n)
}

function randomDiff(exclude) {
  let idx
  do { idx = Math.floor(Math.random() * SHAPE_COUNT) } while (idx === exclude && SHAPE_COUNT > 1)
  return idx
}

/* ── Single flip-card cell ─────────────────────────────── */
function ShapeCell({ initialShape, fill }) {
  const [flipped, setFlipped] = useState(false)
  const [front, setFront]     = useState(initialShape)
  const [back, setBack]       = useState(() => randomDiff(initialShape))

  const handleEnter = () => {
    const shown = flipped ? back : front
    const nextShape = randomDiff(shown)
    if (flipped) setFront(nextShape)
    else         setBack(nextShape)
    setFlipped(f => !f)
  }

  const svgStyle = {
    position: 'absolute',
    inset: 0,
    width: SHAPE,
    height: SHAPE,
    display: 'block',
  }

  return (
    <div
      onMouseEnter={handleEnter}
      style={{ width: SHAPE, height: SHAPE, perspective: 700, cursor: 'default' }}
    >
      <div style={{
        width: '100%',
        height: '100%',
        position: 'relative',
        transformStyle: 'preserve-3d',
        transform: flipped ? 'rotateY(180deg)' : 'rotateY(0deg)',
        transition: 'transform 0.45s ease',
      }}>
        {/* Front */}
        <svg viewBox="0 0 360 360" fill={fill} style={{ ...svgStyle, backfaceVisibility: 'hidden' }}>
          {SHAPES[front].map((d, j) => <path key={j} d={d} />)}
        </svg>
        {/* Back */}
        <svg viewBox="0 0 360 360" fill={fill} style={{ ...svgStyle, backfaceVisibility: 'hidden', transform: 'rotateY(180deg)' }}>
          {SHAPES[back].map((d, j) => <path key={j} d={d} />)}
        </svg>
      </div>
    </div>
  )
}

/* ── Grid ──────────────────────────────────────────────── */
// `rows` fixes the number of rows (for bands of rows * CELL high); without it the grid fills the container
export default function ShapeGrid({ color = '#002AE5', opacity = 1, rows }) {
  const containerRef = useRef(null)
  const [grid, setGrid] = useState({ cols: 0, rows: 0 })

  const measure = useCallback(() => {
    if (!containerRef.current) return
    const { offsetWidth: w, offsetHeight: h } = containerRef.current
    let c = Math.ceil(w / CELL); if (c % 2 === 0) c++
    let r = rows ?? Math.ceil(h / CELL); if (!rows && r % 2 === 0) r++
    setGrid(prev => (prev.cols === c && prev.rows === r) ? prev : { cols: c, rows: r })
  }, [rows])

  useEffect(() => {
    measure()
    window.addEventListener('resize', measure)
    return () => window.removeEventListener('resize', measure)
  }, [measure])

  // Computed synchronously in the same render cycle — no timing gap
  const seeds = useMemo(() => {
    if (grid.cols === 0) return {}
    const s = {}
    for (let row = 0; row < grid.rows; row++) {
      for (let col = 0; col < grid.cols; col++) {
        s[`${col},${row}`] = Math.floor(Math.random() * SHAPE_COUNT)
      }
    }
    return s
  }, [grid.cols, grid.rows])

  const totalW = grid.cols * SHAPE + (grid.cols - 1) * GAP
  const totalH = grid.rows * SHAPE + (grid.rows - 1) * GAP

  return (
    <div
      ref={containerRef}
      style={{
        position: 'absolute',
        inset: 0,
        overflow: 'hidden',
        zIndex: 0,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
      }}
    >
      <div style={{
        width: totalW,
        height: totalH,
        flexShrink: 0,
        display: 'grid',
        gridTemplateColumns: `repeat(${grid.cols}, ${SHAPE}px)`,
        gridTemplateRows:    `repeat(${grid.rows}, ${SHAPE}px)`,
        gap: GAP,
        opacity,
      }}>
        {grid.cols > 0 && Array.from({ length: grid.cols * grid.rows }, (_, i) => {
          const col = i % grid.cols
          const row = Math.floor(i / grid.cols)
          const key = `${col},${row}`
          const initial = seeds[key] ?? 0
          return (
            <ShapeCell key={key} initialShape={initial} fill={color} />
          )
        })}
      </div>
    </div>
  )
}
