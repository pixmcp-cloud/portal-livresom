#!/usr/bin/env python3
"""OG 1200x630 (WhatsApp) das páginas de patrocinador — ordem Maikon
15/12/2026 01:16: preview cortado porque og:image era o banner largo
1493x300. Gera og-patrocinador-<id>-20261215-v2.jpg (cache-bust 01:20, Maikon: cortado de novo) com conteúdo
na área central segura (margens laterais largas, sobrevive a crop 4:3 do WhatsApp), título e subtítulo legíveis."""
import json, os, textwrap
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
W, H = 1200, 630

def font(p, s): return ImageFont.truetype(p, s)

def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f) <= maxw: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def center(draw, lines, f, y, fill, lh):
    for ln in lines:
        draw.text(((W - draw.textlength(ln, font=f)) / 2, y), ln, font=f, fill=fill)
        y += lh
    return y

def gerar(ad):
    hero = (ad.get("pagina") or {}).get("hero")
    if hero:  # arte oficial inteira em 1200x630, sem corte (Maikon 15/12 01:28)
        img = Image.new("RGB", (W, H), (7, 22, 51))
        src = os.path.join(BASE, hero.lstrip("/").replace("-1200.webp", ".webp"))
        b = Image.open(src).convert("RGB")
        bw = round(W * 0.933); bh = round(b.height * bw / b.width)
        if bh > H: bh = H; bw = round(b.width * bh / b.height)
        img.paste(b.resize((bw, bh), Image.LANCZOS), ((W-bw)//2, (H-bh)//2))
        ImageDraw.Draw(img).rectangle([3, 3, W-4, H-4], outline=(201, 162, 39), width=6)
        out = os.path.join(BASE, f"og-patrocinador-{ad['id']}-20261215-v3.jpg")
        img.save(out, quality=88); print(out, os.path.getsize(out)); return
    img = Image.new("RGB", (W, H), (7, 22, 51))
    d = ImageDraw.Draw(img)
    for y in range(H):  # gradiente azul profundo
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(7+10*t), int(22+22*t), int(51+55*t)))
    d.rounded_rectangle([22, 22, W-23, H-23], radius=26, outline=(201, 162, 39), width=5)
    y = 72
    if ad.get("imagem"):
        src = os.path.join(BASE, ad["imagem"].lstrip("/").replace("-1200.webp", ".webp"))
        if not os.path.exists(src): src = os.path.join(BASE, ad["imagem"].lstrip("/"))
        b = Image.open(src).convert("RGB")
        bw = 820; bh = round(b.height * bw / b.width)
        b = b.resize((bw, bh), Image.LANCZOS)
        img.paste(b, ((W-bw)//2, y)); y += bh + 34
    else:
        y = 150
    tf = font(BOLD, 52 if ad.get("imagem") else 64)
    y = center(d, wrap(d, ad["titulo"], tf, 800), tf, y, (255, 255, 255), 62 if ad.get("imagem") else 76)
    sf = font(REG, 34)
    y = center(d, wrap(d, ad.get("sub", ""), sf, 780)[:2], sf, y + 10, (245, 197, 66), 44)
    ff = font(BOLD, 30)
    txt = "PORTAL LIVRESOM  •  portal.livresom.com"
    d.text(((W - d.textlength(txt, font=ff)) / 2, H - 78), txt, font=ff, fill=(219, 231, 255))
    out = os.path.join(BASE, f"og-patrocinador-{ad['id']}-20261215-v2.jpg")
    img.save(out, quality=88)
    print(out, os.path.getsize(out))

if __name__ == "__main__":
    for ad in json.load(open(os.path.join(BASE, "publicidade.json")))["anuncios"]:
        gerar(ad)
