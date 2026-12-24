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
subprocess.run(["python3","tools/fonte_curta.py","registrar","ESCALA2026-01","NSC e ND e a redistribuição de horas na jornada 5x2 (SJSC)","https://sjsc.org.br/15/12/2026/nsc-e-nd-atropelam-jornada-5x2-e-impoem-redistribuicao-de-horas-aos-jornalistas/","santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas"],cwd=BASE,check=True)
subprocess.run(["python3","tools/fonte_curta.py","registrar","ESCALA2026-02","Comunicado das entidades patronais sobre a EC 141/2026 e as jornadas de jornalistas e radialistas (ABERT)","https://www.abert.org.br/site/comunicacaoabert/noticias/comunicado-sobre-a-emenda-constitucional-no-141-2026-jornadas-semanais-de-jornalistas-e-radialistas","santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas"],cwd=BASE,check=True)
subprocess.run(["python3","tools/fonte_curta.py","registrar","ESCALA2026-03","Mesa de mediação sobre a jornada dos jornalistas após audiência com a FENAJ (FENAJ)","https://fenaj.org.br/apos-audiencia-com-a-fenaj-ministro-luiz-marinho-propoe-mesa-de-mediacao-sobre-a-jornada-dos-jornalistas/","santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas"],cwd=BASE,check=True)
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
om=max(d.get("ordem",0) for d in dados); slugs={d["slug"] for d in dados}; novos=[]
# 1 SJSC
slug="santa-catarina-sjsc-denuncia-nsc-nd-redistribuicao-horas-escala-5x2-jornalistas"; assert slug not in slugs
capa(Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-realista-16-0-8fa52386-9616-4729-bacb-2c12b0766475.webp",slug)
corpo=[
"O Sindicato dos Jornalistas de Santa Catarina, o SJSC, denunciou a NSC, afiliada da Globo no estado, e o Grupo ND por redistribuírem as horas do sexto dia de trabalho pelos cinco dias da nova escala 5x2. Na avaliação do sindicato, a medida foi imposta sem diálogo e transforma o segundo dia de descanso em jornada mais longa nos demais dias. O SJSC chama a prática de “atropelo patronal” e anuncia ação na Justiça.",
"Segundo o SJSC, a NSC comunicou a mudança em reunião na tarde de terça-feira, 15 de dezembro, a repórteres, editores, analistas de conteúdo, radialistas, cinegrafistas e chefes de redação. No mesmo dia, o Grupo ND enviou comunicado interno informando que, para jornalistas e radialistas, a carga semanal continuaria a mesma, com as horas do sexto dia redistribuídas nos cinco dias de trabalho, sem redução de salário e com dois dias de descanso por semana.",
"A escala 5x2 vale desde 16 de dezembro pela Emenda Constitucional nº 141, de 2026, com dois dias de repouso remunerado e jornada geral máxima de 42 horas semanais nesta primeira etapa, sem redução de salário. Na véspera, o Supremo Tribunal Federal, o STF, formou maioria de 6 votos a 0 para manter o calendário e rejeitar o adiamento pedido por entidades empresariais; o julgamento terminou em 7 votos a 3. A portaria do Ministério do Trabalho e Emprego citada pelo sindicato é a de nº 2.141, de 2026, que trata dos regimes especiais, entre eles o dos jornalistas.",
"O outro lado também já se manifestou. Entidades patronais da comunicação, como a CNCOM, a FENAERT e a FENAJORE, defendem, com base no artigo 4º da emenda, que as cargas semanais das jornadas especiais de jornalistas e radialistas devem ser preservadas e redistribuídas nos cinco dias, sem acordo coletivo e sem hora extra pelo acréscimo diário. As entidades citam nota informativa do Ministério do Trabalho nesse sentido. A NSC e o Grupo ND não divulgaram posicionamento público próprio além do comunicado interno do ND reproduzido pelo sindicato; o espaço segue aberto.",
"O impasse chegou ao Ministério do Trabalho. Nesta quarta-feira, 23 de dezembro, após audiência com a FENAJ e federações de radialistas, o ministro Luiz Marinho propôs uma mesa de mediação com o setor patronal, segundo a FENAJ. O SJSC afirma que entrará com ação judicial e articula, com assessorias jurídicas de outros estados, processos para garantir a aplicação da escala e reparação aos trabalhadores.",
"Redação Portal LivreSom, com informações do SJSC, das entidades patronais de comunicação e da FENAJ. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"titulo":"SJSC denuncia NSC e Grupo ND por redistribuírem horas do sexto dia na escala 5x2","subtitulo":"Sindicato chama a medida de “atropelo patronal” e anuncia ação na Justiça; entidades patronais defendem a redistribuição com base na Emenda 141/2026","resumo":"SJSC denuncia NSC e Grupo ND por diluírem as horas do sexto dia nos cinco dias da escala 5x2; patronais defendem a redistribuição e o Ministério do Trabalho propôs mesa de mediação","cidade":"Região","cidade_key":"regiao","cidades_keys":['sombrio','gaivota','ararangua','arroio-do-silva','criciuma','ermo','jacinto-machado','maracaja','meleiro','morro-grande','passo-de-torres','praia-grande','santa-rosa-do-sul','sao-joao-do-sul','timbe-do-sul','torres','turvo'],"categoria":"Trabalho","categoria_key":"trabalho","data":"2026-12-24","hora":HORA,"imagem":slug+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Estúdio de telejornal vazio, com relógio e calendário semanal. Imagem ilustrativa","imagem_tipo":"ilustrativa","img_alt":"Estúdio de telejornal vazio com câmeras, bancada, relógio de parede e calendário semanal","fonte_nome":"Sindicato dos Jornalistas de Santa Catarina (SJSC)","fontes":[{"titulo":"NSC e ND e a redistribuição de horas na jornada 5x2 (SJSC)","slug_curto":"ESCALA2026-01"},{"titulo":"Comunicado das entidades patronais sobre a EC 141/2026 (ABERT)","slug_curto":"ESCALA2026-02"},{"titulo":"Mesa de mediação sobre a jornada dos jornalistas (FENAJ)","slug_curto":"ESCALA2026-03"}],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+2,"label":f"Trabalho · Santa Catarina · 24/12, {HORA}","data_cat":"","data_city":"","autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug+".mp3","corpo":corpo}
audio(art["audio"],art["titulo"]+". "+" ".join(corpo))
novos.append((art,cards("🗞️ Escala 5x2 dos jornalistas — o impasse em Santa Catarina",[("📣 Denúncia do SJSC","NSC e Grupo ND redistribuíram as horas do sexto dia nos cinco dias de trabalho, sem diálogo, segundo o sindicato"),("📜 Emenda 141/2026","Escala 5x2 desde 16 de dezembro: dois repousos remunerados e jornada geral de até 42 horas nesta etapa"),("⚖️ STF manteve o calendário","Maioria de 6 a 0 formada em 15 de dezembro contra o adiamento; julgamento fechou em 7 a 3"),("🏢 Outro lado","Entidades patronais defendem preservar a carga semanal e redistribuir as horas, citando nota do Ministério do Trabalho"),("🤝 Mediação proposta","Após audiência com a FENAJ em 23 de dezembro, o ministro Luiz Marinho propôs mesa de mediação com o setor patronal")]),"<p>O Sindicato dos Jornalistas",f"https://portal.livresom.com/images/{slug}-20261224.webp",f"https://portal.livresom.com/images/{slug}-20261224-og.jpg"))
# 2 PAVILHAO
slug2="balneario-arroio-silva-empresa-retorna-concluir-pavilhao-farroupilha-obra-1-28-milhao"; assert slug2 not in slugs
capa(Path.home()/"workspace/user/media_library/image/e9/e908dae414cef8201ae774b61783318868afdaba14fdced9c7bacf668c723ef8.jpg",slug2)
corpo2=[
"A empresa responsável pela obra do Pavilhão Farroupilha, em Balneário Arroio do Silva, está retornando para dar continuidade aos trabalhos e concluir a construção. A retomada é acompanhada pelo prefeito Jorge Luiz Freitas e pelo secretário de Administração e Finanças, Amarante Jairo de Matos, segundo a Prefeitura.",
"O pavilhão está sendo construído em madeira e alvenaria na Avenida Salmi Paladini, no Centro, com área total de 1.036 metros quadrados. Pela placa da obra, o contrato é o de nº 81, de 2025, a empresa executora é a SMC Casa e Construção Ltda. e o valor da obra é de R$ 1.283.673,02, tendo o município de Balneário Arroio do Silva como contratante.",
"A Prefeitura apresentou o retorno da empresa como uma boa notícia de Natal para o município. O prazo para a conclusão do pavilhão ainda não foi divulgado.",
"Redação Portal LivreSom, com informações da Prefeitura de Balneário Arroio do Silva. Narração: repórter do Portal LivreSom."]
art2={"slug":slug2,"titulo":"Empresa retorna para concluir obra do Pavilhão Farroupilha em Balneário Arroio do Silva","subtitulo":"Pavilhão de madeira e alvenaria na Avenida Salmi Paladini tem 1.036 m² e obra de R$ 1,28 milhão, pelo contrato 81/2025","resumo":"Empresa volta para concluir o Pavilhão Farroupilha em Balneário Arroio do Silva: 1.036 m² na Avenida Salmi Paladini, obra de R$ 1.283.673,02","cidade":"Balneário Arroio do Silva","cidade_key":"arroio-do-silva","cidades_keys":["arroio-do-silva"],"categoria":"Cidade","categoria_key":"cidade","data":"2026-12-24","hora":HORA,"imagem":slug2+"-20261224.webp","img_w":1200,"img_h":675,"imagem_credito":"Placa da obra do Pavilhão Farroupilha, em Balneário Arroio do Silva. Foto: Prefeitura de Balneário Arroio do Silva/divulgação","imagem_tipo":"foto","img_alt":"Três homens ao lado da placa da obra do Pavilhão Farroupilha, com caminhão e contêiner ao fundo","fonte_nome":"Prefeitura de Balneário Arroio do Silva","fontes":[],"fonte_url":"","destaque":False,"secao":"grid","ordem":om+1,"label":f"Cidade · Balneário Arroio do Silva · 24/12, {HORA}","data_cat":"","data_city":"","autor":"Redação Portal LivreSom","autor_url":"/","autor_foto":"","audio":slug2+".mp3","corpo":corpo2}
audio(art2["audio"],art2["titulo"]+". "+" ".join(corpo2))
novos.append((art2,cards("🏗️ Pavilhão Farroupilha — Balneário Arroio do Silva",[("📍 Avenida Salmi Paladini, Centro","Pavilhão em madeira e alvenaria, com área total de 1.036 metros quadrados"),("💰 R$ 1.283.673,02","Valor da obra, pelo contrato nº 81/2025 com o município"),("🔧 SMC Casa e Construção","Empresa executora retorna para dar continuidade e concluir a obra"),("👥 Acompanhamento","Prefeito Jorge Luiz Freitas e secretário Amarante Jairo de Matos acompanham a retomada")]),"<p>A empresa responsável",f"https://portal.livresom.com/images/{slug2}-20261224.webp",f"https://portal.livresom.com/images/{slug2}-20261224-og.jpg"))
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
import subprocess as sp
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for a,*_ in novos:
 mp3=BASE/"audios"/a["audio"]
 out=sp.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
 ha[a["slug"]]={"seconds":round(float(out.stdout.strip()),3),"src":f"/audios/{a['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("noticias",len(dados),"sitemap-news",len(manter))
