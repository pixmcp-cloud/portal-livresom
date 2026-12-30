#!/usr/bin/env python3
"""30/12 10:17 Maikon: Gaivota 31 anos multidao + programacao. Atualiza mesma URL."""
import json,re,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
BASE=Path.home()/"workspace/portal-livresom"; ML=BASE.parent/"user/media_library/image"
slug="balneario-gaivota-31-anos-bolo-31-metros-beira-mar-29-dezembro"
logo=Image.open(BASE/"images/logo-portal-branco.png").convert("RGBA")
def timbra(im):
 w,h=im.size;lw=int(w*0.26);lh=int(logo.height*lw/logo.width);lg=logo.resize((lw,lh))
 pill=Image.new("RGBA",(lw+28,lh+20),(0,0,0,150));d=ImageDraw.Draw(pill)
 d.rounded_rectangle([0,0,lw+27,lh+19],14,fill=(0,0,0,150));im.paste(pill,(16,16),pill);im.paste(lg,(30,26),lg);return im
def inteiro(src,W,H):
 esc=max(W/src.width,H/src.height);bg=src.resize((int(src.width*esc)+2,int(src.height*esc)+2)).filter(ImageFilter.GaussianBlur(40))
 bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H))
 fg=src.resize((W,int(W*src.height/src.width))) if src.width/src.height>=W/H else src.resize((int(H*src.width/src.height),H))
 bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2));return bg
fotos={"grupo":"11/1138d57585b6781741678dcb632de195492113934320d4e9ec921aca81432c4f.jpg",
"kekinha":"3e/3e05a3a2d1946a90873f7c2d75ef55275ebb4f5c65eccb5dafbe5b6773ac268d.jpg",
"multidao":"36/3637632a9af52f02051b9a4d9cca16ad9b10dce1b33b01b9ec6fe77ae69211da.jpg",
"everaldo":"b2/b288fe75e648fcb0cd949d9bf74fbc6ad6deb9bc6b3c5a293286794b3ad606b1.jpg",
"bolo":"8d/8d788880cc3af4650d55b8b93044601853852f5d73aa4eae12d69d981d57ef8a.jpg",
"multidao2":"c6/c6fc79ad70eacf2dfc84b87efe691f1f4e0758bfaa62b034bf43e7e8a5b61c51.jpg"}
capa="balneario-gaivota-31-anos-multidao-beira-mar-20261229-limpo.webp"
og="balneario-gaivota-31-anos-multidao-beira-mar-20261229-og-limpo.jpg"
im=Image.open(ML/fotos["multidao"]).convert("RGB");print("capa src",im.size)
timbra(inteiro(im,1200,800)).save(BASE/"images"/capa,quality=88)
timbra(inteiro(im,1200,630)).save(BASE/"images"/og,quality=90)
gal={}
for k in fotos:
 src=Image.open(ML/fotos[k]).convert("RGB")
 nome=capa if k=="multidao" else f"balneario-gaivota-31-anos-{k}-20261229-limpo.webp"
 if k!="multidao": timbra(inteiro(src,1200,800)).save(BASE/"images"/nome,quality=88)
 gal[k]=nome;print(k,src.size,nome)
# audio v9 so fato novo
mp3=BASE/f"audios/{slug}-v9.mp3"
if not mp3.exists():
 texto=("Atualização do Portal LivreSom. Balneário Gaivota celebrou trinta e um anos de emancipação na noite desta terça-feira, dia vinte e nove, "
 "com multidão, bênção de pastor e padre, o coral de Parabéns a Você, o corte do bolo de trinta e um metros e shows do D J Cardoso e da banda G D O. "
 "O primeiro prefeito do município, doutor Everaldo João Ferreira, esteve presente com a esposa Elania. "
 "O prefeito Kekinha desceu do palco, caminhou entre o público, conversou e entrevistou turistas e acompanhou a distribuição do bolo, preparada pela equipe da secretária Téia Santos. "
 "A programação continua: nesta quarta, dia trinta, escolha da Garota Verão noventa e três, com D J Marlon Borges e Plano B. "
 "E no Réveillon, quinta-feira, D J Marlon Borges, banda Novos Garotos, fogos sem estampidos à meia-noite e Elton e Éverton. "
 "Narração: repórter do Portal LivreSom.")
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
 print(x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400];bruto.unlink()
