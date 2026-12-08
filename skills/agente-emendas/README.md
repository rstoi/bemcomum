# Skill: Rastreabilidade de emendas

Verifica, para cada emenda individual do aderente, se objeto, beneficiário, valor, plano de trabalho e identificador estão publicados em até 30 dias da indicação. Alimenta `d2_emendas_rastreaveis`.

Contexto: o STF, na ADPF 854, e a Lei Complementar 210/2024 exigem transparência e rastreabilidade de ponta a ponta das emendas; o identificador único em definição será adotado como chave primária.

- O modelo de linguagem só extrai campos de planos de trabalho em PDF; a regra "rastreável / não rastreável" é determinística.
- Manifesto: [skill.yaml](skill.yaml)

Mudança em relação à v0.1: a estimativa de "impacto em renda e qualidade de vida" foi retirada. Exige avaliação causal que a plataforma não tem como produzir com rigor em escala e introduz juízo de mérito (ADR-0001).
