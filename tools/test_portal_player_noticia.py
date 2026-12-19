import unittest
from tools.portal_player_noticia import AUDIO, CSS, JS, compact_news_player

HEAD = '<html><head><meta name="portal:audio" content="/audios/noticia.mp3"></head>'
READER = '<script src="/leitor-noticias.js?v=3" defer></script>'
PAGE = HEAD + '<body>' + READER + '</body></html>'


class CompactNewsPlayerTest(unittest.TestCase):
    def test_only_two_opt_in_tags_are_added_once(self):
        result = compact_news_player(PAGE)
        self.assertEqual(result.replace(CSS+'\n', '').replace('\n'+JS, ''), PAGE)
        self.assertEqual(compact_news_player(result), result)

    def test_device_reader_unchanged_without_mp3(self):
        no_mp3 = AUDIO.sub('', PAGE)
        self.assertEqual(compact_news_player(no_mp3), no_mp3)

    def test_existing_mp3_requires_one_original_reader(self):
        with self.assertRaises(ValueError):
            compact_news_player(PAGE.replace(READER, ''))
        with self.assertRaises(ValueError):
            compact_news_player(PAGE.replace(READER, READER+READER))
