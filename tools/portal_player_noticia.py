"""Player compacto editorial: ÚNICO padrão de áudio do Portal.

Ordem do Maikon (2026-12-21): proibido publicar matéria/coluna nova
com o player antigo grande; qualquer traço dele sai dos caminhos de
publicação. Toda página nova ou completada (regional, Brasil e Mundo
e colunas, inclusive as nascidas no editor) passa por aqui: recebe os
assets compactos e as versões vigentes de leitor/extras, para o
celular nunca servir o player antigo do cache. Acervo já no ar não é
migrado em massa; página antiga só muda se for republicada/completada.
"""
import re

CSS = '<link rel="stylesheet" href="/portal-player-editorial.css?v=20261219-ref2">'
JS = '<script src="/portal-player-editorial.js?v=20261219-ref2" defer></script>'
AUDIO = re.compile(r'<meta\s+name="portal:audio"\s+content="(/audios/[a-z0-9-]+\.mp3)"\s*/?>')
READER = re.compile(r'<script\s+src="/leitor-noticias\.js(?:\?[^"]*)?"\s+defer\s*></script>')

VERSOES_VIGENTES = (
    (re.compile(r'/leitor-noticias\.css(?:\?[^"]*)?"'),
     '/leitor-noticias.css?v=20261216-botao-3d-premium"'),
    (re.compile(r'/leitor-noticias\.js(?:\?[^"]*)?"'),
     '/leitor-noticias.js?v=20261216-botao-3d-premium"'),
    (re.compile(r'/portal-extras\.js(?:\?[^"]*)?"'),
     '/portal-extras.js?v=20261221-player-compacto"'),
)

def _versoes_vigentes(page):
    for padrao, vigente in VERSOES_VIGENTES:
        page = padrao.sub(vigente, page)
    return page

def compact_news_player(page):
    if not AUDIO.search(page):
        return page  # Sem MP3: manter a leitura nativa já existente.
    page = _versoes_vigentes(page)
    if CSS in page and JS in page:
        return page
    readers = list(READER.finditer(page))
    if CSS in page or JS in page or len(readers) != 1 or page.count("</head>") != 1:
        raise ValueError("Não foi possível localizar o leitor original para o player compacto")
    end = readers[0].end()
    page = page[:end] + "\n" + JS + page[end:]
    return page.replace("</head>", CSS + "\n</head>", 1)
