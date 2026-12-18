#!/usr/bin/env python3
"""Financeiro do dia 19h de 18/12/2026 — Brasil e Mundo/Economia. Fora do feed AMESC."""
import html as H, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont
BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-18T19:00:00-03:00"; HORA = "19:00"
VOZ = "avocado_v2:vd2_suave_cello"  # Astonished Cello (Brasil e Mundo/Economia)
SLUG = "financeiro-do-dia-18-dezembro-2026-dolar-ibovespa-petroleo"
IMG = "brasil-mundo-financeiro-do-dia-pregao-entardecer-20261218-1900.webp"
TITULO = "Financeiro do dia: dólar fecha a R$ 5,66 e cai 1,59% na semana; Ibovespa fica estável e petróleo passa dos US$ 90"
SUB = "Real resistiu à força global da moeda americana, Bolsa sustentou os 165 mil pontos com Petrobras e mercado pesou o Orçamento de 2027 e a dívida pública"
ALT = "Mesa de operações com notas de real e dólar diante de painéis de cotações ao entardecer"
FONTE = "UOL Economia, Times Brasil, Banco Central, B3 e TradeMap"
FONTE_URL = "https://economia.uol.com.br/cotacoes/noticias/redacao/2026/12/18/fechamento-bolsa-dolar-ibovespa-18-dezembro-2026.ghtm"
CORPO = [
 "O dólar comercial fechou esta sexta-feira (18) em queda de 0,33%, cotado a R$ 5,6593 na venda, acumulando desvalorização de 1,59% na semana, a última semana completa de negociações de 2026. O movimento veio na contramão do exterior: o índice DXY, que compara a moeda americana a outras seis divisas fortes, avançava 0,24%, aos 106,300 pontos no fim da tarde. A taxa oficial do Banco Central, a PTAX de fechamento, ficou em R$ 5,6801 na compra e R$ 5,6807 na venda, queda de 0,78% no dia. O euro PTAX fechou a R$ 6,0664 na venda, recuo de 0,99%, e a libra comercial terminou o dia em torno de R$ 7,25.",
 "O Ibovespa, principal índice da Bolsa brasileira, encerrou o pregão praticamente estável, em alta de 0,02%, aos 165.061,41 pontos, após oscilar entre a mínima de 163.721,63 e a máxima de 165.255,08 pontos, com volume financeiro de R$ 27,2 bilhões. Na semana, o índice acumulou leve queda de 0,07%. A Petrobras ajudou a sustentar o resultado, acompanhando o petróleo: as ações preferenciais da estatal subiam 1,42%, a R$ 40,66, no fim da tarde. O Bradesco avançava 0,71%, a R$ 14,20, enquanto a Vale operava em leve queda de 0,11%, a R$ 55,04. Fora do índice, as novas units da Raízen despencaram cerca de 31% na estreia, após a companhia anunciar a conclusão de sua recuperação extrajudicial.",
 "No mercado de energia, o barril do petróleo Brent para entrega em fevereiro fechou em alta de 0,40%, a US$ 90,02, acumulando valorização de cerca de 6% na semana, em meio às preocupações com a oferta global e às tensões no Oriente Médio. O WTI, referência nos Estados Unidos, fechou em queda de 0,32%, a US$ 81,25. O ouro recuou: o contrato para fevereiro na Comex caiu 1,52%, a US$ 3.677,90 por onça-troy, pressionado por declarações de autoridades do Federal Reserve que reforçaram as expectativas de juros elevados nos Estados Unidos. O Bitcoin circulava perto de US$ 46,1 mil, em leve alta no dia.",
 "O fato econômico que guiou o pregão foi fiscal. O Congresso aprovou na noite de quinta-feira o Orçamento de 2027 e a Lei de Diretrizes Orçamentárias, com meta de superávit primário de R$ 73,2 bilhões, o equivalente a 0,5% do PIB. Mesmo assim, a Instituição Fiscal Independente avaliou nesta sexta que o pacote de ajuste é insuficiente para estabilizar a dívida pública, e o Tesouro Nacional estimou que a dívida pública federal pode chegar a R$ 11,5 trilhões no fim de 2027. A arrecadação federal bateu recorde em novembro, com R$ 253,9 bilhões, mas analistas ouvidos no mercado apontam que o desafio segue no controle das despesas. Os juros futuros recuavam nos vencimentos intermediários e longos: 13,653% para janeiro de 2027, 13,460% para janeiro de 2029 e 13,590% para janeiro de 2030, no fim da tarde.",
 "Nas contas externas, dados divulgados nesta sexta pelo Banco Central mostraram déficit em transações correntes de US$ 4,4 bilhões em novembro, ante US$ 3,4 bilhões no mesmo mês de 2025. Os investimentos diretos no País somaram ingressos líquidos de US$ 11,3 bilhões, acima dos US$ 7,4 bilhões de um ano antes. No exterior, as bolsas de Nova York ampliaram os ganhos da véspera, com Dow Jones, S&P 500 e Nasdaq em alta no fim da tarde, após a confiança do consumidor americano subir de 51,5 para 56,4 pontos em dezembro, acima do esperado. O Banco do Japão elevou sua taxa básica para 1,5% ao ano.",
 "A taxa Selic segue em 13,75% ao ano, mantida pelo Copom na reunião de 8 e 9 de dezembro, a segunda pausa seguida após cinco cortes no ano. A próxima reunião está marcada para 26 e 27 de janeiro de 2027. No Relatório de Política Monetária divulgado nesta semana, o Banco Central reduziu de 1,4% para 0,7% a projeção de crescimento do PIB em 2027 e elevou a estimativa de inflação de 2027 para 5,1%, acima do teto da meta. O IPCA, inflação oficial medida pelo IBGE, subiu 0,36% em novembro e acumula 4,82% em 12 meses e 4,47% no ano, também acima do limite de tolerância de 4,5%.",
 "Para quem acompanha o bolso: dólar mais barato alivia preços de importados, combustíveis e viagens, mas o petróleo acima de US$ 90 e a inflação acima do teto mantêm a pressão sobre os preços e seguram a queda dos juros. Na segunda-feira, o mercado volta a olhar o câmbio, o petróleo e os sinais sobre as contas públicas na reta final do ano.",
]
TABELA = [
 ("Dólar comercial (venda)", "R$ 5,6593", "−0,33% no dia · −1,59% na semana"),
 ("Dólar PTAX (compra/venda)", "R$ 5,6801 / R$ 5,6807", "−0,78% no dia"),
 ("Euro PTAX (venda)", "R$ 6,0664", "−0,99% no dia"),
 ("Libra comercial", "≈ R$ 7,25", "fechamento do dia"),
 ("Ibovespa", "165.061,41 pontos", "+0,02% no dia · −0,07% na semana"),
 ("Petróleo Brent (fevereiro)", "US$ 90,02/barril", "+0,40% no dia · ≈ +6% na semana"),
 ("Petróleo WTI (janeiro)", "US$ 81,25/barril", "−0,32% no dia"),
 ("Ouro (fevereiro, Comex)", "US$ 3.677,90/onça-troy", "−1,52% no dia"),
 ("Bitcoin", "≈ US$ 46,1 mil", "leve alta no dia"),
 ("Selic", "13,75% ao ano", "mantida pelo Copom em 9/12"),
 ("IPCA (novembro, IBGE)", "0,36% no mês", "4,82% em 12 meses · 4,47% no ano"),
]
def esc(s): return H.escape(s, quote=True)

