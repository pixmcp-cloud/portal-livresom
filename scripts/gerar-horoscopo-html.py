#!/usr/bin/env python3
"""Gera a seção de horóscopo do portal a partir de horoscopo.json.

Uso: python3 gerar-horoscopo-html.py [--json horoscopo.json] [--index index.html]
Lê o JSON produzido por buscar-horoscopo.py e substitui o trecho entre
<!-- HOROSCOPO-INICIO --> e <!-- HOROSCOPO-FIM --> no index.html.
"""
import html as htmlmod
import json
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

JSON_PATH = "horoscopo.json"
INDEX_PATH = "index.html"


def build_section(data):
    hoje = datetime.now(ZoneInfo('America/Sao_Paulo'))
    data_txt = hoje.strftime("%d/%m/%Y")
    data_longa = hoje.strftime("%d/%m/%Y")  # DD/MM/YYYY: o horoscopo-audio.js só reconhece este formato
    parts = []
    parts.append("<!-- HOROSCOPO-INICIO -->")
    parts.append('<section id="horoscopo" class="horoscope-section">')
    parts.append(
        '  <h2 class="section-title"><span>Horóscopo do dia</span> '
        f'<span class="horo-date">{htmlmod.escape(data_longa)}</span></h2>'
    )
    parts.append('  <div class="horo-grid">')
    for s in data["signos"]:
        parts.append('    <article class="horo-card">')
        parts.append(
            f'      <h3><span class="horo-symbol">{htmlmod.escape(s["simbolo"])}</span> '
            f'{htmlmod.escape(s["nome"])}</h3>'
        )
        parts.append(
            f'      <p class="horo-dates">{htmlmod.escape(s["datas"])} · '
            f'{htmlmod.escape(s["elemento"])}</p>'
        )
        for t in s.get("topicos", []):
            parts.append(
                f'      <p class="horo-topic"><strong>{htmlmod.escape(t["rotulo"])}:</strong> '
                f'{htmlmod.escape(t["texto"])}</p>'
            )
        if s.get("cor") and s.get("bicho"):
            parts.append(
                '      <p class="horo-topic"><strong>Cor do dia:</strong> '
                f'{htmlmod.escape(s["cor"])} · <strong>Número da sorte:</strong> '
                f'{s["numero_sorte"]} · <strong>Bicho do dia:</strong> '
                f'{htmlmod.escape(s["bicho"])}</p>'
            )
        parts.append("    </article>")
    parts.append("  </div>")
    parts.append(
        '  <p class="source">Fonte: <a href="https://joaobidu.com.br/horoscopo-do-dia/" '
        'target="_blank" rel="noopener">João Bidu — Horóscopo do dia</a> · '
        f"atualizado em {htmlmod.escape(data_txt)}</p>"
    )
    parts.append("</section>")
    parts.append("<!-- HOROSCOPO-FIM -->")
    return "\n".join(parts)


def main():
    json_path = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else JSON_PATH
    index_path = sys.argv[sys.argv.index("--index") + 1] if "--index" in sys.argv else INDEX_PATH
    with open(json_path, encoding="utf-8") as f:
        data = json.load(f)
    section = build_section(data)
    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    start = page.index("<!-- HOROSCOPO-INICIO -->")
    end = page.index("<!-- HOROSCOPO-FIM -->") + len("<!-- HOROSCOPO-FIM -->")
    page = page[:start] + section + page[end:]
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"OK: horóscopo de {len(data['signos'])} signos inserido em {index_path}")


if __name__ == "__main__":
    main()
