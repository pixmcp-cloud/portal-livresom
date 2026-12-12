#!/usr/bin/env python3
"""Otimiza foto de matéria do Portal LivreSom para WebP leve (2026-12-12).

Fluxo das edições: antes de publicar a foto de uma matéria nova, rode

    python3 tools/otimizar-imagem.py foto-original.jpg -o images/minha-foto.webp

Resultado: WebP com no máximo 120 KB (padrão) e largura máxima de 1200 px
(suficiente p/ card, matéria e compartilhamento), sem distorcer a imagem.
Com --og, gera também a versão Open Graph 1200x628 (recorte central):

    python3 tools/otimizar-imagem.py foto.jpg -o images/x.webp --og images/x-og.jpg

Nunca sobrescreve o arquivo de entrada. Não altera matérias antigas:
a troca de imagem já publicada continua exigindo nome de arquivo novo
(cache de 7 dias do servidor), conforme o Log Mestre.
"""
import argparse
import io
import sys
from pathlib import Path

from PIL import Image, ImageOps


def _melhor_qualidade(img, max_bytes):
    lo, hi, melhor = 30, 90, None
    while lo <= hi:
        q = (lo + hi) // 2
        buf = io.BytesIO()
        img.save(buf, "WEBP", quality=q, method=6)
        if buf.tell() <= max_bytes:
            melhor = (q, buf.getvalue())
            lo = q + 1
        else:
            hi = q - 1
    return melhor


def salvar_webp(img, destino, max_bytes):
    """Salva WebP cabendo em max_bytes.

    Prefere qualidade >= 55: se a foto detalhada exigir qualidade menor
    que isso na largura cheia, reduz a largura em degraus (foto um pouco
    menor e nítida vence foto grande e borrada)."""
    atual, reserva = img, None
    while True:
        melhor = _melhor_qualidade(atual, max_bytes)
        if melhor and melhor[0] >= 55:
            destino.write_bytes(melhor[1])
            return melhor[0], atual.size, len(melhor[1])
        if melhor and reserva is None:
            reserva = (melhor[0], atual.size, melhor[1])
        if atual.width <= 800:
            if reserva:
                destino.write_bytes(reserva[2])
                return reserva[0], reserva[1], len(reserva[2])
            raise SystemExit("ERRO: não coube no limite nem em 800 px de largura.")
        novo_w = int(atual.width * 0.85)
        novo_h = max(1, round(atual.height * novo_w / atual.width))
        atual = atual.resize((novo_w, novo_h), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("entrada", help="foto original (jpg/png/webp)")
    ap.add_argument("-o", "--saida", required=True, help="arquivo .webp de saída")
    ap.add_argument("--max-kb", type=int, default=120, help="teto de tamanho (padrão 120)")
    ap.add_argument("--largura", type=int, default=1200, help="largura máxima (padrão 1200)")
    ap.add_argument("--og", metavar="ARQUIVO", help="também gera OG 1200x628 neste arquivo (.jpg ou .webp)")
    args = ap.parse_args()

    entrada, saida = Path(args.entrada), Path(args.saida)
    if not entrada.is_file():
        raise SystemExit(f"ERRO: entrada não encontrada: {entrada}")
    if entrada.resolve() == saida.resolve():
        raise SystemExit("ERRO: saída igual à entrada; use outro nome de arquivo.")
    if saida.suffix.lower() != ".webp":
        raise SystemExit("ERRO: a saída principal deve ser .webp")

    antes = entrada.stat().st_size
    img = ImageOps.exif_transpose(Image.open(entrada)).convert("RGB")
    dims_antes = img.size
    if img.width > args.largura:
        h = max(1, round(img.height * args.largura / img.width))
        img = img.resize((args.largura, h), Image.LANCZOS)

    saida.parent.mkdir(parents=True, exist_ok=True)
    qualidade, dims, depois = salvar_webp(img, saida, args.max_kb * 1024)
    print(f"{entrada.name}: {antes/1024:.0f} KB ({dims_antes[0]}x{dims_antes[1]}) "
          f"-> {saida} {depois/1024:.0f} KB ({dims[0]}x{dims[1]}, WebP q{qualidade}) "
          f"= {100 - depois*100/antes:.0f}% menor")

    if args.og:
        og = Path(args.og)
        if og.resolve() == entrada.resolve():
            raise SystemExit("ERRO: --og igual à entrada; use outro nome de arquivo.")
        base = ImageOps.exif_transpose(Image.open(entrada)).convert("RGB")
        recorte = ImageOps.fit(base, (1200, 628), Image.LANCZOS)  # recorte central, sem distorcer
        og.parent.mkdir(parents=True, exist_ok=True)
        if og.suffix.lower() == ".webp":
            q, _, tam = salvar_webp(recorte, og, 200 * 1024)
            print(f"OG: {og} {tam/1024:.0f} KB (1200x628, WebP q{q})")
        else:
            recorte.save(og, "JPEG", quality=82, optimize=True, progressive=True)
            print(f"OG: {og} {og.stat().st_size/1024:.0f} KB (1200x628, JPEG q82)")


if __name__ == "__main__":
    main()
