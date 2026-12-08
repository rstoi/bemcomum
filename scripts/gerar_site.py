"""Gera o site estático (pasta site/) a partir dos arquivos Markdown do repositório.

O site publicado em https://bemcomum.app é a publicação do repositório:
- paginas/*.md  -> páginas para o público (paginas/inicio.md vira a página inicial);
- README.md     -> /repositorio (visão para quem desenvolve);
- demais .md    -> página .html no mesmo caminho.
Links para arquivos que não são .md apontam para o GitHub.

Uso:   python3 scripts/gerar_site.py           # regenera site/
       python3 scripts/gerar_site.py --checar  # falha se site/ estiver desatualizado

Requer: pip install markdown
"""

from __future__ import annotations

import argparse
import html
import posixpath
import re
import shutil
import sys
import tempfile
from pathlib import Path

import markdown

RAIZ = Path(__file__).resolve().parents[1]
SAIDA = RAIZ / "site"
REPO = "https://github.com/rstoi/bemcomum"
DOMINIO = "https://bemcomum.app"
NOME = "Inteligência para o Bem Comum"
IGNORAR = {".git", "site", "node_modules", ".wrangler", "exemplos", "__pycache__", ".pytest_cache"}
MIN_H2_SUMARIO = 4

NAV_PRINCIPAL = [
    ("index.html", "Início"),
    ("como-funciona.html", "Como funciona"),
    ("ia-transparente.html", "IA transparente"),
    ("eleitores.html", "Eleitores"),
    ("parlamentares.html", "Parlamentares"),
    ("imprensa-e-pesquisa.html", "Imprensa e pesquisa"),
    ("documentos.html", "Documentos"),
]
NAV_RODAPE = [
    ("especificacoes/documento-fundacional.html", "Documento fundacional"),
    ("cinco-ondas.html", "Cinco ondas"),
    ("participe.html", "Participe"),
    ("especificacoes/codigo-de-conduta.html", "Código de Conduta"),
    ("especificacoes/metodologia-perfil.html", "Metodologia"),
    ("GOVERNANCE.html", "Governança"),
    ("especificacoes/roadmap.html", "Cronograma"),
    ("perguntas-frequentes.html", "Perguntas frequentes"),
    ("glossario.html", "Glossário"),
    ("agentes/index.html", "Squad de agentes"),
    ("identidade/index.html", "Identidade visual"),
    ("repositorio.html", "Sobre o repositório"),
]

