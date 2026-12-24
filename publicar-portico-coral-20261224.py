#!/usr/bin/env python3
import html as H, importlib.util, json, re, subprocess, urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py"); gp=importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"
agora=datetime.now(ZoneInfo("America/Sao_Paulo")); HORA=agora.strftime("%H:%M")
print("hora",HORA)
def audio(nome,texto):
 mp3=BASE/"audios"/nome
 if mp3.exists(): print("audio existe",nome); return
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto.replace("Maikon","Máikon"),capture_output=True,text=True,timeout=900)
 print("tts",x.stdout[:200]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]; assert VOZ in x.stdout
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400]; bruto.unlink(); print("audio",nome,mp3.stat().st_size)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'.pl-galeria{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin:14px 0}'
'.pl-galeria figure{margin:0}.pl-galeria img{width:100%;height:auto;border-radius:14px;display:block}'
'.pl-galeria figcaption{font-size:.9rem;margin-top:6px}.pl-video{position:relative;padding-top:56.25%;margin:14px 0}'
'.pl-video iframe{position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:14px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(t,itens):
 c=CSS+f'<h2 class="pl-servico-titulo">{t}</h2><div class="pl-servico-cards">'
 for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
 return c+'</div>'
def travas(p,slug):
 for m in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","/leitor-noticias.","/portal-player-editorial."):
  assert m not in p,(slug,m)
 assert "/portal-leitor-compacto.css?v=4" in p and "/portal-leitor-compacto.js?v=4" in p
 assert p.count('name="portal:audio"')==1; print("travas zeradas",slug)
def salvar(im,dest,teto=140000):
 if dest.exists(): print("existe",dest.name); return
 for q in (82,76,70,64,58,52,46):
  im.save(dest,"WEBP",quality=q,method=6)
  if dest.stat().st_size<=teto: break
 print(dest.name,dest.stat().st_size,im.size)
def capa(src,slug):
 im=ImageOps.exif_transpose(Image.open(src)).convert("RGB")
 fit=ImageOps.fit(im,(1200,675)); salvar(fit,BASE/"images"/f"{slug}-20261224.webp")
 og=BASE/"images"/f"{slug}-20261224-og.jpg"
 if not og.exists(): ImageOps.fit(im,(1200,630)).save(og,"JPEG",quality=82,optimize=True)
 print("og",og.stat().st_size)
def galeria(src,nome):
 im=ImageOps.exif_transpose(Image.open(src)).convert("RGB"); im.thumbnail((1200,1200))
 salvar(im,BASE/"images"/nome,180000)
