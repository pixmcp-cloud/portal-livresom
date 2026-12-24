#!/usr/bin/env python3
import html as H, importlib.util, json, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image, ImageOps
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py"); gp=importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ="avocado_v2:melody"  # Dynamic Sparkler, Trânsito
AGORA=datetime.now(timezone(timedelta(hours=-3))); HORA=AGORA.strftime("%H:%M")
S="alerta-antes-ligar-carro-verifique-criancas-perto-rodas"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"].startswith("telemensagem-alpha")
assert not any(d["slug"]==S for d in dados)
# capa
src=BASE/"instagram/alerta-carro-20261223/media-generation-foto-realista-16-9-cena-de-ale-0-69fd12e2-19df-4943-9688-af072f3cf3aa.webp"
im=ImageOps.exif_transpose(Image.open(src)).convert("RGB").resize((1200,675))
dest=BASE/"images"/f"{S}-20261223.webp"
for q in (80,74,68,62,56,50,44,38):
 im.save(dest,"WEBP",quality=q,method=6)
 if dest.stat().st_size<=120000: break
og=BASE/"images"/f"{S}-20261223-og.jpg"; im.resize((1200,630)).save(og,"JPEG",quality=85,optimize=True)
print("capa",dest.stat().st_size,og.stat().st_size)
corpo=[
"⚠️ Prudência que salva: antes de entrar no carro e ligar o motor, dê uma volta completa ao redor do veículo. Criança pequena pode estar escondida perto da roda, atrás do para-lama ou bem atrás do carro, fora do seu campo de visão.",
"A atenção precisa ser redobrada quando há visita em casa, festa de família ou parentes e amigos com filhos pequenos. Na correria da despedida, é justamente quando uma criança pode sair de perto dos adultos sem ninguém perceber.",
"Confira as quatro rodas, a frente e a traseira. Depois, já no banco, baixe os vidros, desligue o som por alguns segundos e saia bem devagar. Se precisar dar ré e não tiver certeza de que o caminho está livre, desça e olhe de novo — ou peça para um adulto acompanhar por fora.",
"Um minuto de conferência evita uma tragédia. Compartilhe este alerta com quem tem criança em casa e com quem vai receber a família nas festas de fim de ano.",
"Por Maikon Cristian — Portal LivreSom. Narração: repórter do Portal LivreSom."]
titulo="⚠️ Alerta: antes de ligar o carro, verifique se há criança perto das rodas"
# audio
mp3=BASE/"audios"/f"{S}.mp3"
if not mp3.exists():
 bruto=mp3.with_name(".bruto-"+mp3.name)
 texto=titulo.replace("⚠️ ","Alerta. ")+" "+" ".join(corpo).replace("⚠️ ","")
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto,capture_output=True,text=True,timeout=900)
 print(x.stdout[:200]); assert x.returncode==0 and VOZ in x.stdout, x.stderr[:300]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:300]; bruto.unlink()
print("audio",mp3.stat().st_size)
art={"slug":S,"data":"2026-12-23","hora":HORA,"titulo":titulo,
"subtitulo":"Um minuto de conferência ao redor do veículo pode evitar uma tragédia, principalmente quando há visita e criança pequena por perto",
"resumo":"Antes de ligar o carro, confira rodas, frente e traseira; atenção redobrada com visita e criança pequena. Compartilhe o alerta",
"cidade":"Região","cidade_key":"regiao","cidades_keys":['sombrio', 'gaivota', 'ararangua', 'arroio-do-silva', 'criciuma', 'ermo', 'jacinto-machado', 'maracaja', 'meleiro', 'morro-grande', 'passo-de-torres', 'praia-grande', 'santa-rosa-do-sul', 'sao-joao-do-sul', 'timbe-do-sul', 'torres', 'turvo'],
"categoria":"Trânsito","categoria_key":"transito",
"imagem":S+"-20261223.webp","img_w":1200,"img_h":675,
"imagem_credito":"Imagem ilustrativa","imagem_tipo":"foto",
"img_alt":"Adulto agachado conferindo ao redor da roda dianteira de carro estacionado em garagem. Imagem ilustrativa",
"fonte_nome":"","fontes":[],"fonte_url":"","destaque":False,"secao":"grid","data_cat":"","data_city":"",
"label":f"Trânsito · Região · 23/12, {HORA}",
"autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
"audio":S+".mp3","corpo":corpo,"ordem":max(d.get("ordem",0) for d in dados)+1}
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#7c2d12,#b45309);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(124,45,18,.25)}'
'.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
itens=[("👀 Dê a volta completa","Confira as quatro rodas, a frente e a traseira antes de ligar o motor"),
("🧒 Visita com criança? Atenção dobrada","Na despedida e na correria, criança pequena pode sair de perto sem ninguém ver"),
("🚗 Ré só com certeza","Vidros baixos, som desligado e saída bem devagar; na dúvida, desça e olhe de novo"),
("📲 Compartilhe o alerta","Mande para quem tem criança em casa e para quem vai receber a família")]
cards=CSS+'<h2 class="pl-servico-titulo">⚠️ Antes de ligar o carro</h2><div class="pl-servico-cards">'+''.join(f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>' for b,s in itens)+'</div>'
dados[1:1]=[art]
pagina=gp.render_artigo(art,dados)
ancora="<p>⚠️ Prudência que salva"
assert ancora in pagina
pagina=pagina.replace(ancora,cards+ancora,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{S}-20261223.webp",f"https://portal.livresom.com/images/{S}-20261223-og.jpg")
for m in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","gerada por IA"):
 assert m not in pagina,m
assert "/portal-leitor-compacto.css?v=4" in pagina and pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{S}.html").write_text(pagina,encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{S}.html"
if u not in sm: sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n  </url>\n</urlset>",1)
if u not in sn:
 entrada=("  <url>\n"f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n"
 f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n      <news:title>{H.escape(titulo)}</news:title>\n      <news:keywords>Região, Trânsito</news:keywords>\n    </news:news>\n  </url>\n")
 idx=sn.find("  <url>"); sn=sn[:idx]+entrada+sn[idx:]
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8"); (BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("ok",len(dados),HORA)
