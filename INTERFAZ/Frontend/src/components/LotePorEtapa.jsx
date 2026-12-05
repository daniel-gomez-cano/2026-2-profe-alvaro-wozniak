import { useLote } from './useLote.js'
import { useVisible, Contador } from './anim.jsx'
import { ETAPAS } from '../data/mock.js'
import './graficas.css'

function Barras({ lote }) {
  const [ref, visible] = useVisible()
  // Cada banano cuenta una vez, según su última sesión
  const ultimas = lote.filter((b) => b.sesiones.length).map((b) => b.sesiones.at(-1))
  const grupos = [1, 2, 3, 4].map((etapa) => ({ etapa, ids: ultimas.filter((s) => s.etapa === etapa).map((s) => s.bananoId) }))
  const max = Math.max(1, ...grupos.map((g) => g.ids.length))

  return (
    <figure ref={ref} className={`card lote ${visible ? 'on' : ''}`}>
      <figcaption>
        <h3>Bananos por etapa</h3>
        <span className="muted">{ultimas.length} bananos · última sesión de cada uno</span>
      </figcaption>
      {grupos.map(({ etapa, ids }) => (
        <div className="fila" key={etapa}>
          <span>E{etapa} · {ETAPAS[etapa]}</span>
          <div className="pista"><i style={{ '--ancho': `${(ids.length / max) * 100}%`, background: `var(--e${etapa})` }} /></div>
          <strong><Contador valor={ids.length} /></strong>
          <small className="muted">{ids.join(', ') || '—'}</small>
        </div>
      ))}
    </figure>
  )
}

export default function LotePorEtapa() {
  const { lote, error } = useLote()
  if (!lote) return <p className="card muted">{error ? `No se pudo cargar el lote: ${error}` : 'Cargando lote…'}</p>
  return <Barras lote={lote} />
}
