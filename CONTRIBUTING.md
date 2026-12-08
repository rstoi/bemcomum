# Como contribuir

## Antes de começar

- Leia o [README](README.md), a [governança](GOVERNANCE.md) e a [metodologia](especificacoes/metodologia-perfil.md).
- Contribuições que tratem do mérito de políticas públicas não entram no perfil nem no selo ([ADR-0001](especificacoes/adr/0001-score-procedimental.md)).

## Fluxo

1. Abra uma issue descrevendo o problema ou a proposta.
2. Faça fork e crie um branch.
3. Assine cada commit com `git commit -s` (Developer Certificate of Origin, <https://developercertificate.org/>). Ao assinar, você declara ter o direito de contribuir e aceita as licenças de [LICENSING.md](LICENSING.md).
4. Abra um Pull Request indicando o tipo de mudança (ver tabela em GOVERNANCE.md).

## Requisitos por tipo de PR

| Tipo | Requisitos |
|---|---|
| Código do núcleo | Testes passando (`cd nucleo && python -m pytest -q`); sem mudança de resultado nos fixtures, ou justificativa explícita |
| Nova skill ou mudança de skill | `skill.yaml` completo conforme [padrão de manifesto](docs/manifesto-skill.md); resultado no conjunto de avaliação |
| Mudança metodológica | ADR no modelo [0000](especificacoes/adr/0000-modelo.md); análise de sensibilidade; relatório de neutralidade antes e depois |

## Declaração de interesses

Quem contribui com metodologia declara no PR qualquer vínculo com partido, mandato ou gabinete.

## Conduta na comunidade

Discussões são públicas, técnicas e respeitosas. Ataques pessoais e propaganda partidária levam ao bloqueio do participante.
