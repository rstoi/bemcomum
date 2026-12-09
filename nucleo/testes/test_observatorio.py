import json
import pathlib
from datetime import datetime, timezone

from bemcomum import observatorio as obs

CATALOGO = pathlib.Path(__file__).resolve().parents[2] / "observatorio" / "instituicoes.json"
AGORA = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def falso(mapa):
    def obter(url):
        if url.endswith("/robots.txt"):
            return mapa.get(url, obs.Resposta(404, url))
        return mapa.get(url, obs.Resposta(0, url, erro="URLError"))
    return obter


def test_catalogo_valido_e_completo():
    cat = json.loads(CATALOGO.read_text(encoding="utf-8"))
    assert obs.validar_catalogo(cat) == []
    inst = cat["instituicoes"]
    assert len(inst) == 57
    estaduais = [i for i in inst if i["esfera"] == "estadual"]
    for poder in ("executivo", "legislativo"):
        assert len({i["uf"] for i in estaduais if i["poder"] == poder}) == 27


def test_sondagem_ok_com_hsts_e_frescor():
    inst = {"id": "x", "pontos": []}
    ponto = {"tipo": "api", "url": "https://a.gov.br/api", "frescor": "dados.0.data"}
    corpo = json.dumps({"dados": [{"data": "2026-12-08T09:00:00"}]}).encode()
    r = obs.sondar_ponto(inst, ponto, AGORA, falso({
        "https://a.gov.br/api": obs.Resposta(200, "https://a.gov.br/api",
                                             {"strict-transport-security": "max-age=1"}, corpo, 120)}))
    assert r["ok"] and r["https"] and r["hsts"] and r["json_valido"]
    assert r["frescor_dias"] == 1.0


def test_respeita_robots():
    robots = obs.Resposta(200, "", {}, b"User-agent: *\nDisallow: /\n")
    r = obs.sondar_ponto({"id": "x"}, {"tipo": "portal", "url": "https://b.gov.br/"}, AGORA,
                         falso({"https://b.gov.br/robots.txt": robots}))
    assert r["ok"] is None and "robots" in r["nota"]


def test_falha_de_rede_e_agregacao():
    regs = [
        {"instituicao": "x", "tipo": "portal", "ok": True, "latencia_ms": 100, "https": True, "hsts": True},
        {"instituicao": "x", "tipo": "api", "ok": False, "latencia_ms": 20000, "https": True, "hsts": False},
        {"instituicao": "x", "tipo": "transparencia", "ok": None},
    ]
    a = obs.agregar(regs)["x"]
    assert a["disponibilidade"] == 0.5 and a["latencia_mediana_ms"] == 100
    assert a["canais_ativos"] == ["portal"] and a["tem_dados_abertos"] is False
    r = obs.sondar_ponto({"id": "y"}, {"tipo": "portal", "url": "https://c.gov.br"}, AGORA, falso({}))
    assert r["ok"] is False and r["erro"]


def test_catalogo_rejeita_http_e_tipo_invalido():
    cat = {"instituicoes": [{"id": "z", "poder": "executivo", "esfera": "federal",
                             "pontos": [{"tipo": "blog", "url": "http://z"}]}]}
    assert len(obs.validar_catalogo(cat)) == 2


def test_categoria_erro():
    c = obs.categoria_erro
    assert c(200, None) is None and c(404, "HTTP 404") == "http"
    assert c(0, "URLError: [Errno -2] Name or service not known") == "dns"
    assert c(0, "[SSL: CERTIFICATE_VERIFY_FAILED]") == "tls"
    assert c(0, "timed out") == "tempo_esgotado"
    assert c(0, "Network is unreachable") == "rede"


def test_segunda_tentativa_recupera_falha_de_rota():
    tent = {"n": 0}

    def obter(url):
        if url.endswith("/robots.txt"):
            return obs.Resposta(404, url)
        tent["n"] += 1
        return obs.Resposta(0, url, erro="timed out") if tent["n"] == 1 else obs.Resposta(200, url, {}, b"", 10)

    cat = {"instituicoes": [{"id": "x", "pontos": [{"tipo": "portal", "url": "https://x.gov.br"}]}]}
    r = obs.sondar(cat, AGORA, obter, pausa=0)[0]
    assert r["ok"] and r["tentativas"] == 2
