#!/usr/bin/env python3
"""Estreia da área Brasil e Mundo (ordem do Maikon, 14/12/2026).
Fora do feed AMESC: dados em brasil-mundo.json, páginas em /brasil-e-mundo/.
Não toca noticias.json, feed.xml nem home-audio.json."""
import html as H
import json
import subprocess
from pathlib import Path
from urllib.parse import quote

BASE = Path.home() / "workspace/portal-livresom"
DATA_ISO = "2026-12-14T18:40:00-03:00"
HORA = "18:40"

ARTIGOS = [
 {
  "slug": "stf-escala-5x2-tres-votos-transicao-quarta-feira",
  "cat": "brasil", "cat_label": "Brasil", "secao": "Brasil",
  "titulo": "STF forma 3 a 0 para a escala 5x2 começar na quarta-feira e mudar a jornada de milhões de trabalhadores",
  "subtitulo": "Dino, Moraes e Cármen Lúcia votaram por manter o cronograma: jornada cai de 44 para 42 horas semanais já nesta quarta (16), sem redução de salário, e chega a 40 horas em dezembro de 2027",
  "img": "brasil-mundo-stf-escala-5x2-20261214.webp",
  "alt": "Fachada do Supremo Tribunal Federal em Brasília ao entardecer, com a bandeira do Brasil e trabalhadores caminhando em primeiro plano",
  "voice": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "O Supremo Tribunal Federal formou nesta segunda-feira (14) um placar de 3 a 0 para manter o início da transição para a escala 5x2 já nesta quarta-feira (16). O relator, ministro Flávio Dino, foi acompanhado por Alexandre de Moraes e Cármen Lúcia no julgamento das ações que questionam as regras da mudança.",
   "Pelo cronograma aprovado pelo Congresso, a jornada máxima semanal cai de 44 para 42 horas nesta primeira etapa, com dois dias de descanso remunerado por semana e sem redução salarial. A etapa final, com jornada de 40 horas semanais, está prevista para dezembro de 2027.",
   "Dino rejeitou o pedido de mais prazo para adaptação das empresas e autorizou que as 42 horas sejam distribuídas em cinco dias de até 8 horas e 24 minutos, sem adicional de hora extra sobre os 24 minutos enquanto não houver acordo coletivo. O julgamento segue no plenário virtual até as 23h59 desta terça-feira (15), com os demais ministros ainda por votar.",
   "A decisão mexe diretamente com a rotina de milhões de trabalhadores brasileiros, inclusive no comércio, nos serviços e na indústria do sul de Santa Catarina, onde a escala 6x1 ainda é comum. Empresas e sindicatos da região terão de ajustar escalas e acordos já nesta semana.",
  ],
  "fonte_nome": "UOL Notícias e Gazeta do Paraná",
  "fonte_url": "https://noticias.uol.com.br/politica/ultimas-noticias/2026/12/14/moraes-acompanha-dino-e-vota-para-transicao-a-5x2-comecar-na-quarta-feira.ghtm",
 },
 {
  "slug": "lula-g20-miami-critica-tarifas-discurso-cupula",
  "cat": "mundo", "cat_label": "Mundo", "secao": "Mundo",
  "titulo": "No G20 em Miami, Lula critica tarifas discriminatórias e defende comércio sem disputa geopolítica",
  "subtitulo": "Presidente discursou na abertura da cúpula das maiores economias do planeta, em Doral, na Flórida, e tem reuniões previstas com os líderes de China, México e Canadá",
  "img": "brasil-mundo-g20-miami-20261214.webp",
  "alt": "Mesa longa de cúpula internacional com líderes de terno e bandeiras de vários países em salão de resort na Flórida",
  "voice": "avocado_v2:vd2_r82_rep5k_2234_v068_28k_g5k",
  "corpo": [
   "O presidente Luiz Inácio Lula da Silva criticou nesta segunda-feira (14), na abertura da cúpula do G20 em Miami, o uso de tarifas discriminatórias entre países. Para Lula, aceitar esse tipo de barreira equivale a transformar o comércio em arma, quando as relações comerciais deveriam ser guiadas por benefícios mútuos, e não por disputas geopolíticas.",
   "A cúpula reúne, nesta segunda e terça-feira (15), em Doral, na região de Miami, os líderes das maiores economias do planeta, sob a presidência dos Estados Unidos. Crescimento, energia e inovação estão entre os temas das sessões, em meio a divergências sobre tarifas, desregulamentação e o futuro da matriz energética mundial.",
   "Na agenda paralela, Lula tem reunião prevista com o presidente da China, Xi Jinping, principal parceiro comercial do Brasil, e encontro com a presidenta do México, Claudia Sheinbaum, e o primeiro-ministro do Canadá, Mark Carney. O presidente também criticou a exclusão da África do Sul, membro fundador do G20, desta edição do encontro.",
   "O que se decide no G20 pesa no bolso de quem produz e exporta no Brasil, do agronegócio à indústria catarinense: tarifas e regras do comércio internacional afetam preços, empregos e o câmbio que chega à prateleira do supermercado.",
  ],
  "fonte_nome": "Reuters",
  "fonte_url": "https://www.reuters.com/world/americas/brazils-lula-warns-against-weaponizing-trade-through-discriminatory-tariffs-2026-12-14/",
 },
 {
  "slug": "terremoto-china-62-mortos-resgate-neve-gansu",
  "cat": "mundo", "cat_label": "Mundo", "secao": "Mundo",
  "titulo": "Terremoto na China deixa 62 mortos e equipes de resgate trabalham sob neve no noroeste do país",
  "subtitulo": "Tremor de magnitude 5,8 atingiu o condado de Huining, em Gansu, na madrugada desta segunda (14); mais de 120 pessoas ficaram feridas e milhares de casas foram danificadas",
  "img": "brasil-mundo-terremoto-china-20261214.webp",
  "alt": "Equipe de resgate com capacetes laranja e cão farejador entre escombros de casas de pedra cobertos de neve em aldeia montanhosa da China",
  "voice": "avocado_v2:vdc_5723_pt_br_2324b424",
  "corpo": [
   "Um terremoto de magnitude 5,8 atingiu na madrugada desta segunda-feira (14) o condado de Huining, na província de Gansu, no noroeste da China, e deixou pelo menos 62 mortos e mais de 120 feridos. O tremor ocorreu às 5h13 no horário local, a 10 quilômetros de profundidade, e derrubou casas de pedra em uma área rural e montanhosa.",
   "Segundo as autoridades locais, 60 mortes foram registradas em Gansu e duas na vizinha região de Ningxia. Mais de 6.300 casas foram danificadas ou destruídas, e estradas rurais ficaram bloqueadas por desabamentos e deslizamentos de terra.",
   "As buscas avançaram ao longo do dia com mais de mil socorristas, cães farejadores e equipes médicas, em meio à neve e a temperaturas abaixo de zero. Dezenas de pessoas foram resgatadas dos escombros e centenas de moradores foram retirados para abrigos com tendas, fogões e roupas de inverno.",
   "O presidente chinês, Xi Jinping, que está nos Estados Unidos para a cúpula do G20, determinou esforço total de resgate e monitoramento da atividade sísmica e do clima, para evitar novos desastres na região atingida.",
  ],
  "fonte_nome": "SBT News e NPR/AP",
  "fonte_url": "http://sbt.news/noticia/mundo/terremoto-de-magnitude-5-8-deixa-61-mortos-e-mais-de-100-feridos-na-china",
 },
]

