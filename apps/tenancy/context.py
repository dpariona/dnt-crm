from contextvars import ContextVar
from typing import Optional

_current_empresa_id: ContextVar[Optional[int]] = ContextVar(
    "current_empresa_id", default=None
)


def get_current_empresa_id() -> Optional[int]:
    """Devuelve el empresa_id activo en la petición actual, o None."""
    return _current_empresa_id.get()


def set_current_empresa_id(empresa_id: Optional[int]):
    """Activa un empresa_id en el contexto actual. Devuelve un token para resetear."""
    return _current_empresa_id.set(empresa_id)


def reset_current_empresa_id(token) -> None:
    """Restaura el valor anterior del contexto."""
    _current_empresa_id.reset(token)