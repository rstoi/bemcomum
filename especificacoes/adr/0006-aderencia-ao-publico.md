# ADR-0006: Métrica de aderência ao público

- **Status:** proposta, em consulta pública por 15 dias
- **Data:** 2026-12-08
- **Decisores:** fundador, no modo fundador (ADR-0008); conselho, quando instalado

## Contexto

O público adota cada nova tecnologia antes das instituições: 90,5% da população de 10 anos ou mais usa internet (IBGE, PNAD Contínua 2025), 65% dos internautas acessam a rede só pelo celular e 32% já usam IA generativa (Cetic.br, TIC Domicílios 2025). Um mandato que presta contas apenas em canais pouco usados cumpre a regra formal e não chega ao eleitor. Ver o [documento fundacional](../documento-fundacional.md), seções 4 e 8.

## Decisão

1. Criar a métrica **aderência ao público** (A), que pondera cada canal de prestação de contas pela parcela da população que o usa diariamente:

   A = Σ w_c · p_c / Σ w_c

   em que w_c é a parcela da população que usa o canal c (TIC Domicílios, edição mais recente) e p_c vale 1 quando o mandato presta contas nesse canal com a periodicidade mínima.
2. Canais sem internet entram com peso mínimo garantido, para não penalizar quem atende a população desconectada.
3. A métrica avalia canal, formato e periodicidade. Nunca mede audiência, seguidores ou engajamento.
4. A aderência é **informativa** e não compõe o selo até o conselho fixar pesos e limiar.

## Alternativas consideradas

| Alternativa | Ganho | Custo |
|---|---|---|
| Medir alcance (seguidores, visualizações) | Fácil de coletar | Confunde popularidade com transparência; favorece quem tem mais recursos |
| Ponderar canais pelo uso do público (escolhida) | Liga a prestação de contas aos hábitos reais do eleitor | Depende de pesquisa externa atualizada a cada ano |
| Não medir canais | Simplicidade | Ignora que a transparência precisa chegar ao público |

## Consequências

- O selo passa a ter um indicador de acesso, além de indicadores de conteúdo.
- Os pesos mudam quando a pesquisa de referência muda; cada atualização é registrada com data e fonte.