# fontes
subprocess.run(["python3","tools/fonte_curta.py","registrar","PORTICO2026-01","Contrato nº 90/2026 — iluminação cênica do pórtico de Timbé do Sul (DOM/SC)","https://diariomunicipal.sc.gov.br/arquivosbd/atos/2026/07/1784319480_contrato_90_2026.pdf","timbe-do-sul-portico-iluminacao-cenica-2027-cabeamento-br-285"],cwd=BASE,check=True)
subprocess.run(["python3","tools/fonte_curta.py","registrar","CORAL2026-01","Céu de Santo Amaro — Coral Vozes do Santuário, especial de Natal (YouTube)","https://www.youtube.com/watch?v=ay7HO9WKFMI","ararangua-coral-vozes-santuario-ceu-santo-amaro-especial-natal-10-anos"],cwd=BASE,check=True)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
om=max(d.get("ordem",0) for d in dados); slugs={d["slug"] for d in dados}; novos=[]
M=Path.home()/"workspace/user/media_library/image"
# 1 PORTICO
slug="timbe-do-sul-portico-iluminacao-cenica-2027-cabeamento-br-285"; assert slug not in slugs
capa(M/"32/32db5e09844281a902d3a39925b42e3c15b8df50dd2a7b212497a2e7098c9e96.jpg",slug)
galeria(M/"0d/0dd3c9a3f631156ca0f1860e65edb4aa3451d6dfb2d1fcd10b76934ea8d20f92.jpg",slug+"-portico-20261224.webp")
galeria(M/"33/3323f758692753c2a822351e03e9fb24929706929f52a6aa719a16fd9aa5ef3f.jpg",slug+"-equipe-20261224.webp")
galeria(M/"5f/5f66e91f7e3e0b8ab4202600f06d2bef43ed7697da5051282e7de7501bb92c8d.jpg",slug+"-cabeamento-20261224.webp")
corpo=[
"O pórtico de entrada de Timbé do Sul, às margens da BR-285, começou a receber a instalação da iluminação cênica nesta quarta-feira (23), véspera de Natal. Nesta primeira etapa, a empresa Ilustre Materiais Elétricos Ltda. faz a passagem do cabeamento elétrico, acompanhada pela Secretaria Municipal de Turismo, Esporte e Cultura. A previsão da Prefeitura é que o pórtico ganhe o novo visual em 2027.",
"A obra é executada com recursos de emenda parlamentar impositiva do deputado estadual Pepê Colaço. Pela placa da obra, a emenda é a SCC 20247, do ano de 2025, prevista na Lei Orçamentária Anual nº 19.229/2025. O valor total é de R$ 119.900, sendo R$ 100 mil de repasse do Governo do Estado e R$ 19.900 de contrapartida do município.",
"O secretário municipal de Turismo, Esporte e Cultura, Edemilson Mondardo, afirmou que o pórtico é o cartão de visitas de Timbé do Sul e que a nova iluminação valoriza a identidade cultural, o turismo e a segurança de moradores e visitantes. O prefeito Vilmar Maffiolette também destacou a melhoria e agradeceu a parceria do deputado Pepê Colaço na destinação dos recursos.",
"Redação Portal LivreSom, com informações da Assessoria de Comunicação da Prefeitura de Timbé do Sul. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"titulo":"Pórtico de Timbé do Sul terá iluminação cênica em 2027; cabeamento começou na véspera de Natal","subtitulo":"Obra na BR-285 custa R$ 119,9 mil, com R$ 100 mil de emenda do deputado Pepê Colaço e R$ 19,9 mil do município","resumo":"Começou o cabeamento da iluminação cênica do pórtico de Timbé do Sul, na BR-285: obra de R$ 119.900, emenda SCC 20247/2025, novo visual previsto para 2027","cidade":"Timbé do Sul","cidade_key":"timbe-do-sul","cidades_keys":["timbe-do-sul"],"categoria":"Cidade","categoria_key":"cidade","data":"2026-12-24","hora":HORA,"imagem":slug+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Placa da obra de iluminação cênica do pórtico de Timbé do Sul. Foto: Prefeitura de Timbé do Sul/divulgação","imagem_tipo":"foto","img_alt":"Placa da obra de instalação de iluminação cênica no pórtico de Timbé do Sul, com valores da emenda impositiva","fonte_nome":"Assessoria de Comunicação da Prefeitura de Timbé do Sul","fontes":[{"titulo":"Contrato nº 90/2026 — iluminação cênica do pórtico de Timbé do Sul (DOM/SC)","slug_curto":"PORTICO2026-01"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+2,"label":f"Cidade · Timbé do Sul · 24/12, {HORA}","data_cat":"","data_city":"","autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3","corpo":corpo}
audio(art["audio"],art["titulo"]+". "+" ".join(corpo))
gal=('<h2 class="pl-servico-titulo">📸 Fotos da obra</h2><div class="pl-galeria">'
f'<figure><img src="/images/{slug}-portico-20261224.webp" alt="Pórtico de entrada de Timbé do Sul" loading="lazy"><figcaption>Pórtico de entrada de Timbé do Sul, na BR-285. Foto: Prefeitura de Timbé do Sul/divulgação</figcaption></figure>'
f'<figure><img src="/images/{slug}-equipe-20261224.webp" alt="Equipe instalando cabeamento elétrico" loading="lazy"><figcaption>Equipe no início da instalação do cabeamento. Foto: Prefeitura de Timbé do Sul/divulgação</figcaption></figure>'
f'<figure><img src="/images/{slug}-cabeamento-20261224.webp" alt="Cabeamento na parede do pórtico" loading="lazy"><figcaption>Cabeamento elétrico na estrutura do pórtico. Foto: Prefeitura de Timbé do Sul/divulgação</figcaption></figure></div>')
novos.append((art,cards("💡 Iluminação cênica do pórtico — Timbé do Sul",[("📍 BR-285 · pórtico de entrada","Cabeamento começou nesta quarta-feira (23); novo visual previsto para 2027"),("💰 R$ 119.900 no total","R$ 100 mil do Governo do Estado e R$ 19.900 de contrapartida do município"),("🧾 Emenda SCC 20247/2025","Emenda impositiva do deputado estadual Pepê Colaço, LOA nº 19.229/2025"),("🔧 Ilustre Materiais Elétricos","Empresa responsável pela execução, acompanhada pela Secretaria de Turismo, Esporte e Cultura")])+gal,"<p>O pórtico de entrada",f"https://portal.livresom.com/images/{slug}-20261224.webp",f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))
# 2 CORAL
slug2="ararangua-coral-vozes-santuario-ceu-santo-amaro-especial-natal-10-anos"; assert slug2 not in slugs
thumb=Path("/tmp/coral-thumb.jpg")
urllib.request.urlretrieve("https://i.ytimg.com/vi/ay7HO9WKFMI/maxresdefault.jpg",thumb)
capa(thumb,slug2)
corpo2=[
"O Coral Vozes do Santuário de Nossa Senhora Mãe dos Homens, de Araranguá, lançou o especial de Natal \"Céu de Santo Amaro\" para marcar os dez anos do grupo. O videoclipe revive a história de Maria e José na jornada até Belém, o nascimento de Jesus, em uma produção feita para renovar a fé de quem assiste neste Natal.",
"A apresentação é do coral do Santuário Nossa Senhora Mãe dos Homens, no Centro de Araranguá, e pode ser assistida no vídeo acima, direto nesta matéria. É o trabalho especial dos dez anos do Coral Vozes do Santuário, divulgado pelo próprio grupo nesta véspera de Natal.",
"Redação Portal LivreSom, com informações do Coral Vozes do Santuário. Narração: repórter do Portal LivreSom."]
art2={"slug":slug2,"titulo":"Coral Vozes do Santuário de Araranguá lança especial de Natal \"Céu de Santo Amaro\" nos 10 anos do grupo","subtitulo":"Videoclipe revive a jornada de Maria e José até Belém; assista ao especial do coral do Santuário Nossa Senhora Mãe dos Homens","resumo":"Especial de Natal \"Céu de Santo Amaro\" marca os 10 anos do Coral Vozes do Santuário de Araranguá, com a história de Maria e José até Belém","cidade":"Araranguá","cidade_key":"ararangua","cidades_keys":["ararangua"],"categoria":"Cultura","categoria_key":"cultura","data":"2026-12-24","hora":HORA,"imagem":slug2+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Cena do especial de Natal \"Céu de Santo Amaro\". Foto: Coral Vozes do Santuário/divulgação","imagem_tipo":"foto","img_alt":"Cena do videoclipe Céu de Santo Amaro, especial de Natal do Coral Vozes do Santuário de Araranguá","fonte_nome":"Coral Vozes do Santuário","fontes":[{"titulo":"Céu de Santo Amaro — Coral Vozes do Santuário, especial de Natal (YouTube)","slug_curto":"CORAL2026-01"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+1,"label":f"Cultura · Araranguá · 24/12, {HORA}","data_cat":"","data_city":"","autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug2+".mp3","corpo":corpo2}
audio(art2["audio"],art2["titulo"]+". "+" ".join(corpo2))
video=('<h2 class="pl-servico-titulo">▶️ Assista ao especial de Natal</h2><div class="pl-video">'
'<iframe src="https://www.youtube.com/embed/ay7HO9WKFMI" title="Céu de Santo Amaro — Especial de Natal do Coral Vozes do Santuário" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen loading="lazy"></iframe></div>')
novos.append((art2,cards("🎄 Céu de Santo Amaro — Coral Vozes do Santuário",[("🎶 10 anos de coral","Especial de Natal marca a primeira década do Coral Vozes do Santuário"),("⛪ Santuário Mãe dos Homens","Coral do Santuário Nossa Senhora Mãe dos Homens, em Araranguá"),("✨ Maria e José até Belém","Videoclipe revive a jornada até Belém e o nascimento de Jesus"),("▶️ Vídeo nesta matéria","Assista ao especial completo no player acima, sem sair do Portal")])+video,"<p>O Coral Vozes",f"https://portal.livresom.com/images/{slug2}-20261224.webp",f"https://portal.livresom.com/images/{slug2}-20261224-og.jpg"))
for a,*_ in reversed(novos): dados.insert(1,a)
print("topo",[d["slug"] for d in dados[:5]])
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for a,extra,ancora,img,og in novos:
 p=gp.render_artigo(a,dados); assert ancora in p,a["slug"]
 p=p.replace(ancora,extra+ancora,1).replace(img,og); travas(p,a["slug"])
 (BASE/"noticias"/f"{a['slug']}.html").write_text(p,encoding="utf-8"); print("pagina",a["slug"],len(p))
 u=f"https://portal.livresom.com/noticias/{a['slug']}.html"
 if u not in sm: sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-24</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
 e=("  <url>\n"+f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n      <news:publication_date>2026-12-24T{HORA}:00-03:00</news:publication_date>\n      <news:title>{H.escape(a['titulo'])}</news:title>\n      <news:keywords>{a['cidade']}, {a['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
 idx=sn.find("  <url>"); assert idx>0
 if u not in sn: sn=sn[:idx]+e+sn[idx:]
limite=agora-timedelta(hours=48); blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S); vistos=set(); manter=[]
for b in blocos:
 loc=re.search(r"<loc>([^<]+)</loc>",b).group(1); dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
 if loc in vistos or dt<limite or dt>agora+timedelta(minutes=5): continue
 vistos.add(loc); manter.append(b)
(BASE/"sitemap-news.xml").write_text(sn[:sn.find("  <url>")]+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# home-audio durações
import subprocess as sp
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for a,*_ in novos:
 mp3=BASE/"audios"/a["audio"]
 out=sp.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
 ha[a["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{a['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias",len(dados),"sitemap-news",len(manter))
