#!/usr/bin/env python3
"""Financeiro do dia 19h de 20/12/2026 (domingo, sem pregão) — Brasil e Mundo/Economia."""
import html as H, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont
BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-20T19:00:00-03:00"; HORA = "19:00"
VOZ = "avocado_v2:vd2_suave_cello"
SLUG = "financeiro-do-dia-20-dezembro-2026-dolar-ibovespa-bitcoin"
IMG = "brasil-mundo-financeiro-domingo-sem-pregao-20261220-1900.webp"
TITULO = "Financeiro do dia: domingo sem pregão mantém dólar a R$ 5,66 e Ibovespa a 165 mil; Bitcoin recua para US$ 46,6 mil"
SUB = "Valores são do fechamento de sexta-feira (18), último pregão: semana do Natal terá só três pregões na B3, com Focus na segunda e IPCA-15 na quarta"
ALT = "Mesa de casa brasileira no domingo com calculadora, caderno de contas, café e televisão com gráfico financeiro ao fundo"
FONTE = "B3, Banco Central, UOL Economia, Agência Brasil e Investing.com"
FONTE_URL = "https://economia.uol.com.br/cotacoes/noticias/redacao/2026/12/18/fechamento-bolsa-dolar-ibovespa-18-dezembro-2026.ghtm"
CORPO = [
 "Domingo sem pregão no Brasil: Bolsa e câmbio comercial não negociam no fim de semana, então os valores que valem para esta noite são os do fechamento de sexta-feira (18), o último pregão. O dólar comercial terminou a sexta cotado a R$ 5,6593 na venda, em queda de 0,33% no dia e de 1,59% na semana, mesmo com a moeda americana se valorizando no exterior. A taxa oficial do Banco Central, a PTAX de fechamento, ficou em R$ 5,6801 na compra e R$ 5,6807 na venda. O euro PTAX fechou a R$ 6,0664 na venda e a libra comercial terminou a sexta em torno de R$ 7,25.",
 "O Ibovespa, principal índice da Bolsa brasileira, encerrou a sexta praticamente estável, em alta de 0,02%, aos 165.061,41 pontos, com leve queda de 0,07% na semana. A Petrobras ajudou a sustentar o índice, acompanhando a alta do petróleo, enquanto as construtoras pesaram do outro lado. Na semana, o real foi o destaque positivo: dólar e euro recuaram, enquanto a Bolsa andou de lado, com o mercado pesando a aprovação do Orçamento de 2027 pelo Congresso e as perspectivas para a dívida pública.",
 "No petróleo, o barril do tipo Brent para entrega em fevereiro fechou a sexta acima dos US$ 90, a US$ 90,02, em alta de 0,40% no dia e de mais de 6% na semana, em meio aos ataques a embarcações no Golfo Pérsico e às preocupações com a oferta global. O WTI, referência nos Estados Unidos, fechou em torno de US$ 81. O ouro recuou: o contrato de fevereiro terminou a sexta a US$ 3.677,90 por onça-troy, em queda de 1,52% no dia, pressionado pelo dólar forte no exterior e pelas expectativas de juros elevados nos Estados Unidos.",
 "Quem se mexeu neste domingo foi o Bitcoin, que negocia todos os dias. Depois de voltar a superar os US$ 47 mil no sábado, a criptomoeda devolveu parte da alta e era negociada em torno de US$ 46,6 mil neste domingo (20), em queda de cerca de 1% em 24 horas, ainda em clima de medo extremo entre os investidores de criptoativos. O movimento de fim de semana tem menos liquidez e pode mudar até a abertura de segunda-feira: serve como termômetro do humor do mercado, não como fechamento.",
 "O pano de fundo segue sendo juros e inflação. A taxa Selic está em 13,75% ao ano, mantida pelo Copom na reunião de 8 e 9 de dezembro. O IPCA, inflação oficial medida pelo IBGE, subiu 0,36% em novembro e acumula 4,82% em 12 meses, acima do limite de tolerância da meta, de 4,5%. Não houve divulgação nova de inflação neste fim de semana; o próximo número é o IPCA-15 de dezembro, a prévia da inflação do mês, na quarta-feira (23), às 9h.",
 "A semana do Natal será curta no mercado: a B3 tem pregão normal de segunda (21) a quarta (23) e fecha na quinta (24) e na sexta (25). A segunda começa com o Boletim Focus, às 8h25, com as expectativas do mercado para inflação e juros, e a quarta concentra o IPCA-15 no Brasil e, nos Estados Unidos, o PCE, índice de inflação acompanhado de perto pelo banco central americano. Para o bolso, dólar mais barato alivia importados, combustíveis e viagens, mas petróleo acima de US$ 90 e inflação acima do teto mantêm a pressão sobre os preços e seguram a queda dos juros, o que mantém financiamento e cartão caros.",
]
TABELA = [
 ("Dólar comercial (venda) — sexta (18)", "R$ 5,6593", "−0,33% no dia · −1,59% na semana"),
 ("Dólar PTAX (compra/venda) — sexta (18)", "R$ 5,6801 / R$ 5,6807", "−0,78% no dia"),
 ("Euro PTAX (venda) — sexta (18)", "R$ 6,0664", "−0,99% no dia"),
 ("Libra comercial — sexta (18)", "≈ R$ 7,25", "fechamento do último pregão"),
 ("Ibovespa — sexta (18)", "165.061,41 pontos", "+0,02% no dia · −0,07% na semana"),
 ("Petróleo Brent (fevereiro) — sexta (18)", "US$ 90,02/barril", "+0,40% no dia · mais de +6% na semana"),
 ("Petróleo WTI — sexta (18)", "em torno de US$ 81/barril", "fechamento do último pregão"),
 ("Ouro (fevereiro) — sexta (18)", "US$ 3.677,90/onça-troy", "−1,52% no dia"),
 ("Bitcoin — domingo (20)", "em torno de US$ 46,6 mil", "queda de cerca de 1% em 24 horas"),
 ("Selic", "13,75% ao ano", "mantida pelo Copom em 9/12"),
 ("IPCA (novembro, IBGE)", "0,36% no mês", "4,82% em 12 meses"),
]
def esc(s): return H.escape(s, quote=True)

