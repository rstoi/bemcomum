"""Observatório de instituições (ADR-0009).

Sonda diária, somente leitura, dos canais digitais públicos de instituições
dos Poderes Executivo e Legislativo. Mede disponibilidade, tempo de resposta,
segurança de transporte e frescor de dados abertos. Não coleta dados pessoais.

Biblioteca padrão apenas. A função de rede é injetável para testes.
"""
from __future__ import annotations

import json
import statistics
import time
import urllib.error
import urllib.request
import urllib.robotparser
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Callable, Iterable
from urllib.parse import urlsplit

AGENTE = "BemComumObservatorio/0.1 (+https://bemcomum.app/documentos)"
TIPOS = ("portal", "transparencia", "dados_abertos", "api")
TIMEOUT = 15


@dataclass
class Resposta:
    status: int
    url_final: str
    cabecalhos: dict = field(default_factory=dict)
    corpo: bytes = b""
    latencia_ms: int = 0
    erro: str | None = None


def buscar(url: str, timeout: int = TIMEOUT, limite: int = 512_000) -> Resposta:
    """GET simples, segue redirecionamentos, lê no máximo `limite` bytes."""
    req = urllib.request.Request(url, headers={"User-Agent": AGENTE, "Accept": "*/*"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            corpo = r.read(limite)
            return Resposta(r.status, r.geturl(), {k.lower(): v for k, v in r.headers.items()},
                            corpo, int((time.monotonic() - t0) * 1000))
    except urllib.error.HTTPError as e:
        return Resposta(e.code, url, {k.lower(): v for k, v in (e.headers or {}).items()},
                        b"", int((time.monotonic() - t0) * 1000), f"HTTP {e.code}")
    except Exception as e:  # rede, DNS, TLS, tempo esgotado
        return Resposta(0, url, {}, b"", int((time.monotonic() - t0) * 1000),
                        f"{type(e).__name__}: {e}"[:200])


_ROBOTS: dict[str, urllib.robotparser.RobotFileParser | None] = {}


def robots_permite(url: str, obter: Callable[[str], Resposta] = buscar,
                   cache: dict | None = None) -> bool:
    """Respeita robots.txt (lido uma vez por domínio). Sem robots.txt legível, permite."""
    cache = _ROBOTS if cache is None else cache
    p = urlsplit(url)
    chave = f"{p.scheme}://{p.netloc}"
    if chave not in cache:
        r = obter(f"{chave}/robots.txt")
        rp = None
        if r.status == 200 and r.corpo:
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(r.corpo.decode("utf-8", "replace").splitlines())
        cache[chave] = rp
    rp = cache[chave]
    return True if rp is None else rp.can_fetch(AGENTE, url)


def categoria_erro(status: int, erro: str | None) -> str | None:
    """Classifica a falha para separar problema da instituição de problema de rota."""
    if 200 <= status < 400:
        return None
    if status >= 400:
        return "http"
    e = (erro or "").lower()
    if "name or service" in e or "name resolution" in e or "nodename" in e:
        return "dns"
    if "certificate" in e or "ssl" in e or "handshake" in e:
        return "tls"
    if "timed out" in e or "timeout" in e:
        return "tempo_esgotado"
    if "unreachable" in e or "reset" in e or "refused" in e or "disconnected" in e:
        return "rede"
    return "outro"


def _caminho(obj, caminho: str):
    for parte in caminho.split("."):
        obj = obj[int(parte)] if isinstance(obj, list) else obj[parte]
    return obj


def frescor_dias(corpo: bytes, caminho: str, agora: datetime) -> float | None:
    """Dias entre o registro mais recente informado pela API e `agora`."""
    try:
        valor = _caminho(json.loads(corpo), caminho)
        dt = datetime.fromisoformat(str(valor).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone(timedelta(hours=-3)))  # horário de Brasília
        return round((agora - dt).total_seconds() / 86400, 2)
    except Exception:
        return None


def sondar_ponto(inst: dict, ponto: dict, agora: datetime,
                 obter: Callable[[str], Resposta] = buscar, cache: dict | None = None) -> dict:
    url = ponto["url"]
    reg = {"data": agora.date().isoformat(), "instituicao": inst["id"], "tipo": ponto["tipo"],
           "url": url}
    if not robots_permite(url, obter, {} if cache is None else cache):
        reg.update(status=None, ok=None, nota="bloqueado por robots.txt; não sondado")
        return reg
    r = obter(url)
    final = r.url_final or url
    reg.update(
        status=r.status,
        ok=200 <= r.status < 400,
        latencia_ms=r.latencia_ms,
        https=final.startswith("https://"),
        hsts="strict-transport-security" in r.cabecalhos,
        url_final=final,
        bytes=len(r.corpo),
        erro=r.erro,
        categoria_erro=categoria_erro(r.status, r.erro),
    )
    if ponto["tipo"] == "api" and reg["ok"]:
        try:
            json.loads(r.corpo)
            reg["json_valido"] = True
        except Exception:
            reg["json_valido"] = False
        if ponto.get("frescor"):
            reg["frescor_dias"] = frescor_dias(r.corpo, ponto["frescor"], agora)
    return reg


def sondar(catalogo: dict, agora: datetime | None = None,
           obter: Callable[[str], Resposta] = buscar, pausa: float = 1.0,
           paralelo: int = 8) -> list[dict]:
    """Sonda as instituições em paralelo; dentro de cada uma, canais em sequência com pausa."""
    agora = agora or datetime.now(timezone.utc)
    cache: dict = {}

    def uma(inst: dict) -> list[dict]:
        regs = []
        for ponto in inst["pontos"]:
            regs.append(sondar_ponto(inst, ponto, agora, obter, cache))
            if pausa:
                time.sleep(pausa)
        return regs

    with ThreadPoolExecutor(max_workers=max(1, paralelo)) as ex:
        regs = [r for lote in ex.map(uma, catalogo["instituicoes"]) for r in lote]
    # Segunda tentativa para falhas de rota (não para erros HTTP), após a primeira passada.
    indice = {i["id"]: i for i in catalogo["instituicoes"]}
    for k, r in enumerate(regs):
        if r.get("ok") is False and r.get("categoria_erro") in ("tempo_esgotado", "rede", "dns"):
            inst = indice[r["instituicao"]]
            ponto = next(p for p in inst["pontos"] if p["url"] == r["url"])
            novo = sondar_ponto(inst, ponto, agora, obter, cache)
            novo["tentativas"] = 2
            regs[k] = novo
            if pausa:
                time.sleep(pausa)
    return regs


def agregar(registros: Iterable[dict]) -> dict[str, dict]:
    """Resumo por instituição. Uso interno; não publicado sem revisão (ADR-0009)."""
    por: dict[str, list[dict]] = {}
    for r in registros:
        por.setdefault(r["instituicao"], []).append(r)
    resumo = {}
    for iid, regs in por.items():
        sondados = [r for r in regs if r.get("ok") is not None]
        oks = [r for r in sondados if r["ok"]]
        lat = [r["latencia_ms"] for r in oks if r.get("latencia_ms") is not None]
        tipos_ok = sorted({r["tipo"] for r in oks})
        fres = [r["frescor_dias"] for r in regs if r.get("frescor_dias") is not None]
        resumo[iid] = {
            "sondagens": len(sondados),
            "disponibilidade": round(len(oks) / len(sondados), 3) if sondados else None,
            "latencia_mediana_ms": int(statistics.median(lat)) if lat else None,
            "https_hsts": round(sum(1 for r in oks if r["https"] and r["hsts"]) / len(oks), 3) if oks else None,
            "canais_ativos": tipos_ok,
            "tem_dados_abertos": any(t in ("dados_abertos", "api") for t in tipos_ok),
            "frescor_dias_max": max(fres) if fres else None,
        }
    return resumo


def validar_catalogo(catalogo: dict) -> list[str]:
    erros, ids = [], set()
    for i in catalogo.get("instituicoes", []):
        if i["id"] in ids:
            erros.append(f"id repetido: {i['id']}")
        ids.add(i["id"])
        if i.get("poder") not in ("executivo", "legislativo"):
            erros.append(f"{i['id']}: poder inválido")
        if i.get("esfera") not in ("federal", "estadual"):
            erros.append(f"{i['id']}: esfera inválida")
        for p in i.get("pontos", []):
            if p.get("tipo") not in TIPOS:
                erros.append(f"{i['id']}: tipo inválido {p.get('tipo')}")
            if not str(p.get("url", "")).startswith("https://"):
                erros.append(f"{i['id']}: url sem https {p.get('url')}")
    return erros