CSS = """
main img { display: block; max-width: 100%; height: auto; margin: 1.25rem auto; border-radius: 10px; border: 1px solid #1B2D44; box-shadow: 0 0 0 6px rgba(63,224,197,.06), 0 18px 40px rgba(0,0,0,.45); }
main img[src$=".png"] { background: #FFFFFF; }
main img[src$=".svg"] { border: 0; box-shadow: none; }
@font-face{font-family:"Sora";src:url("fontes/sora-latin-wght-normal.woff2") format("woff2");font-weight:100 800;font-display:swap}
@font-face{font-family:"Inter";src:url("fontes/inter-latin-wght-normal.woff2") format("woff2");font-weight:100 900;font-display:swap}
:root{color-scheme:dark;
 --tinta:#E6EEF6;--tinta2:#9FB2C6;--fundo:#050B14;--fundo2:#0A1626;--linha:#1B2D44;
 --verde:#3FE0C5;--verde2:#17A9AE;--verde3:#0B2A33;--ambar:#FFB86B;--ambar2:#241A0E;--sobre:#03121A;
 --brilho:0 0 18px rgba(63,224,197,.35);
 --raio:14px;--sombra:0 1px 2px rgba(0,0,0,.4),0 10px 30px rgba(0,0,0,.45);
 --pad:clamp(16px,4vw,32px);--titulo:"Sora","Segoe UI",system-ui,sans-serif;--texto:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:84px}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*{transition:none!important;animation:none!important}}
body{margin:0;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='42.0' height='72.75'%3E%3Cpath d='M0.00 -24.25L21.00 -12.12L0.00 0.00L-21.00 -12.12ZM42.00 -24.25L63.00 -12.12L42.00 0.00L21.00 -12.12ZM21.00 12.12L42.00 24.25L21.00 36.37L0.00 24.25ZM0.00 48.50L21.00 60.62L0.00 72.75L-21.00 60.62ZM42.00 48.50L63.00 60.62L42.00 72.75L21.00 60.62Z' fill='%233FE0C5' fill-opacity='0.03'/%3E%3Cpath d='M-21.00 -12.12L0.00 0.00L0.00 24.25L-21.00 12.12ZM21.00 -12.12L42.00 0.00L42.00 24.25L21.00 12.12ZM0.00 24.25L21.00 36.37L21.00 60.62L0.00 48.50ZM-21.00 60.62L0.00 72.75L0.00 97.00L-21.00 84.87ZM21.00 60.62L42.00 72.75L42.00 97.00L21.00 84.87Z' fill='%2303070D' fill-opacity='0.14'/%3E%3Cpath d='M0.00 0.00L21.00 -12.12L21.00 12.12L0.00 24.25ZM42.00 0.00L63.00 -12.12L63.00 12.12L42.00 24.25ZM21.00 36.37L42.00 24.25L42.00 48.50L21.00 60.62ZM0.00 72.75L21.00 60.62L21.00 84.87L0.00 97.00ZM42.00 72.75L63.00 60.62L63.00 84.87L42.00 97.00Z' fill='%2317A9AE' fill-opacity='0.02'/%3E%3C/svg%3E") repeat,linear-gradient(180deg,#0B2238 0,#071626 520px,#050B14 1400px,#03070D 100%) fixed;background-color:var(--fundo);color:var(--tinta);font:clamp(16px,1.05vw + 12px,18px)/1.65 var(--texto);font-feature-settings:"cv11","ss01"}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;opacity:.55;background:
 radial-gradient(1.5px 1.5px at 12% 18%,#7FF5E0,transparent 60%),radial-gradient(1px 1px at 34% 62%,#9FB2C6,transparent 60%),
 radial-gradient(1.5px 1.5px at 58% 28%,#3FE0C5,transparent 60%),radial-gradient(1px 1px at 76% 74%,#7FF5E0,transparent 60%),
 radial-gradient(2px 2px at 88% 12%,#3FE0C5,transparent 60%),radial-gradient(1px 1px at 22% 86%,#9FB2C6,transparent 60%),
 radial-gradient(1.5px 1.5px at 66% 92%,#7FF5E0,transparent 60%),radial-gradient(1px 1px at 46% 8%,#9FB2C6,transparent 60%);
 background-size:640px 640px;animation:neve 90s linear infinite}
@keyframes neve{to{background-position:0 640px}}
@media (prefers-reduced-motion:reduce){body::before{animation:none}}
h1,h2,h3{font-family:var(--titulo);letter-spacing:-.015em;color:var(--tinta)}
h1{text-shadow:0 0 28px rgba(63,224,197,.18)}
a{color:var(--verde);text-decoration-thickness:1px;text-underline-offset:3px;transition:color .15s}
a:hover{color:#7FF5E0}
a:focus-visible,summary:focus-visible{outline:3px solid var(--ambar);outline-offset:3px;border-radius:6px}
.pular{position:absolute;left:-999px;top:8px;background:var(--fundo);padding:8px 12px;z-index:20}
.pular:focus{left:8px}
header{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--fundo) 86%,transparent);backdrop-filter:saturate(1.4) blur(10px);-webkit-backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--linha)}
.barra{max-width:1120px;margin:0 auto;padding:10px var(--pad);display:flex;align-items:center;gap:20px}
.marca{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--tinta);font-family:var(--titulo);font-weight:700;font-size:19px;letter-spacing:-.02em;min-height:44px}
.marca svg{width:38px;height:38px;flex:none;filter:drop-shadow(0 0 8px rgba(63,224,197,.35))}
.marca span b{color:var(--verde);font-weight:700}
.nav-desktop{display:flex;flex-wrap:wrap;gap:2px;margin-left:auto}
.nav-desktop a,.nav-movel a{display:inline-block;padding:9px 12px;border-radius:999px;color:var(--tinta2);text-decoration:none;font-size:15px;font-weight:500;transition:background .15s,color .15s}
.nav-desktop a:hover,.nav-movel a:hover{background:var(--fundo2);color:var(--tinta)}
.nav-desktop a[aria-current],.nav-movel a[aria-current]{color:var(--verde);background:var(--verde3);font-weight:600}
.nav-movel{display:none;margin-left:auto}
.nav-movel summary{cursor:pointer;list-style:none;padding:10px 16px;border:1px solid var(--linha);border-radius:999px;font-size:15px;font-weight:600;min-height:44px;display:flex;align-items:center}
.nav-movel summary::-webkit-details-marker{display:none}
.nav-movel[open] summary{background:var(--verde3);border-color:var(--verde2)}
.nav-movel nav{position:absolute;left:0;right:0;top:100%;background:var(--fundo);border-bottom:1px solid var(--linha);box-shadow:var(--sombra);padding:8px var(--pad) 16px;display:grid}
.nav-movel nav a{padding:13px 14px;font-size:17px;border-radius:10px}
@media (max-width:900px){.nav-desktop{display:none}.nav-movel{display:block}}
.status{background:var(--ambar2);color:var(--tinta);border-bottom:1px solid color-mix(in srgb,var(--ambar) 45%,transparent);font-size:14px}
.status p{max-width:1120px;margin:0 auto;padding:8px var(--pad)}
main{max-width:1120px;margin:0 auto;padding:clamp(20px,4vw,40px) var(--pad) 56px}
.texto-largo>*:not(.tabela):not(.cartoes):not(.hero):not(pre){max-width:74ch}
.trilha{font-size:14px;color:var(--tinta2);margin:0 0 10px}
.trilha a{color:var(--tinta2)}
h1{font-size:clamp(1.85rem,3.6vw + .6rem,3rem);line-height:1.12;font-weight:700;margin:.15em 0 .45em}
h2{font-size:clamp(1.3rem,1.4vw + .8rem,1.65rem);line-height:1.25;font-weight:650;margin-top:2.2em;padding-top:.2em}
h2::before{content:"";display:block;width:22px;height:25px;margin-bottom:.55em;background:conic-gradient(from -60deg at 50% 50%,#7FF5E0 0 120deg,#17A9AE 120deg 240deg,#0E6E7A 240deg 360deg);clip-path:polygon(50% 0,100% 25%,100% 75%,50% 100%,0 75%,0 25%);filter:drop-shadow(0 0 6px rgba(63,224,197,.45))}
h3{font-size:1.12rem;font-weight:650;margin-top:1.5em}
li{margin:.3em 0}
.hero{position:relative;overflow:hidden;border-radius:calc(var(--raio) * 1.6);padding:clamp(28px,5vw,64px) clamp(22px,5vw,56px);margin:0 0 28px;border:1px solid var(--linha);box-shadow:var(--sombra),inset 0 1px 0 rgba(127,245,224,.08);background:
 radial-gradient(55% 70% at 85% 0%,rgba(63,224,197,.22),transparent 70%),
 radial-gradient(40% 60% at 5% 100%,rgba(255,184,107,.10),transparent 70%),
 linear-gradient(180deg,#0D2338,#050B14)}
.hero>*{position:relative;z-index:1}
.hero::after{content:"";position:absolute;z-index:0;inset:0 0 0 38%;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='42.0' height='72.75'%3E%3Cpath d='M0.00 -24.25L21.00 -12.12L0.00 0.00L-21.00 -12.12ZM42.00 -24.25L63.00 -12.12L42.00 0.00L21.00 -12.12ZM21.00 12.12L42.00 24.25L21.00 36.37L0.00 24.25ZM0.00 48.50L21.00 60.62L0.00 72.75L-21.00 60.62ZM42.00 48.50L63.00 60.62L42.00 72.75L21.00 60.62Z' fill='%233FE0C5' fill-opacity='0.16'/%3E%3Cpath d='M-21.00 -12.12L0.00 0.00L0.00 24.25L-21.00 12.12ZM21.00 -12.12L42.00 0.00L42.00 24.25L21.00 12.12ZM0.00 24.25L21.00 36.37L21.00 60.62L0.00 48.50ZM-21.00 60.62L0.00 72.75L0.00 97.00L-21.00 84.87ZM21.00 60.62L42.00 72.75L42.00 97.00L21.00 84.87Z' fill='%2303070D' fill-opacity='0.35'/%3E%3Cpath d='M0.00 0.00L21.00 -12.12L21.00 12.12L0.00 24.25ZM42.00 0.00L63.00 -12.12L63.00 12.12L42.00 24.25ZM21.00 36.37L42.00 24.25L42.00 48.50L21.00 60.62ZM0.00 72.75L21.00 60.62L21.00 84.87L0.00 97.00ZM42.00 72.75L63.00 60.62L63.00 84.87L42.00 97.00Z' fill='%2317A9AE' fill-opacity='0.1'/%3E%3C/svg%3E");-webkit-mask-image:linear-gradient(100deg,transparent 0,#000 55%,#000 70%,transparent 100%),linear-gradient(180deg,#000 30%,transparent 100%);-webkit-mask-composite:source-in;mask-image:linear-gradient(100deg,transparent 0,#000 55%,#000 70%,transparent 100%),linear-gradient(180deg,#000 30%,transparent 100%);mask-composite:intersect}
@media (max-width:640px){.hero::after{inset:55% 0 0 0}}
.botoes{display:flex;flex-wrap:wrap;gap:10px;margin-top:1.4em}
.botoes a{display:inline-flex;align-items:center;min-height:46px;padding:11px 20px;border-radius:999px;font-weight:600;text-decoration:none;font-size:16px;transition:transform .15s,background .15s}
.botoes a:first-child{background:var(--verde);color:var(--sobre);box-shadow:var(--brilho)}
.botoes a:first-child:hover{background:#7FF5E0;transform:translateY(-1px)}
.botoes a+a{border:1.5px solid var(--verde);color:var(--verde);background:color-mix(in srgb,var(--fundo) 70%,transparent)}
.botoes a+a:hover{background:var(--verde3)}
.hero h1{max-width:20ch;font-size:clamp(2rem,4.5vw + .4rem,3.5rem)}
.hero p{max-width:60ch;font-size:clamp(1.02rem,.6vw + .9rem,1.2rem);color:var(--tinta2)}
.aviso{background:var(--ambar2);border:1px solid color-mix(in srgb,var(--ambar) 50%,transparent);border-radius:var(--raio);padding:6px 20px;margin:1.2em 0}
.sumario{background:var(--fundo2);border:1px solid var(--linha);border-radius:var(--raio);padding:14px 20px;margin:1em 0 1.6em;font-size:15px}
.sumario strong{display:block;margin-bottom:4px;font-family:var(--titulo)}
.sumario ul{margin:0;padding-left:1.2em}
.cartoes{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:16px;margin:1.2em 0}
.cartao{background:linear-gradient(180deg,rgba(13,35,56,.85),rgba(5,11,20,.92));border:1px solid var(--linha);border-radius:var(--raio);padding:6px 20px 18px;display:flex;flex-direction:column;box-shadow:var(--sombra);transition:transform .2s ease,box-shadow .2s ease,border-color .2s}
.cartao:hover{transform:translateY(-3px);border-color:var(--verde2);box-shadow:0 0 0 1px rgba(63,224,197,.25),0 16px 40px rgba(0,0,0,.5),0 0 24px rgba(63,224,197,.12)}
.cartao h3{margin-top:.9em}
.cartao p:last-child{margin-top:auto;margin-bottom:0}
.cartao p:last-child a{display:inline-flex;align-items:center;gap:6px;background:var(--verde);color:var(--sobre);padding:11px 18px;border-radius:999px;text-decoration:none;font-weight:600;font-size:15px;min-height:44px;transition:background .15s,transform .15s}
.cartao p:last-child a::after{content:"→";transition:transform .15s}
.cartao p:last-child a:hover{background:#7FF5E0}
.cartao p:last-child a:hover::after{transform:translateX(3px)}
ol.passos{list-style:none;counter-reset:p;padding:0;margin:1.4em 0}
ol.passos li{counter-increment:p;position:relative;padding:4px 0 18px 58px;margin:0}
ol.passos li::before{content:counter(p);position:absolute;left:0;top:0;width:40px;height:40px;border-radius:50%;background:linear-gradient(135deg,#7FF5E0,var(--verde2));color:var(--sobre);box-shadow:var(--brilho);font:700 16px var(--titulo);display:flex;align-items:center;justify-content:center}
ol.passos li:not(:last-child)::after{content:"";position:absolute;left:19px;top:44px;bottom:2px;border-left:2px dashed var(--linha)}
.tabela{overflow-x:auto;margin:1.2em 0;border:1px solid var(--linha);border-radius:var(--raio)}
table{border-collapse:collapse;width:100%;font-size:15px}
th,td{border-bottom:1px solid var(--linha);padding:10px 14px;text-align:left;vertical-align:top}
tr:last-child td{border-bottom:0}
th{background:var(--fundo2);font-family:var(--titulo);font-weight:600;font-size:14px}
@media (max-width:640px){
 .tabela{border:0}
 .tabela table,.tabela tbody,.tabela tr,.tabela td{display:block;width:100%}
 .tabela thead{position:absolute;left:-9999px}
 .tabela tr{border:1px solid var(--linha);border-radius:var(--raio);margin:0 0 12px;padding:8px 14px;box-shadow:var(--sombra)}
 .tabela td{border:0;padding:6px 0}
 .tabela td[data-rotulo]::before{content:attr(data-rotulo);display:block;font-size:12px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--tinta2)}
}
code{background:var(--fundo2);padding:.1em .38em;border-radius:6px;font-size:.86em;word-break:break-word}
pre{background:var(--fundo2);border:1px solid var(--linha);padding:16px;border-radius:var(--raio);overflow-x:auto}
pre code{background:none;padding:0;word-break:normal}
blockquote{margin:1em 0;padding:.2em 1em;border-left:3px solid var(--verde2);color:var(--tinta2)}
.acoes{font-size:14px;color:var(--tinta2);border-top:1px solid var(--linha);margin-top:3em;padding-top:14px}
footer{border-top:1px solid var(--linha);background:linear-gradient(180deg,rgba(10,22,38,.9),#03070D);font-size:14px;color:var(--tinta2)}
footer .barra{display:block;padding:28px var(--pad)}
footer .marca{margin-bottom:10px}
footer nav{display:flex;flex-wrap:wrap;gap:2px 18px;margin-bottom:12px}
footer nav a{color:var(--tinta);padding:8px 0;text-decoration:none}
footer nav a:hover{color:var(--verde)}
@media print{header,footer,.status,.acoes,.pular{display:none}a{color:inherit}body{font-size:11pt;background:#fff;color:#000}body::before,.hero::after{display:none}.hero{background:none;padding:0}h1,h2,h3{color:#000;text-shadow:none}}
"""

