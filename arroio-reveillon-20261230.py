#!/usr/bin/env python3
"""30/12 10:43 Maikon: Reveillon Arroio do Silva. Atualiza mesma URL dedicada."""
import json,re,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
BASE=Path.home()/"workspace/portal-livresom"; ML=BASE.parent/"user/media_library/image"
slug="arroio-silva-reveillon-jonas-thiago"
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
capa="balneario-arroio-silva-reveillon-fogos-multidao-20261230-limpo.webp"
og="balneario-arroio-silva-reveillon-fogos-multidao-20261230-og-limpo.jpg"
im=Image.open(ML/"51/51883440bf9505ea26335bb81eda0108d40274272c25dea279ffe391084e7662.jpg").convert("RGB");print("capa src",im.size)
timbra(inteiro(im,1200,800)).save(BASE/"images"/capa,quality=88)
timbra(inteiro(im,1200,630)).save(BASE/"images"/og,quality=90)
# audio v2 fato novo
mp3=BASE/f"audios/{slug}-v2.mp3"
if not mp3.exists():
 texto=("Atualização do Portal LivreSom. Balneário Arroio do Silva se prepara para o Réveillon desta quinta-feira, dia trinta e um, gratuito, na área central. "
 "A programação começa às vinte e uma horas e trinta minutos com Jonas e Thiago, no palco principal. Às vinte e três horas e cinquenta e nove minutos, o espetáculo pirotécnico anuncia a chegada de dois mil e vinte e sete, e às zero hora e vinte minutos a Banda Matusa assume o palco. "
 "Os fogos terão efeitos visuais coloridos e limite de ruído de até cem decibéis, em quatro pontos: Centro, Plataforma, Jardim Atlântico e Praia da Caçamba. "
 "A Prefeitura reforça a Lei Municipal número mil duzentos e quatorze, de vinte e oito de abril de dois mil e vinte e seis, que proíbe fogos com estampido no município. "
 "Nesta quarta, dia trinta, tem Jeito Louco às vinte e duas horas. E no fim de semana, Três e Um, Elton e Éverton e o encontro de carros antigos Beach Summer. "
 "Narração: repórter do Portal LivreSom.")
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto,capture_output=True,text=True,timeout=900)
 print(x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400];bruto.unlink()
