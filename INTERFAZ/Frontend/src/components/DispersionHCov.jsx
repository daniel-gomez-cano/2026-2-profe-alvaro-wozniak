import { useState } from 'react'
import { useLote } from './useLote.js'
import { useVisible } from './anim.jsx'
import { ETAPAS } from '../data/mock.js'
import './graficas.css'

const W = 640, H = 340, M = { l: 52, r: 16, t: 12, b: 44 }
// Forma distinta por etapa, para no depender solo del color
const FORMAS = {
  1: 'M0-5a5 5 0 1 0 .01 0Z',
  2: 'M-4.5-4.5h9v9h-9Z',
  3: 'M0-6L6 5H-6Z',
  4: 'M0-6.5L6.5 0 0 6.5-6.5 0Z',
}

function rango(valores) {
  const min = Math.min(...valores), max = Math.max(...valores)
  const aire = (max - min) * 0.06 || 1
  return [min - aire, max + aire]
}

function Puntos({ lote }) {
  const [ref, visible] = useVisible()
  const [activo, setActivo] = useState(null)
  const puntos = lote.flatMap((b) => b.sesiones)
  if (!puntos.length) return <p className="card muted">Aún no hay sesiones.</p>

  const [x0, x1] = rango(puntos.map((p) => p.h))
  const [y0, y1] = rango(puntos.map((p) => p.covIndice))
  const x = (v) => M.l + ((v - x0) / (x1 - x0)) * (W - M.l - M.r)
  const y = (v) => H - M.b - ((v - y0) / (y1 - y0)) * (H - M.t - M.b)
  const marcas = (a, b) => [0, 1, 2, 3, 4].map((i) => a + ((b - a) * i) / 4)

  return (
    <figure ref={ref} className={`card dispersion ${visible ? 'on' : ''}`}>
      <figcaption>
        <h3>Tono H vs. índice de COV</h3>
        <span className="muted">
          {activo ? `${activo.id} · E${activo.etapa} · H ${activo.h}° · COV ${activo.covIndice}×` : `Todos los bananos · ${puntos.length} sesiones`}
        </span>
      </figcaption>
      <div className="leyenda">
        {[1, 2, 3, 4].map((e) => (
          <span key={e}><svg width="14" height="14" viewBox="-7 -7 14 14"><path d={FORMAS[e]} fill={`var(--e${e})`} /></svg>E{e} · {ETAPAS[e]}</span>
        ))}
      </div>
      <svg className="plano" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Dispersión de tono H contra índice de COV por etapa">
        {marcas(y0, y1).map((v) => (
          <g key={v}>
            <line x1={M.l} x2={W - M.r} y1={y(v)} y2={y(v)} />
            <text x={M.l - 8} y={y(v) + 4} textAnchor="end">{v.toFixed(2)}</text>
          </g>
        ))}
        {marcas(x0, x1).map((v) => <text key={v} x={x(v)} y={H - 24} textAnchor="middle">{Math.round(v)}°</text>)}
        <text x={(W + M.l) / 2} y={H - 6} textAnchor="middle">Tono H (grados)</text>
        <text transform={`translate(12 ${(H - M.b) / 2}) rotate(-90)`} textAnchor="middle">Índice de COV</text>
        {puntos.map((p, i) => (
          <g key={p.id} transform={`translate(${x(p.h)} ${y(p.covIndice)})`} onPointerEnter={() => setActivo(p)} onPointerLeave={() => setActivo(null)}>
            <circle r="9" fill="transparent" />
            <path d={FORMAS[p.etapa]} fill={`var(--e${p.etapa})`} style={{ transitionDelay: `${i * 20}ms` }} />
          </g>
        ))}
      </svg>
      <p className="muted">Etapa estimada por el modelo. Es una ayuda visual: el aporte del MQ-135 se concluye comparando los modelos.</p>
    </figure>
  )
}

export default function DispersionHCov() {
  const { lote, error } = useLote()
  if (!lote) return <p className="card muted">{error ? `No se pudo cargar el lote: ${error}` : 'Cargando lote…'}</p>
  return <Puntos lote={lote} />
}
