#!/usr/bin/env python3
"""Cross-language QA using a synthetic author session, local disk and HTTP."""
from copy import deepcopy
from datetime import datetime, timezone
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from urllib.request import urlopen
import hashlib
import json
import os
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = spec_from_file_location("preparar_coluna", ROOT / "tools/preparar-publicacao-coluna.py")
WORKER = module_from_spec(SPEC)
SPEC.loader.exec_module(WORKER)

PHP_FIXTURE = """<?php
define('LS_PRO_CONTEXT', true);
require $argv[1].'/portal-profissional-lib.php';
require $argv[1].'/portal-publicacao-privada.php';
$authors=['franco'=>['name'=>'Conta de teste']];
$u=['role'=>'columnist','author'=>'franco','sub'=>'1007'];
$pic=pro_photo(base64_decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+a2ioAAAAASUVORK5CYII='));
$input=['title'=>'Coluna QA <local>','subtitle'=>'Prévia isolada','body'=>'Conteúdo local de QA.','credit'=>'Fixture','caption'=>'Foto local','tema'=>'humor'];
$id=pro_save($argv[2],$u,$authors,$input,$pic);
pro_stage_column($argv[2],$u,$authors,$id,1);
echo $id;
"""


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class TestBridge(unittest.TestCase):
    def setUp(self):
        self.t = TemporaryDirectory()
        self.addCleanup(self.t.cleanup)
        self.tmp = Path(self.t.name)
        self.site = self.tmp / "fonte"
        self.site.mkdir()
        self.out = self.tmp / "saida"
        self.private = self.tmp / "privado"
        self.private.mkdir(mode=0o700)
        for name in ("franco.html", "colunistas.html", "colunas.json", "feed.xml"):
            if name != "feed.xml":
                copyfile(ROOT / name, self.site / name)
        (self.site / "feed.xml").write_bytes(b"<rss>regional</rss>")
        (self.site / "noticias.json").write_bytes(b'{"sentinela":"regional"}')
        fixture = self.tmp / "fixture.php"
        fixture.write_text(PHP_FIXTURE, encoding="utf-8")
        ident = subprocess.check_output([os.environ.get("PHP_BIN","php"), "-n", str(fixture),
            str(ROOT), str(self.private)], text=True).strip()
        self.job = json.loads((self.private / "professional-v1" / ("publication-"+ident+".json")).read_bytes())
        self.momento = datetime(2026, 12, 17, 1, 15, tzinfo=timezone.utc)

    def preparar(self, job=None):
        return WORKER.plano(self.job if job is None else job, self.site, self.out, self.momento)

    def test_php_ate_pagina_http_local(self):
        antes = {f.name:f.read_bytes() for f in self.site.iterdir()}
        m = self.preparar()
        self.assertEqual(m["publication_date"], "2026-12-16")
        self.assertEqual(len(m["files"]), 5)
        self.assertEqual(m["status"], "staged")
        self.assertEqual(antes, {f.name:f.read_bytes() for f in self.site.iterdir()})
        self.assertEqual(m["files"]["franco.html"]["base_sha256"], hashlib.sha256(antes["franco.html"]).hexdigest())
        for p, fields in m["files"].items():
            self.assertEqual(fields["new_sha256"], hashlib.sha256((self.out / p).read_bytes()).hexdigest())
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(Quiet, directory=self.out))
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{server.server_port}"
            final = "/franco/coluna-"+self.job["id"]+".html"
            with urlopen(base + final, timeout=3) as res:
                self.assertEqual(res.status, 200)
                pagina = res.read().decode()
            self.assertIn("Coluna QA &lt;local&gt;", pagina)
            self.assertIn("Opinião e visão pessoal do colunista.", pagina)
            self.assertIn("data-pl-column-audio", pagina)
            self.assertNotIn('name="portal:audio"', pagina)
            for ruta in ("/franco.html", "/colunistas.html", "/colunas.json"):
                with urlopen(base + ruta, timeout=3) as res:
                    self.assertIn(final, res.read().decode())
            with urlopen(base + "/" + self.job["payload"]["foto"], timeout=3) as res:
                self.assertEqual(res.headers.get_content_type(), "image/png")
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)

    def test_recusa_de_troca_de_autor_e_foto(self):
        for chave, valor in (("autor", "maikon"), ("foto", "../index.html")):
            copy = deepcopy(self.job)
            copy["payload"][chave] = valor
            with self.assertRaises(ValueError):
                self.preparar(copy)
            self.assertFalse(self.out.exists())

    def test_recusa_de_imagem_corrompida(self):
        self.job["image_sha256"] = "a"*64
        with self.assertRaises(ValueError):
            self.preparar()
        self.assertFalse(self.out.exists())

    def test_recusa_de_saida_dentro_da_fonte(self):
        self.out = self.site / "publicacao"
        with self.assertRaises(ValueError):
            self.preparar()
        self.assertFalse(self.out.exists())

    def test_falha_no_catalogo_nao_deixa_pacote_incompleto(self):
        path = self.site / "colunistas.html"
        html = path.read_text()
        path.write_text(html.replace('class="pl-colunista"', 'class="inválida"'))
        with self.assertRaises(SystemExit):
            self.preparar()
        self.assertFalse(self.out.exists())

    def test_repeticao_preserva_a_primeira_preparacao(self):
        self.preparar()
        old = (self.out / "manifesto.json").read_bytes()
        with self.assertRaises(ValueError):
            self.preparar()
        self.assertEqual((self.out / "manifesto.json").read_bytes(), old)


if __name__ == "__main__":
    unittest.main()
