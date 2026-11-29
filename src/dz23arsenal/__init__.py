"""dz23arsenal — distribuição PyPI do Arsenal, com os dados empacotados.

O pacote não reimplementa nada: ele embarca `scripts/`, `skills/`, `prompts/`, `mcp/` e `bundle/`
como dados e expõe um CLI fino (`dz23`) que chama os verificadores originais. Assim o que roda no
PyPI é o **mesmo código** que roda no repositório — não uma cópia que envelhece.
"""
from __future__ import annotations

__version__ = "1.7.0"
__all__ = ["__version__", "raiz_dados"]


def raiz_dados():
    """Caminho da raiz de dados empacotada (contém `scripts/`, `skills/`, ...)."""
    from pathlib import Path

    return Path(__file__).resolve().parent / "_data"