MODELO = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo_aba}</title>
<meta name="description" content="{descricao}">
<link rel="canonical" href="{canonico}">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:site_name" content="{nome}">
<meta property="og:title" content="{titulo}">
<meta property="og:description" content="{descricao}">
<meta property="og:url" content="{canonico}">
<meta name="theme-color" content="#050B14">
<meta property="og:image" content="{dominio}/identidade/compartilhamento.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="{prefixo}fontes/sora-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="icon" href="{prefixo}identidade/marca.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefixo}estilo.css">
</head>
<body>
<a class="pular" href="#conteudo">Pular para o conteúdo</a>
<header><div class="barra">
<a class="marca" href="{prefixo}index.html" aria-label="Bem Comum, página inicial"><svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 7L53.65 19.5L32 32L10.35 19.5Z" fill="#7FF5E0"/><path d="M10.35 19.5L32 32V57L10.35 44.5Z" fill="#0E6E7A"/><path d="M32 32L53.65 19.5V44.5L32 57Z" fill="#17A9AE"/><path d="M24.5 19.6l5.2 3.1l9.6-7.2" fill="none" stroke="#FFB86B" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>bem<b>comum</b></span></a>
<nav class="nav-desktop" aria-label="Principal">{nav}</nav>
<details class="nav-movel"><summary aria-label="Abrir menu">Menu</summary><nav aria-label="Principal">{nav}</nav></details>
</div></header>
{status}
<main id="conteudo">
{trilha}<div class="texto-largo">
{corpo}
</div>
{acoes}
</main>
<footer><div class="barra">
<a class="marca" href="{prefixo}index.html"><svg viewBox="0 0 64 64" aria-hidden="true"><path d="M32 7L53.65 19.5L32 32L10.35 19.5Z" fill="#7FF5E0"/><path d="M10.35 19.5L32 32V57L10.35 44.5Z" fill="#0E6E7A"/><path d="M32 32L53.65 19.5V44.5L32 57Z" fill="#17A9AE"/><path d="M24.5 19.6l5.2 3.1l9.6-7.2" fill="none" stroke="#FFB86B" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/></svg><span>bem<b>comum</b></span></a>
<nav aria-label="Rodapé">{rodape}</nav>
<p>Publicação automática do repositório <a href="{repo}">rstoi/bemcomum</a>. Projeto apartidário, sem financiamento de quem é avaliado. Textos sob CC BY-SA 4.0; código sob MIT.</p>
</div></footer>
</body>
</html>
"""

STATUS = (
    '<div class="status" role="note"><p><strong>Em construção:</strong> ainda não há perfis nem selos publicados. '
    'Primeiro ciclo público previsto para o fim de 2027. <a href="{prefixo}especificacoes/roadmap.html">Ver cronograma</a></p></div>'
)


CABECALHOS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Content-Security-Policy: default-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; script-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
"""


