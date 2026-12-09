#!/usr/bin/env python3
"""Executa a sonda diária do Observatório de instituições (ADR-0009).

Uso: python3 scripts/observatorio.py --saida DIR [--pausa 1.0]
Grava DIR/AAAA/AAAA-MM-DD.jsonl (registros) e DIR/resumo-AAAA-MM-DD.json.
"""
import argparse
import json
import pathlib
import sys
from datetime import datetime, timezone

RAIZ = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "nucleo"))
from bemcomum import observatorio as obs  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--saida", required=True)
    ap.add_argument("--pausa", type=float, default=1.0)
    a = ap.parse_args()
    cat = json.loads((RAIZ / "observatorio" / "instituicoes.json").read_text(encoding="utf-8"))
    erros = obs.validar_catalogo(cat)
    if erros:
        print("\n".join(erros), file=sys.stderr)
        return 2
    agora = datetime.now(timezone.utc)
    regs = obs.sondar(cat, agora, pausa=a.pausa)
    dia = agora.date().isoformat()
    pasta = pathlib.Path(a.saida) / dia[:4]
    pasta.mkdir(parents=True, exist_ok=True)
    with open(pasta / f"{dia}.jsonl", "w", encoding="utf-8") as f:
        for r in regs:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    resumo = obs.agregar(regs)
    (pathlib.Path(a.saida) / f"resumo-{dia}.json").write_text(
        json.dumps(resumo, ensure_ascii=False, indent=1), encoding="utf-8")
    ok = sum(1 for r in regs if r.get("ok"))
    print(f"{dia}: {len(cat['instituicoes'])} instituições, {len(regs)} canais, {ok} respondendo")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
