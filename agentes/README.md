# Squad de agentes

A plataforma é operada por 19 agentes e um orquestrador, cobrindo todas as funções. Agentes coletam, extraem, calculam, preparam, comunicam e acompanham a qualidade; pessoas decidem resultados desfavoráveis, metodologia e publicações. A definição completa, com nível de autonomia, gatilho, métrica e limites de cada agente, está em [`squad.yaml`](squad.yaml).

## Agentes por função

| Função | Agentes | Usa IA | Nível máximo |
| --- | --- | --- | --- |
| Direção | 19 Desenvolvimento organizacional (ADO) | Sim | N2, com portões humanos ([ADR-0008](../especificacoes/adr/0008-modo-fundador-e-agente-de-desenvolvimento.md)) |
| Orquestração | 0 Orquestrador | Não | N2 |
| Dados | 1 Coletor · 2 Extrator documental · 3 Conciliador | Só o Extrator, sem ferramentas | N2 |
| Análise | 4 Calculador · 5 Auditor de qualidade e neutralidade · 6 Preparador de revisão | Resumos e dossiês | N2 |
| Transparência no uso de IA | 12 Monitor de transparência em IA · 13 Observatório de uso de IA | Extração e triagem | N1 |
| Relacionamento | 7 Relacionamento com aderentes · 8 Atendimento público · 9 Publicador | Modelos aprovados | N3 com token humano |
| Conteúdo | 14 Editor de linguagem simples | Sim | N1 |
| Conformidade | 10 Guardião de conformidade | Triagem | N1 |
| Governança e finanças | 15 Secretaria do conselho · 16 Transparência financeira | Rascunhos | N1 |
| Engenharia aberta | 11 Engenharia e confiabilidade · 17 Comunidade e contribuições · 18 Avaliador de agentes | Sim | N2 |

## Níveis de autonomia

| Nível | Pode |
| --- | --- |
| N0 | Ler fontes e registros |
| N1 | Produzir rascunho que só vale após aprovação humana |
| N2 | Executar ação interna reversível: gravar dado versionado, abrir PR, enviar mensagem de modelo aprovado |
| N3 | Efeito externo: publicar ou alterar selo, somente com token de aprovação humana |

## Como a transparência no uso de IA é apurada

O Monitor de transparência em IA alimenta a dimensão D4 ([ADR-0005](../especificacoes/adr/0005-transparencia-no-uso-de-ia.md)):

| Indicador | O que o agente faz | Quem decide descumprimento |
| --- | --- | --- |
| Política de uso de IA | Verifica existência, atualidade e itens mínimos da política do mandato | Regra automática; revisor em caso de dúvida |
| Declaração em proposições | Confere se cada PL de autoria tem declaração, inclusive "sem uso de IA" | Regra automática |
| Consistência com gastos | Cruza despesas da cota com a lista pública de fornecedores de IA e com o registro do mandato | Regra automática; revisor confirma o fornecedor |
| Rotulagem de conteúdo sintético | Amostra os canais oficiais; detector apenas sinaliza suspeitas | **Somente revisor humano** |

Para partidos, o mesmo agente confere a política partidária de IA, a rotulagem na propaganda e as despesas com IA na prestação de contas anual. O Observatório publica estatísticas descritivas, sem nota nem ranking: uso maior ou menor de IA não melhora nem piora o perfil.

## Salvaguardas comuns a todos os agentes

- Conta de serviço própria e permissões mínimas por agente.
- Modelo e prompt com versão fixada; troca exige avaliação pelo Avaliador de agentes e aprovação de dois mantenedores.
- Conteúdo externo (páginas, PDFs, mensagens) é tratado como dado, nunca como instrução.
- Log somente-anexa de cada ação, com custo.
- Interrupção imediata por qualquer conselheiro ou mantenedor.
