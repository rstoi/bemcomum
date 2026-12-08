from bemcomum import auditar_neutralidade, calcular_perfil
from conftest import gerar


def _perfis(corte, taxa_a, taxa_b, n=6):
    eventos, grupos = [], {}
    for k in range(n):
        for partido, posicao, taxa in (("PARTIDO-A", "governo", taxa_a), ("PARTIDO-B", "oposicao", taxa_b)):
            p = f"{partido}-{k}"
            eventos += gerar(p, "d1_justificativa_prazo", int(taxa * 40), 40)
            grupos[p] = {"partido": partido, "posicao": posicao}
    ids = sorted({e.parlamentar_id for e in eventos})
    return [calcular_perfil(eventos, i, corte, n_bootstrap=50) for i in ids], grupos


def test_sem_alerta_quando_grupos_semelhantes(corte):
    perfis, grupos = _perfis(corte, 0.80, 0.75)
    rel = auditar_neutralidade(perfis, grupos)
    assert rel["dimensoes"]["D1"]["alertas"] == []
    assert not rel["exige_exame_do_conselho"]


def test_alerta_quando_diferenca_excede_limite(corte):
    perfis, grupos = _perfis(corte, 0.90, 0.50)
    rel = auditar_neutralidade(perfis, grupos)
    assert rel["exige_exame_do_conselho"]
    assert rel["dimensoes"]["D1"]["por_chave"]["partido"]["diferenca_maxima"] == 0.4


def test_grupos_pequenos_nao_geram_alerta(corte):
    perfis, grupos = _perfis(corte, 0.90, 0.50, n=4)
    rel = auditar_neutralidade(perfis, grupos)
    assert not rel["exige_exame_do_conselho"]
    assert rel["dimensoes"]["D1"]["por_chave"]["partido"]["diferenca_maxima"] is None


def test_dimensoes_indeterminadas_ficam_fora(corte):
    perfis, grupos = _perfis(corte, 0.8, 0.8)
    rel = auditar_neutralidade(perfis, grupos)
    assert rel["dimensoes"]["D2"]["n"] == 0
