#!/usr/bin/env python3
"""Edição 12:00 de 31/12/2026 Brasil e Mundo (3 matérias). Fora do feed AMESC."""
import html as H, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image
BASE = Path.home() / "workspace/portal-livresom"
sys.path.insert(0, str(BASE))
from importlib import import_module
ARTIGOS = import_module("financeiro-20270101-dados").ARTIGOS
DATA_ISO = "2027-01-01T19:00:00-03:00"; HORA = "19:00"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello, exclusiva da sessão

def esc(s): return H.escape(s, quote=True)

def imagem(a):
    src = BASE / ".tmp-financeiro-20270101/capas" / a["raw"]; dst = BASE / "images" / a["img"]
    im = Image.open(src).convert("RGB")
    w, h = im.size; alvo = 1200/800
    if w/h > alvo:
        nw = int(h*alvo); x = (w-nw)//2; im = im.crop((x,0,x+nw,h))
    else:
        nh = int(w/alvo); y = 20 if a["raw"]=="lavrov.jpg" else (h-nh)//2; im = im.crop((0,y,w,y+nh))
    im = im.resize((1200,800), Image.LANCZOS)
    from PIL import ImageDraw, ImageFont
    d = ImageDraw.Draw(im, "RGBA")
    B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    d.rectangle([0,800-190,1200,800], fill=(4,20,45,225))
    d.text((48,800-172), "FINANCEIRO DO DIA · 19H", font=ImageFont.truetype(B,40), fill=(255,210,63))
    d.text((44,800-118), "SEXTA 01/01/2027", font=ImageFont.truetype(B,84), fill=(255,255,255))
    for q in (82,76,70,64,58,52,46):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000: break
    print("capa", dst.name, dst.stat().st_size, flush=True)

def audio(a):
    dst = BASE / "audios" / f"{a['slug']}.mp3"
    if dst.exists(): print("audio existe", dst.name); return
    bruto = dst.with_name(".bruto-" + dst.name)
    texto = a["tts"]
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", a["slug"], x.stdout[:300], flush=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert "vd2_suave_cello" in x.stdout, x.stdout[:400]
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(dst)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", dst.name, dst.stat().st_size, flush=True)

# Template clonado da matéria da estreia (identidade homologada, menu PC/tablet 1 linha, nav v8)
tpl = (BASE/"brasil-e-mundo/datafolha-52-por-cento-brasileiros-brasil-otimo-bom-viver-menor-nivel-2018.html").read_text(encoding="utf-8")
head_extra = tpl.split('<meta name="portal:audio"')[1].split("</head>")[0]
head_extra = head_extra.split("\n",1)[1]  # depois da meta de áudio
masthead = re.search(r"<header class=\"masthead\">.*?</header>", tpl, re.S).group(0)
footer = re.search(r"<footer class=\"footer\">.*?</footer>", tpl, re.S).group(0)
scripts = tpl.split("</footer>")[1].replace("</body>","").replace("</html>","").strip()

