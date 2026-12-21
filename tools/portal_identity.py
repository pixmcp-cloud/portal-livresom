"""Contrato da identidade pública. Sem regeneração de matéria ou alteração de conteúdo."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import argparse, re, sys, xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ORIGIN = 'portal.livresom.com'
ASSETS = {
    'portal-nav.css': ('head', 'link', '/portal-nav.css?v=1'),
    'portal-identidade.css': ('head', 'link', '/portal-identidade.css?v=20261214-cabecalho1'),
    'portal-identidade.js': ('head', 'script', '/portal-identidade.js?v=20261214-cabecalho1'),
    'portal-nav.js': ('body', 'script', '/portal-nav.js?v=15'),
}
PUBLIC_ROOTS = set('sobre contato anuncie colunistas agenda utilidade expediente autor-maikon-cristian correcoes privacidade transparencia-ia cidades horoscopo videos tempo salvetti-gaivota'.split())
# GA4 do Portal LivreSom (conta portallivresom@gmail.com, propriedade criada em
# 17/12/2026 por ordem do Maikon): snippet oficial no <head> de toda página
# pública, inserido por ensure_identity para páginas futuras nascerem medidas.
GA_ID = 'G-RJLD45385F'
GA_SNIPPET = ('<!-- Google tag (gtag.js) -->\n'
              '<script async src="https://www.googletagmanager.com/gtag/js?id=' + GA_ID + '"></script>\n'
              '<script>\n'
              'window.dataLayer = window.dataLayer || [];\n'
              'function gtag(){dataLayer.push(arguments);}\n'
              "gtag('js', new Date());\n"
              "gtag('config', '" + GA_ID + "');\n"
              '</script>\n')
PRIVATE = re.compile(r'(^|[-_])(admin|login|comercial|teste|test|preview|backup|rascunho|private)([-_.]|$)', re.I)

# URL editorial histórica que aponta para a publicação original, não para outra matéria.
EDITORIAL_ALIASES = {
    'criciuma-praca-resistencia-democratica-santa-luzia-revitalizada-entregue.html':
        'praca-santa-luzia-criciuma.html',
}


class EditorialRoute(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.area = ''
        self.canonicals = []
        self.refreshes = []
        self.links = []
        self.articles = 0
        self.redirect_markup = True
        self.feed(source)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ('head', 'body'):
            self.area = tag
        if tag not in ('html', 'head', 'body', 'title', 'meta', 'link', 'p', 'a'):
            self.redirect_markup = False
        if tag == 'link' and 'canonical' in (a.get('rel') or '').lower().split():
            self.canonicals.append((self.area, a.get('href')))
        if tag == 'meta' and (a.get('http-equiv') or '').strip().lower() == 'refresh':
            self.refreshes.append((self.area, a.get('content') or ''))
        if tag == 'a':
            self.links.append((self.area, a.get('href')))
        if tag == 'article':
            self.articles += 1

    def handle_endtag(self, tag):
        if tag in ('head', 'body'):
            self.area = ''


def valid_editorial_alias(root, path, source):
    target_name = EDITORIAL_ALIASES.get(path.name)
    if path.parent != root/'noticias' or target_name is None:
        return False
    local = '/noticias/' + target_name
    url = 'https://' + ORIGIN + local
    alias = EditorialRoute(source)
    if (not alias.redirect_markup or alias.canonicals != [('head', url)]
            or len(alias.refreshes) != 1 or alias.refreshes[0][0] != 'head'
            or alias.links not in ([('body', local)], [('body', url)])):
        return False
    match = re.fullmatch(r'0\s*;\s*url\s*=\s*(\S+)', alias.refreshes[0][1].strip(), re.I)
    if not match or match[1] not in (local, url):
        return False
    target = root/'noticias'/target_name
    if not target.is_file() or target.is_symlink():
        return False
    canonical = EditorialRoute(target.read_text(encoding='utf-8'))
    # A matéria de destino permanece sujeita a todas as verificações normais.
    return canonical.canonicals == [('head', url)] and not canonical.refreshes and canonical.articles > 0


class Scan(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=False)
        self.where = ''
        self.in_masthead = False
        self.mastheads = self.navs = 0
        self.refs = {name: [] for name in ASSETS}
        self.raws = {name: [] for name in ASSETS}
        self.feed(source)
        self.close()
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get('class') or '').split()
        if tag in ('head', 'body'):
            self.where = tag
        if tag == 'header' and 'masthead' in classes:
            self.in_masthead = True
            self.mastheads += 1
        if tag == 'nav' and self.in_masthead and 'main-nav' in classes:
            self.navs += 1
        if tag in ('link', 'script'):
            value = a.get('href' if tag == 'link' else 'src') or ''
            name = urlsplit(value).path.rsplit('/', 1)[-1]
            if name in self.refs:
                self.refs[name].append((self.where, tag, value, a))
                self.raws[name].append(self.get_starttag_text())
    def handle_endtag(self, tag):
        if tag in ('head', 'body'):
            self.where = ''
        if tag == 'header':
            self.in_masthead = False

def valid_ref(name, entry):
    area, tag, url, attrs = entry
    expected_area, expected_tag, expected_url = ASSETS[name]
    if (area, tag, url) != (expected_area, expected_tag, expected_url):
        return False
    if tag == 'link':
        return 'stylesheet' in (attrs.get('rel') or '').split()
    if attrs.get('type') not in (None, '', 'text/javascript', 'application/javascript'):
        return False
    return 'async' not in attrs and ('defer' in attrs) == (name == 'portal-nav.js')

def problems(source):
    scan = Scan(source)
    errors = []
    if scan.mastheads != 1 or scan.navs != 1:
        errors.append('expected one masthead and one main-nav')
    for name, entries in scan.refs.items():
        if len(entries) != 1 or not valid_ref(name, entries[0]):
            errors.append(name + ': expected exactly one correctly placed/versioned reference')
    if source.count(GA_SNIPPET) != 1:
        errors.append('ga4: expected exactly one official gtag snippet in head')
    return errors

def insert_before(source, close, addition):
    matches = list(re.finditer(r'</'+close+r'\s*>', source, re.I))
    if len(matches) != 1:
        raise ValueError('expected one closing '+close)
    i = matches[0].start()
    return source[:i] + addition + source[i:]

def ensure_identity(source):
    """Idempotent, surgical insertion; fails closed on conflicting or duplicate tags."""
    scan = Scan(source)
    if scan.mastheads != 1:
        raise ValueError('missing or duplicate masthead')
    if scan.navs == 0:
        source = insert_before(source, 'header', '<nav class="main-nav" aria-label="Navegação"><a class="nav-link" href="/">Início</a></nav>')
    elif scan.navs != 1:
        raise ValueError('duplicate main-nav')
    for name, (area, tag, url) in ASSETS.items():
        entries = scan.refs[name]
        if entries:
            if len(entries) != 1:
                raise ValueError('duplicate identity reference: '+name)
            if not valid_ref(name, entries[0]):
                area0, tag0, url0, attrs0 = entries[0]
                # Migrate only a known old, local version with otherwise correct semantics.
                if (name == 'portal-nav.js' and url0 in ('/portal-nav.js?v=5','/portal-nav.js?v=6','/portal-nav.js?v=7','/portal-nav.js?v=8','/portal-nav.js?v=9','/portal-nav.js?v=10','/portal-nav.js?v=11','/portal-nav.js?v=12')
                        and valid_ref(name,(area0,tag0,url,attrs0))):
                    raw = scan.raws[name][0]
                    if source.count(raw) != 1:
                        raise ValueError('ambiguous legacy reference')
                    source = source.replace(raw, raw.replace(url0,url,1),1)
                else:
                    raise ValueError('conflicting existing identity reference: '+name+' '+url0+' in '+area0)
            continue
        markup = ('<link rel="stylesheet" href="'+url+'">' if tag == 'link' else
                  '<script src="'+url+'"'+(' defer' if area == 'body' else '')+'></script>')
        source = insert_before(source, area, markup)
    if GA_ID in source and source.count(GA_SNIPPET) != 1:
        raise ValueError('conflicting or duplicate GA4 snippet')
    if GA_SNIPPET not in source:
        source = insert_before(source, 'head', GA_SNIPPET)
    issues = problems(source)
    if issues:
        raise ValueError('; '.join(issues))
    return source

def public_paths(root=ROOT):
    """All canonical sitemap routes + whole editorial/municipal archives + public branded root pages."""
    paths = {root/'index.html'} | {root/(p+'.html') for p in PUBLIC_ROOTS}
    for loc in ET.parse(root/'sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc'):
        u = urlsplit(loc.text or '')
        if u.scheme != 'https' or u.netloc != ORIGIN:
            raise ValueError('unexpected sitemap origin')
        rel = u.path.lstrip('/') or 'index.html'
        if '..' in Path(rel).parts or not rel.endswith('.html'):
            raise ValueError('unexpected sitemap route '+rel)
        paths.add(root/rel)
    for folder in ('noticias', 'cidades'):
        paths.update((root/folder).glob('*.html'))
    for p in root.glob('*.html'):
        if PRIVATE.search(p.stem):
            continue
        source = p.read_bytes().decode('utf-8')
        if Scan(source).mastheads and re.search(r'<link\b[^>]*rel=["\']canonical["\'][^>]*portal\.livresom\.com',source,re.I):
            paths.add(p)
    return sorted(paths)

def audit(root=ROOT):
    errors = []
    paths = public_paths(root)
    for p in paths:
        rel = str(p.relative_to(root))
        if not p.is_file():
            errors.append(rel+': missing public page')
            continue
        source = p.read_bytes().decode('utf-8')
        if p == root/'index.html':
            scan = Scan(source)
            if scan.mastheads != 1 or scan.navs != 1 or 'id="pl-theme-toggle"' not in source or '20261214-colunistas1' not in source or 'portal-livresom-theme' not in source:
                errors.append(rel+': protected home theme missing')
            for name in ('portal-nav.css','portal-nav.js'):
                if len(scan.refs[name]) != 1 or not valid_ref(name, scan.refs[name][0]):
                    errors.append(rel+': invalid '+name)
            if scan.refs['portal-identidade.js'] or scan.refs['portal-identidade.css']:
                errors.append(rel+': internal theme must not override home')
            if source.count(GA_SNIPPET) != 1:
                errors.append(rel+': ga4 expected exactly one official gtag snippet in head')
            continue
        if valid_editorial_alias(root, p, source):
            continue
        errors.extend(rel+': '+e for e in problems(source))
    return paths, errors

def repair(root=ROOT):
    pending = []
    for p in public_paths(root):
        if p == root/'index.html':
            continue
        original = p.read_bytes().decode('utf-8')
        if valid_editorial_alias(root, p, original):
            continue
        try:
            fixed = ensure_identity(original)
        except ValueError as exc:
            raise ValueError(str(p.relative_to(root))+': '+str(exc)) from exc
        if fixed != original:
            pending.append((p, original, fixed))
    for p, original, fixed in pending:
        p.write_bytes(fixed.encode('utf-8'))
    paths, errors = audit(root)
    if errors:
        for p, original, _ in pending:
            p.write_bytes(original.encode('utf-8'))
        raise ValueError('\n'.join(errors))
    print('IDENTITY REPAIRED', len(pending), 'of', len(paths), 'public pages', flush=True)
    for p, _, _ in pending:
        print('REPAIRED', p.relative_to(root))
    return pending

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repair', action='store_true', help='local additive repair; no publish')
    parser.add_argument('--check', action='store_true', help='read-only audit (default)')
    args=parser.parse_args()
    try:
        if args.repair:
            repair()
        paths, errors=audit()
        if errors:
            print('\n'.join(errors))
            return 1
        print('PASS PUBLIC IDENTITY',len(paths),'pages, canonical routes + all archives')
        return 0
    except Exception as exc:
        print('BLOCKED PUBLIC IDENTITY:',exc)
        return 1

if __name__=='__main__':
    sys.exit(main())
