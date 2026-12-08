# Relatório de Impacto à Proteção de Dados Pessoais — esboço

Status: rascunho técnico. Deve ser revisado por profissional de proteção de dados antes da Fase 1.

## 1. Controlador e encarregado

A definir com a constituição da entidade. Até lá, nenhum dado pessoal de aderente é coletado.

## 2. Tratamentos

| Tratamento | Titulares | Dados | Finalidade | Base legal (LGPD) | Retenção |
|---|---|---|---|---|---|
| Camada descritiva | Parlamentares em exercício | Nome parlamentar, partido, UF, votos, proposições, despesas CEAP, emendas | Transparência sobre exercício de mandato | Art. 7º, IX (legítimo interesse), observado o art. 7º, §§ 3º e 7º (finalidade, boa-fé e interesse público da divulgação original) | Enquanto houver interesse público; histórico versionado |
| Adesão e perfil | Aderentes | Os acima + página de justificativas, agenda, declaração de interesses | Mensurar compromissos assumidos | Art. 7º, I (consentimento item a item, revogável) | Até a revogação + período de contestação; fato da saída permanece |
| Verificação de identidade | Aderentes; representantes de partidos | CPF, nível gov.br, certificado ICP-Brasil | Garantir que quem adere é o titular do mandato | Art. 7º, I e IX | CPF armazenado com criptografia, nunca publicado; descartado ao fim da adesão |
| Revisão e contestação | Aderentes; revisores | Manifestações, decisões | Contraditório e revisão do art. 20 | Art. 7º, VI (exercício regular de direitos) | 5 anos |

## 3. Riscos e medidas

| Risco | Medida |
|---|---|
| Perfilamento automatizado com dano reputacional | Revisão humana obrigatória para resultado desfavorável; notificação prévia; linguagem factual |
| Exposição de CPF ou dados de verificação | Logs públicos registram só data, nível e fontes consultadas; CPF cifrado em repouso |
| Uso secundário dos dados por terceiros | Licença CC BY exige atribuição; publicação apenas de dados já públicos ou consentidos |
| Erro de extração por IA | Revisão por amostra; concordância mínima medida; correção em 2 dias úteis |
| Dados sensíveis (art. 11) em justificativas ou agenda | Filtro na ingestão; exclusão quando não necessários à finalidade |

## 4. Direitos dos titulares

Acesso, correção, revogação do consentimento e revisão (art. 18 e art. 20) por canal próprio, com resposta em até 15 dias.
