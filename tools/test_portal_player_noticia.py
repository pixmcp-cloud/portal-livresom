import unittest
from tools.portal_player_noticia import AUDIO, CSS, JS, OLD_REF, compact_news_player

LEGACY = '<link rel="stylesheet" href="/leitor-noticias.css?v=old"><script src="/leitor-noticias.js?v=old" defer></script>'
ADAPTER = '<link rel="stylesheet" href="/portal-player-editorial.css?v=ref"><script src="/portal-player-editorial.js?v=ref" defer></script>'
MP3 = '<meta name="portal:audio" content="/audios/som.mp3">'
PROOF = '<main><h1>Exemplo</h1><p>Conteúdo original.</p></main>'
def html(head):
    return '<!doctype html><html><head>'+head+'</head><body>'+PROOF+'</body></html>'

class TestCompactPlayer(unittest.TestCase):
    def test_paths(self):
        for assets in (LEGACY, LEGACY + ADAPTER):
            for audio in ('', MP3):
                with self.subTest(assets=assets,audio=audio):
                    result=compact_news_player(html(assets+audio))
                    self.assertEqual(result.count(CSS),1)
                    self.assertEqual(result.count(JS),1)
                    self.assertNotRegex(result,OLD_REF)
                    self.assertIn(PROOF,result)
                    self.assertEqual(bool(AUDIO.search(result)),bool(audio))
                    self.assertEqual(compact_news_player(result),result)
    def test_pages_without_reader_unchanged(self):
        self.assertEqual(compact_news_player(html('')),html(''))
    def test_legacy_is_exact_compatibility_mirror(self):
        from pathlib import Path
        root=Path(__file__).resolve().parents[1]
        self.assertEqual((root/'leitor-noticias.js').read_bytes(), (root/'portal-leitor-compacto.js').read_bytes())
        self.assertIn('/portal-comentarios-qa/mount.js', (root/'portal-leitor-compacto.js').read_text())
        self.assertIn('/portal-leitor-compacto.js?v=2', (root/'sw.js').read_text())
    def test_fails_closed(self):
        for bad in (MP3, LEGACY+LEGACY, CSS, CSS+JS+LEGACY, CSS+CSS+JS):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    compact_news_player(html(bad))

if __name__ == '__main__':
    unittest.main()
