#!/usr/bin/env python3
"""Encurtador próprio de fontes — Portal LivreSom (ordem do Maikon, 2026-12-23).

Matéria nova termina com bloco "Fontes": título da fonte + link curto
fonte.livresom.com/ASSUNTOANO-NN sequencial (ex.: /IPTU2027-01, outra matéria
do assunto /IPTU2027-02), nova aba, rel nofollow noopener.
O corpo continua citando a fonte em texto, sem link de saída no meio.
Destino fica em fontes-links.json (corrigível num lugar só, sem tocar na matéria).

Uso:
  python3 tools/fonte_curta.py registrar <slug> "<título da fonte>" <url-oficial> [slug-da-matéria]
  python3 tools/fonte_curta.py bloco <slug> ["<título exibido>"]   # imprime o HTML do bloco Fontes
  python3 tools/fonte_curta.py proximo IPTU2027   # imprime o próximo sequencial livre
  python3 tools/fonte_curta.py validar                              # confere o registro
"""
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
REGISTRO = BASE / "fontes-links.json"
SLUG_OK = re.compile(r"^[A-Z][A-Z0-9]*\d{4}-\d{2}$")  # ASSUNTOANO-NN, ex.: IPTU2027-01


def carregar():
    dados = json.loads(REGISTRO.read_text(encoding="utf-8"))
    dados.setdefault("links", {})
    return dados


def salvar(dados):
    REGISTRO.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
                        encoding="utf-8")


def bloco_html(itens):
    """itens: lista de (titulo, slug_curto). Retorna o bloco Fontes do fim da matéria."""
    linhas = []
    for titulo, slug in itens:
        linhas.append(
            f'<li><span class="pl-fonte-titulo">{html.escape(titulo)}</span><br>'
            f'<a href="https://fonte.livresom.com/{slug}" target="_blank" '
            f'rel="nofollow noopener">fonte.livresom.com/{slug}</a></li>')
    return ('<style>.pl-fontes{margin:22px 0 6px;padding:14px 16px;border:1px solid #c3ced8;'
            'border-radius:14px}.pl-fontes-titulo{font-size:1.05rem;margin:0 0 8px}'
            '.pl-fontes-lista{margin:0;padding-left:18px}.pl-fontes-lista li{margin:6px 0}'
            '.pl-fontes-lista a{word-break:break-all}</style>'
            '<section class="pl-fontes" aria-label="Fontes">'
            '<h2 class="pl-fontes-titulo">Fontes</h2>'
            '<ul class="pl-fontes-lista">' + "".join(linhas) + "</ul></section>")


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    dados = carregar()
    if cmd == "registrar":
        slug, titulo, url = argv[2], argv[3], argv[4]
        materia = argv[5] if len(argv) > 5 else ""
        if not SLUG_OK.match(slug):
            print(f"ERRO: slug fora do padrão ASSUNTOANO-NN (ex.: IPTU2027-01): {slug}")
            return 1
        if not url.startswith(("https://", "http://")):
            print(f"ERRO: URL oficial inválida: {url}")
            return 1
        atual = dados["links"].get(slug)
        if atual and atual["url"] != url:
            print(f"ERRO: slug '{slug}' já aponta para outra fonte "
                  f"({atual['url']}). Slug nunca é reutilizado; escolha outro.")
            return 1
        dados["links"][slug] = {"titulo": titulo, "url": url, "materia": materia,
                                "criado": date.today().isoformat()}
        salvar(dados)
        print(f"OK fonte.livresom.com/{slug} -> {url}")
        return 0
    if cmd == "bloco":
        itens = []
        for slug in argv[2:]:
            item = dados["links"].get(slug)
            if not item:
                print(f"ERRO: slug não registrado: {slug}", file=sys.stderr)
                return 1
            itens.append((item["titulo"], slug))
        print(bloco_html(itens))
        return 0
    if cmd == "proximo":
        base = argv[2].upper()
        usados = {int(s.rsplit("-", 1)[1]) for s in dados["links"]
                  if s.startswith(base + "-") and s.rsplit("-", 1)[1].isdigit()}
        n = 1
        while n in usados:
            n += 1
        print(f"{base}-{n:02d}")
        return 0
    if cmd == "validar":
        erros = 0
        for slug, item in dados["links"].items():
            if not SLUG_OK.match(slug) or not item.get("url", "").startswith("http"):
                print(f"ERRO: {slug} -> {item}")
                erros += 1
        print(f"{len(dados['links'])} links curtos registrados, {erros} erros")
        return 1 if erros else 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