def pagina(a, outros):
    url = f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html"
    img_url = f"https://portal.livresom.com/images/{a['img']}"
    cards_html = ""
    if a.get("cards"):
        inner = "".join(f'<div class="pl-servico-card"><b>{esc(b)}</b><span>{esc(t)}</span></div>' for b,t in a["cards"])
        cards_html = ('        <style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
          '.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
          '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
          '.pl-servico-card span{font-size:.98rem;line-height:1.35}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
          f'<div class="pl-servico-cards">{inner}</div>\n')
    import subprocess as _sp
    fontes_html = _sp.run(["python3", str(BASE/"tools/fonte_curta.py"), "bloco", *a["fonte_curta"].split()], capture_output=True, text=True, check=True).stdout.strip()
    tabela = ('<style>.pl-fin-tab{width:100%;border-collapse:collapse;margin:16px 0 22px;font-size:.98rem}'
      '.pl-fin-tab th,.pl-fin-tab td{padding:10px 12px;border-bottom:1px solid rgba(128,128,128,.35);text-align:left}'
      '.pl-fin-tab th{background:#0b3d91;color:#fff}.pl-fin-tab td:last-child{font-weight:700;white-space:nowrap}</style>'
      '<table class="pl-fin-tab"><tr><th>Indicador</th><th>Fechamento</th><th>Variação</th></tr>'
      '<tr><td>Salário mínimo (vale desde 01/01/2027)</td><td>R$ 1.743</td><td>+7,5% sobre 2026</td></tr>'
      '<tr><td>Dólar comercial (30/12, último pregão)</td><td>R$ 5,73</td><td>+4,39% em 2026</td></tr>'
      '<tr><td>Dólar PTAX venda/compra (Banco Central, 30/12)</td><td>R$ 5,6768 / R$ 5,6762</td><td>−0,05% no dia</td></tr>'
      '<tr><td>Euro PTAX venda/compra (30/12)</td><td>R$ 6,0288 / R$ 6,0270</td><td>−0,43% no dia</td></tr>'
      '<tr><td>Libra esterlina (fim da tarde de 30/12)</td><td>perto de R$ 7,26</td><td>—</td></tr>'
      '<tr><td>Ibovespa (30/12)</td><td>168.104,04 pts</td><td>−0,07% no dia · +4,33% em 2026</td></tr>'
      '<tr><td>Petróleo Brent (31/12)</td><td>US$ 90,26</td><td>+5,62% no dia · +48,33% em 2026</td></tr>'
      '<tr><td>Petróleo WTI (31/12)</td><td>US$ 80,64</td><td>+4,16% no dia · +40,44% em 2026</td></tr>'
      '<tr><td>Ouro (31/12)</td><td>US$ 3.575,71/onça</td><td>+1,54% no dia · −17,63% em 2026</td></tr>'
      '<tr><td>Bitcoin (31/12)</td><td>US$ 49.318,94</td><td>−1,25% no dia · −43,64% em 2026</td></tr>'
      '<tr><td>Selic</td><td>13,75% ao ano</td><td>mantida pelo Copom em dezembro</td></tr>'
      '<tr><td>IPCA de novembro (IBGE)</td><td>0,36% no mês</td><td>4,82% em 12 meses</td></tr>'
      '<tr><td>IGP-M de dezembro (FGV, 29/12)</td><td>0,43% no mês</td><td>6,73% em 2026</td></tr>'
      '<tr><td>Emprego formal — Caged de novembro</td><td>−12.751 vagas</td><td>pior novembro desde 2020</td></tr>'
      '</table>\n')
    corpo = cards_html + tabela + "\n".join(f"        <p>{esc(p)}</p>" for p in a["corpo"])
    rel = "\n".join(f'''        <article class="bm-card" data-cat="{o['cat']}">
          <span class="bm-selo">🌎 {esc(o['cat_label'])} · 01/01, {HORA}</span>
          <h3><a href="/brasil-e-mundo/{o['slug']}.html">{esc(o['titulo'])}</a></h3>
        </article>''' for o in outros[:3])
    ld = {"@context":"https://schema.org","@type":"NewsArticle",
      "mainEntityOfPage":{"@type":"WebPage","@id":url},"headline":a["titulo"],
      "description":a["subtitulo"],"image":[img_url],"datePublished":DATA_ISO,"dateModified":DATA_ISO,
      "author":{"@type":"Person","name":"Maikon Cristian",
        "@id":"https://portal.livresom.com/autor-maikon-cristian.html#person",
        "url":"https://portal.livresom.com/autor-maikon-cristian.html"},
      "publisher":{"@type":"NewsMediaOrganization","@id":"https://portal.livresom.com/#organization",
        "name":"Portal LivreSom","url":"https://portal.livresom.com",
        "logo":{"@type":"ImageObject","url":"https://portal.livresom.com/images/logo-portal.png"},
        "sameAs":["https://www.instagram.com/portal.livresom/"]},
      "articleSection":a["cat_label"],"inLanguage":"pt-BR"}
    share = "https://wa.me/?text=" + quote(a["titulo"] + " — Portal LivreSom " + url)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(a['titulo'])} — Portal LivreSom</title>
<meta name="description" content="{esc(a['subtitulo'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Portal LivreSom">
<meta property="og:title" content="{esc(a['titulo'])}">
<meta property="og:description" content="{esc(a['subtitulo'])}">
<meta property="og:image" content="{img_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="800">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{DATA_ISO}">
<meta property="article:section" content="{esc(a['cat_label'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(a['titulo'])}">
<meta name="twitter:description" content="{esc(a['subtitulo'])}">
<meta name="twitter:image" content="{img_url}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="portal:audio" content="/audios/{a['slug']}.mp3">
{head_extra}</head>
<body id="inicio">
{masthead}
<main class="layout artigo-layout">
  <article class="artigo">
    <nav class="breadcrumb" aria-label="Você está aqui">
      <a href="/index.html">Início</a> / <a href="/brasil-e-mundo.html">Brasil e Mundo</a> / {esc(a['cat_label'])}
    </nav>
    <div class="bm-hero bm-banner" style="padding:18px 20px;margin:14px 0">
      <h2 style="font-size:clamp(22px,5vw,34px);margin:0">BRASIL E MUNDO — <span>Só o que é relevante.</span></h2>
    </div>
    <span class="section-label">{esc(a['cat_label'])} · 01/01, {HORA}</span>
    <h1>{esc(a['titulo'])}</h1>
    <p class="artigo-subtitulo">{esc(a['subtitulo'])}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">1º de janeiro de 2027, às {HORA}</p>
    <figure class="artigo-cover">
      <img src="/images/{a['img']}" alt="{esc(a['alt'])}">
      <figcaption>{esc(a.get("credito","Imagem ilustrativa"))}</figcaption>
    </figure>
    <div class="artigo-corpo">
{corpo}
        {fontes_html}
        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>
    </div>
    <p class="source fonte-box">Fonte: {esc(a['fonte_nome'])}</p>
    <div class="share-row">
      <a class="whatsapp-share" href="{share}" target="_blank" rel="noopener">Compartilhar no WhatsApp</a>
      <a class="voltar-portal" href="/brasil-e-mundo.html">← Brasil e Mundo</a>
    </div>
  </article>
  <section class="relacionadas">
    <h2 class="section-title"><span>Mais de Brasil e Mundo</span></h2>
{rel}
  </section>
