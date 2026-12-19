#!/usr/bin/env python3
"""Gera vídeos verticais 9:16 do horóscopo para o Status do WhatsApp.

O Status não aceita MP3 puro (só foto/vídeo/texto/voz gravada) e corta
vídeo em 60s; a narração de Madame Astra, taróloga do Portal, tem ~2min, então cada signo vira
partes de até 58s: card vertical (720x1280) + trecho do áudio.
Saída: videos/horoscopo-status/<data>/<signo>-pN.mp4 e campo "status"
em horoscopo-audio.json. Rodar depois de gerar os MP3s do dia.
"""
import json, math, random, subprocess, sys, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PART = 58.0
W, H = 720, 1280
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(p, s): return ImageFont.truetype(p, s)
def center(d, y, text, f, fill):
    w = d.textlength(text, font=f); d.text(((W - w) / 2, y), text, font=f, fill=fill)
    return y + f.size

def card(sign, date_br, part, total):
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):  # roxo profundo -> violeta
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(38 + 40 * t), int(16 + 10 * t), int(78 + 60 * t)))
    rnd = random.Random(sign["slug"])
    for _ in range(140):
        x, y, r = rnd.randrange(W), rnd.randrange(H), rnd.choice([1, 1, 2])
        d.ellipse([x, y, x + r, y + r], fill=(255, 240, 200))
    d.rounded_rectangle([36, 36, W - 36, H - 36], 28, outline=(212, 175, 55), width=3)
    y = center(d, 90, "PORTAL LIVRESOM", font(SANS, 34), (212, 175, 55)) + 8
    y = center(d, y, "HORÓSCOPO DO DIA", font(SERIF, 44), (255, 255, 255)) + 30
    # círculo com símbolo
    cx, cy, r = W // 2, y + 130, 130
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(52, 24, 102), outline=(212, 175, 55), width=4)
    f = font(SANS, 150)
    sym = sign.get("simbolo", "✦")
    tw = d.textlength(sym, font=f)
    d.text((cx - tw / 2, cy - 95), sym, font=f, fill=(255, 215, 120))
    y = cy + r + 36
    y = center(d, y, sign["nome"].upper(), font(SERIF, 84), (255, 255, 255)) + 6
    y = center(d, y, f"{sign.get('datas','')}  •  {date_br}", font(SANS_R, 34), (230, 220, 255)) + 34
    abertura = (sign.get("abertura") or "").split(". Hoje")[0] + "."
    for line in textwrap.wrap(abertura, 34)[:5]:
        y = center(d, y, line, font(SANS_R, 33), (245, 242, 255)) + 8
    if total > 1:
        center(d, H - 265, f"PARTE {part} DE {total}", font(SANS, 40), (212, 175, 55))
    center(d, H - 195, "Madame Astra, taróloga do Portal", font(SANS, 26), (255, 215, 120))
    center(d, H - 140, "portal.livresom.com", font(SANS, 30), (255, 255, 255))
    return img

def main():
    # Uso: gerar-horoscopo-status.py [--amanha]
    # --amanha gera os vídeos da edição de amanhã (horoscopo-amanha.json +
    # campo "amanha" do horoscopo-audio.json), reaproveitados no dia seguinte.
    amanha = "--amanha" in sys.argv
    audio = json.loads((ROOT / "horoscopo-audio.json").read_text())
    horo = json.loads((ROOT / ("horoscopo-amanha.json" if amanha else "horoscopo.json")).read_text())
    bloco = audio["amanha"] if amanha else audio
    edition = bloco["edition"]
    assert horo["data"] == edition, (horo["data"], edition)
    date_br = "/".join(reversed(edition.split("-")))
    outdir = ROOT / "videos" / "horoscopo-status" / edition
    outdir.mkdir(parents=True, exist_ok=True)
    tmp = outdir / "_cards"; tmp.mkdir(exist_ok=True)
    for sign in horo["signos"]:
        slug = sign["slug"]; rec = bloco["signs"][slug]
        mp3 = ROOT / rec["src"].lstrip("/")
        total = math.ceil(rec["seconds"] / PART)
        paths = []
        for i in range(total):
            img = card(sign, date_br, i + 1, total)
            png = tmp / f"{slug}-p{i+1}.png"; img.save(png)
            mp4 = outdir / f"{slug}-p{i+1}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", "2", "-i", str(png),
                            "-ss", str(i * PART), "-t", str(PART), "-i", str(mp3),
                            "-shortest", "-r", "2", "-c:v", "libx264", "-preset", "medium", "-tune", "stillimage",
                            "-crf", "32", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "48k",
                            "-t", str(PART), "-movflags", "+faststart", str(mp4)], check=True)
            paths.append(f"/videos/horoscopo-status/{edition}/{slug}-p{i+1}.mp4")
            print(mp4.name, mp4.stat().st_size)
        rec["status"] = paths
    (ROOT / "horoscopo-audio.json").write_text(json.dumps(audio, ensure_ascii=False, indent=1))
    print("OK", edition)

if __name__ == "__main__":
    main()