print("audio",mp3.stat().st_size)
dados=json.loads((BASE/"noticias.json").read_text())
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art=[d for d in dados if d["slug"]==slug][0]
assert "1.214" not in json.dumps(art,ensure_ascii=False),"ja atualizado"
titulo="Réveillon promete noite de festa e celebração em Balneário Arroio do Silva"
art.update({"titulo":titulo,
"subtitulo":"Quinta (31), gratuito na área central: Jonas & Thiago às 21h30, fogos em quatro pontos às 23h59 e Banda Matusa às 00h20; lei municipal proíbe fogos com estampido",
"resumo":"Réveillon no Arroio do Silva, quinta (31) e gratuito: Jonas & Thiago 21h30, fogos 23h59 em Centro, Plataforma, Jardim Atlântico e Caçamba, Matusa 00h20; estampido proibido por lei",
"cidade":"Balneário Arroio do Silva","imagem":capa,"img_w":1200,"img_h":800,"imagem_tipo":"foto",
"imagem_credito":"Multidão acompanha o espetáculo de fogos no Réveillon em Balneário Arroio do Silva. Foto: Prefeitura de Balneário Arroio do Silva/divulgação",
"img_alt":"Multidão à noite acompanha fogos coloridos no céu de Balneário Arroio do Silva, com prédio e comércio ao fundo",
"data":"2026-12-30","hora":"10:43","label":"Eventos · Balneário Arroio do Silva · 30/12, 10:43",
"fonte_nome":"Prefeitura de Balneário Arroio do Silva, Secretaria de Turismo, 30/12/2026",
"autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
"audio":f"{slug}-v2.mp3"})
art["fontes"]=[{"titulo":"Prefeitura de Balneário Arroio do Silva — Réveillon com Jonas & Thiago, fogos em quatro pontos, Banda Matusa e proibição de estampido, 30/12/2026","slug_curto":"ARROIOREVEILLON2026-01"}]
novo=("Atualização — 30/12 às 10:43: Balneário Arroio do Silva se prepara para receber milhares de pessoas na chegada de 2027. "
"A programação do Réveillon, nesta quinta-feira (31), é gratuita, acontece na área central e inicia às 21h30 com o show de Jonas & Thiago, no palco principal. Às 23h59, o espetáculo pirotécnico anuncia a chegada do novo ano e, às 00h20, a Banda Matusa assume o palco para continuar a festa, segundo a Prefeitura. "
"O espetáculo de fogos seguirá a legislação municipal e estadual, com efeitos visuais coloridos e limite de ruído de até 100 decibéis. O show de luzes acontece em quatro pontos: Centro, Plataforma, Jardim Atlântico e Praia da Caçamba. "
"A programação de verão é realizada pela Prefeitura, por meio da Secretaria de Turismo, com patrocínio de Rede Furnas, De Bem Tintas, Unesc, Sicredi e Salvetti Atacadista. "
"A Administração Municipal reforça a Lei Municipal nº 1.214, sancionada em 28 de abril de 2026, que proíbe o uso, a queima, a soltura e a comercialização de fogos de artifício e artefatos pirotécnicos que produzam estampido no município. A orientação é colaborar para uma celebração mais tranquila, inclusiva e respeitosa com as pessoas e os animais. A programação completa está nos cards abaixo.")
art["corpo"]=[novo]+art["corpo"]
dados.remove(art);dados.insert(1,art)
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n")
# page
p=BASE/f"noticias/{slug}.html";s=p.read_text()
assert "1.214" not in s
s=s.replace("Arroio do Silva terá Jonas &amp; Thiago, fogos e Banda Matusa na virada",titulo.replace("&","&amp;"))
s=s.replace("Arroio do Silva terá Jonas & Thiago, fogos e Banda Matusa na virada",titulo)
s=s.replace("Dupla sertaneja, fogos e Banda Matusa na festa de virada na praça central do município.",art["resumo"])
s=s.replace("reveillon-arroio-silva-praca-otim.webp",capa)
s=re.sub(r'(<meta property="og:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'(<meta name="twitter:image" content="https://portal\.livresom\.com/images/)[^"]+(")',rf'\g<1>{og}\g<2>',s,count=1)
s=re.sub(r'(<meta name="portal:audio" content=")[^"]+(")',rf'\g<1>/audios/{slug}-v2.mp3\g<2>',s,count=1)
s=s.replace('<span class="section-label">Balneário Arroio do Silva · 10/12</span>','<span class="section-label">Eventos · Balneário Arroio do Silva · 10/12 · atualizado às 10:43 de 30/12</span>')
s=s.replace('<p class="artigo-data">10 de dezembro de 2026 · Arroio do Silva</p>','<p class="artigo-data">10 de dezembro de 2026 · atualizado em 30 de dezembro de 2026 às 10:43 · Balneário Arroio do Silva</p>')
s=s.replace('alt="Festa de Réveillon na Praça Central de Balneário Arroio do Silva"',f'alt="{art["img_alt"]}"')
s=s.replace('<figcaption>Imagem ilustrativa</figcaption>',f'<figcaption>{art["imagem_credito"]}</figcaption>',1)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-fontes{margin:22px 0}.pl-fontes ul{padding-left:20px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def card(t,l):return f'<div class="pl-servico-card"><b>{t}</b><span>'+"<br>".join(l)+'</span></div>'
bloco=CSS+'<h2 class="pl-servico-titulo">🎆 Réveillon — quinta-feira (31/12), gratuito, área central</h2><div class="pl-servico-cards">'
bloco+=card("🎤 21h30",["Jonas & Thiago","Palco Principal"])
bloco+=card("🎆 23h59",["Espetáculo pirotécnico","Chegada de 2027"])
bloco+=card("🎸 00h20",["Banda Matusa","Palco Principal"])
bloco+=card("📍 Fogos em 4 pontos",["Centro · Plataforma","Jardim Atlântico · Praia da Caçamba","Limite de ruído: até 100 decibéis"])
bloco+=card("🚫 Sem estampido",["Lei Municipal nº 1.214","28 de abril de 2026","Proíbe fogos com estampido"])
bloco+='</div><h2 class="pl-servico-titulo">📅 Programação dos próximos dias</h2><div class="pl-servico-cards">'
bloco+=card("🎵 Quarta 30/12",["22h — Jeito Louco","Palco Principal"])
bloco+=card("🎵 Sexta 01/01/2027",["20h — Música na Praça (Palco 2)","22h30 — Banda Três & Um"])
bloco+=card("🏖️ Sábado 02/01/2027",["9h — Ginástica na Praia","20h — Música na Praça (Palco 2)","22h30 — Elton & Everton"])
bloco+=card("🚗 Domingo 03/01/2027",["9h — 8º Beach Summer","Encontro de Carros Antigos · Praça Central","18h — Música na Praça (Palco 2)"])
bloco+=f'</div><p>{novo}</p>'
bloco+=('<div class="pl-fontes"><h2 class="pl-servico-titulo">Fontes</h2><ul>'
'<li><span class="pl-fonte-titulo">Prefeitura de Balneário Arroio do Silva — Réveillon com Jonas &amp; Thiago, fogos em quatro pontos, Banda Matusa e proibição de estampido, 30/12/2026</span><br>'
'<a href="https://fonte.livresom.com/ARROIOREVEILLON2026-01" target="_blank" rel="nofollow noopener">fonte.livresom.com/ARROIOREVEILLON2026-01</a></li></ul></div>')
idx=s.find('<div class="artigo-corpo">');assert idx>0
end=s.find('</div>',idx);assert end>0
# insert bloco before old corpo div, keep old paragraph as history after
s=s[:idx]+bloco+s[idx:]
s=re.sub(r'<p class="source fonte-box">Fonte:.*?</p>','<p class="source fonte-box">Fonte: Prefeitura de Balneário Arroio do Silva, Secretaria de Turismo</p>',s,count=1,flags=re.S)
for marca in ("Ouça esta notícia","&lt;style","&lt;div","inteligência artificial"):
 assert marca not in s,marca
assert s.count('name="portal:audio"')==1
p.write_text(s);print("pagina",len(s))
ha=json.loads((BASE/"home-audio.json").read_text())
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
ha[slug]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{slug}-v2.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n");print("home-audio",ha[slug])
fl=json.loads((BASE/"fontes-links.json").read_text())
if "ARROIOREVEILLON2026-01" not in fl["links"]:
 fl["links"]["ARROIOREVEILLON2026-01"]={"criado":"2026-12-30","materia":slug,"titulo":art["fontes"][0]["titulo"],"url":"https://www.arroiodosilva.sc.gov.br/"}
(BASE/"fontes-links.json").write_text(json.dumps(fl,ensure_ascii=False,indent=2)+"\n");print("fontes",len(fl["links"]))
print("OK",len(dados))
