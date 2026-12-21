"""Valida datas declaradas nas atualizações de matérias, sem reescrever arquivos."""
import argparse
from datetime import date, datetime, time
from html.parser import HTMLParser
import hashlib
import json
from pathlib import Path
import re
import sys
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as ET

SITE = 'https://portal.livresom.com/'
BRT = ZoneInfo('America/Sao_Paulo')
NS = '{http://www.sitemaps.org/schemas/sitemap/0.9}'
NEWS = '{http://www.google.com/schemas/sitemap-news/0.9}'
MONTHS = {m: n for n, m in enumerate(
    'janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro'.split(), 1)}
MARK = re.compile(
    r'^\s*(?:Atualiza[cç][aã]o|Nota de corre[cç][aã]o)\s*[-–—:]\s*'
    r'(?:(?P<numeric>\d{2}/\d{2}/\d{4})(?!\d)|'
    r'(?P<day>\d{1,2}) de (?P<month>[a-zç]+) de (?P<year>\d{4})(?!\d))'
    r'(?:\s*,?\s*(?:hr\s*|às\s*|[·–—-]\s*)?'
    r'(?P<hour>\d{1,2})(?::(?P<colon>\d{2})|h(?P<hminute>\d{2})?)(?!\d))?'
    r'\s*(?=[:.·–—-]|$)', re.I)
ARTICLES = {'NewsArticle', 'Article', 'ReportageNewsArticle', 'OpinionNewsArticle', 'BlogPosting'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())


class ArticleHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.paragraphs = []
        self.json_ld = []
        self.body_text = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        a = dict(attrs)
        classes = set((a.get('class') or '').split())
        body, hidden = self.stack[-1][1:3] if self.stack else (False, False)
        body = body or 'artigo-corpo' in classes
        hidden = hidden or tag in ('template', 'noscript') or 'hidden' in a or bool(
            classes & {'relacionadas', 'related', 'artigo-relacionadas'})
        capture = ('paragraph' if tag in ('p', 'h2', 'h3', 'h4') and body and not hidden else
                   'json' if tag == 'script' and a.get('type', '').lower() == 'application/ld+json' else None)
        self.stack.append((tag, body, hidden, capture, []))

    def handle_startendtag(self, tag, attrs):
        if tag not in VOID:
            self.handle_starttag(tag, attrs)
            self.handle_endtag(tag)

    def _finish(self, end):
        for _, _, _, capture, parts in self.stack[end:]:
            if capture:
                (self.paragraphs if capture == 'paragraph' else self.json_ld).append(''.join(parts))
        del self.stack[end:]

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                self._finish(i)
                return

    def handle_data(self, data):
        if self.stack and self.stack[-1][1] and not self.stack[-1][2] and not any(
                v[0] in ('script', 'style') for v in self.stack):
            self.body_text.append(data)
        for tag, _, hidden, capture, parts in reversed(self.stack):
            if capture == 'json' or (capture == 'paragraph' and not hidden):
                parts.append(data)
                break
            if hidden or tag in ('script', 'style'):
                break


def structured_articles(raw):
    def entities(item):
        if isinstance(item, list):
            for entity in item:
                yield from entities(entity)
        elif isinstance(item, dict):
            kinds = item.get('@type', [])
            if ARTICLES.intersection([kinds] if isinstance(kinds, str) else kinds or []):
                yield item
            yield from entities(item.get('@graph'))
    result = []
    for script in raw:
        try:
            result.extend(entities(json.loads(script)))
        except (json.JSONDecodeError, TypeError):
            continue
    return result


def material_update(paragraphs):
    marks = []
    for paragraph in paragraphs:
        m = MARK.match(paragraph)
        if not m:
            continue
        if m['numeric']:
            day = datetime.strptime(m['numeric'], '%d/%m/%Y').date()
        else:
            month = MONTHS.get(m['month'].casefold())
            if month is None:
                raise ValueError('mês editorial inválido')
            day = date(int(m['year']), month, int(m['day']))
        # A marker without a time establishes only the editorial day.
        clock = time(int(m['hour']), int(m['colon'] or m['hminute'] or 0)) if m['hour'] is not None else None
        marks.append((day, clock))
    return max(marks, key=lambda x: (x[0], x[1] is not None, x[1] or time.min), default=None)


def parse_iso(value):
    if not isinstance(value, str):
        raise ValueError('data ausente')
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        return date.fromisoformat(value), None
    stamp = datetime.fromisoformat(value)
    if stamp.utcoffset() is None:
        raise ValueError('data e hora sem fuso')
    local = stamp.astimezone(BRT)
    return local.date(), local


def articles(root):
    yield from root.glob('*.html')
    for name in ('noticias', 'brasil-e-mundo', 'maikon', 'pimentel', 'franco'):
        yield from (root / name).glob('*.html')


