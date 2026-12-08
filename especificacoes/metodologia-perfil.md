# Metodologia do perfil de conduta e do selo

**Versão metodológica:** `2026.12-proposta` · Status: proposta para o conselho metodológico.

Estrutura segundo o *Handbook on Constructing Composite Indicators* (OCDE/JRC, 2008): quadro teórico → seleção de indicadores → tratamento de dados ausentes → normalização → ponderação e agregação → incerteza e sensibilidade → publicação com decomposição.

## 1. Conceito medido

**Conduta procedimental de prestação de contas:** o grau em que um representante torna verificáveis seus atos (votos, proposições, uso de recursos) e responde por eles. Não se mede o conteúdo ou o mérito desses atos.

## 2. Dimensões e indicadores

| Dimensão | Indicador | Numerador | Denominador | Fonte |
|---|---|---|---|---|
| D1 Transparência ativa | `d1_justificativa_prazo` | Votações nominais com justificativa publicada em ≤ 7 dias | Votações nominais em plenário com presença do parlamentar | API Câmara (`/votacoes`, `/votacoes/{id}/votos`) + registro do aderente |
| D1 | `d1_justificativa_qualidade` | Justificativas da amostra aprovadas na rubrica | Justificativas sorteadas | Revisão humana |
| D1 | `d1_nota_evidencia` | PLs de autoria com nota de evidência completa | PLs de autoria apresentados | API Câmara (`/proposicoes`) + registro do aderente |
| D2 Rastreabilidade | `d2_emendas_rastreaveis` | Emendas com objeto, beneficiário, valor, plano de trabalho e identificador em ≤ 30 dias | Emendas individuais indicadas | Portal da Transparência, Transferegov |
| D2 | `d2_ceap_documentada` | Despesas CEAP com documento fiscal válido | Despesas CEAP | API Câmara (`/deputados/{id}/despesas`) |
| D3 Integridade | `d3_agenda` | Semanas com agenda publicada | Semanas de sessão legislativa | Registro do aderente |
| D3 | `d3_declaracao_interesses` | 1 se declaração anual vigente | 1 | Registro do aderente |
| D3 | `d3_identidade_contas` | 1 se identidade verificada e contas TSE regulares | 1 | gov.br/ICP-Brasil; TSE |
| D3 | `d3_resposta_pedidos` | Pedidos respondidos em ≤ 15 dias úteis | Pedidos enviados | Registro da plataforma |

Todo indicador é uma **proporção de eventos elegíveis** em [0, 1], com numerador e denominador publicados. Não há normalização adicional.

## 3. Dados ausentes

- Denominador zero (nenhum evento elegível) → indicador **não aplicável**, excluído da média da dimensão.
- Dimensão sem nenhum indicador aplicável → dimensão **indeterminada**.
- Nunca se imputa valor.

## 4. Agregação

- Janela móvel de 12 meses. Dados atualizados diariamente; perfil publicado mensalmente.
- Dimensão = média simples dos indicadores aplicáveis (pesos iguais). Pesos alternativos só após análise de sensibilidade aprovada em ADR.
- **Selo (regra não compensatória):**

```
Selo_i = 1  se  D1_i ≥ τ1  e  D2_i ≥ τ2  e  D3_i ≥ τ3
```

## 5. Incerteza

- Cada dimensão é publicada com intervalo de 90% por *bootstrap* sobre os eventos elegíveis (2.000 reamostragens, semente fixa registrada).
- Se o intervalo de alguma dimensão contém o limiar, o resultado é **indeterminado** e segue para revisão humana.

## 6. Auditoria de neutralidade (pré-publicação obrigatória)

Para cada dimensão: média por partido e por posição governo/oposição, diferença máxima entre grupos e correlação com o número de eventos elegíveis. O relatório é publicado com cada ciclo. Diferenças acima de 0,15 entre grupos com n ≥ 5 obrigam exame do conselho, que decide e registra em ata se o indicador favorece estruturalmente algum grupo.

## 7. Defesa contra manipulação

- Rubrica pública de qualidade das justificativas: (a) identifica a matéria votada; (b) expõe razão específica ao voto; (c) cita ao menos uma fonte verificável.
- Amostra aleatória mensal de 10% das justificativas e emendas (mínimo 5 por aderente) para revisão humana dupla-cega. A regra de sorteio e a semente são publicadas após o sorteio.
- Informação publicada pelo aderente divergente da fonte oficial anula o evento e gera pedido de esclarecimento.

## 8. Partidos

Instrumento separado (a especificar em ADR): prestação de contas anual partidária, critérios publicados de distribuição de recursos entre candidaturas e proporção da bancada com selo.

## 9. Reprodutibilidade

Cada perfil publicado registra: versão metodológica, commit do código, hash de cada evidência, data de corte e semente do bootstrap. A implementação de referência está em [`nucleo/`](../nucleo/).
