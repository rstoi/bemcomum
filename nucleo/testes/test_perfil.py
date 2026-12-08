import random
from datetime import date

import pytest

from bemcomum import Evento, calcular_perfil
from conftest import gerar

P = "dep-ficticio-001"


def test_indicador_e_proporcao_de_eventos(exemplar, corte):
    perfil = calcular_perfil(exemplar, P, corte, n_bootstrap=200)
    d1 = {i.indicador: i for i in perfil.dimensoes["D1"].indicadores}
    assert d1["d1_justificativa_prazo"].cumpridos == 57
    assert d1["d1_justificativa_prazo"].elegiveis == 60
    assert d1["d1_justificativa_prazo"].valor == pytest.approx(0.95)


def test_indicador_sem_eventos_nao_aplicavel_nao_imputado(exemplar, corte):
    perfil = calcular_perfil(exemplar, P, corte, n_bootstrap=200)
    d1 = perfil.dimensoes["D1"]
    qualidade = next(i for i in d1.indicadores if i.indicador == "d1_justificativa_qualidade")
    assert not qualidade.aplicavel and qualidade.valor is None
    # média simples só dos aplicáveis: (0.95 + 1.0) / 2
    assert d1.valor == pytest.approx(0.975)


def test_dimensao_sem_eventos_indeterminada(corte):
    eventos = gerar(P, "d1_justificativa_prazo", 5, 10)
    perfil = calcular_perfil(eventos, P, corte, n_bootstrap=100)
    assert perfil.dimensoes["D2"].indeterminada
    assert perfil.dimensoes["D2"].ic_inferior is None


def test_janela_de_12_meses_exclui_eventos_antigos(corte):
    antigos = [Evento(P, "d2_ceap_documentada", date(2026, 6, 1), False, "antigo")]
    recentes = gerar(P, "d2_ceap_documentada", 10, 10)
    perfil = calcular_perfil(antigos + recentes, P, corte, n_bootstrap=100)
    assert perfil.dimensoes["D2"].valor == pytest.approx(1.0)


def test_outros_parlamentares_nao_interferem(exemplar, corte):
    ruido = gerar("dep-ficticio-999", "d1_justificativa_prazo", 0, 50)
    a = calcular_perfil(exemplar, P, corte, n_bootstrap=200)
    b = calcular_perfil(exemplar + ruido, P, corte, n_bootstrap=200)
    assert a.para_dict() == b.para_dict()


def test_intervalo_contem_estimativa_e_estreita_com_mais_eventos(corte):
    poucos = calcular_perfil(gerar(P, "d2_ceap_documentada", 7, 10), P, corte, n_bootstrap=1000)
    muitos = calcular_perfil(gerar(P, "d2_ceap_documentada", 140, 200), P, corte, n_bootstrap=1000)
    for perfil in (poucos, muitos):
        d = perfil.dimensoes["D2"]
        assert d.ic_inferior <= d.valor <= d.ic_superior
    largura = lambda p: p.dimensoes["D2"].ic_superior - p.dimensoes["D2"].ic_inferior  # noqa: E731
    assert largura(muitos) < largura(poucos)


def test_reprodutivel_independente_da_ordem(exemplar, corte):
    embaralhado = exemplar[:]
    random.Random(1).shuffle(embaralhado)
    a = calcular_perfil(exemplar, P, corte).para_dict()
    b = calcular_perfil(embaralhado, P, corte).para_dict()
    assert a == b
    assert len(a["hash_entrada"]) == 64


def test_semente_registrada_muda_apenas_o_intervalo(exemplar, corte):
    a = calcular_perfil(exemplar, P, corte, semente=1, n_bootstrap=300)
    b = calcular_perfil(exemplar, P, corte, semente=2, n_bootstrap=300)
    assert a.dimensoes["D1"].valor == b.dimensoes["D1"].valor
    assert a.para_dict()["semente"] == 1


def test_indicador_desconhecido_rejeitado():
    with pytest.raises(ValueError):
        Evento(P, "impacto_em_renda", date(2027, 1, 1), True, "x")
