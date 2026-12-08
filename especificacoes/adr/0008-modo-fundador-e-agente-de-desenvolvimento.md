# ADR-0008: Modo fundador e Agente de Desenvolvimento Organizacional (ADO)

- **Status:** proposta, em consulta pública por 15 dias
- **Data:** 2026-12-08
- **Decisores:** fundador

## Contexto

O plano original dependia de um conselho, de revisores e de uma entidade jurídica antes de operar. O projeto precisa funcionar com uma pessoa, o fundador, e o squad de agentes, e acolher outras pessoas quando chegarem, sem redesenho. Ver o [documento fundacional](../documento-fundacional.md), seções 15 a 17.

## Decisão

1. **Modo fundador.** Onde a documentação menciona o conselho, enquanto ele não existir, decide o fundador, com quatro salvaguardas: consulta pública de 15 dias para mudanças de alto risco; registro público do motivo em ADR; teste automático de neutralidade obrigatório; declaração pública semestral de conflitos de interesse.
2. **Rigor acima de volume.** Nenhum resultado desfavorável a um ator é publicado sem revisão humana. Sem revisor disponível, o caso fica "em revisão". O escopo se ajusta à capacidade de revisão.
3. **Gatilhos objetivos** para o modo ampliado: conselho com cinco conselheiros aprovados e composição equilibrada; dupla revisão com dois revisores calibrados; associação sem fins lucrativos na primeira doação ou contrato.
4. **Agente 19, Desenvolvimento organizacional (ADO).** Mantém a coerência entre propósito, proposição de valor, modelo de negócio, métricas, estratégia, tática e operação; cria, desenvolve, promove e aposenta agentes; publica tudo o que faz.
5. **Classes de mudança.** A (baixo risco): merge automático após CI verde. B (risco moderado): merge após 48 horas sem objeção. C (alto risco): aprovação explícita de pessoa.
6. **Portões humanos.** O ADO nunca, sozinho: altera propósito, código de conduta, metodologia, limiares ou pesos; publica ou altera avaliação de ator; gasta ou compromete recursos; cria agente N3 ou com acesso a dados pessoais; desliga auditoria, logs, boletim ou monitoramento.
7. **Transparência.** Cada ato do ADO gera registro público com motivo, dados usados e forma de reverter. Boletim semanal automático em /evolucao. Monitor independente dispara alarme se o boletim não sair.

## Alternativas consideradas

| Alternativa | Ganho | Custo |
|---|---|---|
| Esperar o conselho para operar | Legitimidade coletiva desde o início | Paralisa o projeto por prazo indeterminado |
| Modo fundador com salvaguardas públicas (escolhida) | Opera já, com decisões auditáveis | Decisões estruturais mais lentas; legitimidade apoiada em transparência |
| Autonomia total do ADO | Velocidade máxima | Concentra poder num agente; incompatível com a tese de transparência |

## Consequências

- `agentes/squad.yaml` ganha o agente 19.
- `GOVERNANCE.md` passa a valer com a leitura do modo fundador até a instalação do conselho.
- A página Participe publica a escada de participação e a chamada permanente.
