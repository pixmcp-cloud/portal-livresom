#!/usr/bin/env python3
"""Convert a private editor request into 5 scoped deploy files, without publishing."""
import argparse
import base64
import binascii
from datetime import datetime
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import tempfile
from zoneinfo import ZoneInfo

MAX_PHOTO = 5 * 1024 * 1024
TYPE = {"image/jpeg": "jpg", "image/png": "png", "image/webp": "webp"}
# Slug canônico público (colunas.json/página/diretório) por slug gravado no
# editor privado. O cadastro privado do Maikon usa "maikon-cristian"; o
# catálogo oficial usa "maikon". Normalizar aqui, na entrada, faz todo o
# restante (gerador, commit, recibo) enxergar só o slug canônico — inclusive
# pedidos já enfileirados com o slug privado.
AUTOR_CANONICO = {"maikon-cristian": "maikon"}
SPEC = spec_from_file_location("gerador_colunas", Path(__file__).with_name("gerar-coluna.py"))
GERADOR = module_from_spec(SPEC)
SPEC.loader.exec_module(GERADOR)


def exigir(condicao, mensagem):
    if not condicao:
        raise ValueError(mensagem)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def entrada(job):
    exigir(isinstance(job, dict) and job.get("schema") == 1 and job.get("status") == "pending",
           "Solicitação privada inválida ou já processada.")
    ident, autor, rev = job.get("id"), job.get("author"), job.get("revision")
    exigir(isinstance(ident, str) and re.fullmatch(r"[a-f0-9]{32}", ident)
           and isinstance(autor, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}", autor)
           and type(rev) is int and rev > 0, "Identificação inválida.")
    original, image = job.get("payload"), job.get("image")
    exigir(isinstance(original, dict) and isinstance(image, dict), "Pacote incompleto.")
    slug = f"coluna-{ident}"
    exigir(original.get("autor") in (autor, AUTOR_CANONICO.get(autor, autor))
           and original.get("slug") == slug, "Autoria ou URL divergente.")
    mime, encoded = image.get("mime"), image.get("data")
    exigir(isinstance(mime, str) and mime in TYPE and isinstance(encoded, str)
           and len(encoded) <= 4 * ((MAX_PHOTO + 2) // 3), "Capa inválida.")
    try:
        capa = base64.b64decode(encoded, validate=True)
    except (binascii.Error, ValueError):
        raise ValueError("Capa inválida.") from None
    formato = (
        mime == "image/jpeg" and capa.startswith(b"\xff\xd8\xff")
        or mime == "image/png" and capa.startswith(b"\x89PNG\r\n\x1a\n")
        or mime == "image/webp" and capa.startswith(b"RIFF") and capa[8:12] == b"WEBP"
    )
    exigir(formato and 15 < len(capa) <= MAX_PHOTO and digest(capa) == job.get("image_sha256"),
           "Tamanho, formato ou integridade da capa inválidos.")
    canonico = AUTOR_CANONICO.get(autor, autor)
    foto = f"images/{canonico}-{slug}.{TYPE[mime]}"
    exigir(original.get("foto") in (foto, f"images/{autor}-{slug}.{TYPE[mime]}"),
           "Destino de capa divergente.")
    autor = canonico
    # Lista positiva: não herda número, arquivo de áudio, OG, data ou outras chaves
    # da solicitação. A foto e o slug são derivados da própria identidade persistida.
    pacote = {k: original.get(k) for k in ("titulo", "subtitulo", "texto", "legenda", "credito")}
    exigir(all(isinstance(v, str) and v.strip() for v in pacote.values()), "Texto, legenda ou crédito ausente.")
    return ident, rev, autor, slug, foto, capa, pacote


def ler_fonte(raiz, relativo, opcional=False):
    item = raiz / relativo
    exigir(item.resolve().is_relative_to(raiz) and not item.is_symlink(), "Caminho fora da base editorial.")
    return None if opcional and not item.exists() else item.read_bytes()


def plano(job, base, saida, momento):
    ident, rev, autor, slug, foto, capa, pacote = entrada(job)
    base = base.resolve(strict=True)
    saida = saida.absolute()
    exigir(momento.utcoffset() is not None, "O horário da publicação precisa de fuso.")
    exigir(not saida.exists() and not saida.is_symlink() and
           not saida.resolve().is_relative_to(base), "Use uma área vazia fora do site.")
    catalogo = ler_fonte(base, "colunas.json")
    registro = json.loads(catalogo)
    exigir(autor in registro["colunistas"], "Autor não cadastrado no catálogo oficial.")
    perfil = registro["colunistas"][autor]["pagina"]
    exigir(isinstance(perfil, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]{0,60}\.html", perfil)
           and perfil != "colunistas.html", "Perfil editorial inválido.")
    publicos = [f"{autor}/{slug}.html", foto, perfil, "colunistas.html", "colunas.json"]
    bases = {p: ler_fonte(base, p, p in publicos[:2]) for p in publicos}
    exigir(bases["colunas.json"] == catalogo, "O catálogo mudou; releia a versão atual.")
    exigir(all(bases[p] is None for p in publicos[:2]), "Arquivo dessa solicitação já existe; confira sem duplicar.")
    data = momento.astimezone(ZoneInfo("America/Sao_Paulo")).date().isoformat()
    pacote.update(autor=autor, slug=slug, foto=foto, data=data)
    with tempfile.TemporaryDirectory(dir=saida.parent, prefix=".ls-coluna-") as pasta:
        staged = Path(pasta) / "ready"
        staged.mkdir(mode=0o700)
        for p, previous in bases.items():
            if previous is not None:
                (staged / p).write_bytes(previous)
        (staged / foto).parent.mkdir()
        (staged / foto).write_bytes(capa)
        _, url = GERADOR.gerar(pacote, staged)
        manifesto = {
            "schema": 1, "status": "staged", "id": ident, "revision": rev,
            "author": autor, "url": url, "publication_date": data,
            "files": {p: {"base_sha256": None if bases[p] is None else digest(bases[p]),
                           "new_sha256": digest((staged / p).read_bytes())} for p in publicos},
        }
        exigir(set(publicos) == {p.relative_to(staged).as_posix() for p in staged.rglob("*") if p.is_file()},
               "O gerador produziu arquivos inesperados.")
        (staged / "manifesto.json").write_text(json.dumps(manifesto, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        exigir(not saida.exists(), "Já existe uma preparação para essa saída.")
        staged.rename(saida)
    return manifesto


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pedido", required=True, type=Path)
    ap.add_argument("--fonte", required=True, type=Path)
    ap.add_argument("--saida", required=True, type=Path)
    args = ap.parse_args()
    try:
        with args.pedido.open("rb") as f:
            raw = f.read(8 * 1024 * 1024 + 1)
        exigir(len(raw) <= 8 * 1024 * 1024, "Solicitação privada excede o tamanho permitido.")
        m = plano(json.loads(raw), args.fonte, args.saida, datetime.now(ZoneInfo("America/Sao_Paulo")))
        print(json.dumps({"status": m["status"], "files": len(m["files"])}))
    except (OSError, ValueError, KeyError, TypeError):
        ap.exit(1, "Preparação recusada: confira a solicitação e a base editorial privada.\n")


if __name__ == "__main__":
    main()
