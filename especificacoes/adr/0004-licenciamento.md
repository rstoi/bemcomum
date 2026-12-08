# ADR-0004: Licenças por tipo de conteúdo e proteção da marca do selo

- **Status:** proposta
- **Data:** 2026-12-08
- **Decisores:** mantenedor; ratificação pela entidade

## Contexto

O repositório usava MIT para todo o conteúdo. A licença MIT cobre software e não trata de bases de dados, textos normativos nem marcas. Sem proteção de marca, qualquer pessoa pode copiar o selo do repositório e exibi-lo em propaganda.

## Decisão

| Conteúdo | Licença |
|---|---|
| Código (`nucleo/`, `plataforma/`, código em `skills/`) | MIT |
| Dados e perfis publicados | CC BY 4.0 |
| Especificações, metodologia, código de conduta, documentação | CC BY-SA 4.0 |
| Nome e marca do selo | Não licenciados; uso regido pelo [regulamento](../regulamento-uso-selo.md); registro no INPI a requerer pela entidade |

## Consequências

`LICENSING.md` passa a indicar a licença de cada pasta. Contribuições aceitam essas licenças via DCO.
