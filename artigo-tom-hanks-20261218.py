#!/usr/bin/env python3
"""Matéria avulsa Brasil e Mundo: Tom Hanks / Harvey (ordem Maikon 2026-12-18 10:55).
Gera só capa, áudio e página; arquivos compartilhados são aplicados depois sobre a main fresca."""
import html as H, json, re, subprocess, sys
from pathlib import Path
from urllib.parse import quote
from PIL import Image
BASE = Path.home() / "workspace/portal-livresom"
HORA = sys.argv[1] if len(sys.argv) > 1 else "10:56"
DATA_ISO = f"2026-12-18T{HORA}:00-03:00"
VOZ = "avocado_v2:vd2_suave_cello"
A = dict(
 slug="tom-hanks-nao-quer-nova-versao-harvey-classico-1950-deixem-no-em-paz",
 cat="mundo", cat_label="Mundo",
 titulo="“Deixem-no em paz. É perfeito”: Tom Hanks não quer, de jeito nenhum, nova versão do clássico “Harvey”",
 subtitulo="Ator recusou seguir os passos de James Stewart no papel de Elwood P. Dowd e comparou a ideia a refazer “A Felicidade Não Se Compra”: “Para quê?”",
 img="brasil-mundo-tom-hanks-tapete-vermelho-harvey-20261218.webp",
 alt="Tom Hanks de terno escuro e camisa branca em tapete vermelho de estreia de cinema, com fotógrafos ao fundo",
 credito="Imagem ilustrativa",
 corpo=[
  "Tom Hanks tem uma opinião bem clara sobre refazer clássicos do cinema — pelo menos um deles. Perguntado se aceitaria seguir os passos de James Stewart e trazer “Harvey”, filme de 1950 dirigido por Henry Koster, para os dias de hoje, o ator respondeu sem rodeios: “É como dizer que vamos fazer uma versão atualizada de ‘A Felicidade Não Se Compra’. Para quê? Deixem-no em paz. ‘Harvey’ é perfeito do jeito que está, obrigado.”",
  "“Harvey” conta a história de Elwood P. Dowd, um homem gentil cujo melhor amigo é um coelho gigante que só ele consegue enxergar. O papel ficou eternamente ligado a James Stewart, ator com quem Hanks foi comparado durante boa parte da carreira — comparação que ele sempre tratou como honra, mas que também ajuda a explicar a recusa: para Hanks, o clássico já está completo e não precisa ser reaberto.",
  "A ironia é que “Harvey” já ganhou novas versões ao longo das décadas, incluindo uma produção feita para a televisão em 1972, na qual o próprio James Stewart voltou ao papel de Elwood mais de vinte anos depois, insatisfeito com a própria atuação no filme original. Mesmo assim, a posição de Hanks nunca mudou: nem ele, nem outro ator deveria mexer na obra.",
  "A declaração voltou a circular e repercutiu entre fãs de cinema, num momento em que Hollywood segue apostando em refilmagens, continuações e versões atualizadas de sucessos antigos. Para Tom Hanks, porém, há filmes que devem ser apenas assistidos, celebrados e deixados em paz — e “Harvey” é um deles."],
 fonte_nome="Terra e Far Out Magazine",
 fonte_url="https://www.terra.com.br/diversao/gente/deixem-no-em-paz-e-perfeito-tom-hanks-nao-quer-de-jeito-nenhum-que-facam-uma-nova-versao-deste-filme-classico,299b0601f3c3eb1a6be6a5c66af776f3s80fv8ji.html")
def esc(s): return H.escape(s, quote=True)

# capa 1200x800 webp <=120KB
src = next((BASE/"capas-raw-tom-hanks-20261218").glob("*.webp"))
im = Image.open(src).convert("RGB").resize((1200,800), Image.LANCZOS)
dst = BASE/"images"/A["img"]
for q in (82,76,70,64,58,52,46):
    im.save(dst,"WEBP",quality=q,method=6)
    if dst.stat().st_size <= 120_000: break
print("capa", dst.name, dst.stat().st_size)

# áudio Astonished Cello + sino
mp3 = BASE/"audios"/f"{A['slug']}.mp3"
if not mp3.exists():
    bruto = mp3.with_name(".bruto-"+mp3.name)
    texto = A["titulo"]+". "+" ".join(A["corpo"])+" Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom."
    x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300], x.stderr[:300])
    assert x.returncode==0 and bruto.exists()
    y = subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode==0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

