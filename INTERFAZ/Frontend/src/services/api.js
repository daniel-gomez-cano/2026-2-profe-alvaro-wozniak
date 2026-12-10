// Único punto de contacto con los datos. La interfaz nunca importa el mock de sesiones directamente.
// Sin VITE_API_URL se usan datos de demostración.
import { BANANOS, SESIONES, DESTINOS } from '../data/mock.js'

// Datos de demostracion solo si VITE_DEMO=true. En produccion la API esta en el mismo origen (BASE vacio).
const BASE = import.meta.env?.VITE_API_URL ?? ''
export const esDemo = import.meta.env?.VITE_DEMO === 'true'

async function http(ruta, opciones) {
  const res = await fetch(BASE + ruta, { headers: { 'Content-Type': 'application/json' }, ...opciones })
  if (!res.ok) throw new Error(`El servidor respondió ${res.status}`)
  return res.json()
}

export const getBananos = async () => (esDemo ? BANANOS : http('/api/bananos'))

// Orden esperado: cronológico ascendente
export const getSesiones = async (id) =>
  esDemo ? SESIONES[id] : http(`/api/bananos/${encodeURIComponent(id)}/sesiones`)

// Botón «Medir banano». Responde {bananoId, listoEnSeg, simulada}
export async function medir(bananoId) {
  if (esDemo) return { bananoId, listoEnSeg: 0, simulada: true }
  return http(`/api/bananos/${encodeURIComponent(bananoId)}/medir`, { method: 'POST' })
}

export async function preguntar(bananoId, mensaje) {
  if (!esDemo) return http('/api/chat', { method: 'POST', body: JSON.stringify({ bananoId, mensaje }) })
  // Respuestas por palabras clave; solo usan datos almacenados (RF29)
  const s = SESIONES[bananoId].at(-1)
  const q = mensaje.toLowerCase()
  await new Promise((r) => setTimeout(r, 500))
  let respuesta = 'No tengo ese dato en el sistema. En la demostración respondo sobre destino, tiempo restante, etapa y valor.'
  if (/tiempo|queda|d[ií]as|cu[aá]ndo/.test(q))
    respuesta = `A ${bananoId} le quedan unos ${s.vidaUtilDias} día(s) según la tabla de contexto (etapa ${s.etapa}).`
  else if (/transport|vend|destino|hago/.test(q))
    respuesta = `Recomendación para ${bananoId}: ${DESTINOS[s.destino]}. ${s.justificacion}`
  else if (/precio|valor|cuesta/.test(q))
    respuesta = `El valor estimado de ${bananoId} es de ${s.valorCopKg.toLocaleString('es-CO')} COP/kg.`
  else if (/etapa|madur|estado/.test(q))
    respuesta = `${bananoId} está en la etapa ${s.etapa} de 4.`
  return { respuesta }
}

// Indicador «en vivo»: última toma del sensor. Responde {enLinea, segundos, dispositivo, simulada, lectura}
export const getSensor = async () =>
  esDemo ? { enLinea: true, simulada: true, segundos: 0, dispositivo: 'demo', lectura: null } : http('/api/sensor')

// Alertas activas de los bananos medidos y del sensor. Responde {alertas: [...], sensor}
export const getAlertas = async () => (esDemo ? { alertas: [], sensor: null } : http('/api/alertas'))

// Control remoto: muestra un aviso en la pantalla OLED del nodo sensor
export const enviarAviso = async (bananoId, titulo) =>
  http('/api/dispositivo/aviso', { method: 'POST', body: JSON.stringify({ bananoId, titulo }) })
