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
