import { Reveal, Contador, Escribir } from '../components/anim.jsx'
import Grafica from '../components/Grafica.jsx'
import { ETAPAS, DESTINOS } from '../data/mock.js'
import { fechaCorta } from '../format.js'
import LotePorEtapa from '../components/LotePorEtapa.jsx'

export default function Inicio({ sesiones }) {
  const s = sesiones.at(-1)
  const destinoTxt = DESTINOS[s.destino] ?? 'Sin recomendación'

  return (
    <>
      <section className="hero" key={s.id}>
        <div className="orb" style={{ '--tono': s.color }}>
          <i /><i />
          <div className="muestra" />
        </div>
        <div>
          <p className="eyebrow">Último registro · {s.bananoId} · {fechaCorta(s.fecha)}</p>
          <h1>Etapa {s.etapa}<span> de 4</span></h1>
          <p className="grande">{ETAPAS[s.etapa]} · {destinoTxt}</p>
          <div className="canales">
            {[['R', s.r], ['G', s.g], ['B', s.b], ['Clear', s.clear]].map(([n, v]) => (
              <div key={n}><small>{n}</small><strong><Contador valor={v} /></strong></div>
            ))}
          </div>
        </div>
        <a className="bajar" href="#detalle" onClick={(e) => { e.preventDefault(); document.getElementById('detalle').scrollIntoView({ behavior: 'smooth' }) }}>
          Desliza para ver más ↓
        </a>
      </section>

      <section id="detalle" className="bloque">
        <Reveal><h2>Qué dice la lectura</h2></Reveal>
        <div className="rejilla4">
          <Reveal className="card">
            <p className="eyebrow">Etapa de maduración</p>
            <p className="cifra"><Contador valor={s.etapa} prefijo="E" /></p>
            <div className="etapas">{[1, 2, 3, 4].map((n) => <i key={n} className={n <= s.etapa ? 'llena' : ''} style={{ transitionDelay: `${n * 180}ms` }} />)}</div>
          </Reveal>
          <Reveal className="card" retraso={120}>
            <p className="eyebrow">Vida útil restante</p>
            <p className="cifra"><Contador valor={s.vidaUtilDias} prefijo="≈ " /> <small>días</small></p>
            <p className="muted">Según la tabla de contexto</p>
          </Reveal>
          <Reveal className="card" retraso={240}>
            <p className="eyebrow">Índice de COV</p>
            <p className="cifra"><Contador valor={s.covIndice} decimales={2} sufijo="×" /></p>
            <p className="muted">Relativo a la línea base (MQ-135)</p>
          </Reveal>
          <Reveal className="card" retraso={360}>
            <p className="eyebrow">Valor estimado</p>
            <p className="cifra">{s.valorCopKg == null ? '—' : <Contador valor={s.valorCopKg} prefijo="$" />}</p>
            <p className="muted">COP por kg</p>
          </Reveal>
        </div>

        <Reveal className="card destino">
          <div>
            <p className="eyebrow">Destino recomendado</p>
            <p className="cifra">{destinoTxt}</p>
            <span className="chip">
              {s.destino == null ? '⚠ Sin decisión' : s.corregidaPorReglas ? '⚠ Corregida por reglas'
                : s.origenDecision === 'tabla' ? 'Según la tabla de contexto' : '✓ Validado por reglas'}
            </span>
            {s.confianza != null && <span className="chip">Confianza <Contador valor={s.confianza * 100} sufijo=" %" /></span>}
          </div>
          <p className="justificacion"><Escribir texto={s.justificacion ?? s.errorDecision ?? 'No hay recomendación para esta sesión.'} /></p>
        </Reveal>

        <LotePorEtapa />   {/* nuevo */}
      </section>

      <section className="bloque">
        <Reveal><h2>Cómo ha cambiado</h2></Reveal>
        <div className="rejilla2">
          <Grafica titulo="Color (tono H)" nota="grados" datos={sesiones} campo="h" formato={(v) => `${Math.round(v)}°`} />
          <Grafica titulo="Índice de COV" nota="relativo, sin unidades" datos={sesiones} campo="covIndice" formato={(v) => `${v.toFixed(2)}×`} />
        </div>
        <Grafica titulo="Etapa en el tiempo" nota="E1 a E4" datos={sesiones} campo="etapa" escalonada dominio={[1, 4]} ticks={[1, 2, 3, 4]} formato={(v) => `E${v}`} />
      </section>
    </>
  )
}
