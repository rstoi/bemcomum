# ADR-0007: Índice de Adesão Tecnológica (IAT) dos atores públicos

- **Status:** proposta, em consulta pública por 15 dias
- **Data:** 2026-12-08
- **Decisores:** fundador, no modo fundador (ADR-0008); conselho, quando instalado

## Contexto

O público adota as ondas tecnológicas (processadores, software, internet, redes e mensageiros, IA) antes dos mandatos, partidos e órgãos. A TIC Governo 2025 registra IA em 59% dos órgãos federais e estaduais, mas na esfera federal 65% usam IA generativa em processos internos e só 29% em serviços ao cidadão. Falta uma medida comparável de quanto cada ator acompanha o público. Ver o [documento fundacional](../documento-fundacional.md), seção 10.

## Decisão

1. Criar o **IAT**, que dá a cada ator uma nota de maturidade de 0 a 4 em cada onda, com indicadores observáveis em material público:

   IAT_a = Σ b_o · (n_a,o / 4) / Σ b_o

   em que n_a,o é o nível do ator a na onda o e b_o é a parcela do público que já adotou o hábito daquela onda.
2. Medir também o **atraso de adoção**, em anos, entre a adoção pela maioria do público e o nível 2 do ator.
3. Para mandatos, o IAT apoia as dimensões D1 a D4. Para partidos e órgãos, é **somente informativo** e nunca gera selo.
4. Salvaguardas: só material público; mesma regra e mesma data de corte para todos; nota abaixo de 2 passa por revisão humana antes de publicar; nenhum ranking por partido no lançamento; direito de contestação com prova.

## Alternativas consideradas

| Alternativa | Ganho | Custo |
|---|---|---|
| Ranking de partidos por tecnologia | Comunicação simples | Risco de parcialidade percebida; incentivo a disputa de imagem |
| Índice ponderado pela adoção do público (escolhido) | Reconhece primeiro quem acompanha o que a maioria já faz | Exige atualização anual dos pesos |
| Medir só mandatos aderentes | Escopo menor | Perde a referência comparativa de partidos e órgãos |

## Consequências

- O piloto de 2027 usa 30 mandatos voluntários e um órgão por esfera.
- Resultados comparativos só são publicados após validação de pesos e escala.