def capa():
    src = sorted((BASE/"capas-raw-financeiro-20261220").glob("*.webp"))[0]
    im = Image.open(src).convert("RGB").resize((1200,800), Image.LANCZOS)
    d = ImageDraw.Draw(im, "RGBA")
    # faixa central com data bem grande (regra capa de resumo)
    d.rectangle([0, 318, 1200, 482], fill=(0,0,0,165))
    def fonte(tam):
        for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                  "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"]:
            if Path(p).exists(): return ImageFont.truetype(p, tam)
        return ImageFont.load_default()
    d.text((600, 352), "FINANCEIRO DO DIA · 19H", font=fonte(44), fill=(255,209,26), anchor="mm", stroke_width=2, stroke_fill=(0,0,0))
    d.text((600, 428), "20/12/2026 · DOMINGO", font=fonte(72), fill=(255,255,255), anchor="mm", stroke_width=3, stroke_fill=(0,0,0))
    dst = BASE/"images"/IMG
    for q in (82,76,70,64,58,52,46):
        im.save(dst, "WEBP", quality=q, method=6)
        if dst.stat().st_size <= 120_000: break
    print("capa", dst.name, dst.stat().st_size)

def audio():
    dst = BASE/"audios"/f"{SLUG}.mp3"
    if dst.exists(): print("audio existe"); return
    bruto = dst.with_name(".bruto-"+dst.name)
    texto = TITULO + ". " + " ".join(CORPO) + " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom."
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin",
                        "--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(dst)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", dst.name, dst.stat().st_size)

tpl = (BASE/"brasil-e-mundo/raizen-vende-distribuicao-combustiveis-postos-shell-51-bilhoes.html").read_text(encoding="utf-8")
head_extra = tpl.split('<meta name="portal:audio"')[1].split("</head>")[0].split("\n",1)[1]
masthead = re.search(r"<header class=\"masthead\">.*?</header>", tpl, re.S).group(0)
footer = re.search(r"<footer class=\"footer\">.*?</footer>", tpl, re.S).group(0)
scripts = tpl.split("</footer>")[1].replace("</body>","").replace("</html>","").strip()