def lookup_xml(path, fields):
    out = {}
    for row in ET.parse(path).getroot().findall(NS + 'url'):
        loc = row.findtext(NS + 'loc')
        out.setdefault(loc, []).append(tuple(row.findtext(f) for f in fields))
    return out


def inspect(root):
    signatures = {}
    general = lookup_xml(root / 'sitemap.xml', [NS + 'lastmod'])
    news = lookup_xml(root / 'sitemap-news.xml', [NEWS + 'news/' + NEWS + 'publication_date'])
    issues, checked = [], 0
    for path in sorted(articles(root)):
        source = path.read_text(encoding='utf-8')
        if 'artigo-corpo' not in source or not re.search(r'atualiza[cç][aã]o|nota de corre[cç][aã]o', source, re.I):
            continue
        parser = ArticleHTML()
        parser.feed(source)
        parser.close()
        parser._finish(0)
        name = path.relative_to(root).as_posix()
        start = len(issues)
        body = ' '.join(' '.join(parser.body_text).split())
        # Only the exact inherited issue and editorial text are exempt.
        def record():
            for issue in issues[start:]:
                signatures[issue] = hashlib.sha256((issue + '\n' + body).encode()).hexdigest()
        try:
            marker = material_update(parser.paragraphs)
        except ValueError as exc:
            issues.append(f'{name}: data/hora editorial inválida ({exc})')
            record()
            continue
        if marker is None:
            continue
        checked += 1
        day, clock = marker
        url = SITE + name
        data = structured_articles(parser.json_ld)
        if len(data) != 1:
            issues.append(f'{name}: esperava um único JSON-LD de matéria, encontrei {len(data)}')
            record()
            continue
        a = data[0]
        try:
            pub_day, pub = parse_iso(a.get('datePublished'))
        except ValueError as exc:
            issues.append(f'{name}: datePublished inválido ({exc}); preserve a data original')
            pub_day, pub = None, None
        mod_day = None
        try:
            mod_day, mod = parse_iso(a.get('dateModified'))
            # Do not erase a later recorded edit; the visible marker gives the minimum real edit time.
            if mod_day < day or (mod_day == day and clock is not None and
                    (mod is None or mod < datetime.combine(day, clock, BRT))):
                issues.append(f'{name}: dateModified {a.get("dateModified")} anterior à atualização editorial '
                              f'{day.isoformat()}{(" " + clock.strftime("%H:%M")) if clock else ""} BRT')
            if pub_day is not None and (mod_day < pub_day or (mod and pub and mod < pub)):
                issues.append(f'{name}: dateModified anterior à publicação original')
        except ValueError as exc:
            issues.append(f'{name}: dateModified inválido ({exc})')
        rows = general.get(url, [])
        try:
            if len(rows) != 1:
                raise ValueError(f'esperava uma URL no sitemap.xml; encontrei {len(rows)}')
            last_day, last = parse_iso(rows[0][0])
            if last_day != (mod_day if mod_day and mod_day >= day else day):
                raise ValueError(f'{rows[0][0]} não coincide com a atualização')
            if last is not None and mod_day is not None and (mod is None or last != mod):
                raise ValueError(f'{rows[0][0]} não coincide com dateModified')
        except ValueError as exc:
            issues.append(f'{name}: sitemap.xml lastmod: {exc}')
        if url in news:
            rows = news[url]
            try:
                if len(rows) != 1 or pub is None or parse_iso(rows[0][0])[1] != pub:
                    raise ValueError('deve manter o instante original de datePublished, não dateModified')
            except ValueError as exc:
                issues.append(f'{name}: sitemap-news.xml publication_date: {exc}')
        record()
    return checked, signatures


def check(root, full=False):
    checked, signatures = inspect(root)
    path = root / 'tools' / 'editorial-update-date-debt.json'
    debt = {} if full else json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(debt, dict) or any(not isinstance(key, str) or not re.fullmatch('[0-9a-f]{64}', key)
                                        for key in debt.values()):
        raise ValueError('registro histórico de datas inválido')
    current = [issue for issue, token in signatures.items() if debt.get(issue) != token]
    return checked, current, len(signatures) - len(current)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    cli.add_argument('--full', action='store_true', help='inclui desvios históricos inventariados')
    args = cli.parse_args()
    try:
        checked, issues, debt = check(args.root, full=args.full)
    except (OSError, ValueError, ET.ParseError) as exc:
        cli.exit(1, f'BLOQUEADO: datas de atualização: {exc}\n')
    if issues:
        print('\n'.join(issues), file=sys.stderr)
        cli.exit(1, f'BLOQUEADO: {len(issues)} divergências de data em {checked} matérias com atualização datada\n')
    print(f'PASS: datas editoriais conferidas em {checked} matérias com atualização datada; {debt} desvios históricos, sem regressão nova')
    return 0


if __name__ == '__main__':
    sys.exit(main())
