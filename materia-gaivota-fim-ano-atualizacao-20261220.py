#!/usr/bin/env python3
"""Atualiza matéria Gaivota fim de ano (mesma URL): Prefeitura Decreto 099/2026 + Saúde/SHE, cards premium, utilidade."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/".gerar-portal-remoto-tmp.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
SLUG="balneario-gaivota-saude-horarios-especiais-fim-de-ano"
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"  # Stalwart Gong — Serviço
# capa nova inédita
raw=sorted((BASE/"capas-raw-gaivota-fim-ano-20261220").glob("*.webp"))[0]
im=Image.open(raw).convert("RGB").resize((1200,800),Image.LANCZOS)
img="balneario-gaivota-prefeitura-saude-fim-ano-20261220.webp"
dst=BASE/"images"/img
for q in (84,78,72,66,60,54,48):
    im.save(dst,"WEBP",quality=q,method=6)
    if dst.stat().st_size<=120000: break
og="balneario-gaivota-prefeitura-saude-fim-ano-og-20261220.jpg"
im.crop((0,85,1200,715)).save(BASE/"images"/og,"JPEG",quality=85)
print("capa",img,dst.stat().st_size,"og",og)

titulo="Balneário Gaivota: Prefeitura fecha à tarde no dia 24 e tem ponto facultativo nos dias 30 e 31; veja saúde e SHE"
subtitulo="Decreto nº 099/2026 define o expediente de fim de ano; ESFs, TFD e farmácias atendem no dia 24 até as 17h e o SHE tem horários próprios"
corpo=[
 "⏳ Validade deste aviso: horários de 24 de dezembro de 2026 a 1º de janeiro de 2027, com retorno do expediente normal da Prefeitura na segunda-feira, 4 de janeiro de 2027.",
 "Atualização em 20 de dezembro de 2026: quem precisa resolver algo na Prefeitura de Balneário Gaivota neste fim de ano deve se programar. Conforme o Decreto nº 099, de 17 de dezembro de 2026, publicado no Diário Oficial dos Municípios de Santa Catarina, haverá ponto facultativo nas repartições públicas municipais no período da tarde de 24 de dezembro, véspera de Natal, e nos dias 30 e 31 de dezembro. Na manhã do dia 24, o atendimento é normal, das 7h30 às 11h30.",
 "No dia 25 de dezembro, feriado de Natal, e no dia 1º de janeiro de 2027, feriado da Confraternização Universal, não há expediente. Na segunda-feira, 28 de dezembro, o expediente é normal. Na terça-feira, 29 de dezembro, feriado municipal do Dia do Município, não há atendimento administrativo. O expediente normal, das 7h30 às 11h30 e das 13h às 17h, volta na segunda-feira, 4 de janeiro de 2027.",
 "Os serviços essenciais e de continuidade indispensável funcionam normalmente, com escalas definidas pelos órgãos responsáveis, conforme o próprio decreto.",
 "Na Saúde, conforme informativo da Secretaria Municipal de Saúde divulgado pela Prefeitura, as ESFs, o TFD e as farmácias atendem no dia 24 de dezembro das 7h30 às 11h30 e das 13h às 17h, ou seja, a Saúde atende também à tarde na véspera de Natal. No dia 28 de dezembro o horário é normal. No dia 29, feriado do Dia do Município, não há atendimento. Nos dias 30 e 31 de dezembro há ponto facultativo nesses serviços.",
 "Já o Serviço de Horário Estendido, o SHE, tem horários próprios: no dia 24 de dezembro, das 6h às 17h; no dia 25, fechado; nos dias 29 e 30 de dezembro, das 8h às 17h; no dia 31, das 6h às 14h; e no dia 1º de janeiro, fechado.",
 "Serviço — onde: Prefeitura de Balneário Gaivota, ESFs, TFD, farmácias e SHE. Quando: de 24 de dezembro de 2026 a 1º de janeiro de 2027, nos horários de cada card acima. Como acessar: atendimento presencial dentro dos horários informados; em emergência de saúde, ligue 192.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota, do Decreto nº 099/2026 publicado no Diário Oficial dos Municípios de Santa Catarina e da Secretaria Municipal de Saúde. Narração: repórter do Portal LivreSom."]

# áudio novo (arquivo novo)
mp3name=SLUG+"-v2.mp3"; mp3=BASE/"audios"/mp3name
if not mp3.exists():
    bruto=mp3.with_name(".bruto-"+mp3name)
    texto=titulo+". "+" ".join(corpo).replace("⏳ ","")
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto,capture_output=True,text=True,timeout=900)
    assert x.returncode==0 and bruto.exists(),x.stderr[:300]
    assert VOZ in x.stdout,("voz diferente",x.stdout[:200])
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:300]
    bruto.unlink()
print("audio",mp3name,mp3.stat().st_size)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
art=[d for d in dados if d["slug"]==SLUG][0]
art.update({"titulo":titulo,"subtitulo":subtitulo,"resumo":subtitulo,
 "categoria":"Serviço","categoria_key":"servico","imagem":img,"img_w":1200,"img_h":800,
 "imagem_credito":"Imagem ilustrativa","imagem_tipo":"ilustrativa",
 "img_alt":"Fachada de prefeitura de cidade litorânea com decoração de Natal e moradores chegando para atendimento",
 "fonte_nome":"Prefeitura de Balneário Gaivota e Secretaria Municipal de Saúde","fonte_url":"",
 "label":"Serviço · Balneário Gaivota · 14/12, 16:00 · atualizado 20/12, 18h20",
 "audio":mp3name,"corpo":corpo,"ordem":328})
dados=[d for d in dados if d["slug"]!=SLUG]
dados=[dados[0],art]+dados[1:]
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias.json",len(dados),"posicao",[d["slug"] for d in dados[:3]])

CSS="""<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
def grupo(tit,cards):
    return f'<h2 class="pl-servico-titulo">{H.escape(tit)}</h2><div class="pl-servico-cards">'+"".join(
        f'<div class="pl-servico-card"><b>{H.escape(b)}</b><span>{H.escape(s)}</span></div>' for b,s in cards)+"</div>"
