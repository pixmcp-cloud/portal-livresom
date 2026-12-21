"""New regression tests, independent of previous browser homologations."""
from pathlib import Path
import contextlib, importlib.util, io, sys, tempfile, unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools.portal_identity import ASSETS, ensure_identity, problems, audit, valid_editorial_alias
SAMPLE='<!doctype html><html><head><title>Original</title></head><body><header class="masthead"><nav class="main-nav"><a href="/">Início</a></nav></header><main><p>Original &amp; intacto</p></main></body></html>'
class IdentityTests(unittest.TestCase):
    def test_additive_idempotent(self):
        fixed=ensure_identity(SAMPLE)
        self.assertEqual(problems(fixed),[])
        self.assertEqual(ensure_identity(fixed),fixed)
        self.assertIn('<main><p>Original &amp; intacto</p></main>',fixed)
    def test_missing_duplicate_or_invalid(self):
        fixed=ensure_identity(SAMPLE)
        for name,(_,tag,url) in ASSETS.items():
            with self.subTest(name=name):
                self.assertTrue(problems(fixed.replace(url,'/wrong.js',1)))
                self.assertTrue(problems(fixed.replace(url,url+'-stale',1)))
                if tag=='script':
                    markup='<script src="'+url+'"></script>'
                else:
                    markup='<link rel="stylesheet" href="'+url+'">'
                broken=fixed.replace('</head>',markup+'</head>')
                self.assertTrue(problems(broken))
                with self.assertRaises(ValueError):
                    ensure_identity(broken)
    def test_wrong_loading_mode(self):
        fixed=ensure_identity(SAMPLE)
        self.assertTrue(problems(fixed.replace('portal-identidade.js?v=20261214-cabecalho1"','portal-identidade.js?v=20261214-cabecalho1" defer')))
        self.assertTrue(problems(fixed.replace('portal-nav.js?v=15" defer','portal-nav.js?v=15" async')))
    def test_fake_reference_in_comment(self):
        self.assertTrue(problems(SAMPLE.replace('</head>','<!-- <script src="/portal-identidade.js?v=20261214-cabecalho1"></script> --></head>')))
    def test_legacy_version(self):
        fixed=ensure_identity(SAMPLE)
        self.assertEqual(ensure_identity(fixed.replace('/portal-nav.js?v=15','/portal-nav.js?v=5')),fixed)
    def test_legacy_nav(self):
        legacy=SAMPLE.replace('<nav class="main-nav"><a href="/">Início</a></nav>','')
        self.assertEqual(problems(ensure_identity(legacy)),[])
    def test_actual_generator_with_fixture(self):
        spec=importlib.util.spec_from_file_location('portal_generator',ROOT/'gerar-portal.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        # Actual repository lacks the legacy article template; use a minimal test fixture only.
        fixture=SAMPLE.replace('<title>Original</title>','<title>{{PAGE_TITLE}}</title>{{AUDIO_META}}').replace('<main><p>Original &amp; intacto</p></main>','<main>{{CORPO_HTML}} {{FONTE_HTML}} <a href="{{WHATSAPP_URL}}">WhatsApp</a></main>')
        record={'slug':'qa-identity-only','titulo':'Teste isolado','cidade':'Sombrio','categoria':'AMESC','data':'2026-12-13','hora':'12:00','corpo':['Texto de teste preservado.'],'imagem':'fixture.webp','fonte_nome':'Fonte QA','fonte_url':'https://example.org'}
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'artigo.html';p.write_text(fixture,encoding='utf-8')
            with patch.object(module,'TEMPLATE_ARTIGO',p),contextlib.redirect_stdout(io.StringIO()):
                rendered=module.render_artigo(record,[record])
        self.assertEqual(problems(rendered),[])
        self.assertIn('Texto de teste preservado.',rendered)
        self.assertIn('pl-narracao-reporter',rendered)
        self.assertIn('20261213-logo1',rendered)
    def test_full_archive(self):
        paths,errors=audit(ROOT)
        self.assertGreater(len(paths),200)
        self.assertEqual(errors,[])
class EditorialAliasTests(unittest.TestCase):
    def test_current_route_and_rejected_variants(self):
        slug='criciuma-praca-resistencia-democratica-santa-luzia-revitalizada-entregue.html'
        local='/noticias/praca-santa-luzia-criciuma.html'
        canonical='https://portal.livresom.com'+local
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            (root/'noticias').mkdir()
            path=root/'noticias'/slug
            source=(ROOT/'noticias'/slug).read_text(encoding='utf-8')
            target=root/local.lstrip('/')
            original='<head><link rel="canonical" href="'+canonical+'"></head><body><article>Notícia</article></body>'
            target.write_text(original, encoding='utf-8')
            self.assertTrue(valid_editorial_alias(root,path,source))
            self.assertTrue(valid_editorial_alias(ROOT,ROOT/'noticias'/slug,source))
            cases={
                'unknown route': (root/'noticias'/'outra.html',source),
                'wrong directory': (root/slug,source),
                'external refresh': (path,source.replace('url='+local,'url=https://example.org'+local)),
                'different canonical': (path,source.replace('href="'+canonical,'href="https://example.org'+local)),
                'different fallback': (path,source.replace('href="'+local,'href="/noticias/errada.html')),
                'repeated refresh': (path,source.replace('</head>','<meta http-equiv="refresh" content="0; url='+local+'"></head>')),
                'not a redirect stub': (path,source.replace('</body>','<article>Notícia</article></body>')),
            }
            for name,(candidate,markup) in cases.items():
                with self.subTest(name=name):
                    self.assertFalse(valid_editorial_alias(root,candidate,markup))
            target.write_text(original.replace('</head>','<meta http-equiv="refresh" content="0; url=/"></head>'), encoding='utf-8')
            self.assertFalse(valid_editorial_alias(root,path,source))
            target.write_text(original.replace('<article>Notícia</article>','<p>Não é matéria</p>'), encoding='utf-8')
            self.assertFalse(valid_editorial_alias(root,path,source))
            target.unlink()
            self.assertFalse(valid_editorial_alias(root,path,source))

from tools.test_editorial_freshness import Fresh
if __name__=='__main__':unittest.main(verbosity=2)
