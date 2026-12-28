"""Stub de pydantic para Termux sin toolchain Rust.

Si pydantic está instalado, este módulo re-exporta las clases reales.
Si no, proporciona stubs mínimos para que el código importe sin fallar.
Los stubs NO validan tipos en runtime: solo permiten que los tests de
flujo no relacionado con validación estricta se ejecuten.
"""
from __future__ import annotations

try:
    from pydantic import BaseModel, Field, field_validator
    PYDANTIC_AVAILABLE = True
except ModuleNotFoundError:
    PYDANTIC_AVAILABLE = False

    class BaseModel:  # type: ignore[no-redef]
        def model_dump(self, *args, **kwargs):
            return dict(self.__dict__)
        def dict(self, *args, **kwargs):
            return dict(self.__dict__)

    def Field(default=None, **kwargs):  # type: ignore[no-redef]
        return default

    def field_validator(*args, **kwargs):  # type: ignore[no-redef]
        def decorator(fn):
            return fn
        return decorator
