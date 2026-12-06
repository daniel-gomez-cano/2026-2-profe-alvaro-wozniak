import { useState } from 'react'
import Grafica from '../components/Grafica.jsx'
import { DESTINOS } from '../data/mock.js'
import { hora, dia, claveDia } from '../format.js'
import DispersionHCov from '../components/DispersionHCov.jsx'

function descargarCSV(filas) {
  const cols = ['bananoId', 'id', 'fecha', 'r', 'g', 'b', 'clear', 'h', 'covIndice', 'etapa', 'destino']
  const csv = [cols.join(','), ...filas.map((f) => cols.map((c) => f[c]).join(','))].join('\n')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' }))
  a.download = `historial_${filas[0].bananoId}.csv`
  a.click()
  URL.revokeObjectURL(a.href)
}

export default function Historial({ sesiones }) {
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const [etapa, setEtapa] = useState(0)

  const filtradas = sesiones.filter((s) =>
    (!desde || claveDia(s.fecha) >= desde) &&
    (!hasta || claveDia(s.fecha) <= hasta) &&
    (!etapa || s.etapa === etapa))
  const recientes = [...filtradas].reverse()

  return (
    <section className="pagina">
      <header className="titulo">
        <h1>Historial</h1>
        <button className="boton" disabled={!filtradas.length} onClick={() => descargarCSV(recientes)}>↓ Descargar CSV</button>
      </header>

      <div className="filtros">
        <label>Desde<input type="date" value={desde} onChange={(e) => setDesde(e.target.value)} /></label>
        <label>Hasta<input type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} /></label>
        <div className="segmentos" role="group" aria-label="Etapa">
          {['Todas', 'E1', 'E2', 'E3', 'E4'].map((t, i) => (
            <button key={t} aria-pressed={etapa === i} onClick={() => setEtapa(i)}>{t}</button>
          ))}
        </div>
        <button className="enlace" onClick={() => { setDesde(''); setHasta(''); setEtapa(0) }}>Limpiar</button>
      </div>

      {filtradas.length > 0 && (
        <Grafica titulo="Color en el tiempo (tono H)" nota={`${filtradas.length} sesiones`} datos={filtradas} campo="h" formato={(v) => `${Math.round(v)}°`} />
      )}

       <DispersionHCov />

      <div className="card tabla">
        {recientes.length === 0 ? <p className="muted">Ninguna sesión cumple los filtros.</p> : (
          <table>
            <thead><tr><th>Fecha</th><th>Hora</th><th>Color (R · G · B)</th><th>COV</th><th>Etapa</th><th>Destino</th></tr></thead>
            <tbody>
              {recientes.map((s, i) => (
                <tr key={s.id} style={{ animationDelay: `${Math.min(i, 12) * 45}ms` }}>
                  <td>{dia(s.fecha)}</td>
                  <td>{hora(s.fecha)}</td>
                  <td><i className="punto-color" style={{ background: s.color }} />{s.r} · {s.g} · {s.b}</td>
                  <td>{s.covIndice.toFixed(2)}×</td>
                  <td><span className="chip">E{s.etapa}</span></td>
                  <td>{DESTINOS[s.destino] ?? '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </section>
  )
}
