# Skill: Integração TSE

Coleta dados oficiais do TSE (candidaturas, resultados, prestação de contas) e os entrega normalizados, cada registro com URL de origem, data de coleta e SHA-256 do arquivo. Alimenta a verificação de mandato e o indicador `d3_identidade_contas`.

- Manifesto: [skill.yaml](skill.yaml)
- Determinística (sem modelo de linguagem).
- Usa `nucleo.proveniencia.Evidencia` para registrar a origem de cada dado.

Status: especificação v0.2; implementação na Fase 1.
