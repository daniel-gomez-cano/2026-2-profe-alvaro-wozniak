export const fechaCorta = (iso) =>
  new Date(iso).toLocaleString('es-CO', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })
export const hora = (iso) => new Date(iso).toLocaleTimeString('es-CO', { hour: 'numeric', minute: '2-digit' })
export const dia = (iso) => new Date(iso).toLocaleDateString('es-CO', { day: 'numeric', month: 'long', year: 'numeric' })
// AAAA-MM-DD en hora local, para comparar con <input type="date">
export const claveDia = (iso) => new Date(iso).toLocaleDateString('en-CA')