MASTHEAD = """<header class="masthead">
  <div class="masthead-top">
    <div class="masthead-date">
      <span id="data-hoje"></span>
      <span class="masthead-place">Sombrio — SC</span>
    </div>
  </div>
  <div class="logo-row">
    <a href="/index.html" class="logo"><img src="/logo-portal.webp?v=20261210-identidade-final2" alt="Portal LivreSom" style="display:block;width:min(440px,85vw);height:auto;margin:auto"></a>
    <p class="tagline">O jornal do sul de Santa Catarina — região da AMESC</p>
  </div>
  <nav class="main-nav" aria-label="Seções">
    <a class="nav-link" href="/index.html">Início</a>
    <a class="nav-link" href="/index.html#escolas">Escolas</a>
    <a class="nav-link" href="/tempo.html">Tempo</a>
    <a class="nav-link" href="/videos.html#videos">Vídeos</a>
    <a class="nav-link" href="/videos.html#tv-amesc">TV AMESC</a>
  </nav>
</header>"""

FOOTER = """<footer class="footer">
  <div class="footer-inner">
    <p class="footer-logo"><img src="/logo-rodape-portal-20261214.webp" alt="Portal LivreSom" style="display:block;width:min(100vw,1240px);max-width:none;height:auto;margin-left:calc(50% - min(50vw,620px))"></p>
    <p>Portal LivreSom — Sombrio/SC · As principais notícias do sul de Santa Catarina, região da AMESC.</p>
    <p>Contato: (48) 99995-1729 · Todas as matérias citam a fonte original.</p>
    <p class="footer-note">© 2026 Portal LivreSom. As notícias são de responsabilidade dos veículos citados.</p>
  </div>
</footer>"""

