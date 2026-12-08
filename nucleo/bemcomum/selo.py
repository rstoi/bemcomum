"""Regra não compensatória do selo (metodologia, seção 4) e encaminhamento à revisão humana."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .eventos import DIMENSOES, DIMENSOES_SELO_OBRIGATORIAS
from .perfil import Perfil


class Situacao(str, Enum):
    CONCEDIDO = "concedido"
    NAO_CONCEDIDO = "nao_concedido"
    INDETERMINADO = "indeterminado"
    SEM_LIMIARES = "sem_limiares"  # antes do Portão 3 nenhum selo é concedido


@dataclass(frozen=True)
class ResultadoSelo:
    situacao: Situacao
    revisao_humana: bool
    motivos: tuple[str, ...]

    def para_dict(self) -> dict:
        return {"situacao": self.situacao.value, "revisao_humana": self.revisao_humana, "motivos": list(self.motivos)}


def avaliar_selo(perfil: Perfil, limiares: dict[str, float] | None) -> ResultadoSelo:
    """Selo só se TODAS as dimensões avaliadas (D1-D3 sempre; D4 quando houver limiar) atingem seu limiar com o intervalo de 90% inteiro acima dele.

    - Intervalo contendo o limiar, ou dimensão sem indicador aplicável -> indeterminado.
    - Qualquer resultado diferente de 'concedido' exige revisão humana (LGPD art. 20; política de contestação).
    """
    if limiares is None:
        return ResultadoSelo(Situacao.SEM_LIMIARES, False, ("limiares ainda não fixados pelo conselho metodológico",))

    faltando = [d for d in DIMENSOES_SELO_OBRIGATORIAS if d not in limiares]
    if faltando:
        raise ValueError(f"limiar ausente para: {', '.join(faltando)}")

    abaixo: list[str] = []
    incertas: list[str] = []
    avaliadas = [d for d in DIMENSOES if d in limiares]
    for d in avaliadas:
        r = perfil.dimensoes[d]
        tau = limiares[d]
        if r.indeterminada:
            incertas.append(f"{d}: sem eventos elegíveis na janela")
        elif r.ic_superior is not None and r.ic_superior < tau:
            abaixo.append(f"{d}: {r.valor:.3f} abaixo do limiar {tau:.2f} (IC90 [{r.ic_inferior:.3f}, {r.ic_superior:.3f}])")
        elif r.ic_inferior is not None and r.ic_inferior < tau:
            incertas.append(f"{d}: IC90 [{r.ic_inferior:.3f}, {r.ic_superior:.3f}] contém o limiar {tau:.2f}")

    if abaixo:
        return ResultadoSelo(Situacao.NAO_CONCEDIDO, True, tuple(abaixo + incertas))
    if incertas:
        return ResultadoSelo(Situacao.INDETERMINADO, True, tuple(incertas))
    return ResultadoSelo(Situacao.CONCEDIDO, False, ())
