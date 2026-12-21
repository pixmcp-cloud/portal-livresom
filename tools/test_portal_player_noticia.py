import unittest
from tools.portal_player_noticia import AUDIO, CSS, JS, compact_news_player

HEAD = '<html><head><meta name="portal:audio" content="/audios/noticia.mp3"></head>'
READER = '<script src="/leitor-noticias.js?v=3" defer></script>'
PAGE = HEAD + '<body>' + READER + '</body></html>'


class CompactNewsPlayerTest(unittest.TestCase):
    def test_only_two_opt_in_tags_are_added_once(self):
        result = compact_news_player(PAGE)
        sem_tags = result.replace(CSS+'\n', '').replace('\n'+JS, '')
        self.assertEqual(
            sem_tags,
            PAGE.replace('leitor-noticias.js?v=3',
                         'leitor-noticias.js?v=20261216-botao-3d-premium'))
        self.assertEqual(compact_news_player(result), result)

    def test_old_column_page_loses_every_trace_of_old_player(self):
        # Página nascida no editor com versões antigas (caso Coluna 04
        # do Pimentel, 2026-12-21): sai compacta e com versões vigentes.
        antiga = (HEAD + '<link rel="stylesheet" href="/leitor-noticias.css">'
                  '<body><script src="/leitor-noticias.js?v=20261216-coluna-audio1" defer></script>'
                  '<script src="/portal-extras.js?v=20261215-tempos6e7" defer></script>'
                  '</body></html>')
        result = compact_news_player(antiga)
        self.assertIn(CSS, result)
        self.assertIn(JS, result)
        self.assertNotIn('coluna-audio1', result)
        self.assertNotIn('tempos6e7', result)
        self.assertIn('leitor-noticias.css?v=20261216-botao-3d-premium', result)
        self.assertIn('portal-extras.js?v=20261221-player-compacto', result)
        self.assertEqual(compact_news_player(result), result)

    def test_device_reader_unchanged_without_mp3(self):
        no_mp3 = AUDIO.sub('', PAGE)
        self.assertEqual(compact_news_player(no_mp3), no_mp3)

    def test_existing_mp3_requires_one_original_reader(self):
        with self.assertRaises(ValueError):
            compact_news_player(PAGE.replace(READER, ''))
        with self.assertRaises(ValueError):
            compact_news_player(PAGE.replace(READER, READER+READER))
