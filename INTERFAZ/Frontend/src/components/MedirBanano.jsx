import { useEffect, useState } from 'react'
import { medir } from '../services/api.js'

// Botón «Medir banano» (KAN-57): las lecturas del sensor de los próximos segundos quedan a nombre de este banano.
export default function MedirBanano({ sugerido, alTerminar }) {
  const [id, setId] = useState('')
  const [faltan, setFaltan] = useState(0)
  const [msg, setMsg] = useState('')

  useEffect(() => {
    if (faltan <= 0) return
    const t = setTimeout(() => {
      if (faltan === 1) { setMsg(''); alTerminar(id.trim()) }
      setFaltan(faltan - 1)
    }, 1000)
    return () => clearTimeout(t)
  }, [faltan]) // eslint-disable-line react-hooks/exhaustive-deps

  async function enviar(e) {
    e.preventDefault()
    const banano = id.trim() || sugerido
    if (!banano) return
    setId(banano)
    setMsg('')
    try {
      const r = await medir(banano)
      if (r.listoEnSeg > 0) { setFaltan(r.listoEnSeg); setMsg('Pon el banano en la cámara y gíralo para leer 3 zonas') }
      else alTerminar(banano)
    } catch (err) {
      setMsg(err.message)
    }
  }

  return (
    <form className="medir" onSubmit={enviar}>
      <input value={id} onChange={(e) => setId(e.target.value)} placeholder={sugerido || 'ID del banano'}
        aria-label="ID del banano a medir" maxLength={40} disabled={faltan > 0} />
      <button type="submit" disabled={faltan > 0}>{faltan > 0 ? `Midiendo… ${faltan} s` : 'Medir banano'}</button>
      {msg && <small className="muted medir-msg">{msg}</small>}
    </form>
  )
}
