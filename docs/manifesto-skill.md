# Padrão de manifesto de skill (`skill.yaml`)

Toda skill tem uma pasta `skills/<nome>/` com `skill.yaml` (manifesto) e `README.md` (explicação). O padrão segue a lógica de *Model Cards* (Mitchell et al., 2019) e *Datasheets for Datasets* (Gebru et al., 2021): quem audita precisa saber o que entra, o que sai, como foi avaliado e onde a skill falha.

## Campos obrigatórios

| Campo | Conteúdo |
|---|---|
| `nome`, `versao` | Identificador e versão semântica |
| `descricao` | Uma frase sobre o que a skill produz |
| `camada` | `coleta`, `extracao`, `calculo` ou `verificacao` |
| `afeta_perfil` | `true` se a saída alimenta indicador de pessoa; nesse caso, `revisao_humana` é obrigatório |
| `entradas`, `saidas` | Caminho do JSON Schema versionado de cada uma |
| `fontes` | Endpoints oficiais, frequência de coleta, licença do dado |
| `modelo` | `null` se determinística; senão provedor, modelo e versão fixados, caminho do prompt versionado, parâmetros |
| `avaliacao` | Conjunto de teste, métrica, resultado da versão vigente, limiar mínimo para merge |
| `limitacoes` | Casos conhecidos de erro ou não aplicação |
| `revisao_humana` | Quando ocorre e quem revisa |
| `responsaveis` | Mantenedores |
| `licenca` | Do código da skill |

Modelo pronto: [`skills/_modelo/skill.yaml`](../skills/_modelo/skill.yaml).

## Regras

- Skill com `modelo` diferente de `null` grava, para cada saída, o hash da entrada, a versão do modelo e o hash do prompt (ADR-0002).
- Skill com `afeta_perfil: true` não entra em produção sem resultado de avaliação acima do limiar declarado.
- Mudança de `modelo` ou de prompt é mudança de extração: exige 2 mantenedores e nova rodada de avaliação (GOVERNANCE.md).