print("audio",mp3.stat().st_size)
# catalog
dados=json.loads((BASE/"noticias.json").read_text())
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art=[d for d in dados if d["slug"]==slug][0]
assert "Téia Santos" not in json.dumps(art,ensure_ascii=False),"ja atualizado"
art["titulo"]="Balneário Gaivota celebra 31 anos com multidão e abre contagem regressiva para 2027"
art["subtitulo"]="Festa desta terça (29) teve bênção, primeiro prefeito Everaldo João Ferreira, bolo de 31 metros, DJ Cardoso e GDÓ; hoje tem Garota Verão 93 e Plano B, e o Réveillon terá fogos sem estampidos"
art["resumo"]="Gaivota 31 anos: multidão, bênção, bolo de 31 metros, DJ Cardoso e GDÓ nesta terça (29); Garota Verão hoje e Réveillon com fogos sem estampidos"
art["imagem"]=capa;art["img_w"]=1200;art["img_h"]=800;art["imagem_tipo"]="foto"
art["imagem_credito"]="Multidão na festa dos 31 anos de Balneário Gaivota, nesta terça-feira (29). Foto: Prefeitura de Balneário Gaivota/divulgação"
art["img_alt"]="Multidão à noite na festa dos 31 anos de Balneário Gaivota, com tenda e iluminação de Natal ao fundo"
art["label"]="Cidades · Balneário Gaivota · 28/12, 06:00 · atualizado às 10:17 de 30/12"
art["audio"]=f"{slug}-v9.mp3"
if not any(f["slug_curto"]=="GAIVOTA2026-15" for f in art.get("fontes",[])):
 art.setdefault("fontes",[]).append({"titulo":"Prefeitura de Balneário Gaivota — 31 anos com multidão, bênção, bolo de 31 metros e programação de fim de ano, 30/12/2026","slug_curto":"GAIVOTA2026-15"})
