#!/usr/bin/env python3
"""Edicao regional 15h 23/12/2026: Torres SCFV (721 nova) + Aldir Blanc (720 atualizacao).
722 ja completa desde 13:08 (preco/kit/prazo); 715/717/718/719 sem confirmacao primaria."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
from PIL import Image, ImageOps
BASE=Path(__file__).resolve().parent; TMP=BASE/".tmp-edicao-15h-20261223"
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py"); gp=importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
HORA="15:00"; VOZ="avocado_v2:vdc_5723_pt_br_2324b424"
def audio(nome,texto):
 mp3=BASE/"audios"/nome
 if mp3.exists(): print("audio existe",nome); return
 bruto=mp3.with_name(".bruto-"+mp3.name)
 x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",VOZ],input=texto.replace("Maikon","Máikon"),capture_output=True,text=True,timeout=900)
 print("tts",nome,x.stdout[:200]); assert x.returncode==0 and bruto.exists(),x.stderr[:400]; assert VOZ in x.stdout,x.stdout[:200]
 y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],capture_output=True,text=True,timeout=300)
 assert y.returncode==0,y.stderr[:400]; bruto.unlink(); print("audio",nome,mp3.stat().st_size)
CARDS_CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(t,itens):
 c=CARDS_CSS+f'<h2 class="pl-servico-titulo">{t}</h2><div class="pl-servico-cards">'
 for b,s in itens: c+=f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
 return c+'</div>'
def travas(p,slug):
 for m in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","/leitor-noticias.","/portal-player-editorial."):
  assert m not in p,(slug,m)
 assert "/portal-leitor-compacto.css?v=4" in p and "/portal-leitor-compacto.js?v=4" in p
 assert p.count('name="portal:audio"')==1,slug; assert "fonte.livresom.com/" in p,slug; print("travas zeradas",slug)
def fonte(assunto,titulo,url,slug):
 curto=subprocess.run(["python3",str(BASE/"tools/fonte_curta.py"),"proximo",assunto],capture_output=True,text=True).stdout.strip()
 reg=subprocess.run(["python3",str(BASE/"tools/fonte_curta.py"),"registrar",curto,titulo,url,slug],capture_output=True,text=True)
 print(reg.stdout,reg.stderr); assert reg.returncode==0; return {"titulo":titulo,"slug_curto":curto}
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc" and len(dados)==524
ordem_max=max(d.get("ordem",0) for d in dados); slugs={d["slug"] for d in dados}
# --- 721 Torres SCFV nova ---
slug="torres-scfv-aldeia-nhu-pora-parque-guarita-dino-parque-ararangua"
assert slug not in slugs
src=ImageOps.exif_transpose(Image.open(next(TMP.glob("media-generation-*.webp")))).convert("RGB").resize((1200,675))
dest=BASE/"images"/f"{slug}-20261223.webp"
if not dest.exists():
 for q in (80,74,68,62,56,50,44):
  src.save(dest,"WEBP",quality=q,method=6)
  if dest.stat().st_size<=120000: break
og=BASE/"images"/f"{slug}-20261223-og.jpg"
if not og.exists(): src.resize((1200,630)).save(og,"JPEG",quality=82,optimize=True)
print("capa",dest.stat().st_size,"og",og.stat().st_size)
fontes=[fonte("SCFV2026","Prefeitura de Torres — SCFV realiza atividades especiais de fim de ano com a Aldeia Nhu Porã (23/12/2026)","https://www.instagram.com/p/DhTHULnh1Z5/",slug),
 fonte("SCFV2026","Prefeitura de Torres — Secretaria de Assistência Social e Direitos Humanos, Carta de Serviços (SCFV/CRAS)","https://torres.rs.gov.br/secretarias/secretaria-de-assistencia-social-e-direitos-humanos/",slug)]
corpo=[
 "O Serviço de Convivência e Fortalecimento de Vínculos (SCFV) de Torres encerrou o ano com duas saídas de campo com os grupos da Aldeia Nhu Porã. Segundo a Prefeitura de Torres, a primeira foi no dia 15 de dezembro, com passeio ao Parque Estadual José Lutzenberger, no Parque da Guarita, para aproveitar a natureza e promover integração, convivência e lazer.",
 "Na segunda saída, no dia 18 de dezembro, o grupo das mulheres, acompanhado das crianças pequenas, foi até Araranguá: visitou o Belizoni Dino Parque, com dinossauros animatrônicos em tamanho real, e aproveitou a pracinha da Praça Hercílio Luz.",
 "Para a Prefeitura, as saídas fortalecem os vínculos entre usuários, educadores e monitores, ampliam horizontes e ajudam a garantir o acesso a direitos por meio de experiências de convivência e lazer. O SCFV é um serviço da Proteção Social Básica do Sistema Único de Assistência Social (SUAS), complementar ao trabalho social com as famílias, oferecido em grupos com atividades conforme a idade dos participantes.",
 "Quem quiser participar do SCFV em Torres deve procurar o Centro de Referência de Assistência Social (CRAS), na Rua Pedro Cincinato Borges, nº 341, no Centro, conforme a Carta de Serviços da Secretaria Municipal de Assistência Social e Direitos Humanos. O acesso também pode ocorrer por encaminhamento da rede socioassistencial; leve os documentos do grupo familiar.",
 "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]
art={"slug":slug,"titulo":"Torres: SCFV leva grupos da Aldeia Nhu Porã ao Parque da Guarita e ao Dino Parque de Araranguá",
 "subtitulo":"Saídas de fim de ano foram nos dias 15 e 18 de dezembro; grupo das mulheres, com as crianças pequenas, também aproveitou a pracinha da Praça Hercílio Luz",
 "resumo":"SCFV de Torres encerrou o ano com passeios dos grupos da Aldeia Nhu Porã ao Parque da Guarita, em 15 de dezembro, e ao Belizoni Dino Parque e à Praça Hercílio Luz, em Araranguá, no dia 18",
 "cidade":"Torres","cidade_key":"torres","cidades_keys":["torres","ararangua"],"categoria":"Cidade","categoria_key":"cidade",
 "data":"2026-12-23","hora":HORA,"imagem":slug+"-20261223.webp","img_w":1200,"img_h":675,
 "imagem_credito":"Grupo em trilha do Parque da Guarita, em Torres, com as falésias e o mar ao fundo. Imagem ilustrativa",
 "imagem_tipo":"ilustrativa","img_alt":"Mulheres e crianças de costas caminhando por passarela de madeira no Parque da Guarita, em Torres, com falésias basálticas e o mar ao fundo",
 "fonte_nome":"Prefeitura de Torres (23/12/2026)","fontes":fontes,"fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":f"Cidade · Torres · 23/12, {HORA}","data_cat":"","data_city":"","autor":"Maikon Cristian","autor_url":"/maikon.html",
 "autor_foto":"/maikon-cristian-colunista-20261216-480.webp","audio":slug+".mp3","corpo":corpo}
audio(art["audio"],"Torres: SCFV leva grupos da Aldeia Nhu Porã ao Parque da Guarita e ao Dino Parque de Araranguá. "+" ".join(corpo).replace("SCFV","Serviço de Convivência e Fortalecimento de Vínculos").replace("SUAS","Sistema Único de Assistência Social").replace("CRAS","Centro de Referência de Assistência Social").replace("nº","número"))
dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
anc="<p>O Serviço de Convivência"
assert anc in pagina
pagina=pagina.replace(anc,cards("🌿 SCFV e Aldeia Nhu Porã — as duas saídas de fim de ano",[
 ("📅 15 de dezembro","Parque da Guarita, em Torres: passeio ao Parque Estadual José Lutzenberger, com natureza, integração, convivência e lazer"),
 ("🦕 18 de dezembro","Araranguá: grupo das mulheres, com as crianças pequenas, no Belizoni Dino Parque e na pracinha da Praça Hercílio Luz"),
 ("🤝 Para que serve","Fortalecer vínculos entre usuários, educadores e monitores e ampliar o acesso a direitos, segundo a Prefeitura de Torres"),
 ("📍 Como participar","Procurar o CRAS de Torres, na Rua Pedro Cincinato Borges, nº 341, Centro, com os documentos do grupo familiar; também por encaminhamento da rede socioassistencial"),
])+anc,1)
pagina=pagina.replace(f"https://portal.livresom.com/images/{slug}-20261223.webp",f"https://portal.livresom.com/images/{slug}-20261223-og.jpg")
travas(pagina,slug); (BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8"); print("pagina",slug,len(pagina))
# --- 720 Aldir Blanc atualizacao mesma URL ---
slug2="ararangua-aldir-blanc-resultado-preliminar-1-fase"
a2=[d for d in dados if d["slug"]==slug2][0]
assert "28 de dezembro" not in " ".join(a2["corpo"])
fontes2=[fonte("ALDIR2026","Prefeitura de Araranguá — Comunicado oficial do Conselho Municipal de Política Cultural sobre o resultado final da habilitação da Lei Aldir Blanc (23/12/2026)","https://www.instagram.com/p/DhTEQBmKsa7/",slug2)]
upd=["Atualização — 23/12/2026 hr15:00: o resultado final da 2ª etapa, de habilitação, dos editais da Lei Aldir Blanc em Araranguá será publicado na segunda-feira, 28 de dezembro de 2026, no Diário Oficial dos Municípios. O comunicado é do Conselho Municipal de Política Cultural de Araranguá (CMPC), por meio da Comissão de Editais, e explica que a data leva em conta o recesso do Diário Oficial. A resolução é a etapa seguinte ao resultado preliminar da 1ª fase, de seleção, já divulgado nesta matéria.",
 "⏳ Validade desta informação: a publicação oficial da resolução do CMPC com o resultado final da habilitação está marcada para segunda-feira, 28/12/2026, no Diário Oficial dos Municípios. Proponentes devem conferir a resolução nesse dia e os prazos que ela trouxer. O Portal LivreSom atualiza esta mesma matéria no dia 28, com o resultado e os próximos passos.",
 "O comunicado cita a Lei Municipal nº 3.339/2015, que rege o conselho, e a implementação da Lei Federal nº 14.399/2022, a Lei Aldir Blanc, no município."]
a2["corpo"]=upd+a2["corpo"][:-1]+["Por Maikon Cristian — Portal LivreSom, com informações do Conselho Municipal de Política Cultural de Araranguá e do Diário Oficial dos Municípios de Santa Catarina. Narração: repórter do Portal LivreSom."]
a2["fontes"]=fontes2; a2["audio"]=slug2+"-v2.mp3"; a2["autor"]="Maikon Cristian"; a2["autor_url"]="/maikon.html"; a2["autor_foto"]="/maikon-cristian-colunista-20261216-480.webp"
audio(a2["audio"],"Araranguá: resultado final da habilitação da Lei Aldir Blanc sai dia vinte e oito de dezembro no Diário Oficial. "+" ".join(a2["corpo"]).replace("⏳ ","").replace("nº","número").replace("CMPC","Conselho Municipal de Política Cultural"))
p2=gp.render_artigo(a2,dados)
anc2="<p>Atualização — 23/12/2026"
assert anc2 in p2
p2=p2.replace(anc2,cards("🎭 Lei Aldir Blanc em Araranguá — o que vem agora",[
 ("📅 Segunda, 28 de dezembro","Publicação oficial da resolução do CMPC com o resultado final da 2ª etapa, de habilitação, no Diário Oficial dos Municípios"),
 ("⏸️ Por que não saiu antes","O conselho aponta o recesso do Diário Oficial dos Municípios como motivo da data"),
 ("✅ Etapa anterior","Resultado preliminar da 1ª fase, de seleção, já divulgado pela Resolução nº 07/2026/CMPC, com convocação para entrega de documentação"),
 ("👀 Proponente, confira","No dia 28, conferir a resolução no Diário Oficial e os prazos que ela trouxer"),
])+anc2,1)
p2=p2.replace('"dateModified": "2026-12-13T12:00:00-03:00"','"dateModified": "2026-12-23T15:00:00-03:00"')
travas(p2,slug2); (BASE/"noticias"/f"{slug2}.html").write_text(p2,encoding="utf-8"); print("pagina atualizada",slug2,len(p2))
# sitemaps
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
if u not in sm:
 sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-23</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
sm=re.sub(r"(<loc>https://portal\.livresom\.com/noticias/"+slug2+r"\.html</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-23",sm)
entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n      </news:publication>\n"
 f"      <news:publication_date>2026-12-23T{HORA}:00-03:00</news:publication_date>\n      <news:title>{H.escape(art['titulo'])}</news:title>\n      <news:keywords>Torres, Cidade</news:keywords>\n    </news:news>\n  </url>\n")
idx=sn.find("  <url>"); assert idx>0
if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
agora=datetime(2026,12,23,15,0,tzinfo=ZoneInfo("America/Sao_Paulo")); limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?\n  </url>\n",sn,re.S); vistos=set(); manter=[]
for b in blocos:
 loc=re.search(r"<loc>([^<]+)</loc>",b).group(1); dt=datetime.fromisoformat(re.search(r"<news:publication_date>([^<]+)</news:publication_date>",b).group(1))
 if loc in vistos or dt<limite or dt>agora+timedelta(minutes=5): continue
 vistos.add(loc); manter.append(b)
cab=sn[:sn.find("  <url>")]
(BASE/"sitemap-news.xml").write_text(cab+"".join(manter[:1000])+"</urlset>\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("sitemap-news",len(manter),"noticias",len(dados),[d["slug"] for d in dados[:4]])
