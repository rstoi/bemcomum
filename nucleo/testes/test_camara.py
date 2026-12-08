import json
from datetime import date

from bemcomum import Evidencia
from bemcomum.camara import buscar, eventos_ceap, eventos_justificativa_voto, montar_url

DEP = "990001"  # identificador fictício


def _resposta(dados):
    return json.dumps({"dados": dados, "links": []}).encode()


def test_buscar_registra_proveniencia_sem_rede():
    corpo = _resposta([{"id": "v1"}])
    chamadas = []

    def abrir(url):
        chamadas.append(url)
        return corpo

    dados, ev = buscar("votacoes/v1/votos", abrir=abrir)
    assert dados == [{"id": "v1"}]
    assert chamadas == ["https://dadosabertos.camara.leg.br/api/v2/votacoes/v1/votos"]
    assert ev.confere(corpo) and not ev.confere(corpo + b" ")


def test_montar_url_codifica_parametros():
    assert montar_url("/deputados/1/despesas", {"ano": 2027, "itens": 100}).endswith("despesas?ano=2027&itens=100")


def test_justificativa_dentro_e_fora_do_prazo():
    votacoes = [
        {"id": "v1", "data": "2027-03-02T18:00:00"},
        {"id": "v2", "data": "2027-03-03T18:00:00"},
        {"id": "v3", "data": "2027-03-04T18:00:00"},
        {"id": "v4", "data": "2027-03-05T18:00:00"},
    ]
    ev = Evidencia.de_conteudo("teste", "u", b"x")
    votou = [{"tipoVoto": "Sim", "deputado_": {"id": int(DEP)}}]
    nao_votou = [{"tipoVoto": "Não", "deputado_": {"id": 123}}]
    votos = {"v1": (votou, ev), "v2": (votou, ev), "v3": (votou, ev), "v4": (nao_votou, ev)}
    justificativas = {"v1": date(2027, 3, 9), "v2": date(2027, 3, 11)}  # v1: 7 dias (ok); v2: 8 dias; v3: nenhuma

    eventos = eventos_justificativa_voto(DEP, votacoes, votos, justificativas)
    por_ref = {e.referencia: e.cumprido for e in eventos}
    assert por_ref == {"votacao:v1": True, "votacao:v2": False, "votacao:v3": False}  # v4 sem presença: não elegível
    assert all(e.evidencias == (ev,) for e in eventos)


def test_ceap_documentada():
    despesas = [
        {"ano": 2027, "mes": 2, "codDocumento": 1, "dataDocumento": "2027-02-10", "urlDocumento": "https://exemplo/nota.pdf"},
        {"ano": 2027, "mes": 2, "codDocumento": 2, "dataDocumento": None, "urlDocumento": ""},
    ]
    eventos = eventos_ceap(DEP, despesas)
    assert [e.cumprido for e in eventos] == [True, False]
    assert eventos[1].data == date(2027, 2, 1)