HEAD_EXTRA = """<link rel="stylesheet" href="/style.css?v=20261213-logo-largura">
<link rel="icon" type="image/png" href="/favicon.png?v=20261210-identidade-final2"><link rel="apple-touch-icon" href="/logo-quadrado.webp?v=20261210-identidade-final2">
<link rel="stylesheet" href="/leitor-noticias.css?v=3"><meta name="robots" content="max-image-preview:large">
<meta name="theme-color" content="#0a1628">
<link rel="manifest" href="/manifest.json">
<link rel="stylesheet" href="/portal-extras.css?v=20261213-logo1">
<style>.masthead .logo-row{max-width:none;padding:0}.masthead .logo{display:block}.masthead .logo img{width:100% !important;max-width:none;height:auto;max-height:340px;object-fit:cover;object-position:center;display:block;margin:0}.masthead .tagline{text-align:center;padding:10px 16px 14px;margin:0}
.bm-hero{background:linear-gradient(135deg,#0a2a5e,#071426);color:#fff;border-radius:18px;padding:26px 20px;margin:18px 0;border-top:4px solid #f5c542}
.bm-hero .bm-kicker{font-size:12px;letter-spacing:2px;color:#f5c542;font-weight:800}
.bm-hero h1,.bm-hero h2{font-size:clamp(30px,7vw,46px);font-weight:900;line-height:1.05;margin:8px 0}
.bm-hero h1 span,.bm-hero h2 span{color:#f5c542}
.bm-hero p{color:#c9d6ee;margin:0;max-width:640px}
.bm-tabs{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0}
.bm-tab{border:1px solid #5b7db3;background:transparent;color:inherit;font-weight:800;font-size:13px;padding:8px 16px;border-radius:99px;cursor:pointer}
.bm-tab.ativa{background:#f5c542;color:#071426;border-color:#f5c542}
.bm-card{border-top:3px solid #f5c542;padding:16px 0}
.bm-card img{width:100%;height:auto;border-radius:14px;display:block}
.bm-selo{font-size:11px;letter-spacing:1px;font-weight:800;color:#b8860b;text-transform:uppercase}
.bm-card h3{font-size:22px;line-height:1.25;margin:6px 0}
.bm-card h3 a{color:inherit;text-decoration:none}
.bm-card p{opacity:.85}
.bm-voltar{display:inline-block;margin:14px 0;font-weight:800}</style>
<link rel="stylesheet" href="/portal-nav.css?v=1"><link rel="stylesheet" href="/portal-identidade.css?v=20261214-cabecalho1"><script src="/portal-identidade.js?v=20261214-cabecalho1"></script>"""

SCRIPTS = """<script src="/app.js"></script>
<script src="/leitor-noticias.js?v=3" defer></script><script src="/portal-extras.js?v=20261213-logo1" defer></script>
<script>(function(){function f(){var p=document.querySelector('.pl-recorded-heading p');if(p&&/voz de IA/i.test(p.textContent))p.textContent='Narração: repórter do Portal LivreSom.';}f();if(window.MutationObserver){var o=new MutationObserver(f);o.observe(document.body,{childList:true,subtree:true});setTimeout(function(){o.disconnect();},10000);}})();</script>
<script src="/portal-nav.js?v=7" defer></script>"""


def esc(s):
    return H.escape(s, quote=True)


def audio(a):
    destino = BASE / "audios" / f"{a['slug']}.mp3"
    if destino.exists():
        print("audio existe", destino.name)
        return
    bruto = destino.with_name(".bruto-" + destino.name)
    texto = a["titulo"] + ". " + " ".join(a["corpo"]) + " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom."
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", a["voice"]],
                       input=texto, capture_output=True, text=True, timeout=600)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:300])
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:300]
    bruto.unlink()
    print("audio", destino.name, destino.stat().st_size)


