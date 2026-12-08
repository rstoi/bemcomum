# Núcleo de cálculo (`bemcomum`)

Implementação de referência de [especificacoes/metodologia-perfil.md](../especificacoes/metodologia-perfil.md). Python ≥ 3.10, apenas biblioteca padrão.

## O que faz

| Módulo | Função |
|---|---|
| `proveniencia.py` | `Evidencia`: fonte, URL, data de coleta e SHA-256 do conteúdo |
| `eventos.py` | `Evento` elegível e catálogo de indicadores por dimensão |
| `perfil.py` | Perfil D1–D4: proporções, média dos aplicáveis, IC 90% por bootstrap com semente fixa, hash da entrada |
| `selo.py` | Regra não compensatória; `indeterminado` quando o IC contém o limiar; marca revisão humana |
| `neutralidade.py` | Auditoria por partido e posição governo/oposição; correlação valor × volume de eventos |
| `ia.py` | D4 — transparência no uso de IA: registro público de ferramentas, consistência com gastos, declaração em proposições e Observatório descritivo (sem nota) |
| `camara.py` | Adaptador da API de Dados Abertos da Câmara v2 (votos nominais, CEAP) com proveniência |

## Uso

```bash
python -m pytest -q

python -m bemcomum perfil --eventos exemplos/eventos-exemplo.jsonl \
  --parlamentar dep-ficticio-001 --corte 2027-06-30 --limiares D1=0.8,D2=0.8,D3=0.8

python -m bemcomum neutralidade --eventos exemplos/eventos-exemplo.jsonl \
  --grupos exemplos/grupos-exemplo.json --corte 2027-06-30
```

Sem `--limiares`, a situação do selo é `sem_limiares`: até o Portão 3 nenhum selo é concedido.

## Garantias de reprodutibilidade

- Mesma entrada, mesma versão e mesma semente produzem saída idêntica, independentemente da ordem dos eventos (testado).
- `hash_entrada` identifica o conjunto exato de eventos usados.
- Os exemplos em `exemplos/` são **sintéticos e fictícios**.

## Limitações conhecidas

- Os limiares de teste (0,8) são ilustrativos; os valores reais serão fixados pelo conselho metodológico.
- `camara.py` não foi executado contra a API em produção neste ambiente; os testes usam respostas simuladas no formato da API v2. Validar na Fase 1.
- Coleta de emendas (Portal da Transparência/Transferegov) e de TSE ainda não implementada.
