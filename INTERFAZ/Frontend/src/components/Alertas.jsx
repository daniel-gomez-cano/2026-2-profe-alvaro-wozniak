import { useEffect, useRef, useState } from 'react'
import { enviarAviso, getAlertas } from '../services/api.js'

const ICONO = { critica: '⛔', aviso: '⚠', info: 'ℹ' }
const NIVEL = { critica: 'Crítica', aviso: 'Aviso', info: 'Información' }
const SONDEO_MS = 10000

// Alertas de la sesión que se está viendo (arriba de Inicio)
export function AlertasBanano({ alertas }) {
  if (!alertas?.length) return null
  return (
    <div className="alertas" role="status">
      {alertas.map((a) => (
        <div key={a.tipo} className={`alerta ${a.nivel}`}>
          <span className="alerta-icono" aria-hidden="true">{ICONO[a.nivel]}</span>
          <div><strong>{NIVEL[a.nivel]}: {a.titulo}.</strong> {a.mensaje}</div>
        </div>
      ))}
    </div>
  )
}

// Pitido corto con Web Audio. El navegador solo deja sonar después de un clic en la página.
let audio = null
if (typeof window !== 'undefined') addEventListener('pointerdown', () => { audio ??= new AudioContext() }, { once: true })
function pitido() {
  if (!audio) return
  const o = audio.createOscillator(), g = audio.createGain()
  o.frequency.value = 880; g.gain.value = 0.08
  o.connect(g).connect(audio.destination); o.start(); o.stop(audio.currentTime + 0.25)
}

// Campana de la barra: cuenta las alertas activas, las lista y avisa cuando aparece una crítica nueva
export function CampanaAlertas({ alElegir }) {
  const [lista, setLista] = useState([])
  const [abierta, setAbierta] = useState(false)
  const [aviso, setAviso] = useState(null)
  const [conSensor, setConSensor] = useState(false)
  const [envio, setEnvio] = useState({})
  const vistas = useRef(null)

  useEffect(() => {
    let vigente = true
    const cargar = () => getAlertas().then(({ alertas, avisoSensor }) => {
      setConSensor(!!avisoSensor)
      if (!vigente) return
      const nuevas = alertas.filter((a) => a.nivel === 'critica' && vistas.current && !vistas.current.has(a.id))
      if (nuevas.length) {
        const a = nuevas[0]
        setAviso(a); pitido()
        if ('Notification' in window && Notification.permission === 'granted' && document.hidden)
          new Notification(`Bananín: ${a.titulo}`, { body: `${a.bananoId ?? ''} ${a.mensaje}`.trim() })
      }
      vistas.current = new Set(alertas.map((a) => a.id))
      setLista(alertas)
    }).catch(() => {})
    cargar()
    const id = setInterval(cargar, SONDEO_MS)
    return () => { vigente = false; clearInterval(id) }
  }, [])

  useEffect(() => {
    if (!aviso) return
    const t = setTimeout(() => setAviso(null), 9000)
    return () => clearTimeout(t)
  }, [aviso])

  const criticas = lista.filter((a) => a.nivel === 'critica').length
  const abrir = () => {
    setAbierta(!abierta)
    if ('Notification' in window && Notification.permission === 'default') Notification.requestPermission()
  }

  return (
    <div className="campana-caja">
      <button className={`campana ${criticas ? 'hay' : ''}`} onClick={abrir} aria-expanded={abierta}
        aria-label={`Alertas: ${lista.length} activas, ${criticas} críticas`}>
        🔔{lista.length > 0 && <span className="contador">{lista.length}</span>}
      </button>
      {abierta && (
        <div className="panel-alertas" role="dialog" aria-label="Alertas activas">
          <p className="eyebrow">Alertas activas</p>
          {lista.length === 0 ? <p className="muted">Sin alertas. Todo en orden.</p> : (
            <ul>
              {lista.map((a) => (
                <li key={a.id}>
                  <button className={`alerta ${a.nivel}`} disabled={!a.bananoId}
                    onClick={() => { if (a.bananoId) { alElegir(a.bananoId); setAbierta(false) } }}>
                    <span className="alerta-icono" aria-hidden="true">{ICONO[a.nivel]}</span>
                    <div><strong>{a.bananoId ? `${a.bananoId} · ` : ''}{a.titulo}</strong><br /><small>{a.mensaje}</small>
                      {a.enviadaAlSensor && <><br /><small>📟 Mostrada en la pantalla del sensor</small></>}</div>
                  </button>
                  {conSensor && a.bananoId && (
                    <button className="enviar-sensor" disabled={envio[a.id] === '…'}
                      onClick={() => {
                        setEnvio((e) => ({ ...e, [a.id]: '…' }))
                        enviarAviso(a.bananoId, a.titulo)
                          .then(() => setEnvio((e) => ({ ...e, [a.id]: 'Enviado a la pantalla del sensor' })))
                          .catch((err) => setEnvio((e) => ({ ...e, [a.id]: err.message })))
                      }}>
                      📟 {envio[a.id] ?? 'Mostrar en la pantalla del sensor'}
                    </button>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
      {aviso && (
        <div className={`toast alerta ${aviso.nivel}`} role="alert">
          <span className="alerta-icono" aria-hidden="true">{ICONO[aviso.nivel]}</span>
          <div><strong>{aviso.bananoId ? `${aviso.bananoId}: ` : ''}{aviso.titulo}</strong><br /><small>{aviso.mensaje}</small></div>
          <button onClick={() => setAviso(null)} aria-label="Cerrar aviso">✕</button>
        </div>
      )}
    </div>
  )
}