def pagina_artigo(a, outros):
    url = f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html"
    img_url = f"https://portal.livresom.com/images/{a['img']}"
    corpo = "\n".join(f"        <p>{esc(p)}</p>" for p in a["corpo"])
    rel = "\n".join(
        f'''        <article class="bm-card" data-cat="{o['cat']}">
          <span class="bm-selo">🌎 {esc(o['cat_label'])} · 14/12, {HORA}</span>
          <h3><a href="/brasil-e-mundo/{o['slug']}.html">{esc(o['titulo'])}</a></h3>
        </article>''' for o in outros)
    ld = {
        "@context": "https://schema.org", "@type": "NewsArticle",
        "mainEntityOfPage": {"@type": "WebPage", "@id": url},
        "headline": a["titulo"], "description": a["subtitulo"],
        "image": [img_url], "datePublished": DATA_ISO, "dateModified": DATA_ISO,
        "author": {"@type": "Person", "name": "Maikon Cristian",
                   "@id": "https://portal.livresom.com/autor-maikon-cristian.html#person",
                   "url": "https://portal.livresom.com/autor-maikon-cristian.html"},
        "publisher": {"@type": "NewsMediaOrganization", "@id": "https://portal.livresom.com/#organization",
                      "name": "Portal LivreSom", "url": "https://portal.livresom.com",
                      "logo": {"@type": "ImageObject", "url": "https://portal.livresom.com/images/logo-portal.png"},
                      "sameAs": ["https://www.instagram.com/portal.livresom/"]},
        "articleSection": a["secao"], "inLanguage": "pt-BR",
    }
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
<meta property="article:section" content="{esc(a['secao'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(a['titulo'])}">
<meta name="twitter:description" content="{esc(a['subtitulo'])}">
<meta name="twitter:image" content="{img_url}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="portal:audio" content="/audios/{a['slug']}.mp3">
{HEAD_EXTRA}
</head>
<body id="inicio">
{MASTHEAD}
<main class="layout artigo-layout">
  <article class="artigo">
    <nav class="breadcrumb" aria-label="Você está aqui">
      <a href="/index.html">Início</a> / <a href="/brasil-e-mundo.html">Brasil e Mundo</a> / {esc(a['cat_label'])}
    </nav>
    <div class="bm-hero">
      <div class="bm-kicker">🌎 BRASIL E MUNDO · {esc(a['cat_label'].upper())}</div>
      <h2>Só o que é <span>ultra importante</span></h2>
      <p>Área especial do Portal LivreSom, fora do feed da AMESC.</p>
    </div>
    <span class="section-label">{esc(a['cat_label'])} · 14/12, {HORA}</span>
    <h1>{esc(a['titulo'])}</h1>
    <p class="artigo-subtitulo">{esc(a['subtitulo'])}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">14 de dezembro de 2026, às {HORA}</p>
    <figure class="artigo-cover">
      <img src="/images/{a['img']}" alt="{esc(a['alt'])}">
      <figcaption>Imagem ilustrativa</figcaption>
    </figure>
    <div class="artigo-corpo">
{corpo}
        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>
    </div>
    <p class="source fonte-box">Fonte: <a href="{a['fonte_url']}" target="_blank" rel="noopener">{esc(a['fonte_nome'])}</a></p>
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
{FOOTER}
{SCRIPTS}
</body>
</html>
"""


def pagina_area():
    cards = "\n".join(
        f'''      <article class="bm-card" data-cat="{a['cat']}">
        <a href="/brasil-e-mundo/{a['slug']}.html"><img src="/images/{a['img']}" alt="{esc(a['alt'])}" loading="lazy"></a>
        <p class="img-caption">Imagem ilustrativa</p>
        <span class="bm-selo">🌎 {esc(a['cat_label'])} · 14/12, {HORA}</span>
        <h3><a href="/brasil-e-mundo/{a['slug']}.html">{esc(a['titulo'])}</a></h3>
        <p>{esc(a['subtitulo'])}</p>
        <p class="byline">Por Maikon Cristian — Portal LivreSom</p>
      </article>''' for a in ARTIGOS)
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Brasil e Mundo — Portal LivreSom</title>
<meta name="description" content="Área especial do Portal LivreSom: só as notícias ultra importantes do Brasil e do mundo, fora do feed da AMESC.">
<link rel="canonical" href="https://portal.livresom.com/brasil-e-mundo.html">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Portal LivreSom">
<meta property="og:title" content="Brasil e Mundo — Portal LivreSom">
<meta property="og:description" content="Só o que é ultra importante: Brasil, mundo e economia, com curadoria dura do Portal LivreSom.">
<meta property="og:image" content="https://portal.livresom.com/images/{ARTIGOS[0]['img']}">
<meta property="og:url" content="https://portal.livresom.com/brasil-e-mundo.html">
<meta name="twitter:card" content="summary_large_image">
{HEAD_EXTRA}
</head>
<body id="inicio">
{MASTHEAD}
<main class="layout">
  <div class="bm-hero">
    <div class="bm-kicker">PORTAL LIVRESOM · ÁREA ESPECIAL</div>
    <h1>BRASIL <span>E</span> MUNDO</h1>
    <p>Só o que é ultra importante e muito relevante. Fora do feed da AMESC, direto no botão 🌎 do site — sem fofoca, sem crime comum, sem política miúda.</p>
    <div class="bm-tabs" role="tablist" aria-label="Filtrar Brasil e Mundo">
      <button type="button" class="bm-tab ativa" data-filtro="todas">TODAS</button>
      <button type="button" class="bm-tab" data-filtro="brasil">BRASIL</button>
      <button type="button" class="bm-tab" data-filtro="mundo">MUNDO</button>
      <button type="button" class="bm-tab" data-filtro="economia">ECONOMIA</button>
    </div>
  </div>
  <section aria-label="Notícias de Brasil e Mundo">
{cards}
    <p class="bm-vazio" hidden>Nenhuma notícia ultra importante de economia nesta edição. A área só publica quando o fato merece.</p>
  </section>
  <a class="bm-voltar" href="/index.html">← Voltar às notícias da AMESC</a>
</main>
{FOOTER}
<script>
document.querySelectorAll('.bm-tab').forEach(function(b){{b.addEventListener('click',function(){{
  document.querySelectorAll('.bm-tab').forEach(function(x){{x.classList.remove('ativa')}});
  b.classList.add('ativa');
  var f=b.getAttribute('data-filtro'),vis=0;
  document.querySelectorAll('.bm-card').forEach(function(c){{
    var ok=(f==='todas'||c.getAttribute('data-cat')===f||(f==='economia'&&c.getAttribute('data-cat')==='mundo'));
    c.hidden=!ok; if(ok)vis++;
  }});
  document.querySelector('.bm-vazio').hidden=vis>0;
}})}});
</script>
{SCRIPTS}
</body>
</html>
"""