# página a partir do template homologado (mesmo da rodada 09:35)
tpl = (BASE/"brasil-e-mundo/moraes-rejeita-suspender-processo-calunia-flavio-bolsonaro-lula.html").read_text(encoding="utf-8")
head_extra = tpl.split('<meta name="portal:audio"')[1].split("</head>")[0].split("\n",1)[1]
masthead = re.search(r"<header class=\"masthead\">.*?</header>", tpl, re.S).group(0)
footer = re.search(r"<footer class=\"footer\">.*?</footer>", tpl, re.S).group(0)
scripts = tpl.split("</footer>")[1].replace("</body>","").replace("</html>","").strip()
dados = json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
outros = [d for d in dados if d["slug"] != A["slug"]][:3]
url = f"https://portal.livresom.com/brasil-e-mundo/{A['slug']}.html"
img_url = f"https://portal.livresom.com/images/{A['img']}"
corpo = "\n".join(f"        <p>{esc(p)}</p>" for p in A["corpo"])
catlab = {"brasil":"Brasil","mundo":"Mundo","economia":"Economia"}
rel = "\n".join(f'''        <article class="bm-card" data-cat="{o['categoria']}">
          <span class="bm-selo">🌎 {esc(catlab.get(o['categoria'],o['categoria']))}</span>
          <h3><a href="/brasil-e-mundo/{o['slug']}.html">{esc(o['titulo'])}</a></h3>
        </article>''' for o in outros)
ld = {"@context":"https://schema.org","@type":"NewsArticle","mainEntityOfPage":{"@type":"WebPage","@id":url},
 "headline":A["titulo"],"description":A["subtitulo"],"image":[img_url],"datePublished":DATA_ISO,"dateModified":DATA_ISO,
 "author":{"@type":"Person","name":"Maikon Cristian","@id":"https://portal.livresom.com/autor-maikon-cristian.html#person","url":"https://portal.livresom.com/autor-maikon-cristian.html"},
 "publisher":{"@type":"NewsMediaOrganization","@id":"https://portal.livresom.com/#organization","name":"Portal LivreSom","url":"https://portal.livresom.com","logo":{"@type":"ImageObject","url":"https://portal.livresom.com/images/logo-portal.png"},"sameAs":["https://www.instagram.com/portal.livresom/"]},
 "articleSection":A["cat_label"],"inLanguage":"pt-BR"}
share = "https://wa.me/?text=" + quote(A["titulo"] + " — Portal LivreSom " + url)
pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(A['titulo'])} — Portal LivreSom</title>
<meta name="description" content="{esc(A['subtitulo'])}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Portal LivreSom">
<meta property="og:title" content="{esc(A['titulo'])}">
<meta property="og:description" content="{esc(A['subtitulo'])}">
<meta property="og:image" content="{img_url}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="800">
<meta property="og:url" content="{url}">
<meta property="article:published_time" content="{DATA_ISO}">
<meta property="article:section" content="{esc(A['cat_label'])}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(A['titulo'])}">
<meta name="twitter:description" content="{esc(A['subtitulo'])}">
<meta name="twitter:image" content="{img_url}">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=2)}
</script>
<meta name="portal:audio" content="/audios/{A['slug']}.mp3">
{head_extra}</head>
<body id="inicio">
{masthead}
<main class="layout artigo-layout">
  <article class="artigo">
    <nav class="breadcrumb" aria-label="Você está aqui">
      <a href="/index.html">Início</a> / <a href="/brasil-e-mundo.html">Brasil e Mundo</a> / {esc(A['cat_label'])}
    </nav>
    <div class="bm-hero bm-banner" style="padding:18px 20px;margin:14px 0">
      <h2 style="font-size:clamp(22px,5vw,34px);margin:0">BRASIL E MUNDO — <span>Só o que é relevante.</span></h2>
    </div>
    <span class="section-label">{esc(A['cat_label'])} · 18/12, {HORA}</span>
    <h1>{esc(A['titulo'])}</h1>
    <p class="artigo-subtitulo">{esc(A['subtitulo'])}</p>
    <p class="byline">Por <a href="/autor-maikon-cristian.html">Maikon Cristian</a> — Portal LivreSom</p>
    <p class="artigo-data">18 de dezembro de 2026, às {HORA}</p>
    <figure class="artigo-cover">
      <img src="/images/{A['img']}" alt="{esc(A['alt'])}">
      <figcaption>{esc(A['credito'])}</figcaption>
    </figure>
    <div class="artigo-corpo">
{corpo}
        <p>Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom.</p>
    </div>
    <p class="source fonte-box">Fonte: {esc(A['fonte_nome'])}</p>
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
(BASE/"brasil-e-mundo"/f"{A['slug']}.html").write_text(pagina, encoding="utf-8")
print("pagina", A["slug"], len(pagina))
json.dump({**A,"hora":HORA,"data_iso":DATA_ISO}, open("/tmp/tom-hanks.json","w"), ensure_ascii=False)