def pagina(outros):
    url = f"https://portal.livresom.com/brasil-e-mundo/{SLUG}.html"
    img_url = f"https://portal.livresom.com/images/{IMG}"
    linhas = "\n".join(f"          <tr><td>{esc(a)}</td><td><strong>{esc(b)}</strong></td><td>{esc(c)}</td></tr>" for a,b,c in TABELA)
    tabela = f'''        <div style="overflow-x:auto;margin:18px 0">
        <table style="width:100%;border-collapse:collapse;font-size:15px">
          <caption style="text-align:left;font-weight:700;padding:8px 0">Fechamentos do último pregão, sexta-feira, 18 de dezembro de 2026 (domingo sem pregão)</caption>
          <thead><tr><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Indicador</th><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Valor</th><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Variação</th></tr></thead>
          <tbody>
{linhas}
          </tbody>
        </table>
        </div>'''
    corpo = "\n".join(f"        <p>{esc(p)}</p>" for p in CORPO[:2]) + "\n" + tabela + "\n" + "\n".join(f"        <p>{esc(p)}</p>" for p in CORPO[2:])
    rel = "\n".join(f'''        <article class="bm-card" data-cat="{o['categoria']}">
          <span class="bm-selo">🌎 {esc(o['categoria'].capitalize())} · 20/12</span>
          <h3><a href="{o['url']}">{esc(o['titulo'])}</a></h3>
        </article>''' for o in outros[:3])
    ld = {"@context":"https://schema.org","@type":"NewsArticle",
      "mainEntityOfPage":{"@type":"WebPage","@id":url},"headline":TITULO,
      "description":SUB,"image":[img_url],"datePublished":DATA_ISO,"dateModified":DATA_ISO,
      "author":{"@type":"Person","name":"Maikon Cristian",
        "@id":"https://portal.livresom.com/autor-maikon-cristian.html#person",
        "url":"https://portal.livresom.com/autor-maikon-cristian.html"},
      "publisher":{"@type":"NewsMediaOrganization","@id":"https://portal.livresom.com/#organization",
        "name":"Portal LivreSom","url":"https://portal.livresom.com",
        "logo":{"@type":"ImageObject","url":"https://portal.livresom.com/images/logo-portal.png"},
        "sameAs":["https://www.instagram.com/portal.livresom/"]},
      "articleSection":"Economia","inLanguage":"pt-BR"}
    share = "https://wa.me/?text=" + quote(TITULO + " — Portal LivreSom " + url)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(TITULO)} — Portal LivreSom</title>
