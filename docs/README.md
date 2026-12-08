# Documentação

| Documento | Conteúdo |
|---|---|
| [Padrão de manifesto de skill](manifesto-skill.md) | Campos obrigatórios do `skill.yaml` e regras de avaliação |
| [CONTRIBUTING](../CONTRIBUTING.md) | Fluxo de contribuição, DCO, requisitos por tipo de PR |
| [GOVERNANCE](../GOVERNANCE.md) | Órgãos, impedimentos, aprovação de mudanças |

## Propor uma skill

1. Copie `skills/_modelo/` para `skills/<nome-da-skill>/`.
2. Preencha `skill.yaml` e `README.md`.
3. Inclua esquemas em `schemas/` e conjunto de avaliação em `avaliacao/` quando a skill extrair ou calcular.
4. Abra PR conforme [CONTRIBUTING](../CONTRIBUTING.md).
