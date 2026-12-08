"""Linha de comando.

  python -m bemcomum perfil --eventos eventos.jsonl --parlamentar ID --corte AAAA-MM-DD [--limiares D1=0.8,D2=0.8,D3=0.9]
  python -m bemcomum neutralidade --eventos eventos.jsonl --grupos grupos.json --corte AAAA-MM-DD
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from . import VERSAO_METODOLOGICA, __version__
from .eventos import ler_jsonl
from .neutralidade import auditar_neutralidade
from .perfil import calcular_perfil
from .selo import avaliar_selo


def _limiares(texto: str | None) -> dict[str, float] | None:
    if not texto:
        return None
    pares = (p.split("=") for p in texto.split(","))
    return {k.strip().upper(): float(v) for k, v in pares}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="bemcomum", description=f"Núcleo v{__version__}, metodologia {VERSAO_METODOLOGICA}")
    sub = ap.add_subparsers(dest="comando", required=True)

    p = sub.add_parser("perfil", help="perfil D1-D3 e situação do selo de um parlamentar")
    p.add_argument("--eventos", required=True)
    p.add_argument("--parlamentar", required=True)
    p.add_argument("--corte", required=True, type=date.fromisoformat)
    p.add_argument("--limiares", default=None, help="ex.: D1=0.8,D2=0.8,D3=0.9 (omitido = sem selo)")
    p.add_argument("--semente", type=int, default=None)

    n = sub.add_parser("neutralidade", help="auditoria de neutralidade de todos os parlamentares do arquivo")
    n.add_argument("--eventos", required=True)
    n.add_argument("--grupos", required=True, help="JSON: {parlamentar_id: {partido, posicao}}")
    n.add_argument("--corte", required=True, type=date.fromisoformat)

    a = ap.parse_args(argv)
    with open(a.eventos, encoding="utf-8") as f:
        eventos = list(ler_jsonl(f))

    if a.comando == "perfil":
        kw = {} if a.semente is None else {"semente": a.semente}
        perfil = calcular_perfil(eventos, a.parlamentar, a.corte, **kw)
        saida = perfil.para_dict()
        saida["selo"] = avaliar_selo(perfil, _limiares(a.limiares)).para_dict()
    else:
        with open(a.grupos, encoding="utf-8") as f:
            grupos = json.load(f)
        ids = sorted({e.parlamentar_id for e in eventos})
        perfis = [calcular_perfil(eventos, i, a.corte) for i in ids]
        saida = auditar_neutralidade(perfis, grupos)

    json.dump(saida, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
