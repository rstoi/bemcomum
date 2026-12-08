import pytest

from bemcomum import avaliar_selo, calcular_perfil
from bemcomum.selo import Situacao
from conftest import gerar

P = "dep-ficticio-001"
LIMIARES = {"D1": 0.80, "D2": 0.80, "D3": 0.80}


def test_sem_limiares_nao_concede(exemplar, corte):
    r = avaliar_selo(calcular_perfil(exemplar, P, corte, n_bootstrap=300), None)
    assert r.situacao is Situacao.SEM_LIMIARES


def test_concedido_quando_todas_as_dimensoes_acima(exemplar, corte):
    r = avaliar_selo(calcular_perfil(exemplar, P, corte), LIMIARES)
    assert r.situacao is Situacao.CONCEDIDO
    assert not r.revisao_humana


def test_regra_nao_compensatoria(exemplar, corte):
    """D1 e D3 perfeitos não compensam D2 baixo."""
    p = "dep-ficticio-002"
    eventos = (
        gerar(p, "d1_justificativa_prazo", 100, 100)
        + gerar(p, "d2_emendas_rastreaveis", 20, 40)
        + gerar(p, "d2_ceap_documentada", 72, 120)
        + gerar(p, "d3_agenda", 25, 25)
    )
    perfil = calcular_perfil(eventos, p, corte)
    media_geral = sum(perfil.dimensoes[d].valor for d in ("D1", "D2", "D3")) / 3
    assert media_geral > 0.80  # uma média compensatória concederia o selo
    r = avaliar_selo(perfil, LIMIARES)
    assert r.situacao is Situacao.NAO_CONCEDIDO
    assert r.revisao_humana
    assert any(m.startswith("D2") for m in r.motivos)


def test_indeterminado_quando_intervalo_contem_limiar(corte):
    p = "dep-ficticio-003"
    eventos = (
        gerar(p, "d1_justificativa_prazo", 8, 10)  # 0.80 com poucos eventos
        + gerar(p, "d2_ceap_documentada", 100, 100)
        + gerar(p, "d3_agenda", 25, 25)
    )
    r = avaliar_selo(calcular_perfil(eventos, p, corte), LIMIARES)
    assert r.situacao is Situacao.INDETERMINADO
    assert r.revisao_humana


def test_indeterminado_quando_dimensao_sem_eventos(corte):
    p = "dep-ficticio-004"
    eventos = gerar(p, "d1_justificativa_prazo", 50, 50) + gerar(p, "d2_ceap_documentada", 50, 50)
    r = avaliar_selo(calcular_perfil(eventos, p, corte), LIMIARES)
    assert r.situacao is Situacao.INDETERMINADO
    assert any("D3" in m for m in r.motivos)


def test_limiar_ausente_e_erro(exemplar, corte):
    with pytest.raises(ValueError):
        avaliar_selo(calcular_perfil(exemplar, P, corte, n_bootstrap=100), {"D1": 0.8})
