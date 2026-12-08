"""Núcleo de cálculo reprodutível do perfil de conduta e do selo.

Implementação de referência de especificacoes/metodologia-perfil.md.
Sem dependências externas: apenas a biblioteca padrão do Python.
"""

VERSAO_METODOLOGICA = "2026.12-proposta"
__version__ = "0.2.0"

from .proveniencia import Evidencia  # noqa: E402
from .eventos import Evento, INDICADORES, DIMENSOES  # noqa: E402
from .perfil import calcular_perfil, Perfil, ResultadoDimensao  # noqa: E402
from .selo import avaliar_selo, ResultadoSelo  # noqa: E402
from .neutralidade import auditar_neutralidade  # noqa: E402

__all__ = [
    "VERSAO_METODOLOGICA",
    "Evidencia",
    "Evento",
    "INDICADORES",
    "DIMENSOES",
    "calcular_perfil",
    "Perfil",
    "ResultadoDimensao",
    "avaliar_selo",
    "ResultadoSelo",
    "auditar_neutralidade",
]