cards=CSS+grupo("🏛️ Prefeitura — expediente administrativo",[
 ("24/12 · quinta","Só de manhã: 7h30 às 11h30 · tarde: ponto facultativo"),
 ("25/12 · sexta","Natal — sem expediente"),
 ("28/12 · segunda","Expediente normal: 7h30–11h30 e 13h–17h"),
 ("29/12 · terça","Dia do Município — feriado municipal, sem atendimento"),
 ("30 e 31/12","Ponto facultativo — repartições fechadas"),
 ("01/01/2027","Confraternização Universal — sem expediente"),
 ("04/01/2027 · segunda","Volta o expediente normal")])
cards+=grupo("🩺 ESFs, TFD e farmácias",[
 ("24/12 · quinta","7h30–11h30 e 13h–17h · atende também à tarde"),
 ("28/12 · segunda","Horário normal"),
 ("29/12 · terça","Feriado do Dia do Município — sem atendimento"),
 ("30 e 31/12","Ponto facultativo")])
cards+=grupo("🕐 SHE — Serviço de Horário Estendido",[
 ("24/12 · quinta","6h às 17h"),
 ("25/12 · sexta","Fechado"),
 ("29 e 30/12","8h às 17h"),
 ("31/12 · quinta","6h às 14h"),
 ("01/01/2027","Fechado")])

pagina=gp.render_artigo(art,dados)
assert pagina.count('name="portal:audio"')==1
idx=pagina.find("</p>",pagina.find(corpo[0][:40])); assert idx>0
pagina=pagina[:idx+4]+cards+pagina[idx+4:]
# OG 1200x630 arquivo novo
pagina=pagina.replace(f"https://portal.livresom.com/images/{img}",f"https://portal.livresom.com/images/{og}")
pagina=pagina.replace('property="og:image:width" content="1200"','property="og:image:width" content="1200"')
import re
pagina=re.sub(r'(property="og:image:height" content=")800(")',r"\g<1>630\g<2>",pagina)
(BASE/"noticias"/(SLUG+".html")).write_text(pagina,encoding="utf-8")
print("pagina",len(pagina),"cards",pagina.count("pl-servico-card"))

# sitemap lastmod da matéria
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{SLUG}.html"
assert u in sm
sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+(</lastmod>)",r"\g<1>2026-12-20\g<2>",sm,count=1)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap ok")

# utilidade.html — seção fim de ano Gaivota
ut=(BASE/"utilidade.html").read_text(encoding="utf-8")
if "Fim de ano em Balneário Gaivota" not in ut:
    bloco="""<h2 class="pl-sec">🎄 Fim de ano em Balneário Gaivota — Prefeitura e Saúde</h2>
<p class="pl-sub">Validade: de 24/12/2026 a 01/01/2027, conforme o Decreto nº 099/2026 e a Secretaria Municipal de Saúde. Expediente normal volta em 04/01/2027.</p>
<div class="pl-grid">
<article class="pl-card"><div class="in"><span class="pl-tag blue">Prefeitura</span><h3>24/12 só de manhã</h3><p>7h30 às 11h30 · tarde com ponto facultativo. 30 e 31/12: ponto facultativo. 28/12: expediente normal.</p></div></article>
<article class="pl-card"><div class="in"><span class="pl-tag blue">ESFs, TFD e farmácias</span><h3>24/12 até as 17h</h3><p>7h30–11h30 e 13h–17h. 28/12 normal · 29/12 feriado · 30 e 31/12 ponto facultativo.</p></div></article>
<article class="pl-card"><div class="in"><span class="pl-tag blue">SHE</span><h3>Horário estendido</h3><p>24/12: 6h–17h · 25/12 fechado · 29 e 30/12: 8h–17h · 31/12: 6h–14h · 01/01 fechado.</p></div></article>
<article class="pl-card"><div class="in"><span class="pl-tag gold">Serviço completo</span><h3>Todos os dias e horários</h3><p>Prefeitura, saúde e SHE dia a dia, em cards.</p><p><a href="/noticias/balneario-gaivota-saude-horarios-especiais-fim-de-ano.html"><strong>Abrir o serviço completo →</strong></a></p></div></article>
</div>
"""
    marcador='<h2 class="pl-sec">💊 Farmácia de plantão'
    assert marcador in ut
    ut=ut.replace(marcador,bloco+marcador,1)
    ut=ut.replace("Atualizado pela redação em 19/12/2026.","Atualizado pela redação em 20/12/2026.")
    (BASE/"utilidade.html").write_text(ut,encoding="utf-8")
    print("utilidade atualizada",len(ut))
else:
    print("utilidade ja tinha bloco")