def arquivos_md() -> list[Path]:
    achados = []
    for p in sorted(RAIZ.rglob("*.md")):
        rel = p.relative_to(RAIZ)
        if any(parte in IGNORAR for parte in rel.parts):
            continue
        achados.append(rel)
    return achados


def destino(rel: Path) -> str:
    """Caminho .html de saída (POSIX) para um .md relativo à raiz."""
    partes = rel.parts
    if partes[0] == "paginas":
        return "index.html" if rel.stem == "inicio" else f"{rel.stem}.html"
    if rel.as_posix() == "README.md":
        return "repositorio.html"
    if rel.name.lower() == "readme.md":
        return rel.with_name("index.html").as_posix()
    return rel.with_suffix(".html").as_posix()


def publica(rel: Path) -> bool:
    return rel.parts[0] == "paginas"


def reescrever_link(href: str, origem: Path, mapa: dict[str, str]) -> str:
    if re.match(r"^[a-z][a-z0-9+.-]*:", href, re.I) or href.startswith(("#", "//")):
        return href
    caminho, _, ancora = href.partition("#")
    if not caminho:
        return href
    alvo = posixpath.normpath(posixpath.join(origem.parent.as_posix(), caminho))
    sufixo = f"#{ancora}" if ancora else ""
    pagina_origem = destino(origem)

    def relativo(dest: str) -> str:
        return posixpath.relpath(dest, posixpath.dirname(pagina_origem) or ".")

    if alvo in mapa:
        return relativo(mapa[alvo]) + sufixo
    readme = posixpath.join(alvo, "README.md")
    if readme in mapa:
        return relativo(mapa[readme]) + sufixo
    if (RAIZ / alvo).is_dir():
        return f"{REPO}/tree/main/{alvo}"
    return f"{REPO}/blob/main/{alvo}{sufixo}"


