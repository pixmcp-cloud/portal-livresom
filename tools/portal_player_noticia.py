"""Opt-in do player compacto: use só no HTML de uma matéria nova."""
import re

CSS = '<link rel="stylesheet" href="/portal-player-editorial.css?v=20261219-ref1">'
JS = '<script src="/portal-player-editorial.js?v=20261219-ref1" defer></script>'
AUDIO = re.compile(r'<meta\s+name="portal:audio"\s+content="(/audios/[a-z0-9-]+\.mp3)"\s*/?>')
READER = re.compile(r'<script\s+src="/leitor-noticias\.js(?:\?[^"]*)?"\s+defer\s*></script>')

def compact_news_player(page):
    if not AUDIO.search(page):
        return page  # Sem MP3: manter a leitura nativa já existente.
    if CSS in page and JS in page:
        return page
    readers = list(READER.finditer(page))
    if CSS in page or JS in page or len(readers) != 1 or page.count("</head>") != 1:
        raise ValueError("Não foi possível localizar o leitor original para o player compacto")
    end = readers[0].end()
    page = page[:end] + "\n" + JS + page[end:]
    return page.replace("</head>", CSS + "\n</head>", 1)
