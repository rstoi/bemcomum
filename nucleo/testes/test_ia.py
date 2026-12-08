from datetime import date

import pytest

from bemcomum import avaliar_selo, calcular_perfil
from bemcomum.ia import (
    eventos_consistencia_gastos,
    eventos_declaracao_proposicoes,
    ler_registro,
    observatorio,
)
from bemcomum.selo import Situacao
from conftest import gerar

P = "dep-ficticio-010"
CNPJ_IA = "11.111.111/0001-11"
REGISTRO = {
    "parlamentar_id": P,
    "atualizado_em": "2027-03-01",
    "politica_url": "https://exemplo/politica-ia",
    "ferramentas": [
        {"nome": "Assistente X", "fornecedor": "Fornecedor Fictício", "cnpj_fornecedor": CNPJ_IA,
         "finalidades": ["redacao", "pesquisa"], "revisao_humana": True, "inicio": "2027-02-01"}
    ],
}


def test_registro_valida_finalidade():
    with pytest.raises(ValueError):
        ler_registro({"parlamentar_id": P, "ferramentas": [{**REGISTRO["ferramentas"][0], "finalidades": ["votar"]}]})


def test_consistencia_gastos_declarados_e_nao_declarados():
    _, ferramentas = ler_registro(REGISTRO)
    despesas = [
        {"codDocumento": 1, "dataDocumento": "2027-02-10", "cnpjCpfFornecedor": "11111111000111"},  # declarada
        {"codDocumento": 2, "dataDocumento": "2027-02-11", "cnpjCpfFornecedor": "22222222000122"},  # IA não declarada
        {"codDocumento": 3, "dataDocumento": "2027-02-12", "cnpjCpfFornecedor": "33333333000133"},  # não é IA: ignorada
    ]
    ev = eventos_consistencia_gastos(P, despesas, ferramentas, {CNPJ_IA, "22.222.222/0001-22"})
    assert [(e.referencia, e.cumprido) for e in ev] == [("ceap-ia:1", True), ("ceap-ia:2", False)]


def test_declaracao_sem_uso_cumpre():
    proposicoes = [{"id": 10, "dataApresentacao": "2027-04-01"}, {"id": 11, "dataApresentacao": "2027-04-02"},
                   {"id": 12, "dataApresentacao": "2027-04-03"}]
    declaracoes = {"10": {"declarado_em": "2027-04-01", "usou_ia": True},
                   "11": {"declarado_em": "2027-04-02", "usou_ia": False},
                   "12": {"declarado_em": "2027-04-20", "usou_ia": False}}  # tardia
    ev = eventos_declaracao_proposicoes(P, proposicoes, declaracoes)
    assert [e.cumprido for e in ev] == [True, True, False]


def test_quantidade_de_uso_nao_altera_perfil(corte):
    """Neutralidade: mesmo cumprimento de declaração, com ou sem uso de IA, gera o mesmo D4."""
    base = gerar(P, "d4_declaracao_proposicoes", 9, 10) + gerar(P, "d4_politica_ia", 1, 1)
    perfil_a = calcular_perfil(base, P, corte, n_bootstrap=200)
    # um registro com muitas ferramentas não produz eventos por si só
    _, muitas = ler_registro({**REGISTRO, "ferramentas": REGISTRO["ferramentas"] * 20})
    assert eventos_consistencia_gastos(P, [], muitas, {CNPJ_IA}) == []
    perfil_b = calcular_perfil(base, P, corte, n_bootstrap=200)
    assert perfil_a.dimensoes["D4"].valor == perfil_b.dimensoes["D4"].valor


def test_d4_informativa_sem_limiar_e_exigida_com_limiar(corte):
    eventos = (
        gerar(P, "d1_justificativa_prazo", 100, 100)
        + gerar(P, "d2_ceap_documentada", 100, 100)
        + gerar(P, "d3_agenda", 25, 25)
        + gerar(P, "d4_declaracao_proposicoes", 2, 20)
    )
    perfil = calcular_perfil(eventos, P, corte)
    assert avaliar_selo(perfil, {"D1": .8, "D2": .8, "D3": .8}).situacao is Situacao.CONCEDIDO
    r = avaliar_selo(perfil, {"D1": .8, "D2": .8, "D3": .8, "D4": .8})
    assert r.situacao is Situacao.NAO_CONCEDIDO and any(m.startswith("D4") for m in r.motivos)


def test_observatorio_descritivo():
    reg_a = ler_registro(REGISTRO)
    reg_b = ler_registro({**REGISTRO, "parlamentar_id": "dep-ficticio-011", "ferramentas": []})
    obs = observatorio([reg_a, reg_b], {"dep-ficticio-010": 1234.5})
    assert obs["aderentes_com_registro"] == 2
    assert obs["declararam_sem_uso"] == 1
    assert obs["finalidades"] == {"pesquisa": 1, "redacao": 1}
    assert obs["proporcao_com_revisao_humana"] == 1.0
    assert obs["gasto_declarado_total_reais"] == 1234.5
    assert "ranking" in obs["aviso"]
