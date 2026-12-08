# Skill: Perfil de conduta e selo

Calcula, para cada aderente, as dimensões D1 (transparência ativa), D2 (rastreabilidade de recursos) e D3 (integridade e prestação de contas) como médias de proporções de eventos elegíveis, com intervalo de 90% por bootstrap, e aplica a regra não compensatória do selo.

- Metodologia: [especificacoes/metodologia-perfil.md](../../especificacoes/metodologia-perfil.md)
- Implementação de referência: [`nucleo/`](../../nucleo/)
- Manifesto: [skill.yaml](skill.yaml)

Mudanças em relação à v0.1: o score único 0–100 com limiar 75 foi substituído por perfil de três dimensões com limiar por dimensão; atualização diária dos dados com publicação mensal; resultado indeterminado quando a incerteza cruza o limiar.