def _texto(fragmento: str) -> str:
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", fragmento))).strip()


def _tabelas_responsivas(corpo: str) -> str:
    """Envolve tabelas para rolagem e adiciona rótulo de coluna em cada célula (cartões no celular)."""

    def tratar(m: re.Match) -> str:
        tabela = m.group(0)
        cab = re.search(r"<thead>(.*?)</thead>", tabela, re.S)
        rotulos = [_texto(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", cab.group(1), re.S)] if cab else []

        def linha(ml: re.Match) -> str:
            n = [0]

            def celula(mc: re.Match) -> str:
                i = n[0]
                n[0] += 1
                attr = f' data-rotulo="{html.escape(rotulos[i], quote=True)}"' if i < len(rotulos) and rotulos[i] else ""
                return f"<td{mc.group(1)}{attr}>"

            return re.sub(r"<td([^>]*)>", celula, ml.group(0))

        tabela = re.sub(r"<tr>.*?</tr>", linha, tabela, flags=re.S)
        return f'<div class="tabela">{tabela}</div>'

    return re.sub(r"<table>.*?</table>", tratar, corpo, flags=re.S)


def converter(rel: Path, mapa: dict[str, str]) -> tuple[str, str, str]:
    texto = (RAIZ / rel).read_text(encoding="utf-8")
    md = markdown.Markdown(
        extensions=["tables", "fenced_code", "sane_lists", "toc", "md_in_html"],
        extension_configs={"toc": {"toc_depth": "2-2"}},
        output_format="html",
    )
    corpo = md.convert(texto)
    corpo = re.sub(
        r'href="([^"]+)"',
        lambda m: f'href="{html.escape(reescrever_link(html.unescape(m.group(1)), rel, mapa), quote=True)}"',
        corpo,
    )
    corpo = _tabelas_responsivas(corpo)

    # sumário "Nesta página" logo após o primeiro parágrafo, para páginas longas
    h2s = [t for t in getattr(md, "toc_tokens", []) for t in [t] if t.get("level") == 2] or [
        t2 for t in getattr(md, "toc_tokens", []) for t2 in t.get("children", []) if t2.get("level") == 2
    ]
    if len(h2s) >= MIN_H2_SUMARIO and 'class="hero"' not in corpo:
        itens = "".join(f'<li><a href="#{t["id"]}">{t["name"]}</a></li>' for t in h2s)
        sumario = f'<nav class="sumario" aria-label="Nesta página"><strong>Nesta página</strong><ul>{itens}</ul></nav>'
        corpo = re.sub(r"(</h1>\s*<p>.*?</p>)", lambda m: m.group(1) + "\n" + sumario, corpo, count=1, flags=re.S)

    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", corpo, re.S)
    titulo = _texto(h1.group(1)) if h1 else rel.stem
    paragrafo = re.search(r"<p>(.*?)</p>", corpo, re.S)
    descricao = _texto(paragrafo.group(1))[:200] if paragrafo else titulo
    return titulo, corpo, descricao


def _links(itens: list[tuple[str, str]], prefixo: str, atual: str) -> str:
    marca = ' aria-current="page"'
    return "".join(f'<a href="{prefixo}{h}"{marca if h == atual else ""}>{r}</a>' for h, r in itens)


def _url_publica(dest: str) -> str:
    if dest == "index.html":
        return f"{DOMINIO}/"
    return f"{DOMINIO}/" + dest.removesuffix("index.html").removesuffix(".html")


def montar(titulo: str, corpo: str, descricao: str, dest: str, fonte: str | None, eh_publica: bool) -> str:
    prefixo = "../" * dest.count("/")
    eh_inicio = dest == "index.html"
    if eh_publica:
        trilha = ""
    else:
        trilha = (
            f'<p class="trilha"><a href="{prefixo}index.html">Início</a> › '
            f'<a href="{prefixo}documentos.html">Documentos</a> › {html.escape(titulo)}</p>'
        )
    acoes = ""
    if fonte:
        acoes = (
            f'<p class="acoes">Fonte desta página: <a href="{REPO}/blob/main/{fonte}">{fonte}</a> · '
            f'<a href="{REPO}/edit/main/{fonte}">Sugerir alteração</a> · '
            f'<a href="{prefixo}glossario.html">Glossário</a></p>'
        )
    if eh_inicio and 'class="hero"' not in corpo:
        corpo = re.sub(r"(<h1[^>]*>.*?</h1>\s*<p>.*?</p>)", r'<section class="hero">\1</section>', corpo, count=1, flags=re.S)
    titulo_aba = f"{NOME} — transparência verificável de parlamentares" if eh_inicio else f"{titulo} · {NOME}"
    return MODELO.format(
        titulo_aba=html.escape(titulo_aba),
        titulo=html.escape(titulo),
        descricao=html.escape(descricao, quote=True),
        canonico=_url_publica(dest),
        nome=NOME,
        prefixo=prefixo,
        nav=_links(NAV_PRINCIPAL, prefixo, dest),
        rodape=_links(NAV_RODAPE, prefixo, dest) + f'<a href="{REPO}">GitHub</a>',
        status="" if eh_inicio else STATUS.format(prefixo=prefixo),
        trilha=trilha,
        corpo=corpo,
        acoes=acoes,
        repo=REPO,
        dominio=DOMINIO,
    )


def gerar(saida: Path) -> list[str]:
    if saida.exists():
        shutil.rmtree(saida)
    saida.mkdir(parents=True)
    fontes = arquivos_md()
    mapa = {rel.as_posix(): destino(rel) for rel in fontes}
    destinos = list(mapa.values())
    if len(destinos) != len(set(destinos)):
        raise SystemExit("dois arquivos .md geram a mesma página")
    gerados = []
    for rel in fontes:
        titulo, corpo, descricao = converter(rel, mapa)
        dest = mapa[rel.as_posix()]
        pagina = montar(titulo, corpo, descricao, dest, rel.as_posix(), publica(rel))
        arquivo = saida / dest
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(pagina, encoding="utf-8")
        gerados.append(dest)

    (saida / "estilo.css").write_text(CSS.lstrip(), encoding="utf-8")
    for origem, pasta in ((RAIZ / "identidade" / "fontes", "fontes"), (RAIZ / "identidade", "identidade")):
        (saida / pasta).mkdir(parents=True, exist_ok=True)
        for arq in sorted(origem.iterdir()):
            if arq.is_file() and arq.suffix in {".woff2", ".svg", ".png"}:
                shutil.copyfile(arq, saida / pasta / arq.name)
    (saida / "_headers").write_text(CABECALHOS, encoding="utf-8")
    (saida / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    urls = "".join(f"<url><loc>{_url_publica(d)}</loc></url>" for d in sorted(gerados))
    (saida / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8",
    )
    corpo_404 = (
        '<h1>Página não encontrada</h1><p>O endereço pode ter mudado. Comece pela <a href="/index.html">página inicial</a> '
        'ou veja a <a href="/documentos.html">lista de documentos</a>.</p>'
    )
    pagina_404 = montar("Página não encontrada", corpo_404, "Página não encontrada", "404.html", None, True)
    pagina_404 = pagina_404.replace('href="index.html"', 'href="/index.html"').replace('href="estilo.css"', 'href="/estilo.css"')
    pagina_404 = re.sub(r'href="(?!/|https?:|#)([^"]+)"', r'href="/\1"', pagina_404)
    (saida / "404.html").write_text(pagina_404, encoding="utf-8")
    return gerados


def checar() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        novo = Path(tmp) / "site"
        gerar(novo)
        diferencas = []
        atuais = {p.relative_to(SAIDA) for p in SAIDA.rglob("*") if p.is_file()} if SAIDA.exists() else set()
        novos = {p.relative_to(novo) for p in novo.rglob("*") if p.is_file()}
        for rel in sorted(atuais | novos):
            a, b = SAIDA / rel, novo / rel
            if not a.exists() or not b.exists() or a.read_bytes() != b.read_bytes():
                diferencas.append(str(rel))
        if diferencas:
            print("site/ desatualizado. Rode: python3 scripts/gerar_site.py", file=sys.stderr)
            print("\n".join(diferencas[:30]), file=sys.stderr)
            return 1
    print("site/ em dia com o Markdown do repositório")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--checar", action="store_true")
    if ap.parse_args().checar:
        raise SystemExit(checar())
    paginas = gerar(SAIDA)
    print(f"{len(paginas)} páginas geradas em site/")
