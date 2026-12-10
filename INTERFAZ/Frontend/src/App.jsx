import { useEffect, useState } from 'react'
import { getBananos, getSesiones, esDemo } from './services/api.js'
import Inicio from './pages/Inicio.jsx'
import Historial from './pages/Historial.jsx'
import Chat from './pages/Chat.jsx'
import MedirBanano from './components/MedirBanano.jsx'
import { CampanaAlertas } from './components/Alertas.jsx'
import SensorEnVivo from './components/SensorEnVivo.jsx'

const PAGINAS = { inicio: 'Inicio', historial: 'Historial', chat: 'Bananín' }
const REFRESCO_MS = 10000

const leerRuta = () => (Object.hasOwn(PAGINAS, location.hash.slice(2)) ? location.hash.slice(2) : 'inicio')
function temaInicial() {
  try { const t = localStorage.getItem('tema'); if (t) return t } catch { /* sin almacenamiento */ }
  return matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'
}

export default function App() {
  const [ruta, setRuta] = useState(leerRuta)
  const [tema, setTema] = useState(temaInicial)
  const [bananos, setBananos] = useState(null)
  const [banano, setBanano] = useState('')
  const [datos, setDatos] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    // Los enlaces internos (#/...) cambian de página
    const alCambiar = () => { setRuta(leerRuta()); window.scrollTo(0, 0) }
    addEventListener('hashchange', alCambiar)
    return () => removeEventListener('hashchange', alCambiar)
  }, [])

  useEffect(() => {
    document.documentElement.dataset.theme = tema
    try { localStorage.setItem('tema', tema) } catch { /* sin almacenamiento */ }
  }, [tema])

  const cargarBananos = (elegido) => getBananos()
    .then((l) => { setBananos(l); setBanano(elegido && l.includes(elegido) ? elegido : (l[0] ?? '')) })
    .catch((e) => setError(e.message))

  useEffect(() => { cargarBananos() }, [])

  // Al terminar una medición se recarga la lista y se muestra ese banano
  const alMedir = (id) => { setDatos(null); cargarBananos(id) }
  const simulada = !!datos?.sesiones?.at(-1)?.simulada

  // Sondeo: actualiza sin recargar (RF20). Se puede cambiar por WebSocket o SSE.
  useEffect(() => {
    if (!banano) return
    let vigente = true
    const cargar = () => getSesiones(banano)
      .then((sesiones) => { if (vigente) { setDatos({ banano, sesiones }); setError('') } })
      .catch((e) => vigente && setError(e.message))
    cargar()
    const id = esDemo ? null : setInterval(cargar, REFRESCO_MS)
    return () => { vigente = false; clearInterval(id) }
  }, [banano])

  const listo = datos && datos.banano === banano

  return (
    <>
      <header className="barra">
        <a className="marca" href="#/inicio"><span>🍌</span> Bananín</a>
        <nav>
          {Object.entries(PAGINAS).map(([k, v]) => (
            <a key={k} href={`#/${k}`} aria-current={ruta === k ? 'page' : undefined}>{v}</a>
          ))}
        </nav>
        <div className="acciones">
          {esDemo && <span className="chip demo">Datos de demostración</span>}
          {simulada && <span className="chip demo" title="Lecturas reales del dataset de captura, reproducidas como si llegaran del sensor">Datos simulados</span>}
          {!esDemo && <MedirBanano sugerido={banano} alTerminar={alMedir} />}
          {!esDemo && <CampanaAlertas alElegir={(b) => { location.hash = '#/inicio'; cargarBananos(b) }} />}
          <select value={banano} onChange={(e) => setBanano(e.target.value)} aria-label="Banano">
            {(bananos ?? []).map((b) => <option key={b}>{b}</option>)}
          </select>
          <button className="tema" onClick={() => setTema(tema === 'dark' ? 'light' : 'dark')}
            aria-label={tema === 'dark' ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}>
            {tema === 'dark' ? '☀' : '☾'}
          </button>
        </div>
      </header>

      {!esDemo && <SensorEnVivo />}
      <main>
        {error && <p className="error" role="alert">No se pudieron cargar los datos: {error}</p>}
        {bananos?.length === 0 ? <p className="estado">Todavía no hay sesiones completas en la base de datos.</p>
          : !listo ? !error && <p className="estado">Cargando lecturas…</p>
          : datos.sesiones.length === 0 ? <p className="estado">{banano} todavía no tiene sesiones.</p>
          : ruta === 'historial' ? <Historial key={banano} sesiones={datos.sesiones} />
          : ruta === 'chat' ? <Chat key={banano} banano={banano} />
          : <Inicio key={banano} sesiones={datos.sesiones} />}
      </main>
    </>
  )
}
