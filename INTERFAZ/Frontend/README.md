# Bananín — interfaz web

```bash
npm install
npm run dev
```
Requiere Node 20.19+ o 22.12+.

## Conectar el backend
Con el backend corriendo en el puerto 8000, `npm run dev` le reenvía `/api` (ver `vite.config.js`); no hace falta `VITE_API_URL`.
Sin esa variable se usan datos de demostración. Todo el acceso a datos está en `src/services/api.js`.
El backend debe permitir CORS para el origen del frontend.

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/api/bananos` | `["R 211","R 212"]` |
| GET | `/api/bananos/{id}/sesiones` | lista de sesiones, de la más antigua a la más reciente |
| POST | `/api/chat` `{bananoId, mensaje}` | `{"respuesta":"..."}` |
| POST | `/api/bananos/{id}/medir` | `{"bananoId":"R 211","listoEnSeg":60,"simulada":false}` |

Sesión:
```json
{"id":"R 211-S01","bananoId":"R 211","fecha":"2026-12-04T19:54:00-05:00",
 "r":21696,"g":18240,"b":4800,"clear":46600,"color":"rgb(226,190,50)","h":48.0,
 "covIndice":1.45,"etapa":3,"vidaUtilDias":3,"destino":"vender_local",
 "justificacion":"...","confianza":0.82,"valorCopKg":2400,"corregidaPorReglas":false}
```
`destino`: `vender_local`, `enviar_lejos`, `procesar` o `descartar`.

Con backend, las sesiones se consultan cada 10 s.

## Pendiente
- Autenticación.
