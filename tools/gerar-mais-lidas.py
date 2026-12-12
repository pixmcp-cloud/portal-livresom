#!/usr/bin/env python3
"""Gera /mais-lidas.json a partir de medição REAL do GA4 (2026-12-12).

O bloco "Mais lidas" da home nasce oculto e só aparece quando este arquivo
existe na raiz do portal, com dados recentes (o portal-extras.js esconde
de novo se o arquivo passar de 7 dias). Sem analytics instalado e sem
exportação real, NÃO rode isto com números inventados: ranking falso é
proibido (Ordem Mestre Editorial).

Como ligar (passo a passo):
  1. Criar a propriedade GA4 do portal e instalar a tag (Measurement ID
     G-XXXX) — etapa própria, ainda pendente.
  2. Com alguns dias de coleta, exportar no GA4 (Relatórios > Engajamento
     > Páginas e telas) um CSV com caminho da página e visualizações.
  3. Rodar:  python3 tools/gerar-mais-lidas.py exportacao-ga4.csv
  4. Publicar o mais-lidas.json gerado (commit na main). O bloco aparece
     sozinho na home; repetir a exportação ao menos 1x por semana.

O CSV precisa ter uma coluna de caminho (pagePath/Caminho da página) e uma
de visualizações (views/Visualizações). Só entram páginas /noticias/<slug>.html
que existam no noticias.json (o título exibido vem de lá, nunca do CSV).
"""
import argparse
import csv
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SLUG_RE = re.compile(r"/noticias/([a-z0-9-]+)\.html")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("csv_ga4", help="CSV exportado do GA4 (página x visualizações)")
    ap.add_argument("--saida", default=str(BASE / "mais-lidas.json"))
    ap.add_argument("--top", type=int, default=10)
    args = ap.parse_args()

    noticias = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
    if isinstance(noticias, dict):
        noticias = noticias.get("noticias", [])
    titulos = {r["slug"]: r["titulo"] for r in noticias if r.get("slug") and r.get("titulo")}

    texto = Path(args.csv_ga4).read_text(encoding="utf-8-sig")
    linhas = [l for l in texto.splitlines() if l.strip() and not l.startswith("#")]
    leitor = csv.DictReader(linhas)
    if not leitor.fieldnames:
        raise SystemExit("ERRO: CSV sem cabeçalho.")
    col_pagina = next((c for c in leitor.fieldnames
                       if re.search(r"page|caminho|p[áa]gina|path", c, re.I)), None)
    col_views = next((c for c in leitor.fieldnames
                      if re.search(r"view|visualiza|screenPageViews", c, re.I)), None)
    if not col_pagina or not col_views:
        raise SystemExit(f"ERRO: colunas não reconhecidas: {leitor.fieldnames}")

    views = {}
    for linha in leitor:
        m = SLUG_RE.search(linha.get(col_pagina) or "")
        if not m or m.group(1) not in titulos:
            continue
        bruto = re.sub(r"[^\d]", "", linha.get(col_views) or "")
        if bruto:
            views[m.group(1)] = views.get(m.group(1), 0) + int(bruto)

    itens = [{"slug": s, "titulo": titulos[s], "visualizacoes": v}
             for s, v in sorted(views.items(), key=lambda kv: -kv[1]) if v > 0][:args.top]
    if len(itens) < 3:
        raise SystemExit("ERRO: menos de 3 matérias com visualização real; "
                         "não gerar ranking (bloco continua oculto).")

    dados = {
        "gerado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "fonte": "GA4 (exportação manual)",
        "itens": itens,
    }
    Path(args.saida).write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n",
                                 encoding="utf-8")
    print(f"{args.saida}: {len(itens)} matérias, líder {itens[0]['slug']} "
          f"({itens[0]['visualizacoes']} visualizações)")


if __name__ == "__main__":
    main()