def main():
    for a in ARTIGOS:
        audio(a)
    (BASE / "brasil-e-mundo").mkdir(exist_ok=True)
    for a in ARTIGOS:
        outros = [o for o in ARTIGOS if o is not a]
        (BASE / "brasil-e-mundo" / f"{a['slug']}.html").write_text(pagina_artigo(a, outros), encoding="utf-8")
    (BASE / "brasil-e-mundo.html").write_text(pagina_area(), encoding="utf-8")
    dados = [{
        "slug": a["slug"], "categoria": a["cat"], "titulo": a["titulo"],
        "subtitulo": a["subtitulo"], "imagem": f"/images/{a['img']}",
        "url": f"/brasil-e-mundo/{a['slug']}.html",
        "audio": f"/audios/{a['slug']}.mp3",
        "data": DATA_ISO, "fonte": a["fonte_nome"], "fonte_url": a["fonte_url"],
    } for a in ARTIGOS]
    (BASE / "brasil-mundo.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Botão/ícone na home, fora da main-nav (portal-nav.js exige 11 itens)
    index = (BASE / "index.html").read_text(encoding="utf-8")
    if "pl-brasil-mundo-btn" not in index:
        botao = ('<p style="text-align:center;margin:10px 12px 4px">'
                 '<a class="pl-brasil-mundo-btn" href="/brasil-e-mundo.html" '
                 'style="display:inline-flex;align-items:center;gap:8px;background:linear-gradient(135deg,#0a2a5e,#071426);'
                 'color:#fff;border:2px solid #f5c542;border-radius:99px;padding:10px 16px;font-weight:900;font-size:15px;white-space:nowrap;max-width:94vw;'
                 'letter-spacing:.5px;text-decoration:none;box-shadow:0 4px 16px rgba(7,20,38,.35)">'
                 '<span aria-hidden="true" style="font-size:20px">🌎</span> BRASIL E MUNDO '
                 '<span style="color:#f5c542;font-size:12px;font-weight:800">só o ultra importante</span></a></p>\n')
        marca = '</nav><p class="home-nav-hint">'
        assert marca in index
        index = index.replace(marca, "</nav>\n" + botao + '<p class="home-nav-hint">', 1)
        (BASE / "index.html").write_text(index, encoding="utf-8")
        print("botao home inserido")
    else:
        print("botao home ja existe")

    # Sitemap (sem tocar noticias.json/feed regional)
    sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
    urls = ["https://portal.livresom.com/brasil-e-mundo.html"] + \
           [f"https://portal.livresom.com/brasil-e-mundo/{a['slug']}.html" for a in ARTIGOS]
    add = ""
    for u in urls:
        if u not in sm:
            add += (f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-14</lastmod>\n"
                    f"    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n")
    if add:
        assert "</urlset>" in sm
        sm = sm.replace("</urlset>", add + "</urlset>", 1)
        (BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
        print("sitemap atualizado")
    print("OK brasil e mundo")


if __name__ == "__main__":
    main()
