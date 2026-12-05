import { useEffect, useRef, useState } from 'react'
import { useVisible } from './anim.jsx'
import { fechaCorta } from '../format.js'

const ALTO = 240, M = { l: 44, r: 16, t: 16, b: 28 }

export default function Grafica({ titulo, nota, datos, campo, escalonada = false, dominio, ticks, formato = (v) => v }) {
  const [ref, visible] = useVisible(0.35)
  const caja = useRef(null)
  const [ancho, setAncho] = useState(600)
  const [activo, setActivo] = useState(null)
  useEffect(() => {
    const ro = new ResizeObserver(([e]) => setAncho(e.contentRect.width))
    ro.observe(caja.current)
    return () => ro.disconnect()
  }, [])

  const vals = datos.map((d) => d[campo])
  const [min, max] = dominio ?? [Math.floor(Math.min(...vals) * 0.95 * 10) / 10, Math.ceil(Math.max(...vals) * 1.03 * 10) / 10]
  const marcas = ticks ?? [0, 1, 2, 3].map((i) => min + ((max - min) * i) / 3)
  const x = (i) => M.l + (datos.length < 2 ? 0.5 : i / (datos.length - 1)) * (ancho - M.l - M.r)
  const y = (v) => M.t + (1 - (v - min) / (max - min || 1)) * (ALTO - M.t - M.b)
  const linea = vals.map((v, i) =>
    i === 0 ? `M${x(0)},${y(v)}` : escalonada ? `H${x(i)}V${y(v)}` : `L${x(i)},${y(v)}`).join('')
  const sel = activo != null && datos[activo] ? activo : null

  const mover = (e) => {
    const px = e.clientX - e.currentTarget.getBoundingClientRect().left
    const i = Math.round(((px - M.l) / (ancho - M.l - M.r)) * (datos.length - 1))
    setActivo(Math.max(0, Math.min(datos.length - 1, i)))
  }

  return (
    <figure ref={ref} className={`card grafica ${visible ? 'on' : ''}`}>
      <figcaption>
        <h3>{titulo}</h3>
        <span className="muted">{sel != null ? `${fechaCorta(datos[sel].fecha)} · ${formato(vals[sel])}` : nota}</span>
      </figcaption>
      <div ref={caja}>
        <svg width="100%" height={ALTO} role="img" aria-label={titulo} onPointerMove={mover} onPointerLeave={() => setActivo(null)}>
          {marcas.map((m) => (
            <g key={m}>
              <line className="rejilla" x1={M.l} x2={ancho - M.r} y1={y(m)} y2={y(m)} />
              <text x={M.l - 8} y={y(m) + 4} textAnchor="end">{formato(+m.toFixed(1))}</text>
            </g>
          ))}
          {datos.length > 0 && <>
            <path className="area" d={`${linea}V${ALTO - M.b}H${x(0)}Z`} />
            <path className="trazo" d={linea} pathLength="1" />
            <text x={M.l} y={ALTO - 6}>{fechaCorta(datos[0].fecha)}</text>
            <text x={ancho - M.r} y={ALTO - 6} textAnchor="end">{fechaCorta(datos.at(-1).fecha)}</text>
            <circle className="punto" cx={x(sel ?? datos.length - 1)} cy={y(vals[sel ?? datos.length - 1])} r="5" />
          </>}
          {sel != null && <line className="cursor" x1={x(sel)} x2={x(sel)} y1={M.t} y2={ALTO - M.b} />}
        </svg>
      </div>
    </figure>
  )
}
