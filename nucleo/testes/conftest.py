from datetime import date, timedelta

import pytest

from bemcomum import Evento


def gerar(parlamentar: str, indicador: str, cumpridos: int, total: int, inicio: date = date(2027, 1, 4)) -> list[Evento]:
    """Eventos sintéticos: os primeiros `cumpridos` de `total` são cumpridos, um por dia."""
    return [
        Evento(parlamentar, indicador, inicio + timedelta(days=k), k < cumpridos, f"{indicador}:{parlamentar}:{k}")
        for k in range(total)
    ]


@pytest.fixture
def corte() -> date:
    return date(2027, 6, 30)


@pytest.fixture
def exemplar() -> list[Evento]:
    """Parlamentar fictício com bom cumprimento em todas as dimensões."""
    p = "dep-ficticio-001"
    return (
        gerar(p, "d1_justificativa_prazo", 57, 60)
        + gerar(p, "d1_nota_evidencia", 10, 10)
        + gerar(p, "d2_emendas_rastreaveis", 19, 20)
        + gerar(p, "d2_ceap_documentada", 118, 120)
        + gerar(p, "d3_agenda", 24, 25)
        + gerar(p, "d3_declaracao_interesses", 1, 1)
        + gerar(p, "d3_identidade_contas", 1, 1)
    )
