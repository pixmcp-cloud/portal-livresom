#!/usr/bin/env python3
"""Gera feed.xml (RSS 2.0) do Portal LivreSom a partir de noticias.json.

Uso: python3 tools/gerar-feed.py [--limite 50]
Rodar a cada edição/publicação de notícias (junto com sitemaps), para o RSS
acompanhar as matérias novas. Sem dependências externas.

Formato segue as diretrizes RSS do Flipboard (about.flipboard.com/rss-guidelines):
50 itens mais recentes (mínimo 20), descrição com 300+ caracteres por item,
pubDate RFC 822 com fuso, guid único (URL permanente), dc:creator e imagem
em enclosure + media:content.
"""
import argparse
import json
import mimetypes
import re
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://portal.livresom.com"
TZ = timezone(timedelta(hours=-3))  # America/Sao_Paulo (sem horário de verão)


def _limpar(texto):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", texto or "")).strip()


def descricao(rec, minimo=300):
    """Resumo do item com 300+ caracteres (diretriz RSS do Flipboard).

    Monta a descrição só com texto já publicado da matéria: subtítulo
    completo (o campo resumo é truncado em ~160) + parágrafos do corpo,
    inteiros, até atingir o mínimo. Nada é inventado nem cortado no meio.
    """
    partes = []
    # Sem subtítulo, começa direto no corpo: o resumo é truncado (~160
    # caracteres, às vezes no meio da palavra) e não serve de abertura.
    base = _limpar(rec.get("subtitulo"))
    if base:
        if base[-1] not in ".!?…":
            base += "."
        partes.append(base)
    corpo = rec.get("corpo") or []
    if isinstance(corpo, str):
        corpo = [corpo]
    for paragrafo in corpo:
        if len(" ".join(partes)) >= minimo:
            break
        paragrafo = _limpar(paragrafo)
        if paragrafo and paragrafo not in partes:
            partes.append(paragrafo)
    if len(" ".join(partes)) < minimo:
        # Matéria curta (corpo inteiro abaixo do mínimo): o resumo entra
        # na abertura, se ainda não estiver no texto montado.
        resumo = _limpar(rec.get("resumo"))
        if resumo and resumo not in " ".join(partes):
            if resumo[-1] not in ".!?…":
                resumo += "."
            partes.insert(0, resumo)
    return " ".join(partes)


def pub_date(rec):
    data = rec.get("data") or ""
    hora = rec.get("hora") or "00:00"
    try:
        dt = datetime.strptime(f"{data} {hora}", "%Y-%m-%d %H:%M").replace(tzinfo=TZ)
    except ValueError:
        dt = datetime.now(TZ)
    return format_datetime(dt)


def gerar(records, limite=50):
    ordenadas = sorted(
        records,
        key=lambda r: ((r.get("data") or ""), (r.get("hora") or "00:00")),
        reverse=True,
    )[:limite]
    agora = format_datetime(datetime.now(TZ))
    linhas = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" '
        'xmlns:media="http://search.yahoo.com/mrss/" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/">',
        "<channel>",
        "<title>Portal LivreSom — Notícias do Sul de Santa Catarina</title>",
        f"<link>{SITE}/</link>",
        "<description>As principais notícias do sul de Santa Catarina, região da "
        "AMESC — Sombrio, Balneário Gaivota, Araranguá, Criciúma e vizinhos.</description>",
        "<language>pt-BR</language>",
        f"<lastBuildDate>{agora}</lastBuildDate>",
        f'<atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>',
        "<image>",
        f"<url>{SITE}/logo-quadrado.webp</url>",
        "<title>Portal LivreSom</title>",
        f"<link>{SITE}/</link>",
        "</image>",
    ]
    for r in ordenadas:
        link = f"{SITE}/noticias/{r['slug']}.html"
        texto_descricao = descricao(r)
        linhas.append("<item>")
        linhas.append(f"<title>{escape(r.get('titulo') or '')}</title>")
        linhas.append(f"<link>{escape(link)}</link>")
        linhas.append(f'<guid isPermaLink="true">{escape(link)}</guid>')
        linhas.append(f"<pubDate>{pub_date(r)}</pubDate>")
        linhas.append(f"<dc:creator>{escape(r.get('autor') or 'Maikon Cristian')}</dc:creator>")
        if r.get("categoria"):
            linhas.append(f"<category>{escape(r['categoria'])}</category>")
        if r.get("cidade"):
            linhas.append(f"<category>{escape(r['cidade'])}</category>")
        if texto_descricao:
            linhas.append(f"<description>{escape(texto_descricao)}</description>")
        imagem = r.get("imagem")
        if isinstance(imagem, str) and imagem and ".." not in imagem and "/" not in imagem:
            url_img = f"{SITE}/images/{imagem}"
            tipo = mimetypes.guess_type(imagem)[0] or "image/jpeg"
            arquivo = ROOT / "images" / imagem
            tamanho = arquivo.stat().st_size if arquivo.is_file() else 0
            linhas.append(
                f'<enclosure url="{escape(url_img)}" length="{tamanho}" type="{tipo}"/>'
            )
            linhas.append(f'<media:content url="{escape(url_img)}" medium="image" type="{tipo}"/>')
        linhas.append("</item>")
    linhas += ["</channel>", "</rss>", ""]
    return "\n".join(linhas)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limite", type=int, default=50)
    args = parser.parse_args()
    records = json.loads((ROOT / "noticias.json").read_text(encoding="utf-8"))
    if isinstance(records, dict):
        records = records.get("noticias", [])
    xml = gerar(records, limite=args.limite)
    (ROOT / "feed.xml").write_text(xml, encoding="utf-8")
    print(f"feed.xml gerado com {min(args.limite, len(records))} matérias")


if __name__ == "__main__":
    main()
