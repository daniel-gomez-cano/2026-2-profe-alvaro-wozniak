import { useEffect, useState } from 'react'
import { getSensor } from '../services/api.js'

const SONDEO_MS = 5000

function hace(seg) {
  if (seg == null) return 'sin lecturas'
  if (seg < 60) return `hace ${seg} s`
  if (seg < 3600) return `hace ${Math.floor(seg / 60)} min`
  return `hace ${Math.floor(seg / 3600)} h`
}

// Franja «en vivo»: demuestra que la interfaz recibe los datos del dispositivo en tiempo real
export default function SensorEnVivo() {
  const [s, setS] = useState(null)
  const [fallo, setFallo] = useState(false)

  useEffect(() => {
    let vigente = true
    const cargar = () => getSensor().then((r) => { if (vigente) { setS(r); setFallo(false) } })
      .catch(() => vigente && setFallo(true))
    cargar()
    const id = setInterval(cargar, SONDEO_MS)
    return () => { vigente = false; clearInterval(id) }
  }, [])

  if (!s && !fallo) return null
  const enLinea = !fallo && s?.enLinea
  const l = s?.lectura
  return (
    <div className={`envivo ${enLinea ? 'ok' : 'mal'}`} role="status" aria-live="polite">
      <span className="punto-vivo" aria-hidden="true" />
      <strong>{fallo ? 'Sin conexión con la API' : s.simulada ? 'Sensor simulado' : enLinea ? 'Sensor en línea' : 'Sensor sin datos'}</strong>
      {!fallo && !s.simulada && <span className="muted">dispositivo {s.dispositivo ?? '—'} · última lectura {hace(s.segundos)}</span>}
      {l && (
        <span className="lectura">
          <i className="punto-color" style={{ background: l.color }} aria-hidden="true" />
          R·G·B {l.r}·{l.g}·{l.b} · Clear {l.clear?.toLocaleString('es-CO')} · Tono {l.h}° · Gas {l.gas}
        </span>
      )}
    </div>
  )
}
