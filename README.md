# Inteligência para o Bem Comum

Plataforma pública, apartidária e de código aberto que acompanha compromissos **verificáveis** de transparência, rastreabilidade de recursos e prestação de contas assumidos voluntariamente por parlamentares e partidos. Cada resultado aponta para o documento oficial que o sustenta e pode ser reproduzido por qualquer pessoa a partir deste repositório.

**Repositório:** [github.com/rstoi/bemcomum](https://github.com/rstoi/bemcomum) (transferência para organização da entidade prevista no [roadmap](especificacoes/roadmap.md)).

## Problema

Dados sobre votações, emendas, cota parlamentar e prestação de contas são públicos, mas dispersos, pouco comparáveis e difíceis de ligar à conduta de cada representante. Rankings existentes misturam esses dados com juízos de mérito sobre políticas, o que compromete sua aceitação por todos os campos políticos.

## O que a plataforma faz

1. **Camada descritiva** (para todos os parlamentares): reúne dados oficiais com proveniência — fonte, data de coleta, hash do documento.
2. **Camada de compromissos** (para aderentes): mede o cumprimento do [Código de Conduta](especificacoes/codigo-de-conduta.md) em três dimensões procedimentais e concede o **selo anual** por regra não compensatória.
3. **Contestação**: todo resultado desfavorável passa por revisão humana e pode ser contestado antes da publicação.

## O que a plataforma não faz (não-objetivos)

- Não avalia o mérito de votos, projetos ou políticas públicas.
- Não recomenda voto, candidato ou partido.
- Não recebe recursos de pessoas avaliadas, partidos ou órgãos de governo.
- Não publica dados pessoais além do necessário (CPF nunca é publicado).

## Princípios

- **Reprodutibilidade:** cálculo determinístico; qualquer perfil passado pode ser recalculado a partir de dados, código e versão metodológica registrados.
- **IA confinada:** modelos de linguagem atuam apenas na extração de documentos, com modelo, prompt e saída registrados; nunca decidem resultado. Ver [ADR-0002](especificacoes/adr/0002-ia-confinada-e-reprodutibilidade.md).
- **Neutralidade verificável:** cada publicação é precedida de auditoria de neutralidade publicada. Ver [metodologia](especificacoes/metodologia-perfil.md).
- **Governança independente:** decisões metodológicas cabem a um conselho plural, com regras de impedimento. Ver [governança](GOVERNANCE.md).

## Estrutura

```
├── README.md
├── GOVERNANCE.md            ← órgãos, impedimentos, decisões
├── CONTRIBUTING.md          ← como contribuir (DCO, PRs de metodologia)
├── LICENSING.md             ← licenças por tipo de conteúdo
├── especificacoes/
│   ├── codigo-de-conduta.md ← compromissos do aderente (v0.2)
│   ├── metodologia-perfil.md← dimensões, indicadores, selo, incerteza
│   ├── politica-contestacao.md
│   ├── regulamento-uso-selo.md
│   ├── ripd-esboco.md       ← relatório de impacto à proteção de dados (rascunho)
│   ├── roadmap.md
│   └── adr/                 ← registros de decisão de arquitetura
├── skills/                  ← skills com manifesto padronizado (skill.yaml)
├── agentes/                 ← squad de agentes (squad.yaml) que opera a plataforma
├── paginas/                 ← páginas para o público do site
├── identidade/              ← marca, selo, fontes e manual de identidade
├── nucleo/                  ← pacote Python de cálculo do perfil e do selo
├── plataforma/              ← aplicação web (a construir)
├── site/                    ← publicação em bemcomum.app (gerada; não editar à mão)
├── scripts/gerar_site.py    ← gera site/ a partir do Markdown
├── wrangler.jsonc           ← configuração do Worker na Cloudflare
└── docs/
```

## Estado atual

Fase 0 (Fundação), conforme [roadmap](especificacoes/roadmap.md). Nenhum perfil ou selo é publicado antes do Portão 3 (auditoria de neutralidade).

## Site

O site [bemcomum.app](https://bemcomum.app) é a publicação deste repositório. Cada arquivo `.md` vira uma página em `site/`, gerada por `scripts/gerar_site.py`. A Cloudflare (Workers Builds) publica o branch `main` a cada merge, conforme `wrangler.jsonc`; pull requests ganham uma prévia. O workflow `site` impede merge com `site/` desatualizado.

```bash
pip install markdown
python3 scripts/gerar_site.py          # regenera site/ após editar qualquer .md
python3 scripts/gerar_site.py --checar # confere sincronia
```

## Rodar o núcleo

```bash
cd nucleo
python -m pytest -q
```

---

*Projeto apartidário. Autoria e manutenção inicial: Renato Toi.*
