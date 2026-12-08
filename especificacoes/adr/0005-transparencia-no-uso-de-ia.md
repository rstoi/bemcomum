# ADR-0005: Dimensão D4 — transparência no uso de inteligência artificial

- **Status:** proposta
- **Data:** 2026-12-08
- **Decisores:** conselho metodológico (a constituir); proposta do mantenedor

## Contexto

Gabinetes e partidos passaram a usar IA para redigir proposições, analisar dados, atender cidadãos e produzir conteúdo de campanha. O TSE exige rotulagem de conteúdo sintético na propaganda eleitoral (Res. 23.610/2019, alterada pelas Res. 23.732/2024 e 23.755/2026), e o PL 2.338/2023 tramita com obrigações de transparência para sistemas de IA. Não há hoje medida pública de quanto cada mandato é transparente sobre esse uso.

Dois desenhos eram possíveis: pontuar a **adoção** de IA ou pontuar a **transparência** sobre o uso. O primeiro mede uma escolha de gestão, favorece quem tem mais recursos e cria conflito de interesse, porque a própria plataforma usa IA (ver ADR-0001 e a retirada do item 4 do Código v0.1). O segundo mede um dever de prestação de contas, aplicável a quem usa muito, pouco ou nada.

## Decisão

1. Criar a dimensão **D4 — Transparência no uso de IA**, com indicadores que medem declaração, rotulagem e consistência das informações, nunca a quantidade de uso.
2. Declarar "não utilizei IA" cumpre o compromisso tanto quanto declarar o uso.
3. Detecção automática de conteúdo sintético **não** gera resultado desfavorável: apenas abre verificação humana. Só conta como descumprimento o caso confirmado por revisor.
4. D4 é **informativa** no piloto de 2027 e passa a compor o selo quando o conselho fixar seu limiar, após análise de sensibilidade.
5. A plataforma mantém, separado do perfil, um **Observatório de uso de IA**: estatísticas descritivas (ferramentas, finalidades, gasto declarado), sem nota nem ranking.

## Alternativas consideradas

| Alternativa | Ganho | Custo |
|---|---|---|
| Pontuar adoção de IA | Incentiva modernização | Viés a favor de gabinetes com mais recursos; conflito de interesse; juízo de mérito |
| Pontuar transparência sobre o uso (escolhida) | Neutra, verificável, alinhada a TSE e PL 2.338 | Depende de autodeclaração, mitigada por cruzamento com gastos e verificação amostral |
| Não medir IA | Simplicidade | Ignora um risco crescente à integridade da informação pública |

## Consequências

- Código de Conduta ganha os compromissos 8 a 10 (v0.3).
- Núcleo de cálculo ganha a dimensão D4 e o módulo `ia.py` (registro, consistência com gastos, observatório).
- Novo agente: Monitor de transparência em IA (ver `agentes/`).
- Partidos terão indicadores próprios de IA no instrumento partidário.