novo=("Atualização — 30/12 às 10:17: a noite de terça-feira (29) entrou para a história de Balneário Gaivota. Uma multidão tomou a festa dos 31 anos de emancipação político-administrativa do município, em uma comemoração marcada pela emoção, pela integração comunitária e por shows de alto astral, segundo a Prefeitura. "
"A solenidade reuniu autoridades municipais — prefeito, vice-prefeito e vereadores — além de pastor e padre, que conduziram uma bênção especial pelo aniversário da cidade. Entre as presenças mais celebradas esteve o primeiro prefeito do município, Dr. Everaldo João Ferreira, ao lado da esposa, Elania. "
"Com o público em sintonia, o prefeito Kekinha desceu do palco para caminhar entre os presentes, conversou e entrevistou turistas e seguiu até o espaço preparado pela equipe da secretária Téia Santos para a distribuição do tradicional bolo de 31 metros. “Agradecemos a cada emancipacionista, morador, veranista, turista e empreendedor que fazem de Balneário Gaivota um lugar melhor para se viver. Vida longa para nosso município”, disse o prefeito. "
"Após a bênção e as falas das lideranças, a festa teve um grande coral de “Parabéns a Você”, o corte do bolo e a animação musical do DJ Cardoso e da banda GDÓ. "
"Divergências nomeadas: o texto da Prefeitura enviado nesta quarta (30) cita a Avenida Beira-Mar como palco; a confirmação no local na noite de terça (29), registrada nas atualizações abaixo, apontou a Terceira Avenida. Para a Garota Verão desta quarta (30), a Prefeitura anuncia início às 19h30; a Gaiva TV divulgou a transmissão a partir das 20h. A programação completa está nos cards abaixo.")
art["corpo"]=[novo]+art["corpo"]
dados.remove(art);dados.insert(1,art)
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n")
# page
p=BASE/f"noticias/{slug}.html";s=p.read_text()
assert "Téia Santos" not in s
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{margin:18px 0}.pl-galeria img{width:100%;border-radius:16px}.pl-galeria figcaption{font-size:.9rem;opacity:.8;margin-top:6px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def card(t,l):return f'<div class="pl-servico-card"><b>{t}</b><span>'+"<br>".join(l)+'</span></div>'
bloco=CSS+'<h2 class="pl-servico-titulo">🎂 Balneário Gaivota, 31 anos — terça-feira (29)</h2><div class="pl-servico-cards">'
bloco+=card("👥 Multidão",["Moradores, veranistas e turistas","na festa de aniversário"])
bloco+=card("🙏 Bênção",["Pastor e padre","pelo aniversário da cidade"])
bloco+=card("🏛️ Primeiro prefeito",["Dr. Everaldo João Ferreira","com a esposa Elania"])
bloco+=card("🍰 Bolo de 31 metros",["Equipe da secretária Téia Santos","distribuído ao público"])
bloco+=card("🎧 Shows",["DJ Cardoso","Banda GDÓ"])
bloco+='</div><h2 class="pl-servico-titulo">📅 Programação de fim de ano</h2><div class="pl-servico-cards">'
bloco+=card("👑 Quarta 30/12",["19h30 — Escolha da Garota Verão 93","Na sequência: DJ Marlon Borges e Plano B","Transmissão Gaiva TV a partir das 20h"])
bloco+=card("🎆 Quinta 31/12 · Réveillon",["21h — DJ Marlon Borges","22h — Banda Novos Garotos","00h — Fogos sem estampidos","Em seguida: Elton e Éverton"])
bloco+=f'</div><p>{novo}</p>'
for k,alt,leg in [("multidao","Multidão à noite na festa dos 31 anos de Balneário Gaivota","Multidão na festa dos 31 anos, nesta terça-feira (29)."),
("grupo","Autoridades e equipe reunidas diante do painel dos 31 anos","Autoridades e equipe no aniversário de 31 anos."),
("everaldo","Primeiro prefeito Everaldo João Ferreira com autoridades","Dr. Everaldo João Ferreira, primeiro prefeito, prestigiou a festa."),
("kekinha","Prefeito Kekinha de braços erguidos no meio do público","Prefeito Kekinha desceu do palco e caminhou entre o público."),
("bolo","Bolo de 31 metros sendo cortado e servido ao público","O bolo de 31 metros foi distribuído ao público."),
("multidao2","Multidão de mãos erguidas durante a festa","Público de mãos erguidas na comemoração.")]:
 bloco+=f'<figure class="pl-galeria"><img src="/images/{gal[k]}" alt="{alt}" loading="lazy"><figcaption>{leg} Foto: Prefeitura de Balneário Gaivota/divulgação</figcaption></figure>'
idx=s.find('<style>.pl-servico-cards');assert idx>0
s=s[:idx]+bloco+s[idx:]
s=re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',rf'\g<1>/audios/{slug}-v9.mp3\g<2>',s,count=1)
s=re.sub(r'(<meta property="og:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'(<meta name="twitter:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'<title>[^<]*</title>',f'<title>{art["titulo"]} — Portal LivreSom</title>',s,count=1)
# hero image in page: replace first images/ orla reference if present
s=s.replace("balneario-gaivota-orla-aerea-31-anos-20261228-limpo.webp",capa)
if "GAIVOTA2026-15" not in s:
 m=re.search(r'(<li><span class="pl-fonte-titulo">.*?GAIVOTA2026-14.*?</li>)',s,re.S)
 assert m,"fontes li"
 s=s[:m.end()]+'<li><span class="pl-fonte-titulo">Prefeitura de Balneário Gaivota — 31 anos com multidão, bênção, bolo de 31 metros e programação de fim de ano, 30/12/2026</span><br><a href="https://fonte.livresom.com/GAIVOTA2026-15" target="_blank" rel="nofollow noopener">fonte.livresom.com/GAIVOTA2026-15</a></li>'+s[m.end():]
for marca in ("Ouça esta notícia","&lt;style","&lt;div","inteligência artificial"):
 assert marca not in s,marca
assert s.count('name="portal:audio"')==1
p.write_text(s);print("pagina",len(s))
# home-audio + fontes
ha=json.loads((BASE/"home-audio.json").read_text())
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{slug}-v9.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n");print("home-audio",ha[slug])
fl=json.loads((BASE/"fontes-links.json").read_text())
if "GAIVOTA2026-15" not in fl["links"]:
 fl["links"]["GAIVOTA2026-15"]={"criado":"2026-12-30","materia":slug,"titulo":art["fontes"][-1]["titulo"],"url":"https://www.balneariogaivota.sc.gov.br/"}
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n");print("fontes",len(fl["links"]))
print("OK",len(dados))
