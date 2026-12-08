"""Eventos elegíveis: a unidade de medida de todo indicador (metodologia, seção 2)."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date
from typing import Iterable, Iterator

from .proveniencia import Evidencia

# indicador -> dimensão
INDICADORES: dict[str, str] = {
    "d1_justificativa_prazo": "D1",
    "d1_justificativa_qualidade": "D1",
    "d1_nota_evidencia": "D1",
    "d2_emendas_rastreaveis": "D2",
    "d2_ceap_documentada": "D2",
    "d3_agenda": "D3",
    "d3_declaracao_interesses": "D3",
    "d3_identidade_contas": "D3",
    "d3_resposta_pedidos": "D3",
    # D4: transparência no uso de IA (ADR-0005) — mede declaração, nunca quantidade de uso
    "d4_politica_ia": "D4",
    "d4_declaracao_proposicoes": "D4",
    "d4_consistencia_gastos": "D4",
    "d4_rotulagem_sintetico": "D4",
}

DIMENSOES: tuple[str, ...] = ("D1", "D2", "D3", "D4")
# Dimensões sempre exigidas pelo selo; D4 entra quando o conselho fixar seu limiar (ADR-0005)
DIMENSOES_SELO_OBRIGATORIAS: tuple[str, ...] = ("D1", "D2", "D3")


@dataclass(frozen=True)
class Evento:
    """Um evento elegível de um indicador, cumprido ou não.

    Ex.: uma votação nominal com presença do parlamentar é um evento de
    d1_justificativa_prazo; cumprido=True se a justificativa saiu em até 7 dias.
    """

    parlamentar_id: str
    indicador: str
    data: date
    cumprido: bool
    referencia: str  # id do objeto de origem (votação, despesa, emenda...)
    evidencias: tuple[Evidencia, ...] = field(default_factory=tuple)

    def __post_init__(self) -> None:
        if self.indicador not in INDICADORES:
            raise ValueError(f"indicador desconhecido: {self.indicador}")

    @property
    def dimensao(self) -> str:
        return INDICADORES[self.indicador]

    def para_dict(self) -> dict:
        return {
            "parlamentar_id": self.parlamentar_id,
            "indicador": self.indicador,
            "data": self.data.isoformat(),
            "cumprido": self.cumprido,
            "referencia": self.referencia,
            "evidencias": [e.para_dict() for e in self.evidencias],
        }

    @classmethod
    def de_dict(cls, d: dict) -> "Evento":
        return cls(
            parlamentar_id=str(d["parlamentar_id"]),
            indicador=d["indicador"],
            data=date.fromisoformat(d["data"]),
            cumprido=bool(d["cumprido"]),
            referencia=str(d["referencia"]),
            evidencias=tuple(Evidencia.de_dict(e) for e in d.get("evidencias", [])),
        )


def ler_jsonl(linhas: Iterable[str]) -> Iterator[Evento]:
    for n, linha in enumerate(linhas, start=1):
        linha = linha.strip()
        if not linha or linha.startswith("#"):
            continue
        try:
            yield Evento.de_dict(json.loads(linha))
        except (KeyError, ValueError) as erro:
            raise ValueError(f"linha {n}: {erro}") from erro
