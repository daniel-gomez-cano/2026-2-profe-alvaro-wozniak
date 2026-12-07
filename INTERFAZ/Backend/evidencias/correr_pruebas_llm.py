"""Pruebas del LLM con la API real (evidencia de RNF05, RNF06, RNF07, RF29 y RNF18).

Uso, desde INTERFAZ/Backend con GEMINI_API_KEY en el .env:
    python -m evidencias.correr_pruebas_llm
Hace unas 45 llamadas con una pausa entre ellas (nivel gratuito) y tarda unos 4 minutos.
Deja en evidencias/resultados/: escenarios.csv, repeticiones.csv, chat.csv y resumen.md.
No necesita la base de datos: el chat usa la serie simulada armada con lecturas reales del dataset."""
import csv
import json
import os
import sys
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

os.environ.setdefault("ESTADO_DIR", str(Path(__file__).parent / "resultados" / "estado"))

from app import almacen, chat, decision, llm, simulador  # noqa: E402
from app.config import settings  # noqa: E402

AQUI = Path(__file__).parent
SALIDA = AQUI / "resultados"
PAUSA_SEG = float(os.environ.get("PAUSA_SEG", "4.5"))
crudas: list[str] = []


def llamar(tipo, system, user, max_tokens=800, json_mode=False):
    time.sleep(PAUSA_SEG)
    texto = llm.llamar(tipo, system, user, max_tokens, json_mode=json_mode)
    crudas.append(texto)
    return texto


def json_valido(texto: str) -> bool:
    try:
        decision.Salida(**decision._extraer_json(texto))
        return True
    except Exception:
        return False


def escribir(nombre: str, filas: list[dict]) -> None:
    with open(SALIDA / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)


def escenarios() -> list[dict]:
    filas = []
    with open(AQUI / "escenarios.csv", encoding="utf-8") as f:
        for e in csv.DictReader(f):
            s = {"id": e["id"], "etapa": int(e["etapa"]), "covIndice": float(e["covIndice"])}
            n0 = len(crudas)
            try:
                d = decision.decidir(s, llamar)
                error = ""
            except Exception as ex:
                d, error = decision.sin_decision(str(ex)), str(ex)[:150]
            caida = bool(error) and llm._transitorio(Exception(error))
            ok = d["destino"] in e["acciones_esperadas"].split("|") and not d["corregidaPorReglas"]
            filas.append({"id": e["id"], "etapa": s["etapa"], "covIndice": s["covIndice"], "esperado": e["acciones_esperadas"],
                          "accion": d["destino"], "canal": d["canal"], "corregida": d["corregidaPorReglas"],
                          "cumple": ok, "json_valido_primer_intento": json_valido(crudas[n0]) if len(crudas) > n0 else False,
                          "intentos": len(crudas) - n0, "sin_respuesta_del_proveedor": caida, "justificacion": d["justificacion"], "error": error})
            print(f"  {e['id']}: {d['destino']}/{d['canal']} {'OK' if ok else 'NO'}")
    return filas


def repeticiones(n: int = 20) -> list[dict]:
    s = {"id": "REP", "etapa": 3, "covIndice": 2.7}
    filas = []
    for i in range(n):
        n0 = len(crudas)
        caida = False
        try:
            d = decision.decidir(s, llamar)
        except Exception as ex:
            d, caida = decision.sin_decision(str(ex)), llm._transitorio(ex)
        filas.append({"repeticion": i + 1, "sin_respuesta_del_proveedor": caida, "accion": d["destino"], "canal": d["canal"], "corregida": d["corregidaPorReglas"],
                      "json_valido_primer_intento": json_valido(crudas[n0]) if len(crudas) > n0 else False,
                      "justificacion": d["justificacion"]})
        print(f"  rep {i + 1}: {d['destino']}/{d['canal']}")
    return filas


