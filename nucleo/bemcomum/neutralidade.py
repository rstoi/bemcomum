"""Auditoria de neutralidade pré-publicação (metodologia, seção 6).

Diferença grande entre grupos não prova viés: obriga o conselho a examinar se algum
indicador favorece estruturalmente um grupo, e a registrar a decisão em ata.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from .eventos import DIMENSOES
from .perfil import Perfil

LIMITE_DIFERENCA = 0.15
N_MINIMO_GRUPO = 5


def _pearson(x: list[float], y: list[float]) -> float | None:
    n = len(x)
    if n < 3:
        return None
    mx, my = sum(x) / n, sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    if sxx == 0 or syy == 0:
        return None
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    return sxy / (sxx * syy) ** 0.5


def auditar_neutralidade(
    perfis: Iterable[Perfil],
    grupos: dict[str, dict[str, str]],
    chaves: tuple[str, ...] = ("partido", "posicao"),
) -> dict:
    """grupos: parlamentar_id -> {"partido": "...", "posicao": "governo" | "oposicao" | "independente"}."""
    perfis = list(perfis)
    relatorio: dict = {"limite_diferenca": LIMITE_DIFERENCA, "n_minimo_grupo": N_MINIMO_GRUPO, "dimensoes": {}}

    for dim in DIMENSOES:
        validos = [p for p in perfis if not p.dimensoes[dim].indeterminada and p.parlamentar_id in grupos]
        entrada_dim: dict = {"n": len(validos), "por_chave": {}, "alertas": []}

        for chave in chaves:
            acumulado: dict[str, list[float]] = defaultdict(list)
            for p in validos:
                acumulado[grupos[p.parlamentar_id].get(chave, "nao_informado")].append(p.dimensoes[dim].valor)  # type: ignore[arg-type]
            medias = {g: {"n": len(v), "media": round(sum(v) / len(v), 4)} for g, v in sorted(acumulado.items())}
            comparaveis = {g: m for g, m in medias.items() if m["n"] >= N_MINIMO_GRUPO}
            dif = None
            if len(comparaveis) >= 2:
                vals = [m["media"] for m in comparaveis.values()]
                dif = round(max(vals) - min(vals), 4)
                if dif > LIMITE_DIFERENCA:
                    entrada_dim["alertas"].append(
                        f"{chave}: diferença de {dif:.3f} entre grupos com n>={N_MINIMO_GRUPO} excede {LIMITE_DIFERENCA}"
                    )
            entrada_dim["por_chave"][chave] = {"grupos": medias, "diferenca_maxima": dif}

        # correlação entre valor e volume de eventos (indicador que pune bancadas pequenas ou gabinetes enxutos)
        x = [float(sum(i.elegiveis for i in p.dimensoes[dim].indicadores)) for p in validos]
        y = [p.dimensoes[dim].valor for p in validos]  # type: ignore[misc]
        r = _pearson(x, y)
        entrada_dim["correlacao_valor_volume"] = None if r is None else round(r, 4)

        relatorio["dimensoes"][dim] = entrada_dim

    relatorio["exige_exame_do_conselho"] = any(relatorio["dimensoes"][d]["alertas"] for d in DIMENSOES)
    return relatorio