def capa():
    src = sorted((BASE/"capas-raw-financeiro-20261218").glob("*.webp"))[0]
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
    d.text((600, 428), "18/12/2026 · SEXTA-FEIRA", font=fonte(72), fill=(255,255,255), anchor="mm", stroke_width=3, stroke_fill=(0,0,0))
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

tpl = (BASE/"brasil-e-mundo/moraes-rejeita-suspender-processo-calunia-flavio-bolsonaro-lula.html").read_text(encoding="utf-8")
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
          <caption style="text-align:left;font-weight:700;padding:8px 0">Fechamentos desta sexta-feira, 18 de dezembro de 2026</caption>
          <thead><tr><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Indicador</th><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Valor</th><th style="text-align:left;padding:8px;border-bottom:2px solid currentColor">Variação</th></tr></thead>
          <tbody>
{linhas}
          </tbody>
        </table>
        </div>'''
    corpo = "\n".join(f"        <p>{esc(p)}</p>" for p in CORPO[:2]) + "\n" + tabela + "\n" + "\n".join(f"        <p>{esc(p)}</p>" for p in CORPO[2:])
    rel = "\n".join(f'''        <article class="bm-card" data-cat="{o['categoria']}">
          <span class="bm-selo">🌎 {esc(o['categoria'].capitalize())} · 18/12</span>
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
    <span class="section-label">Economia · 18/12, {HORA}</span>
    <h1>{esc(TITULO)}</h1>
    <p class="artigo-subtitulo">{esc(SUB)}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">18 de dezembro de 2026, às {HORA}</p>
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
    card = f'''      <article class="bm-card" data-cat="economia" data-dia="2026-12-18" data-slug="{SLUG}">
        <a href="/brasil-e-mundo/{SLUG}.html"><img src="/images/{IMG}" alt="{esc(ALT)}" loading="lazy"></a>
        <p class="img-caption">Imagem ilustrativa</p>
        <span class="bm-selo">🌎 Economia · 18/12, {HORA}</span>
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
        add = (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-18</lastmod>\n"
               f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
        (BASE/"sitemap.xml").write_text(sm.replace("</urlset>",add+"</urlset>",1),encoding="utf-8")
    # Log Mestre
    log = BASE/"LOG-MESTRE-PORTAL.md"
    entrada = f"""
## 2026-12-18 19:00 (Brasília) — Financeiro do dia das 19h (Muse)
- Sincronização com a main 25c99f86a625 antes de publicar (brasil-mundo.json, brasil-e-mundo.html, sitemap.xml, LOG-MESTRE-PORTAL.md, noticias.json e feed.xml locais idênticos à main, blob SHA conferido), sem restaurar arquivo velho, sem force push, identidade protegida intacta.
- Matéria completa de fechamento publicada em Brasil e Mundo/Economia, fora do feed AMESC: {SLUG} (dólar comercial R$ 5,6593, −0,33% no dia e −1,59% na semana; PTAX venda R$ 5,6807; euro PTAX R$ 6,0664; Ibovespa 165.061,41 pontos, +0,02%; Brent US$ 90,02, +0,40%; WTI US$ 81,25, −0,32%; ouro US$ 3.677,90, −1,52%; Selic 13,75%; IPCA 4,82% em 12 meses), com tabela de fechamentos, capa foto-realista inédita com data grande (18/12/2026 · sexta-feira · 19h), áudio na voz Astonished Cello (avocado_v2:vd2_suave_cello), sino 3s + locução imediata a 1,15x, fonte citada em texto sem link de saída ({FONTE}).
- brasil-mundo.json atualizado (nova na frente), card no topo de brasil-e-mundo.html, sitemap.xml com a URL nova. Zero vazamento no feed regional. Conferência ao vivo e divulgação (Instagram primeiro, depois Facebook) na execução.
"""
    with log.open("a", encoding="utf-8") as f: f.write(entrada)
    print("OK financeiro 19h")

if __name__ == "__main__": main()