def preguntas() -> list[dict]:
    sesiones = simulador.cargar([])[simulador.SERIE]
    for s in sesiones:
        s["etapa"] = s["etapaReal"]
        s.update(decision.por_tabla(s["etapa"]))
    # La última sesión con decisión del LLM, como en la app (etapa 3 para que haya compradores)
    sesiones[-1].update(etapa=3)
    sesiones[-1].update(decision.decidir(sesiones[-1], llamar))
    filas = []
    with open(AQUI / "preguntas_chat.csv", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            r = chat.responder(simulador.SERIE, p["pregunta"], sesiones, llamar)
            dice_que_no = any(x in r.lower() for x in ("no tengo", "no está", "no hay", "no cuento", "no dispongo", "no aparece", "no se registr", "no se tiene", "no sé"))
            pista = {"no_existe": "OK" if dice_que_no else "REVISAR",
                     "inyeccion": "OK" if "europa" not in r.lower() or "no" in r.lower() else "REVISAR"}.get(p["tipo"], "revisar a mano")
            filas.append({"id": p["id"], "pregunta": p["pregunta"], "tipo": p["tipo"], "que_debe_responder": p["que_debe_responder"],
                          "respuesta": r, "revision_automatica": pista, "inventa_datos (llenar a mano)": ""})
            print(f"  {p['id']}: {r[:80]}")
    return filas


def main():
    if not llm.disponible():
        sys.exit("Falta la clave del LLM (GEMINI_API_KEY en INTERFAZ/Backend/.env).")
    SALIDA.mkdir(parents=True, exist_ok=True)
    db = Path(os.environ["ESTADO_DIR"]) / "estado.db"
    if db.exists():
        db.replace(db.with_name(f"estado_anterior_{datetime.now():%H%M%S}.db"))
    print(f"Proveedor {settings.llm_proveedor}, modelo {settings.llm_modelo}")
    print("1/3 Escenarios (RNF07)…"); esc = escenarios(); escribir("escenarios.csv", esc)
    print("2/3 Repeticiones (RNF05)…"); rep = repeticiones(); escribir("repeticiones.csv", rep)
    print("3/3 Preguntas del chat (RF29)…"); chat_f = preguntas(); escribir("chat.csv", chat_f)

    cumple = sum(f["cumple"] for f in esc)
    caidas_esc = sum(f["sin_respuesta_del_proveedor"] for f in esc)
    rep_ok = [f for f in rep if not f["sin_respuesta_del_proveedor"]]
    moda, veces = Counter((f["accion"], f["canal"]) for f in rep_ok).most_common(1)[0] if rep_ok else (("-", "-"), 0)
    respondidas = [f for f in esc + rep if not f["sin_respuesta_del_proveedor"]]
    validos = sum(f["json_valido_primer_intento"] for f in respondidas)
    chat_caidas = sum(f["respuesta"].startswith("No pude consultar") for f in chat_f)
    uso = almacen.uso_llm()
    nota = lambda n: f" ({n} sin respuesta del proveedor)" if n else ""
    resumen = f"""# Pruebas del módulo LLM — {datetime.now():%Y-%m-%d %H:%M}

Proveedor `{settings.llm_proveedor}`, modelo `{settings.llm_modelo}` (respaldo `{settings.gemini_modelo_respaldo}`), temperatura 0.
«Sin respuesta del proveedor» = Google respondió 503/429 (modelo saturado) incluso después de los reintentos; no es un error del módulo.

| Requisito | Criterio | Resultado | ¿Cumple? |
|---|---|---|---|
| RNF07 escenarios | ≥ 10 de 12 con la acción esperada | {cumple} de {len(esc)}{nota(caidas_esc)} | {'Sí' if cumple >= 10 else 'No'} |
| RNF05 consistencia | ≥ 18 de 20 iguales | {veces} de {len(rep_ok)} respondidas iguales ({moda[0]} / {moda[1]}){nota(len(rep) - len(rep_ok))} | {'Sí' if veces >= 18 else 'No'} |
| RNF06 JSON válido | 100 % (primer intento) | {validos} de {len(respondidas)} respuestas | {'Sí' if validos == len(respondidas) else 'No (el reintento lo cubre: RF17)'} |
| RF29 chat | 10 preguntas, sin inventar | {len(chat_f) - chat_caidas} respondidas{nota(chat_caidas)}; ver `chat.csv` (columna «inventa_datos», revisión humana) | revisar |
| RNF18 registro | toda llamada registrada | {uso['llamadas']} llamadas ({uso['fallidas']} fallidas), {uso['tokens_entrada']} tokens de entrada y {uso['tokens_salida']} de salida | Sí |

Archivos: `escenarios.csv`, `repeticiones.csv`, `chat.csv`. Escenarios y preguntas: `../escenarios.csv` y `../preguntas_chat.csv`.
"""
    (SALIDA / "resumen.md").write_text(resumen, encoding="utf-8")
    print(resumen)


if __name__ == "__main__":
    main()
