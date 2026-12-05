import { useEffect, useState } from 'react'
import { getBananos, getSesiones, esDemo } from '../services/api.js'

// Sesiones de todos los bananos: [{ bananoId, sesiones }]
export function useLote() {
  const [estado, setEstado] = useState({ lote: null, error: '' })
  useEffect(() => {
    let vigente = true
    const cargar = async () => {
      try {
        const ids = await getBananos()
        const lote = await Promise.all(ids.map(async (bananoId) => ({ bananoId, sesiones: await getSesiones(bananoId) })))
        if (vigente) setEstado({ lote, error: '' })
      } catch (e) {
        if (vigente) setEstado((a) => ({ ...a, error: e.message }))
      }
    }
    cargar()
    const id = esDemo ? null : setInterval(cargar, 10000)
    return () => { vigente = false; clearInterval(id) }
  }, [])
  return estado
}
