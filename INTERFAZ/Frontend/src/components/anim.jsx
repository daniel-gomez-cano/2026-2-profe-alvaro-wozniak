import { useEffect, useRef, useState } from 'react'

const quieto = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches

export function useVisible(umbral = 0.2) {
  const ref = useRef(null)
  const [visible, setVisible] = useState(false)
  useEffect(() => {
    const io = new IntersectionObserver(([e]) => {
      if (e.isIntersecting) { setVisible(true); io.disconnect() }
    }, { threshold: umbral })
    io.observe(ref.current)
    return () => io.disconnect()
  }, [umbral])
  return [ref, visible]
}

export function Reveal({ children, retraso = 0, className = '' }) {
  const [ref, visible] = useVisible()
  return (
    <div ref={ref} className={`reveal ${visible ? 'on' : ''} ${className}`} style={{ transitionDelay: `${retraso}ms` }}>
      {children}
    </div>
  )
}

export function Contador({ valor, decimales = 0, prefijo = '', sufijo = '', duracion = 1300 }) {
  const [ref, visible] = useVisible()
  const [n, setN] = useState(0)
  useEffect(() => {
    if (!visible) return
    if (quieto()) return setN(valor)
    let id, inicio
    const paso = (t) => {
      inicio ??= t
      const p = Math.min((t - inicio) / duracion, 1)
      setN(valor * (1 - (1 - p) ** 3))
      if (p < 1) id = requestAnimationFrame(paso)
    }
    id = requestAnimationFrame(paso)
    return () => cancelAnimationFrame(id)
  }, [visible, valor, duracion])
  const f = (x) => x.toLocaleString('es-CO', { minimumFractionDigits: decimales, maximumFractionDigits: decimales })
  return <span ref={ref} className="num" aria-label={prefijo + f(valor) + sufijo}>{prefijo}{f(n)}{sufijo}</span>
}

export function Escribir({ texto, velocidad = 18 }) {
  const [ref, visible] = useVisible()
  const [i, setI] = useState(0)
  useEffect(() => {
    setI(0)
    if (!visible) return
    if (quieto()) return setI(texto.length)
    const id = setInterval(() => setI((x) => {
      if (x >= texto.length) { clearInterval(id); return x }
      return x + 1
    }), velocidad)
    return () => clearInterval(id)
  }, [visible, texto, velocidad])
  // El texto invisible reserva el espacio para que la tarjeta no salte
  return (
    <span ref={ref} className="typing" aria-label={texto}>
      <span aria-hidden="true">{texto.slice(0, i)}{i < texto.length && <b className="caret" />}</span>
      <span aria-hidden="true" className="ghost">{texto.slice(i)}</span>
    </span>
  )
}
