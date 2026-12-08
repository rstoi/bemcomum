# Skill: Verificação de identidade

Confirma que quem adere é o titular do mandato (pessoa natural) ou o representante legal do partido.

- Pessoa natural: conta gov.br nível ouro ou certificado ICP-Brasil; cruzamento com candidatos eleitos (TSE); prova de cargo pela API da casa legislativa.
- Partido: CNPJ, estatuto vigente e ato de nomeação do representante.
- Qualquer divergência bloqueia a adesão até conferência manual.

**Minimização (mudança em relação à v0.1):** o log público registra apenas data, nível e fontes consultadas. CPF, número de certificado e conteúdo das consultas nunca são publicados; o CPF é cifrado em repouso e descartado ao fim da adesão (ver [RIPD](../../especificacoes/ripd-esboco.md)).

Manifesto: [skill.yaml](skill.yaml)