<meta name="description" content="{esc(SUB)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Portal LivreSom">
<meta property="og:title" content="{esc(TITULO)}">
<meta property="og:description" content="{esc(SUB)}">
<meta property="og:image" content="{img_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="800">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{DATA_ISO}">
<meta property="article:section" content="Economia">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(TITULO)}">
<meta name="twitter:description" content="{esc(SUB)}">
<meta name="twitter:image" content="{img_url}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="portal:audio" content="/audios/{SLUG}.mp3">
{head_extra}</head>
<body id="inicio">
{masthead}
<main class="layout artigo-layout">
  <article class="artigo">
    <nav class="breadcrumb" aria-label="Você está aqui">
      <a href="/index.html">Início</a> / <a href="/brasil-e-mundo.html">Brasil e Mundo</a> / Economia
    </nav>
    <div class="bm-hero bm-banner" style="padding:18px 20px;margin:14px 0">
      <h2 style="font-size:clamp(22px,5vw,34px);margin:0">BRASIL E MUNDO — <span>Só o que é relevante.</span></h2>
    </div>
    <span class="section-label">Economia · 20/12, {HORA}</span>
    <h1>{esc(TITULO)}</h1>
    <p class="artigo-subtitulo">{esc(SUB)}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">20 de dezembro de 2026, às {HORA}</p>
    <figure class="artigo-cover">
      <img src="/images/{IMG}" alt="{esc(ALT)}">
      <figcaption>Imagem ilustrativa</figcaption>
    </figure>
    <div class="artigo-corpo">
{corpo}
        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>
    </div>
    <p class="source fonte-box">Fonte: {esc(FONTE)}</p>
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
    capa(); audio()
    dados = json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
    assert SLUG not in {d["slug"] for d in dados}, "slug já existe"
    outros = [d for d in dados if d["categoria"] == "economia"][:3]
    (BASE/"brasil-e-mundo"/f"{SLUG}.html").write_text(pagina(outros), encoding="utf-8")
    nova = {"slug":SLUG,"categoria":"economia","titulo":TITULO,"subtitulo":SUB,
            "imagem":f"/images/{IMG}","url":f"/brasil-e-mundo/{SLUG}.html",
            "audio":f"/audios/{SLUG}.mp3","data":DATA_ISO,
            "fonte":FONTE,"fonte_url":FONTE_URL}
    dados = [nova] + dados
    (BASE/"brasil-mundo.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("brasil-mundo.json", len(dados))
    area = (BASE/"brasil-e-mundo.html").read_text(encoding="utf-8")
    card = f'''      <article class="bm-card" data-cat="economia" data-dia="2026-12-20" data-slug="{SLUG}">
        <a href="/brasil-e-mundo/{SLUG}.html"><img src="/images/{IMG}" alt="{esc(ALT)}" loading="lazy"></a>
        <p class="img-caption">Imagem ilustrativa</p>
        <span class="bm-selo">🌎 Economia · 20/12, {HORA}</span>
        <h3><a href="/brasil-e-mundo/{SLUG}.html">{esc(TITULO)}</a></h3>
        <p>{esc(SUB)}</p>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
      </article>'''
    marca = '<section class="bm-lista" aria-label="Notícias de Brasil e Mundo">'
    assert marca in area and SLUG not in area
    area = area.replace(marca, marca+"\n"+card, 1)
    (BASE/"brasil-e-mundo.html").write_text(area, encoding="utf-8")
    sm = (BASE/"sitemap.xml").read_text(encoding="utf-8")
    u = f"https://portal.livresom.com/brasil-e-mundo/{SLUG}.html"
    if u not in sm:
        add = (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-20</lastmod>\n"
               f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
        (BASE/"sitemap.xml").write_text(sm.replace("</urlset>",add+"</urlset>",1),encoding="utf-8")
    # Log Mestre
    log = BASE/"LOG-MESTRE-PORTAL.md"
    entrada = f"""
## 2026-12-20 19:00 (Brasília) — Financeiro do dia das 19h, domingo sem pregão (Muse)
- Sincronização com a main 57c7c5fb46b2 antes de publicar (brasil-mundo.json, brasil-e-mundo.html, sitemap.xml, LOG-MESTRE-PORTAL.md, noticias.json, feed.xml e index.html idênticos à main; sem restaurar arquivo velho, sem force push, identidade protegida e feed do GPT/LIA intactos).
- Matéria completa publicada em Brasil e Mundo/Economia, fora do feed AMESC: {SLUG}. Domingo sem pregão: fechamentos identificados como do último pregão, sexta-feira (18) — dólar comercial R$ 5,6593 (−0,33% no dia, −1,59% na semana), PTAX venda R$ 5,6807, euro PTAX R$ 6,0664, Ibovespa 165.061,41 pontos (+0,02%), Brent US$ 90,02 (+0,40%), WTI em torno de US$ 81, ouro US$ 3.677,90 (−1,52%), Selic 13,75%, IPCA 4,82% em 12 meses — e Bitcoin em torno de US$ 46,6 mil no domingo (queda de cerca de 1% em 24h após superar US$ 47 mil no sábado), com agenda da semana do Natal (B3 só até quarta 23, Focus segunda 8h25, IPCA-15 quarta 9h, PCE nos EUA). Tabela de fechamentos, capa foto-realista inédita com data grande (20/12/2026 · domingo · 19h), áudio Astonished Cello (avocado_v2:vd2_suave_cello), sino 3s + locução imediata a 1,15x, fonte citada em texto sem link de saída ({FONTE}).
- brasil-mundo.json atualizado (nova na frente), card no topo de brasil-e-mundo.html, sitemap.xml com a URL nova. Zero vazamento no feed regional. Conferência ao vivo e divulgação (Instagram primeiro, depois Facebook Portal.Livresom; nada na Telemensagem Alpha) na execução.
"""
    with log.open("a", encoding="utf-8") as f: f.write(entrada)
    print("OK financeiro 19h")

if __name__ == "__main__": main()
