import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from xml.sax.saxutils import escape

from editorial_update_dates import check, inspect, SITE, NS, NEWS


class UpdateDates(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        (self.root / 'noticias').mkdir()
        (self.root / 'tools').mkdir()
        self.path = 'noticias/edicao.html'
        self.debt = self.root / 'tools/editorial-update-date-debt.json'
        self.debt.write_text('{}')
        self.old = '2026-12-19T13:00:00-03:00'
        self.new = '2026-12-20T15:00:00-03:00'

    def make(self, mod=None, last='2026-12-20', news=None, paragraphs=None, related='', pub=None):
        if paragraphs is None:
            paragraphs = ('<p>Atualização — 20/12/2026 hr15:00: última.</p>'
                          '<p><strong>Atualização — 20/12/2026 hr11:00:</strong> primeira.</p>')
        script = json.dumps({'@graph': [{'@type': 'WebPage'}, {
            '@type': 'NewsArticle', 'datePublished': pub or self.old,
            'dateModified': self.new if mod is None else mod}]})
        h = ('<script type="application/ld+json">' + script + '</script>'
             '<article class="artigo"><div class="artigo-corpo">' + paragraphs
             + '</div></article><section class="relacionadas">' + related + '</section>')
        (self.root / self.path).write_text(h)
        link = '<loc>' + escape(SITE + self.path) + '</loc>'
        (self.root / 'sitemap.xml').write_text(
            '<urlset xmlns="' + NS[1:-1] + '">' +
            (f'<url>{link}<lastmod>{last}</lastmod></url>' if last else '') + '</urlset>')
        (self.root / 'sitemap-news.xml').write_text(
            '<urlset xmlns="' + NS[1:-1] + '" xmlns:news="' + NEWS[1:-1] + '">' +
            (f'<url>{link}<news:news><news:publication_date>{news}</news:publication_date></news:news></url>'
             if news else '') + '</urlset>')

    def test_updates_and_original_publication(self):
        self.make(news=self.old)
        self.assertEqual(check(self.root), (1, [], 0))

    def test_regression_matches_dazaranha(self):
        self.make(mod=self.old, last='2026-12-19')
        _, issues, _ = check(self.root)
        self.assertEqual(len(issues), 2)
        self.assertTrue(any('dateModified' in i for i in issues))
        self.assertTrue(any('lastmod' in i for i in issues))

    def test_dated_note_no_fake_time(self):
        self.make(mod='2026-12-20', paragraphs='<p>Nota de correção — 20/12/2026: ajuste.</p>')
        self.assertEqual(check(self.root), (1, [], 0))

    def test_heading_and_timezone(self):
        self.make(mod='2026-12-21T01:00:00Z', last='2026-12-20', paragraphs=
                  '<h2>Atualização — 20 de dezembro de 2026</h2>')
        self.assertEqual(check(self.root), (1, [], 0))

    def test_hour_variant(self):
        self.make(mod='2026-12-20T06:00:00-03:00', paragraphs='<p>Atualização — 20/12/2026, 06h: chuva.</p>')
        self.assertEqual(check(self.root), (1, [], 0))

    def test_related_and_unrelated_text_are_ignored(self):
        self.make(mod=self.old, last='2026-12-19',
                  paragraphs='<p>Nota geral sobre a atualização.</p><template><p>Atualização — 21/12/2026.</p></template>',
                  related='<div class="artigo-corpo"><div class="relacionadas"><p>Atualização — 21/12/2026.</p></div></div>')
        self.assertEqual(check(self.root), (0, [], 0))

    def test_missing_sitemap_entry(self):
        self.make(last=None)
        self.assertIn('encontrei 0', check(self.root)[1][0])

    def test_republishing_in_news_is_rejected(self):
        self.make(news=self.new)
        self.assertIn('instante original', check(self.root)[1][0])

    def test_invalid_editorial_date_is_visible(self):
        self.make(paragraphs='<p>Atualização — 31/02/2026 hr15:00: erro.</p>')
        self.assertIn('inválida', check(self.root)[1][0])

    def test_unedited_debt_reported_but_edit_reopens(self):
        self.make(mod=self.old)
        _, entries = inspect(self.root)
        self.debt.write_text(json.dumps(entries))
        self.assertEqual(check(self.root), (1, [], 1))
        self.assertEqual(len(check(self.root, full=True)[1]), 1)
        p = self.root / self.path
        p.write_text(p.read_text().replace('última.', 'última alteração de texto.'))
        self.assertEqual(len(check(self.root)[1]), 1)
        self.make()
        self.assertEqual(check(self.root), (1, [], 0))


if __name__ == '__main__':
    unittest.main()
