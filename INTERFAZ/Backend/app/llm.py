"""Único punto de contacto con el proveedor del LLM (Gemini por defecto, Anthropic como alternativa).
Cada llamada queda registrada con tokens y latencia (RNF18)."""
import time

from . import almacen
from .config import settings

_clientes: dict = {}


def disponible() -> bool:
    return bool(settings.api_key_llm)


def _gemini(system: str, user: str, max_tokens: int, json_mode: bool):
    from google import genai
    from google.genai import types
    if "gemini" not in _clientes:
        _clientes["gemini"] = genai.Client(api_key=settings.gemini_api_key)
    cfg = types.GenerateContentConfig(system_instruction=system, temperature=0, max_output_tokens=max_tokens,
                                      response_mime_type="application/json" if json_mode else None)
    r = _clientes["gemini"].models.generate_content(model=settings.gemini_modelo, contents=user, config=cfg)
    u = r.usage_metadata
    return (r.text or ""), (u.prompt_token_count or 0) if u else 0, (u.candidates_token_count or 0) if u else 0


def _anthropic(system: str, user: str, max_tokens: int, json_mode: bool):
    import anthropic
    if "anthropic" not in _clientes:
        _clientes["anthropic"] = anthropic.Anthropic(api_key=settings.anthropic_api_key, timeout=30)
    r = _clientes["anthropic"].messages.create(model=settings.anthropic_modelo, max_tokens=max_tokens, temperature=0,
                                               system=system, messages=[{"role": "user", "content": user}])
    return "".join(b.text for b in r.content if b.type == "text"), r.usage.input_tokens, r.usage.output_tokens


def llamar(tipo: str, system: str, user: str, max_tokens: int = 800, json_mode: bool = False) -> str:
    proveedor = _gemini if settings.llm_proveedor == "gemini" else _anthropic
    t0 = time.perf_counter()
    try:
        texto, tok_in, tok_out = proveedor(system, user, max_tokens, json_mode)
    except Exception as e:
        almacen.registrar_llamada(tipo, settings.llm_modelo, 0, 0, False, str(e)[:200], round((time.perf_counter() - t0) * 1000))
        raise
    almacen.registrar_llamada(tipo, settings.llm_modelo, tok_in, tok_out, True, None, round((time.perf_counter() - t0) * 1000))
    return texto
