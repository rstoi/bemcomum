# Governança

Este documento define quem decide o quê. Vale de forma transitória até a constituição da entidade jurídica (Fase 0 do [roadmap](especificacoes/roadmap.md)); depois, é incorporado ao estatuto.

## Órgãos

| Órgão | Composição | Decide | Transparência |
|---|---|---|---|
| Assembleia da entidade | Associados | Estatuto, orçamento, eleição do conselho metodológico, política de financiamento (ADR-0003) | Atas públicas |
| Conselho metodológico | 5 a 7 membros: ciência política, estatística, direito público/eleitoral, jornalismo de dados, controle externo; mandatos de 2 anos, escalonados | Indicadores, limiares, versões metodológicas, ADRs de metodologia, resultado da auditoria de neutralidade | Atas e votos nominais publicados |
| Comitê recursal | 3 membros, nenhum do conselho metodológico | Contestações de perfis e de decisões de não renovação | Decisões publicadas com fundamentação |
| Mantenedores técnicos | Definidos em `CODEOWNERS` | Revisão e merge de código que não altera metodologia | Histórico do Git |

## Impedimentos

Não podem integrar o conselho metodológico nem o comitê recursal:

- filiados a partido político, candidatos e ocupantes de mandato eletivo;
- servidores comissionados de gabinete parlamentar ou de liderança partidária;
- quem esteve em qualquer das situações acima nos 2 anos anteriores.

Todos os membros e mantenedores publicam declaração de interesses, atualizada anualmente. O fundador não integra o conselho metodológico.

## Tipos de mudança e quem aprova

| Mudança | Exemplo | Aprovação |
|---|---|---|
| Correção de código sem efeito em resultado | Refatoração, testes, documentação | 1 mantenedor |
| Mudança em coleta ou extração | Nova fonte, novo prompt, nova versão de modelo | 2 mantenedores + avaliação no conjunto de teste da skill |
| Mudança metodológica | Indicador, peso, limiar, rubrica | Conselho metodológico, por maioria, com ADR; nova versão metodológica |
| Mudança no Código de Conduta | Compromisso novo ou alterado | Conselho metodológico + consulta pública de 30 dias |

## Período eleitoral

Mudanças metodológicas ficam suspensas de 1º de julho do ano eleitoral até a diplomação, salvo correção de erro material, que é publicada com justificativa.

## Conflitos

Divergências entre mantenedores sobem ao conselho metodológico; divergências sobre resultado individual seguem a [política de contestação](especificacoes/politica-contestacao.md).
