"""Gera o site estático (pasta site/) a partir dos arquivos Markdown do repositório.

O site publicado em https://bemcomum.app é a publicação do repositório: cada .md vira
uma página .html no mesmo caminho; links para outros arquivos apontam para o GitHub.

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
IGNORAR = {".git", "site", "node_modules", ".wrangler", "exemplos", "__pycache__", ".pytest_cache"}

NAV = [
    ("index.html", "Início"),
    ("especificacoes/codigo-de-conduta.html", "Código de Conduta"),
    ("especificacoes/metodologia-perfil.html", "Metodologia"),
    ("GOVERNANCE.html", "Governança"),
    ("especificacoes/roadmap.html", "Roadmap"),
    ("especificacoes/index.html", "Especificações"),
]

CSS = """
:root{--tx:#1d1f23;--tx2:#5b616b;--bg:#fff;--bg2:#f5f6f8;--ln:#e3e5e9;--ac:#1f5fbf}
@media (prefers-color-scheme:dark){:root{--tx:#e8e9eb;--tx2:#a3a8b0;--bg:#15171a;--bg2:#1e2125;--ln:#2e3238;--ac:#7fb0ff}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif}
a{color:var(--ac)}
header{border-bottom:1px solid var(--ln);background:var(--bg)}
.barra{max-width:960px;margin:0 auto;padding:14px 20px;display:flex;flex-wrap:wrap;gap:6px 18px;align-items:center}
.marca{font-weight:700;text-decoration:none;color:var(--tx);margin-right:8px}
nav a{color:var(--tx2);text-decoration:none;font-size:14px}
nav a[aria-current]{color:var(--tx);font-weight:600}
main{max-width:960px;margin:0 auto;padding:28px 20px 48px}
h1{font-size:1.9rem;line-height:1.25;margin:.2em 0 .6em}
h2{font-size:1.35rem;margin-top:2em;padding-top:.4em;border-top:1px solid var(--ln)}
h3{font-size:1.1rem;margin-top:1.6em}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto;font-size:14px;margin:1em 0}
th,td{border:1px solid var(--ln);padding:7px 10px;text-align:left;vertical-align:top}
th{background:var(--bg2)}
code{background:var(--bg2);padding:.1em .35em;border-radius:4px;font-size:.9em}
pre{background:var(--bg2);padding:14px;border-radius:8px;overflow-x:auto}
pre code{background:none;padding:0}
blockquote{margin:1em 0;padding:.2em 1em;border-left:3px solid var(--ln);color:var(--tx2)}
footer{border-top:1px solid var(--ln);color:var(--tx2);font-size:13px}
footer .barra{display:block}
"""

MODELO = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo} · Inteligência para o Bem Comum</title>
<meta name="description" content="{descricao}">
<link rel="canonical" href="{canonico}">
<link rel="icon" href="{prefixo}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{prefixo}estilo.css">
</head>
<body>
<header><div class="barra"><a class="marca" href="{prefixo}index.html">Inteligência para o Bem Comum</a>
<nav>{nav}</nav></div></header>
<main>
{corpo}
</main>
<footer><div class="barra">
<p>Publicação automática do repositório <a href="{repo}">rstoi/bemcomum</a> · <a href="{fonte}">ver esta página no GitHub</a>.
Projeto apartidário. Conteúdo sob CC BY-SA 4.0; código sob MIT (<a href="{prefixo}LICENSING.html">licenciamento</a>).</p>
</div></footer>
</body>
</html>
"""

FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#1f5fbf"/><path d="M9 16.5l4.5 4.5L23 11.5" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>
"""

CABECALHOS = """/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  X-Frame-Options: DENY
  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()
  Content-Security-Policy: default-src 'self'; style-src 'self'; img-src 'self' data:; script-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'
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
    if rel.name.lower() == "readme.md":
        return str(rel.with_name("index.html").as_posix())
    return str(rel.with_suffix(".html").as_posix())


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

    if alvo in mapa:  # outro .md publicado
        return relativo(mapa[alvo]) + sufixo
    readme = posixpath.join(alvo, "README.md")
    if readme in mapa:  # pasta com README
        return relativo(mapa[readme]) + sufixo
    local = RAIZ / alvo
    if local.is_dir():
        return f"{REPO}/tree/main/{alvo}"
    return f"{REPO}/blob/main/{alvo}{sufixo}"


def converter(rel: Path, mapa: dict[str, str]) -> tuple[str, str, str]:
    texto = (RAIZ / rel).read_text(encoding="utf-8")
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"], output_format="html")
    corpo = md.convert(texto)
    corpo = re.sub(
        r'href="([^"]+)"',
        lambda m: f'href="{html.escape(reescrever_link(html.unescape(m.group(1)), rel, mapa), quote=True)}"',
        corpo,
    )
    h1 = re.search(r"<h1[^>]*>(.*?)</h1>", corpo, re.S)
    titulo = re.sub(r"<[^>]+>", "", h1.group(1)).strip() if h1 else rel.stem
    paragrafo = re.search(r"<p>(.*?)</p>", corpo, re.S)
    descricao = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", paragrafo.group(1))).strip()[:200] if paragrafo else titulo
    return html.unescape(titulo), corpo, descricao


def gerar(saida: Path) -> list[str]:
    if saida.exists():
        shutil.rmtree(saida)
    saida.mkdir(parents=True)
    fontes = arquivos_md()
    mapa = {rel.as_posix(): destino(rel) for rel in fontes}
    gerados = []
    for rel in fontes:
        titulo, corpo, descricao = converter(rel, mapa)
        dest = mapa[rel.as_posix()]
        profundidade = dest.count("/")
        prefixo = "../" * profundidade
        atual = ' aria-current="page"'
        nav = " ".join(
            f'<a href="{prefixo}{href}"{atual if href == dest else ""}>{rotulo}</a>' for href, rotulo in NAV
        ) + f' <a href="{REPO}">GitHub</a>'
        canonico = f"{DOMINIO}/" + ("" if dest == "index.html" else dest.removesuffix("index.html").removesuffix(".html"))
        pagina = MODELO.format(
            titulo=html.escape(titulo),
            descricao=html.escape(descricao, quote=True),
            canonico=canonico,
            prefixo=prefixo,
            nav=nav,
            corpo=corpo,
            repo=REPO,
            fonte=f"{REPO}/blob/main/{rel.as_posix()}",
        )
        arquivo = saida / dest
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(pagina, encoding="utf-8")
        gerados.append(dest)

    (saida / "estilo.css").write_text(CSS.lstrip(), encoding="utf-8")
    (saida / "favicon.svg").write_text(FAVICON, encoding="utf-8")
    (saida / "_headers").write_text(CABECALHOS, encoding="utf-8")
    (saida / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMINIO}/sitemap.xml\n", encoding="utf-8")
    urls = "".join(
        f"<url><loc>{DOMINIO}/{'' if d == 'index.html' else d.removesuffix('index.html').removesuffix('.html')}</loc></url>"
        for d in sorted(gerados)
    )
    (saida / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n',
        encoding="utf-8",
    )
    nao_encontrado = MODELO.format(
        titulo="Página não encontrada",
        descricao="Página não encontrada",
        canonico=f"{DOMINIO}/",
        prefixo="/",
        nav=" ".join(f'<a href="/{h}">{r}</a>' for h, r in NAV),
        corpo='<h1>Página não encontrada</h1><p>Volte ao <a href="/">início</a> ou consulte o <a href="'
        + REPO + '">repositório</a>.</p>',
        repo=REPO,
        fonte=REPO,
    )
    (saida / "404.html").write_text(nao_encontrado, encoding="utf-8")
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