</main>
{footer}
{scripts}
</body>
</html>
"""

def main():
    for a in ARTIGOS: imagem(a)
    for a in ARTIGOS: audio(a)
    from tools.portal_player_noticia import compact_news_player
    for a in ARTIGOS:
        outros = [{"cat":"economia","cat_label":"Economia","slug":"financeiro-31-dezembro-2026-b3-fechada-dolar-573-petroleo-dispara-wall-street-cai","titulo":"Financeiro do dia: B3 fechada, dólar termina 2026 a R$ 5,73 e petróleo dispara com risco de ataque ao Irã"},
                  {"cat":"mundo","cat_label":"Mundo","slug":"pacote-fiscal-comeca-valer-corte-beneficios-20-por-cento-cide-digital-bancos","titulo":"Pacote fiscal começa a valer: corte de benefícios sobe a 20% e novos tributos rendem R$ 15,1 bilhões"}]
        destino = BASE/"brasil-e-mundo"/f"{a['slug']}.html"
        if destino.exists(): raise ValueError(f"slug já existe: {destino.name}")
        destino.write_text(compact_news_player(pagina(a,outros)), encoding="utf-8")
    # brasil-mundo.json: novas na frente
    dados = json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
    slugs = {d["slug"] for d in dados}
    novas = [{"slug":a["slug"],"categoria":a["cat"],"titulo":a["titulo"],"subtitulo":a["subtitulo"],
              "imagem":f"/images/{a['img']}","url":f"/brasil-e-mundo/{a['slug']}.html",
              "audio":f"/audios/{a['slug']}.mp3","data":DATA_ISO,
              "fonte":a["fonte_nome"],"fonte_url":a["fonte_url"]}
             for a in ARTIGOS if a["slug"] not in slugs]
    # Inserir na posição cronológica (topo, acima das edições anteriores)
    pos = next((i for i,d in enumerate(dados) if d.get("data","") <= DATA_ISO), len(dados))
    dados = dados[:pos] + novas + dados[pos:]
    (BASE/"brasil-mundo.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("brasil-mundo.json", len(dados))
    # Cards no topo da lista da área (preserva capa oficial/abas/responsivo)
    area = (BASE/"brasil-e-mundo.html").read_text(encoding="utf-8")
    cards = "\n".join(f'''      <article class="bm-card" data-cat="{a['cat']}" data-dia="2027-01-01" data-slug="{a['slug']}">
        <a href="/brasil-e-mundo/{a['slug']}.html"><img src="/images/{a['img']}" alt="{esc(a['alt'])}" loading="lazy"></a>
        <p class="img-caption">{esc(a.get("credito","Imagem ilustrativa"))}</p>
        <span class="bm-selo">🌎 {esc(a['cat_label'])} · 01/01, {HORA}</span>
        <h3><a href="/brasil-e-mundo/{a['slug']}.html">{esc(a['titulo'])}</a></h3>
        <p>{esc(a['subtitulo'])}</p>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
      </article>''' for a in ARTIGOS if a["slug"] not in area)
    marca = '<section class="bm-lista" aria-label="Notícias de Brasil e Mundo">'
    assert marca in area
    if cards:
        area = area.replace(marca, marca+"\n"+cards, 1)
    (BASE/"brasil-e-mundo.html").write_text(area, encoding="utf-8")
    # Sitemap
    sm = (BASE/"sitemap.xml").read_text(encoding="utf-8"); add=""
    for a in ARTIGOS:
        u = f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html"
        if u not in sm:
            add += (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2027-01-01</lastmod>\n"
                    f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
    if add:
        assert "</urlset>" in sm
        (BASE/"sitemap.xml").write_text(sm.replace("</urlset>",add+"</urlset>",1),encoding="utf-8")
    print("OK financeiro 19:00")

if __name__ == "__main__": main()
