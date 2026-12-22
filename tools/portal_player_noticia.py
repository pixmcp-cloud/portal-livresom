"""Componente compacto único para páginas novas ou republicadas."""
import re

CSS = '<link rel="stylesheet" href="/portal-leitor-compacto.css?v=3">'
JS = '<script src="/portal-leitor-compacto.js?v=3" defer></script>'
AUDIO = re.compile(r'<meta\s+name="portal:audio"\s+content="(/audios/[a-z0-9-]+\.mp3)"\s*/?>')
READER = re.compile(r'<script\s+src="/leitor-noticias\.js(?:\?[^"]*)?"\s+defer\s*></script>')
OLD_CSS = re.compile(r'<link\s+rel="stylesheet"\s+href="/(?:leitor-noticias|portal-player-editorial)\.css(?:\?[^"]*)?"\s*/?>')
OLD_ADAPTER = re.compile(r'<script\s+src="/portal-player-editorial\.js(?:\?[^"]*)?"\s+defer\s*></script>')
OLD_REF = re.compile(r'(?:src|href)="/(?:leitor-noticias|portal-player-editorial)\.(?:js|css)\b')


def compact_news_player(page):
    readers = list(READER.finditer(page))
    if CSS in page or JS in page:
        if page.count(CSS) == page.count(JS) == 1 and not OLD_REF.search(page):
            return page
        raise ValueError("Pacote compacto incompleto, duplicado ou misturado ao antigo")
    if not readers and not AUDIO.search(page) and not OLD_REF.search(page):
        return page
    if len(readers) != 1 or page.count("</head>") != 1:
        raise ValueError("Leitor original ausente, duplicado ou fora do padrão")
    page = READER.sub(lambda _: JS, page, count=1)
    page = OLD_ADAPTER.sub("", OLD_CSS.sub("", page))
    if OLD_REF.search(page):
        raise ValueError("Referência antiga não reconhecida; não publicar")
    page = re.sub(r'/portal-extras\.js(?:\?[^"]*)?"',
                  '/portal-extras.js?v=20261221-arte-proporcao"', page)
    return page.replace("</head>", CSS + "\n</head>", 1)
