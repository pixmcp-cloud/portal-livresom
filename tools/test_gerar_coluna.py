"""Local QA; only synthetic articles in temporary copies of real layouts."""
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile
import unittest

TOOLS = Path(__file__).resolve().parent
SITE = TOOLS.parent
spec = importlib.util.spec_from_file_location("gerar_coluna", TOOLS / "gerar-coluna.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CatalogoTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.site = Path(self.tmp.name)
        for nome in ("colunas.json", "colunistas.html", "franco.html", "maikon.html", "pimentel.html"):
            shutil.copyfile(SITE / nome, self.site / nome)
        (self.site / "images").mkdir()
        (self.site / "images/teste.jpg").touch()

    def publicar(self, autor):
        return module.gerar(dict(autor=autor, titulo=r'Teste \1 <texto>',
            subtitulo='Linha fina', texto='<em>Sem HTML autoral</em>',
            slug='teste-isolado', foto='images/teste.jpg', legenda='Foto de teste',
            credito='Crédito de teste', data='2026-12-16'), self.site)

    def confirmar(self, autor):
        destino, url = self.publicar(autor)
        link = f"/{autor}/teste-isolado.html"
        self.assertTrue(url.endswith(link))
        artigo = destino.read_text()
        self.assertIn('Opinião e visão pessoal do colunista.', artigo)
        self.assertIn('&lt;em&gt;', artigo)
        self.assertIn('data-pl-column-audio', artigo)
        perfil = (self.site / f"{autor}.html").read_text()
        self.assertIn(f'href="{link}"', perfil)
        self.assertIn('class="fr-artigo-card"', perfil)
        self.assertEqual(perfil.count('<section class="fr-feed"'), 1)
        publico = (self.site / "colunistas.html").read_text()
        self.assertIn(f'href="{link}"', publico)
        self.assertIn(r'\1 &lt;texto&gt;', publico)
        self.assertEqual(json.loads((self.site / "colunas.json").read_text())["artigos"][0]["url"], url)

    def test_primeira_coluna_franco(self):
        self.confirmar('franco')
        self.assertNotIn('A coluna do Franco está chegando', (self.site / 'franco.html').read_text())

    def test_primeira_coluna_maikon(self):
        self.confirmar('maikon')

    def test_coluna_existente_pimentel_continua(self):
        self.confirmar('pimentel')
        self.assertIn('coluna-01-presidente-camara-balneario-gaivota', (self.site / 'pimentel.html').read_text())

    def test_cartao_invalido_falha_sem_publicar(self):
        path = self.site / 'colunistas.html'
        path.write_text(path.read_text().replace('class="pl-colunista"', 'class="invalida"'))
        antes = {p: p.read_bytes() for p in self.site.glob('*.html')}
        with self.assertRaises(SystemExit):
            self.publicar('franco')
        self.assertFalse((self.site / 'franco/teste-isolado.html').exists())
        self.assertEqual(antes, {p: p.read_bytes() for p in antes})

if __name__ == "__main__":
    unittest.main()
