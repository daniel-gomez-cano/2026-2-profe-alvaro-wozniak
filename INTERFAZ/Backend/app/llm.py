"""Unico punto de contacto con el proveedor del LLM. Para cambiar de proveedor, reescribe llamar()."""
from . import almacen
from .config import settings

_cliente = None


def disponible() -> bool:
    return bool(settings.api_key_llm)


def llamar(tipo: str, system: str, user: str, max_tokens: int = 500) -> str:
    global _cliente
    if _cliente is None:
        import anthropic
        _cliente = anthropic.Anthropic(api_key=settings.api_key_llm, timeout=30)
    try:
        r = _cliente.messages.create(model=settings.llm_modelo, max_tokens=max_tokens, temperature=0,
                                     system=system, messages=[{"role": "user", "content": user}])
    except Exception as e:
        almacen.registrar_llamada(tipo, settings.llm_modelo, 0, 0, False, str(e)[:200])
        raise
    almacen.registrar_llamada(tipo, settings.llm_modelo, r.usage.input_tokens, r.usage.output_tokens, True)
    return "".join(b.text for b in r.content if b.type == "text")
