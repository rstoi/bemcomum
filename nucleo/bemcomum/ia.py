"""Transparência no uso de IA (D4, ADR-0005) e Observatório de uso de IA.

- Registro de uso de IA: formato aberto publicado pelo aderente (esquemas/registro-ia.schema.json).
- d4_consistencia_gastos: cada despesa paga a fornecedor de IA deve corresponder a uma ferramenta do registro.
- d4_declaracao_proposicoes: cada PL de autoria deve ter declaração ("sem uso" também cumpre).
- Observatório: estatísticas descritivas, sem nota nem ranking.

Regra de neutralidade: nenhuma função deste módulo produz evento a partir da QUANTIDADE de uso de IA.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from datetime import date
from typing import Iterable

from .eventos import Evento

FINALIDADES = (
    "redacao",
    "pesquisa",
    "analise_de_dados",
    "atendimento_ao_cidadao",
    "traducao",
    "imagem_e_video",
    "outra",
)


def _cnpj(valor: str | None) -> str:
    return "".join(ch for ch in (valor or "") if ch.isdigit())


@dataclass(frozen=True)
class Ferramenta:
    nome: str
    fornecedor: str
    cnpj_fornecedor: str
    finalidades: tuple[str, ...]
    revisao_humana: bool
    inicio: date

    @classmethod
    def de_dict(cls, d: dict) -> "Ferramenta":
        finalidades = tuple(d["finalidades"])
        invalidas = [f for f in finalidades if f not in FINALIDADES]
        if invalidas:
            raise ValueError(f"finalidade inválida: {', '.join(invalidas)}")
        return cls(
            nome=d["nome"],
            fornecedor=d["fornecedor"],
            cnpj_fornecedor=_cnpj(d.get("cnpj_fornecedor")),
            finalidades=finalidades,
            revisao_humana=bool(d["revisao_humana"]),
            inicio=date.fromisoformat(d["inicio"]),
        )


def ler_registro(dados: dict) -> tuple[str, list[Ferramenta]]:
    """Retorna (parlamentar_id, ferramentas) de um registro de uso de IA."""
    return str(dados["parlamentar_id"]), [Ferramenta.de_dict(f) for f in dados.get("ferramentas", [])]


def eventos_consistencia_gastos(
    parlamentar_id: str,
    despesas: Iterable[dict],
    ferramentas: list[Ferramenta],
    cnpjs_fornecedores_ia: set[str],
) -> list[Evento]:
    """Um evento por despesa paga a fornecedor de IA (lista pública de CNPJs).

    Cumprido se o CNPJ consta no registro de ferramentas do aderente e a ferramenta já estava
    declarada até 30 dias depois da data da despesa (prazo do compromisso 10).
    """
    lista = {_cnpj(c) for c in cnpjs_fornecedores_ia}
    eventos = []
    for d in despesas:
        cnpj = _cnpj(d.get("cnpjCpfFornecedor"))
        if cnpj not in lista:
            continue
        data_doc = date.fromisoformat(d["dataDocumento"][:10]) if d.get("dataDocumento") else date(int(d["ano"]), int(d["mes"]), 1)
        declarada = any(f.cnpj_fornecedor == cnpj and (f.inicio - data_doc).days <= 30 for f in ferramentas)
        eventos.append(
            Evento(parlamentar_id, "d4_consistencia_gastos", data_doc, declarada, f"ceap-ia:{d.get('codDocumento')}")
        )
    return eventos


def eventos_declaracao_proposicoes(
    parlamentar_id: str, proposicoes: Iterable[dict], declaracoes: dict[str, dict]
) -> list[Evento]:
    """Um evento por PL de autoria. Cumprido se há declaração na data de apresentação ou antes.

    declaracoes: id da proposição -> {"declarado_em": "AAAA-MM-DD", "usou_ia": bool, ...}
    "usou_ia": false cumpre o compromisso tanto quanto true (ADR-0005).
    """
    eventos = []
    for p in proposicoes:
        apresentacao = date.fromisoformat(p["dataApresentacao"][:10])
        dec = declaracoes.get(str(p["id"]))
        cumprido = dec is not None and date.fromisoformat(dec["declarado_em"]) <= apresentacao
        eventos.append(Evento(parlamentar_id, "d4_declaracao_proposicoes", apresentacao, cumprido, f"pl:{p['id']}"))
    return eventos


def observatorio(registros: Iterable[tuple[str, list[Ferramenta]]], gastos_ia: dict[str, float] | None = None) -> dict:
    """Estatísticas descritivas do uso de IA declarado. Sem nota, sem ranking (ADR-0005)."""
    registros = list(registros)
    gastos_ia = gastos_ia or {}
    finalidades: Counter[str] = Counter()
    fornecedores: Counter[str] = Counter()
    total_ferramentas = com_revisao = 0
    sem_uso = 0
    for _, ferramentas in registros:
        if not ferramentas:
            sem_uso += 1
        for f in ferramentas:
            total_ferramentas += 1
            com_revisao += int(f.revisao_humana)
            finalidades.update(f.finalidades)
            fornecedores[f.fornecedor] += 1
    n = len(registros)
    return {
        "aderentes_com_registro": n,
        "declararam_sem_uso": sem_uso,
        "ferramentas_declaradas": total_ferramentas,
        "media_ferramentas_por_aderente": round(total_ferramentas / n, 2) if n else None,
        "proporcao_com_revisao_humana": round(com_revisao / total_ferramentas, 4) if total_ferramentas else None,
        "finalidades": dict(sorted(finalidades.items(), key=lambda kv: (-kv[1], kv[0]))),
        "fornecedores": dict(sorted(fornecedores.items(), key=lambda kv: (-kv[1], kv[0]))),
        "gasto_declarado_total_reais": round(sum(gastos_ia.values()), 2),
        "aviso": "Estatística descritiva. Não é nota nem ranking; uso maior ou menor de IA não melhora nem piora o perfil.",
    }
