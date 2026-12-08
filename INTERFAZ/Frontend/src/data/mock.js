// DATOS DE DEMOSTRACIÓN. Ningún valor es una medición real.
// La forma de cada objeto es el contrato que debe respetar el backend.

// Nombres de la guía de etiquetado (Archivos Varios/GUIA_ETIQUETADO.md)
export const ETAPAS = { 1: 'Verde', 2: 'Verde con amarillo', 3: 'Pintón', 4: 'Maduro' }
export const DESTINOS = {
  enviar_lejos: 'Enviar lejos',
  vender_local: 'Vender local',
  procesar: 'Procesar',
  descartar: 'Descartar',
}

// Tabla de contexto (supuesto): vida útil, destino y precio por etapa
const TABLA = {
  1: { dias: 8, destino: 'enviar_lejos', precio: 2600, rgb: [138, 170, 52], h: 76 },
  2: { dias: 5, destino: 'enviar_lejos', precio: 2900, rgb: [190, 188, 55], h: 59 },
  3: { dias: 3, destino: 'vender_local', precio: 2400, rgb: [226, 190, 50], h: 48 },
  4: { dias: 1, destino: 'procesar', precio: 1300, rgb: [178, 132, 48], h: 39 },
}

const TEXTOS = {
  enviar_lejos: (e, d) => `El banano está en etapa ${e} y le quedan unos ${d} días de vida útil. Alcanza a soportar un transporte largo, por lo que se recomienda enviarlo lejos.`,
  vender_local: (e, d) => `El banano está en etapa ${e} y le quedan unos ${d} días de vida útil. Un transporte largo no es conveniente, por lo que se recomienda venderlo en el mercado local.`,
  procesar: (e, d) => `El banano está en etapa ${e} y le queda cerca de ${d} día de vida útil. Se recomienda procesarlo para aprovechar su valor antes de que se pierda.`,
}

function sesiones(bananoId, total, etapaFinal, semilla) {
  const fin = new Date('2026-12-04T19:54:00-05:00').getTime()
  return Array.from({ length: total }, (_, i) => {
    const t = i / (total - 1)
    const etapa = Math.min(etapaFinal, 1 + Math.floor(t * etapaFinal))
    const ref = TABLA[etapa]
    const ruido = Math.sin(i * 2.3 + semilla)
    const rgb = ref.rgb.map((c) => Math.round(c + ruido * 5))
    return {
      id: `${bananoId}-S${String(i + 1).padStart(2, '0')}`,
      bananoId,
      fecha: new Date(fin - (total - 1 - i) * 6 * 3600 * 1000).toISOString(),
      r: rgb[0] * 96, g: rgb[1] * 96, b: rgb[2] * 96,
      clear: (rgb[0] + rgb[1] + rgb[2]) * 100,
      color: `rgb(${rgb.join(',')})`, // aproximado, solo para mostrar
      h: +(76 - (76 - ref.h) * (0.5 + t / 2) + ruido).toFixed(1),
      covIndice: +(1 + t * etapaFinal * 0.22 + ruido * 0.03).toFixed(2),
      etapa,
      vidaUtilDias: ref.dias,
      destino: ref.destino,
      justificacion: TEXTOS[ref.destino](etapa, ref.dias),
      confianza: +(0.82 + ruido * 0.06).toFixed(2),
      valorCopKg: ref.precio,
      corregidaPorReglas: false,
    }
  })
}

export const BANANOS = ['R 211', 'R 212', 'R 213']
export const SESIONES = {
  'R 211': sesiones('R 211', 12, 3, 1),
  'R 212': sesiones('R 212', 10, 2, 4),
  'R 213': sesiones('R 213', 16, 4, 2),
}
