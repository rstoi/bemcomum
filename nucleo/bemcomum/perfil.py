"""Cálculo do perfil D1-D3 com intervalo de incerteza por bootstrap (metodologia, seções 3 a 5).

Regras:
- indicador = proporção de eventos cumpridos sobre eventos elegíveis na janela;
- indicador sem eventos = não aplicável (nunca imputado);
- dimensão = média simples dos indicadores aplicáveis; sem nenhum = indeterminada;
- intervalo de 90% por bootstrap estratificado por indicador, semente fixa.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Iterable

from . import VERSAO_METODOLOGICA
from .eventos import DIMENSOES, INDICADORES, Evento

N_BOOTSTRAP_PADRAO = 2000
SEMENTE_PADRAO = 20261208
NIVEL_INTERVALO = 0.90


@dataclass(frozen=True)
class ResultadoIndicador:
    indicador: str
    cumpridos: int
    elegiveis: int

    @property
    def aplicavel(self) -> bool:
        return self.elegiveis > 0

    @property
    def valor(self) -> float | None:
        return self.cumpridos / self.elegiveis if self.elegiveis else None


@dataclass(frozen=True)
class ResultadoDimensao:
    dimensao: str
    valor: float | None
    ic_inferior: float | None
    ic_superior: float | None
    indicadores: tuple[ResultadoIndicador, ...]

    @property
    def indeterminada(self) -> bool:
        return self.valor is None


@dataclass(frozen=True)
class Perfil:
    parlamentar_id: str
    data_corte: date
    janela_inicio: date
    dimensoes: dict[str, ResultadoDimensao]
    versao_metodologica: str = VERSAO_METODOLOGICA
    semente: int = SEMENTE_PADRAO
    n_bootstrap: int = N_BOOTSTRAP_PADRAO
    hash_entrada: str = ""
    metadados: dict = field(default_factory=dict)

    def para_dict(self) -> dict:
        def arred(x: float | None) -> float | None:
            return None if x is None else round(x, 6)

        return {
            "parlamentar_id": self.parlamentar_id,
            "data_corte": self.data_corte.isoformat(),
            "janela_inicio": self.janela_inicio.isoformat(),
            "versao_metodologica": self.versao_metodologica,
            "semente": self.semente,
            "n_bootstrap": self.n_bootstrap,
            "hash_entrada": self.hash_entrada,
            "dimensoes": {
                d: {
                    "valor": arred(r.valor),
                    "ic90": [arred(r.ic_inferior), arred(r.ic_superior)],
                    "indeterminada": r.indeterminada,
                    "indicadores": [
                        {"indicador": i.indicador, "cumpridos": i.cumpridos, "elegiveis": i.elegiveis, "valor": arred(i.valor)}
                        for i in r.indicadores
                    ],
                }
                for d, r in self.dimensoes.items()
            },
            "metadados": self.metadados,
        }


def _hash_eventos(eventos: list[Evento]) -> str:
    canonico = sorted(json.dumps(e.para_dict(), sort_keys=True, ensure_ascii=False) for e in eventos)
    return hashlib.sha256("\n".join(canonico).encode("utf-8")).hexdigest()


def _media(valores: list[float]) -> float | None:
    return sum(valores) / len(valores) if valores else None


def _quantil(ordenados: list[float], q: float) -> float:
    """Quantil por interpolação linear (equivalente ao tipo 7 do R / padrão do numpy)."""
    if len(ordenados) == 1:
        return ordenados[0]
    pos = q * (len(ordenados) - 1)
    baixo = int(pos)
    alto = min(baixo + 1, len(ordenados) - 1)
    return ordenados[baixo] + (ordenados[alto] - ordenados[baixo]) * (pos - baixo)


def calcular_perfil(
    eventos: Iterable[Evento],
    parlamentar_id: str,
    data_corte: date,
    janela_dias: int = 365,
    n_bootstrap: int = N_BOOTSTRAP_PADRAO,
    semente: int = SEMENTE_PADRAO,
) -> Perfil:
    inicio = data_corte - timedelta(days=janela_dias - 1)
    selecionados = [
        e for e in eventos if e.parlamentar_id == parlamentar_id and inicio <= e.data <= data_corte
    ]
    # ordem canônica: o resultado não depende da ordem de leitura
    selecionados.sort(key=lambda e: (e.indicador, e.data.isoformat(), e.referencia, e.cumprido))

    por_indicador: dict[str, list[bool]] = {i: [] for i in INDICADORES}
    for e in selecionados:
        por_indicador[e.indicador].append(e.cumprido)

    rng = random.Random(semente)
    dimensoes: dict[str, ResultadoDimensao] = {}
    for dim in DIMENSOES:
        nomes = [i for i, d in INDICADORES.items() if d == dim]
        resultados = tuple(
            ResultadoIndicador(i, sum(por_indicador[i]), len(por_indicador[i])) for i in nomes
        )
        aplicaveis = [r for r in resultados if r.aplicavel]
        valor = _media([r.valor for r in aplicaveis])  # type: ignore[misc]

        ic_inf = ic_sup = None
        if aplicaveis:
            amostras: list[float] = []
            for _ in range(n_bootstrap):
                props = []
                for r in aplicaveis:
                    obs = por_indicador[r.indicador]
                    reamostra = [obs[rng.randrange(len(obs))] for _ in range(len(obs))]
                    props.append(sum(reamostra) / len(reamostra))
                amostras.append(sum(props) / len(props))
            amostras.sort()
            alfa = (1 - NIVEL_INTERVALO) / 2
            ic_inf, ic_sup = _quantil(amostras, alfa), _quantil(amostras, 1 - alfa)

        dimensoes[dim] = ResultadoDimensao(dim, valor, ic_inf, ic_sup, resultados)

    return Perfil(
        parlamentar_id=parlamentar_id,
        data_corte=data_corte,
        janela_inicio=inicio,
        dimensoes=dimensoes,
        semente=semente,
        n_bootstrap=n_bootstrap,
        hash_entrada=_hash_eventos(selecionados),
    )
