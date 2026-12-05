import { useEffect, useRef, useState } from 'react'
import { preguntar } from '../services/api.js'
import { Escribir } from '../components/anim.jsx'

const SUGERENCIAS = ['¿Lo transporto o lo vendo aquí?', '¿Cuánto tiempo le queda?', '¿Cuánto vale?']

export default function Chat({ banano }) {
  const [mensajes, setMensajes] = useState([])
  const [texto, setTexto] = useState('')
  const [esperando, setEsperando] = useState(false)
  const fin = useRef(null)
  useEffect(() => { fin.current?.scrollIntoView({ block: 'nearest' }) }, [mensajes, esperando])

  async function enviar(m) {
    if (!m.trim() || esperando) return
    setMensajes((l) => [...l, { de: 'yo', texto: m }])
    setTexto('')
    setEsperando(true)
    try {
      const { respuesta } = await preguntar(banano, m)
      setMensajes((l) => [...l, { de: 'bot', texto: respuesta }])
    } catch {
      setMensajes((l) => [...l, { de: 'bot', texto: 'No pude conectarme con el servidor. Intenta de nuevo.' }])
    } finally {
      setEsperando(false)
    }
  }

  return (
    <section className="pagina chat">
      <header className="titulo"><h1>Bananín</h1><span className="chip">Consultando {banano}</span></header>
      <div className="conversacion" aria-live="polite">
        <div className="burbuja bot">¡Hola! 🍌 Soy Bananín. Pregúntame por el estado, el destino, el tiempo restante o el valor de tu fruta.</div>
        {mensajes.map((m, i) => (
          <div key={i} className={`burbuja ${m.de}`}>{m.de === 'bot' ? <Escribir texto={m.texto} velocidad={12} /> : m.texto}</div>
        ))}
        {esperando && <div className="burbuja bot puntos"><i /><i /><i /></div>}
        <div ref={fin} />
      </div>
      <div className="sugerencias">{SUGERENCIAS.map((s) => <button key={s} onClick={() => enviar(s)}>{s}</button>)}</div>
      <form onSubmit={(e) => { e.preventDefault(); enviar(texto) }}>
        <input value={texto} onChange={(e) => setTexto(e.target.value)} placeholder="Escribe tu mensaje…" aria-label="Mensaje" />
        <button className="boton" disabled={!texto.trim() || esperando}>Enviar</button>
      </form>
    </section>
  )
}
