#!/usr/bin/env python3
"""Correção 13/12/2026 23:09 (ordem do Maikon): logo do topo em toda a
largura nas páginas de matéria + texto do player sem mencionar IA.

Causa: a regra full-width existe no fim do style.css e inline na home,
mas as páginas de matéria carregavam ../style.css SEM versão (cache
antigo no aparelho) e sem a regra inline — valia o style inline da
imagem (min(440px,85vw)), logo pequena com margens ("figurinha colada").

Patch cirúrgico em noticias/*.html (sem regenerar pelo template, para
não regredir páginas premium/extras): versiona o style.css, injeta a
mesma regra da home no head, sobe a versão dos portal-extras e injeta
script mínimo que troca só o texto "voz de IA" do player (o
leitor-noticias.js é asset protegido e não é alterado).
A fonte para postagens novas é gerar-portal.py (render_artigo).
"""
from pathlib import Path

BASE = Path(__file__).resolve().parent
ESTILO = (
    "<style>/* Logo do Portal em toda a largura do topo "
    "(ordem do Maikon 2026-12-11/13): ponta a ponta, sem "
    "margem lateral, teto de altura no desktop. */\n"
    ".masthead .logo-row{max-width:none;padding:0;}\n"
    ".masthead .logo{display:block;}\n"
    ".masthead .logo img{width:100% !important;max-width:none;"
    "height:auto;max-height:340px;object-fit:cover;"
    "object-position:center;display:block;margin:0;}\n"
    ".masthead .tagline{text-align:center;padding:10px 16px 14px;"
    "margin:0;}</style>\n"
)
SCRIPT = (
    "<script>/* pl-narracao-reporter: texto do player sem "
    "mencionar IA (regra do Maikon) */(function(){function f(){"
    "var p=document.querySelector('.pl-recorded-heading p');"
    "if(p&&/voz de IA/i.test(p.textContent))"
    "p.textContent='Narração: repórter do Portal LivreSom.';}"
    "f();if(window.MutationObserver){var o=new MutationObserver(f);"
    "o.observe(document.body,{childList:true,subtree:true});"
    "setTimeout(function(){o.disconnect();},10000);}})();</script>\n"
)

alteradas = []
for pagina in sorted((BASE / "noticias").glob("*.html")):
    html = pagina.read_text(encoding="utf-8")
    novo = html
    novo = novo.replace('href="../style.css"',
                        'href="../style.css?v=20261213-logo-largura"', 1)
    novo = novo.replace('href="/style.css"',
                        'href="/style.css?v=20261213-logo-largura"', 1)
    novo = novo.replace("portal-extras.css?v=20261212-extras1",
                        "portal-extras.css?v=20261213-logo1")
    novo = novo.replace("portal-extras.js?v=20261212-extras1",
                        "portal-extras.js?v=20261213-logo1")
    novo = novo.replace("portal-extras.js?v=20261213-banner1",
                        "portal-extras.js?v=20261213-logo1")
    if ".masthead .logo img{width:100%" not in novo:
        novo = novo.replace("</head>", ESTILO + "</head>", 1)
    if "pl-narracao-reporter" not in novo:
        novo = novo.replace("</body>", SCRIPT + "</body>", 1)
    if novo != html:
        pagina.write_text(novo, encoding="utf-8")
        alteradas.append(pagina.name)

print(f"{len(alteradas)} páginas de matéria corrigidas")
for nome in alteradas[:5]:
    print(" -", nome)
