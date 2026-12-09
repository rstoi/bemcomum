# ADR-0009: Observatório de instituições

- **Status:** proposta, em consulta pública por 15 dias
- **Data:** 2026-12-09
- **Decisores:** fundador (modo fundador, ADR-0008)

## Contexto

O selo depende de adesão voluntária de parlamentares. Para medir adesão tecnológica (ADR-0007) e comparar atuação tradicional e atuação com IA (documento fundacional, seção 11), o projeto precisa de uma linha de base que não dependa dessa adesão. Coletar dados sobre parlamentares que não aderiram criaria risco de percepção de vigilância, tensão com a neutralidade e tratamento de dados pessoais sensíveis, como filiação partidária (LGPD, art. 11).

## Decisão

1. **Unidade observada: a instituição.** O observatório mede canais digitais públicos de instituições, nunca de pessoas. Parlamentares entram apenas pelo selo, com os dados que autorizam.
2. **Escopo inicial: 57 instituições.** Poder Executivo federal; 27 Executivos estaduais, incluindo o Distrito Federal; Câmara dos Deputados; Senado Federal; 27 Legislativos estaduais, incluindo a Câmara Legislativa do DF.
3. **Medidas.** Disponibilidade, latência, HTTPS com HSTS, existência de dados abertos ou API e frescor dos dados. Medidas adicionais (votações nominais, pauta antecipada, prazos da LAI, política de uso de IA) entram por novo ADR.
4. **Coleta silenciosa e respeitosa.** Execução automática diária, uma requisição por canal, agente identificado, `robots.txt` respeitado, nenhum contato com as instituições.
5. **Sem publicação por ora.** Os registros ficam no branch `observatorio-dados` do repositório. A existência, o código e a metodologia do observatório são públicos; resultados por instituição só são publicados após consulta pública da metodologia e revisão humana. Quando publicados, cada instituição aparece em relação à própria evolução; ranking só com metodologia aprovada.
6. **Linha de base externa.** Resultados públicos do Programa Nacional de Transparência Pública (Atricon e tribunais de contas) e do Índice de Transparência e Governança Pública (Transparência Internacional – Brasil) entram como referência, sem duplicar suas avaliações anuais.

## Alternativas consideradas

| Alternativa | Ganho | Custo |
|---|---|---|
| Recenso de todos os mandatos | Comparação individual direta | Percepção de vigilância; dados pessoais sensíveis; tensão com adesão voluntária |
| Observatório de instituições (escolhida) | Neutro, sem dados pessoais, amostra ampla para comparação | Não informa a atuação individual de cada parlamentar |
| Esperar adesões para medir | Nenhum risco de percepção | Sem linha de base; estudo comparativo inviável |

## Consequências

- O estudo comparativo ganha unidades de análise institucionais (57 agora; milhares quando os municípios entrarem), com maior poder estatístico.
- O agente 2 (Coletor) executa a sonda; o agente 11 (Guardião de conformidade) aprova novas fontes e medidas; o agente 6 (Auditor) verifica cobertura igual entre unidades da federação; o agente 19 (ADO) informa no boletim semanal o volume coletado, nunca resultados por instituição.
- Próximas fases: Legislativos e Executivos municipais das capitais; depois os demais municípios via diários oficiais.

## Revisão

Reavaliar ao fim da consulta pública e após 90 dias de coleta.
