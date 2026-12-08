"""Adaptador da API de Dados Abertos da Câmara dos Deputados (v2) para eventos elegíveis.

Endpoints usados (https://dadosabertos.camara.leg.br/swagger/api.html):
- GET /votacoes/{id}/votos           -> votos nominais (presença do deputado)
- GET /deputados/{id}/despesas       -> despesas da cota parlamentar (CEAP)

A coleta registra Evidencia (URL, data, SHA-256) de cada resposta. O acesso à rede é
injetável (`abrir`) para que testes rodem sem internet e para permitir cache.
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from typing import Callable, Iterable

from .eventos import Evento
from .proveniencia import Evidencia

BASE = "https://dadosabertos.camara.leg.br/api/v2"
FONTE = "camara-dados-abertos-v2"
PRAZO_JUSTIFICATIVA_DIAS = 7

Abridor = Callable[[str], bytes]


def _abrir_http(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "bemcomum/0.2 (+https://github.com/rstoi/bemcomum)"})
    with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (URL fixa da API oficial)
        return resp.read()


def montar_url(caminho: str, params: dict | None = None) -> str:
    url = f"{BASE}/{caminho.lstrip('/')}"
    if params:
        url += "?" + urllib.parse.urlencode(params, doseq=True)
    return url


def buscar(caminho: str, params: dict | None = None, abrir: Abridor = _abrir_http) -> tuple[list[dict], Evidencia]:
    url = montar_url(caminho, params)
    conteudo = abrir(url)
    return json.loads(conteudo)["dados"], Evidencia.de_conteudo(FONTE, url, conteudo)


def eventos_justificativa_voto(
    deputado_id: str,
    votacoes: Iterable[dict],
    votos_por_votacao: dict[str, tuple[list[dict], Evidencia]],
    justificativas: dict[str, date],
    prazo_dias: int = PRAZO_JUSTIFICATIVA_DIAS,
) -> list[Evento]:
    """Um evento d1_justificativa_prazo por votação nominal em que o deputado votou.

    votacoes: [{"id": "...", "data": "AAAA-MM-DD"}]
    votos_por_votacao: id -> (lista de votos da API, evidência da coleta)
    justificativas: votacao_id -> data de publicação declarada pelo aderente
    """
    eventos = []
    for v in votacoes:
        votos, evidencia = votos_por_votacao.get(v["id"], ([], None))
        votou = any(str((voto.get("deputado_") or {}).get("id")) == str(deputado_id) for voto in votos)
        if not votou:
            continue  # sem presença, não há evento elegível
        data_votacao = date.fromisoformat(v["data"][:10])
        publicado = justificativas.get(v["id"])
        cumprido = publicado is not None and data_votacao <= publicado <= data_votacao + timedelta(days=prazo_dias)
        eventos.append(
            Evento(
                parlamentar_id=str(deputado_id),
                indicador="d1_justificativa_prazo",
                data=data_votacao,
                cumprido=cumprido,
                referencia=f"votacao:{v['id']}",
                evidencias=(evidencia,) if evidencia else (),
            )
        )
    return eventos


def eventos_ceap(deputado_id: str, despesas: list[dict], evidencia: Evidencia | None = None) -> list[Evento]:
    """Um evento d2_ceap_documentada por despesa; cumprido se há documento fiscal acessível (urlDocumento)."""
    eventos = []
    for d in despesas:
        data_doc = d.get("dataDocumento")
        data_ev = date.fromisoformat(data_doc[:10]) if data_doc else date(int(d["ano"]), int(d["mes"]), 1)
        url_doc = (d.get("urlDocumento") or "").strip()
        eventos.append(
            Evento(
                parlamentar_id=str(deputado_id),
                indicador="d2_ceap_documentada",
                data=data_ev,
                cumprido=bool(url_doc),
                referencia=f"ceap:{d.get('codDocumento')}",
                evidencias=(evidencia,) if evidencia else (),
            )
        )
    return eventos
