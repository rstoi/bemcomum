# ADR-0002: IA confinada à extração; cálculo determinístico e reprodutível

- **Status:** proposta
- **Data:** 2026-12-08
- **Decisores:** conselho metodológico (a constituir); proposta do mantenedor

## Contexto

O v0.1 descrevia a inteligência como "autoaprimorável". Modelos de linguagem não são determinísticos e mudam de versão; um sistema que muda sozinho impede reproduzir um resultado passado. O art. 20 da LGPD garante revisão de decisões automatizadas que definem perfil. O AI Act europeu (Anexo III, 8(b)) classifica como alto risco sistemas destinados a influenciar eleições — referência de boas práticas, ainda que não aplicável no Brasil.

## Decisão

1. O cálculo de indicadores, dimensões e selo é determinístico e implementado em `nucleo/`.
2. LLMs só extraem campos de documentos ou classificam texto em rubrica, com saída em esquema validado; modelo, versão, prompt, parâmetros e hash da entrada são gravados com a saída, e a saída fica em cache.
3. Nenhum resultado desfavorável ou indeterminado é publicado sem revisão humana registrada.
4. "Autoaprimoramento" ocorre apenas por PR: a mudança roda no conjunto de avaliação público e é aprovada pelo conselho; mudança metodológica gera nova versão e nunca sobrescreve perfis publicados.
5. Cada evidência registra URL, data de coleta e SHA-256 do conteúdo. Lotes publicados são assinados e registrados em log somente-anexa.

## Consequências

- O custo de chamadas a modelos cai (cache), e o perfil de qualquer data pode ser recalculado.
- Exige conjunto de avaliação mantido por skill e revisores humanos com rubrica.
