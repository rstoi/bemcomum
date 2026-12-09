# Observatório de instituições

Sonda diária, somente leitura, dos canais digitais públicos de 57 instituições: o Poder Executivo federal, os 27 Executivos estaduais (incluindo o Distrito Federal), a Câmara dos Deputados, o Senado Federal e os 27 Legislativos estaduais (incluindo a Câmara Legislativa do DF). Decisão em [ADR-0009](../especificacoes/adr/0009-observatorio-de-instituicoes.md).

| Arquivo | Conteúdo |
| --- | --- |
| `instituicoes.json` | Catálogo das instituições e dos canais sondados |
| `../nucleo/bemcomum/observatorio.py` | Sonda, agregação e validação do catálogo |
| `../scripts/observatorio.py` | Execução diária |
| `../.github/workflows/observatorio.yml` | Agendamento às 03h17 de Brasília |

## O que é medido

| Medida | Definição |
| --- | --- |
| Disponibilidade | Proporção de canais que responderam com status 2xx ou 3xx |
| Latência | Mediana do tempo de resposta, em milissegundos |
| Segurança de transporte | Canais com HTTPS e cabeçalho HSTS |
| Dados abertos | Existência de portal de dados abertos ou API respondendo |
| Frescor | Dias entre o registro mais recente da API e a data da sonda |

## Regras

- Uma requisição por canal por dia, com pausa entre requisições e identificação do agente no cabeçalho `User-Agent`.
- `robots.txt` é respeitado; canal bloqueado fica registrado como não sondado.
- Nenhum dado pessoal é coletado. A unidade observada é a instituição.
- Resultados ficam no branch `observatorio-dados`, sem publicação no site. Publicação exige metodologia aprovada em consulta pública e revisão humana (ADR-0008).
- Endereços estaduais com `"confirmado": false` foram inferidos de padrões de domínio e são corrigidos após a primeira execução.

## Limitação conhecida: ponto de origem

A sonda roda em servidores do GitHub fora do Brasil. Parte dos portais estaduais restringe ou degrada acesso internacional, o que aparece como tempo esgotado ou falha de rede sem indicar indisponibilidade para o cidadão brasileiro. Por isso cada falha recebe uma categoria (`dns`, `tls`, `tempo_esgotado`, `rede`, `http`) e falhas de rota têm segunda tentativa. Indicadores de disponibilidade só serão interpretados depois que a sonda rodar também a partir de um ponto no Brasil.
