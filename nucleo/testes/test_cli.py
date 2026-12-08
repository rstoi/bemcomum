import json
from pathlib import Path

from bemcomum.__main__ import main

EXEMPLOS = Path(__file__).resolve().parents[1] / "exemplos"


def test_cli_perfil(capsys):
    main([
        "perfil", "--eventos", str(EXEMPLOS / "eventos-exemplo.jsonl"),
        "--parlamentar", "dep-ficticio-001", "--corte", "2027-06-30",
        "--limiares", "D1=0.8,D2=0.8,D3=0.8",
    ])
    saida = json.loads(capsys.readouterr().out)
    assert saida["versao_metodologica"] == "2026.12-proposta"
    assert set(saida["dimensoes"]) == {"D1", "D2", "D3", "D4"}
    assert saida["selo"]["situacao"] in {"concedido", "nao_concedido", "indeterminado"}


def test_cli_saida_identica_em_duas_execucoes(capsys):
    args = ["perfil", "--eventos", str(EXEMPLOS / "eventos-exemplo.jsonl"),
            "--parlamentar", "dep-ficticio-002", "--corte", "2027-06-30"]
    main(args)
    a = capsys.readouterr().out
    main(args)
    b = capsys.readouterr().out
    assert a == b


def test_cli_neutralidade(capsys):
    main([
        "neutralidade", "--eventos", str(EXEMPLOS / "eventos-exemplo.jsonl"),
        "--grupos", str(EXEMPLOS / "grupos-exemplo.json"), "--corte", "2027-06-30",
    ])
    saida = json.loads(capsys.readouterr().out)
    assert "exige_exame_do_conselho" in saida
