#!/usr/bin/env python3
"""Edição 18h 31/12/2026 — executa o coletor 17:21, sem revarrer.
1075 Torres fiscalização de fogos: publicar (fonte primária @prefeituratorres
conferida no Instagram oficial). 1078 delegado-geral PCSC: publicar (nomeação
corroborada no Diário Oficial extraordinário e nota do Governo de SC).
1077 Réveillon Torres: atualizar mesma URL com movimento da Praia Grande
(atribuído ao @torreseuamoeucuido, sem afirmar esquema de segurança).
1076 painel LED Arroio e 1079 licença IMA: apurar. Sem urgência AMESC."""
import html as H, importlib.util, json, re, subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from PIL import Image
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#046a38"):
    return CSS.replace("#046a38",cor)+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout, "voz divergente no retorno do TTS"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400];bruto.unlink();print("audio",nome,mp3.stat().st_size)
def fonte(curta,titulo,url,slug):
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curta,titulo,url,slug],
                     cwd=BASE,capture_output=True,text=True)
    print("fonte",curta,r.stdout.strip(),r.stderr.strip());assert r.returncode==0
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],
                       capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)

dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==665,len(dados)
ordem_max=max(d.get("ordem",0) for d in dados)

def publicar(art,img_orig,bloco,tts,voz,fontes_reg):
    slug=art["slug"];assert slug not in {d["slug"] for d in dados}
    im=Image.open(img_orig).convert("RGB").resize((1200,675))
    capa=slug+"-20261231.webp"; og=slug+"-20261231-og.jpg"
    im.save(BASE/"images"/capa,quality=42,method=6)
    im.crop((0,22,1200,652)).save(BASE/"images"/og,quality=85)
    print(capa,(BASE/"images"/capa).stat().st_size,og,(BASE/"images"/og).stat().st_size)
    art.update({"data":"2026-12-31","hora":"18:00","imagem":capa,"img_w":1200,"img_h":675,
     "imagem_tipo":"ilustrativa","fonte_url":"","destaque":False,"secao":"grid",
     "data_cat":"","data_city":"","autor":"Maikon Cristian","autor_url":"/maikon.html",
     "autor_foto":"/maikon-cristian-colunista-20261216-480.webp","audio":slug+".mp3",
     "imagem_credito":"Imagem ilustrativa"})
    audio(art["audio"],tts,voz)
    dados.insert(1,art)
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40];assert ancora in pagina
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{capa}",f"https://portal.livresom.com/images/{og}")
    pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    (BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
    print("pagina",slug,len(pagina))
    for curta,titulo,url in fontes_reg: fonte(curta,titulo,url,slug)
    return art

# --- 1078 delegado-geral (entra primeiro, depois Torres fica logo após Alpha) ---
slug2="policia-civil-sc-daniel-regis-delegado-geral-marcelo-nogueira-adjunto"
art2={"slug":slug2,"ordem":ordem_max+1,"label":"Polícia · Santa Catarina · 31/12, 18:00",
 "titulo":"Polícia Civil de SC tem novo delegado-geral: Daniel Régis assume o comando e Marcelo Nogueira vira adjunto",
 "subtitulo":"Nomeação do governador Jorginho Mello foi oficializada nesta quinta-feira (31); Régis comandava a DEIC desde janeiro de 2023 e a mudança vale para todas as delegacias do estado, incluindo as da AMESC",
 "resumo":"O governador Jorginho Mello nomeou nesta quinta-feira (31) o delegado Daniel Sá Fortes Régis como delegado-geral da Polícia Civil de Santa Catarina; Marcelo Sampaio Nogueira passa a delegado-geral adjunto",
 "cidade":"Santa Catarina","cidade_key":"regiao","cidades_keys":[],"categoria":"Polícia","categoria_key":"policia",
 "img_alt":"Fachada de prédio público de segurança em Santa Catarina ao entardecer, com viatura policial preta estacionada e bandeiras do Brasil e de Santa Catarina hasteadas, em imagem ilustrativa",
 "fonte_nome":"Governo de Santa Catarina, 31/12/2026",
 "fontes":[{"titulo":"Governo de SC — Daniel Régis é nomeado delegado-geral da Polícia Civil de Santa Catarina, 31/12/2026","slug_curto":"DELEGADO2026-01"}],
 "corpo":[
  "A Polícia Civil de Santa Catarina tem novo comando. O governador Jorginho Mello nomeou nesta quinta-feira (31) o delegado Daniel Sá Fortes Régis para o cargo de delegado-geral da corporação. Na mesma ocasião, o delegado Marcelo Sampaio Nogueira foi nomeado delegado-geral adjunto. A nomeação foi oficializada em edição extraordinária do Diário Oficial do Estado e anunciada pelo Governo de Santa Catarina.",
  "Régis comandava desde janeiro de 2023 a Diretoria Estadual de Investigações Criminais, a DEIC, responsável por investigações de maior complexidade e pelo enfrentamento ao crime organizado no estado. Ao assumir, ele afirmou que recebe a missão com extremo senso de responsabilidade e defendeu a integração entre as forças de segurança, o Poder Judiciário, o Ministério Público e a sociedade civil organizada para manter Santa Catarina como o estado mais seguro do país.",
  "Formado em Direito e especialista em Direito Tributário pela Universidade Federal de Santa Catarina, a UFSC, Régis também tem pós-graduação em Inteligência de Segurança Pública pela Academia Nacional de Polícia da Polícia Federal. Ele começou a carreira de delegado em 2009, em Goiás, e entrou para a Polícia Civil catarinense em 2010, com passagens por Caçador, Cunha Porã, Maravilha e pelas delegacias regionais de Joaçaba e São José, além de funções de inteligência na Secretaria de Estado da Segurança Pública e no Ministério da Justiça. Também é professor na Academia da Polícia Civil de Santa Catarina, a ACADEPOL.",
  "A troca no comando estadual alcança todas as delegacias da corporação, incluindo as da região da AMESC, como as de Sombrio, Araranguá e Criciúma, que passam a responder à nova Delegacia-Geral a partir desta quinta-feira (31).",
  "Por Maikon Cristian — Portal LivreSom, com informações do Governo de Santa Catarina. Narração: repórter do Portal LivreSom."]}
bloco2=cards("🚔 Novo comando da Polícia Civil de SC",[
 ("👤 Daniel Sá Fortes Régis",["Novo delegado-geral","Comandava a DEIC desde jan/2023"]),
 ("👤 Marcelo Sampaio Nogueira",["Novo delegado-geral adjunto"]),
 ("📅 Quando",["Nomeação nesta quinta-feira, 31/12/2026","Diário Oficial extraordinário do Estado"]),
 ("📍 Alcance",["Todas as delegacias de SC","Inclui Sombrio, Araranguá e Criciúma"])],cor="#0a2a5e")
publicar(art2,Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-066d82d3-834c-466a-b1c1-c16876c3afcd.webp",
 bloco2,
 "Polícia Civil de Santa Catarina tem novo comando. O governador Jorginho Mello nomeou nesta quinta-feira, trinta e um de dezembro, o delegado Daniel Sá Fortes Régis como delegado-geral da corporação. Marcelo Sampaio Nogueira passa a delegado-geral adjunto. "
 "Régis comandava desde janeiro de dois mil e vinte e três a Diretoria Estadual de Investigações Criminais, a D E I C. Ao assumir, ele afirmou que recebe a missão com extremo senso de responsabilidade e defendeu a integração entre as forças de segurança. "
 "Formado em Direito pela Universidade Federal de Santa Catarina, a U F S C, ele começou a carreira de delegado em dois mil e nove e entrou para a Polícia Civil catarinense em dois mil e dez. "
 "A troca alcança todas as delegacias do estado, incluindo as de Sombrio, Araranguá e Criciúma. "
 "Por Máikon Cristian, Portal LivreSom, com informações do Governo de Santa Catarina. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424",
 [("DELEGADO2026-01","Governo de SC — Daniel Régis é nomeado delegado-geral da Polícia Civil de Santa Catarina, 31/12/2026",
   "https://guaranews.net/governador-nomeia-daniel-regis-como-novo-delegado-geral-da-policia-civil-de-sc/")])

# --- 1075 Torres fogos ---
slug1="torres-fiscalizacao-venda-fogos-estampido-proibido-virada-31-dezembro"
art1={"slug":slug1,"ordem":ordem_max+2,"label":"Serviço · Torres · 31/12, 18:00",
 "titulo":"Torres: Prefeitura fiscaliza venda de fogos e lembra que fogos com estampido são proibidos na virada",
 "subtitulo":"Operação da Diretoria de Fiscalização com a Guarda Municipal vistoriou conveniências, mercados, bazares e lojas de caça e pesca na tarde de quarta-feira (30); fiscalização segue intensificada nesta quinta-feira (31)",
 "resumo":"A Prefeitura de Torres intensificou a fiscalização da venda de fogos de artifício para a noite da virada e reforça: em Torres, fogos com estampido ou efeito sonoro ruidoso são proibidos por lei municipal e estadual",
 "cidade":"Torres","cidade_key":"torres","cidades_keys":[],"categoria":"Serviço","categoria_key":"servico",
 "img_alt":"Fiscal municipal de colete refletivo e guarda municipal vistoriando prateleiras com caixas de fogos de artifício dentro de loja de conveniência em cidade litorânea, em imagem ilustrativa",
 "fonte_nome":"Prefeitura de Torres, 31/12/2026",
 "fontes":[{"titulo":"Prefeitura de Torres — fiscalização da venda de fogos de artifício e proibição de fogos com estampido, 31/12/2026","slug_curto":"TORRES2026-15"}],
 "corpo":[
  "Quem for comprar fogos de artifício para a noite da virada em Torres precisa ficar atento às regras. A Prefeitura informou nesta quinta-feira (31) que intensificou a fiscalização sobre a comercialização de fogos no município e reforçou a proibição dos fogos com estampido ou efeito sonoro ruidoso, que não podem ser manuseados, utilizados, queimados ou soltados na cidade.",
  "Na tarde de quarta-feira (30), a Diretoria de Fiscalização, com apoio da Guarda Municipal, fez uma operação em diversos estabelecimentos comerciais de Torres, incluindo conveniências, mercados, bazares e lojas de artigos de caça e pesca, para verificar a venda de fogos de artifício. A ação combate a comercialização sem a devida autorização municipal, conforme a Lei Municipal nº 51/1949, o Código de Posturas, e a Lei Estadual nº 15.364/2019.",
  "A proibição dos fogos com estampido está na Lei Municipal nº 5.415/2024 e na Lei Estadual nº 15.366/2019, com as alterações da Lei Estadual nº 16.453/2025. Segundo a Prefeitura, a medida protege o bem-estar coletivo, especialmente de crianças, idosos, pessoas com sensibilidade auditiva e animais. As ações de fiscalização seguem intensificadas para garantir o cumprimento da lei na noite desta quinta-feira (31).",
  "Serviço — onde: estabelecimentos comerciais de Torres e toda a cidade, na noite da virada. Quando: operação realizada na tarde de 30/12/2026, com fiscalização intensificada em 31/12/2026. Como o morador e o visitante devem agir: não comprar fogos sem autorização municipal e não soltar fogos com estampido ou efeito sonoro ruidoso; a celebração oficial da virada na Praia Grande terá fogos sem estampido, dentro do limite de ruído já definido para a festa.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom."]}
bloco1=cards("🎆 Fogos em Torres: o que pode e o que não pode na virada",[
 ("🚫 Proibido",["Fogos com estampido ou efeito sonoro ruidoso","Lei Municipal nº 5.415/2024 e Lei Estadual nº 15.366/2019"]),
 ("🛒 Venda fiscalizada",["Só com autorização municipal","Lei Municipal nº 51/1949 e Lei Estadual nº 15.364/2019"]),
 ("🔎 Operação",["Tarde de quarta-feira, 30/12","Conveniências, mercados, bazares e lojas de caça e pesca"]),
 ("👮 Fiscalização",["Diretoria de Fiscalização + Guarda Municipal","Intensificada na noite de 31/12"])],cor="#7c2d12")
publicar(art1,Path.home()/"workspace/imagine_media/media-generation-foto-jornal-stica-foto-realist-0-9cb77d0c-256c-44b9-b184-6ca4a456e809.webp",
 bloco1,
 "Torres. A Prefeitura intensificou a fiscalização da venda de fogos de artifício para a noite da virada e reforça: fogos com estampido ou efeito sonoro ruidoso são proibidos na cidade. "
 "Na tarde de quarta-feira, dia trinta, a Diretoria de Fiscalização, com apoio da Guarda Municipal, vistoriou conveniências, mercados, bazares e lojas de artigos de caça e pesca. A ação combate a venda sem autorização municipal. "
 "A proibição dos fogos com estampido está na lei municipal e na lei estadual, para proteger crianças, idosos, pessoas com sensibilidade auditiva e animais. A fiscalização segue intensificada nesta quinta-feira, dia trinta e um. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Prefeitura de Torres. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424",
 [("TORRES2026-15","Prefeitura de Torres — fiscalização da venda de fogos de artifício e proibição de fogos com estampido, 31/12/2026",
   "https://www.instagram.com/p/Dhn-oqplsuI/")])

# --- 1077 atualização mesma URL Réveillon Torres ---
rslug="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
r=[d for d in dados if d["slug"]==rslug][0]
upd=("Atualização — 31/12/2026 hr18:00: a Praia Grande, em Torres, já recebe o público para a festa da virada "
 "nesta quinta-feira (31). Segundo o perfil @torreseuamoeucuido, moradores e visitantes já garantem espaço no "
 "calçadão e na beira-mar, as barracas e tendas estão montadas e a passagem de som prepara a noite de shows, "
 "que começa às 20h e tem Os Paralamas do Sucesso à 00h15, com fogos sem estampido na virada. As orientações "
 "para quem vai à festa seguem as mesmas: recolher o próprio lixo, beber com moderação e não dirigir após beber.")
assert not any("31/12/2026 hr18:00" in p for p in r["corpo"])
r["corpo"].insert(0,upd)
r["label"]="Eventos · Torres · 11/12, 18:00 · atualizado às 18:00 de 31/12"
r["ordem"]=ordem_max+0.5
r["audio"]=rslug+"-v8.mp3"
f={"titulo":"@torreseuamoeucuido — Praia Grande de Torres já recebe público para a virada, 31/12/2026","slug_curto":"REVEILLON2026-11"}
if f["slug_curto"] not in {x["slug_curto"] for x in r["fontes"]}: r["fontes"].append(f)
audio(r["audio"],
 "Atualização do Réveillon de Torres. A Praia Grande já recebe o público para a festa da virada nesta quinta-feira, trinta e um de dezembro. "
 "Moradores e visitantes já garantem espaço no calçadão e na beira-mar, as barracas e tendas estão montadas e a passagem de som prepara a noite de shows, que começa às oito da noite e tem Os Paralamas do Sucesso às zero hora e quinze, com fogos sem estampido na virada. "
 "As orientações para quem vai à festa: recolher o próprio lixo, beber com moderação e não dirigir após beber. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
rp=BASE/"noticias"/f"{rslug}.html"; h=rp.read_text(encoding="utf-8")
assert "31/12/2026 hr18:00" not in h
h=h.replace("<p>Atualização — 30/12/2026 hr18:00:",f"<p>{H.escape(upd)}</p><p>Atualização — 30/12/2026 hr18:00:",1)
h=h.replace("atualizado às 18:00 de 30/12","atualizado às 18:00 de 31/12")
h=re.sub(r'"dateModified":\s*"[^"]+"','"dateModified": "2026-12-31T18:00:00-03:00"',h)
h=h.replace(f"/audios/{rslug}-v7.mp3",f"/audios/{rslug}-v8.mp3")
li=(f'<li><span class="pl-fonte-titulo">{f["titulo"]}</span><br>'
    f'<a href="https://fonte.livresom.com/REVEILLON2026-11" target="_blank" rel="nofollow noopener">fonte.livresom.com/REVEILLON2026-11</a></li>')
assert "REVEILLON2026-11" not in h
h=h.replace("</ul></section>",li+"</ul></section>",1)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
    assert marca not in h,marca
assert h.count('name="portal:audio"')==1
rp.write_text(h,encoding="utf-8"); print("pagina atualizada",rslug,len(h))
fonte("REVEILLON2026-11",f["titulo"],"https://www.instagram.com/reel/DhoC7qnv0Ak/",rslug)

# ordem: Alpha, Torres fogos, delegado, Réveillon atualizado, resto
for d in (art1,art2,r): dados.remove(d)
dados[1:1]=[art1,art2,r]
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),[d["slug"] for d in dados[:5]])
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for a in (art1,art2,r):
    ha[a["slug"]]={"seconds":dur(BASE/"audios"/a["audio"]),"src":f"/audios/{a['audio']}"}
    print("home-audio",a["slug"],ha[a["slug"]])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8");sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for a in (art1,art2):
    u=f"https://portal.livresom.com/noticias/{a['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-31T18:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(a['titulo'])}</news:title>\n"
     f"      <news:keywords>{a['cidade']}, {a['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>");assert idx>0
    if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
agora=datetime(2026,12,31,18,0,tzinfo=timezone(timedelta(hours=-3)))
limite=agora-timedelta(hours=48)
blocos=re.findall(r"  <url>.*?</url>\n",sn,re.S)
vistos=set();manter=[];removidas=0
for b in blocos:
    loc=re.search(r"<loc>(.*?)</loc>",b).group(1)
    dtm=re.search(r"<news:publication_date>(.*?)</news:publication_date>",b)
    dt=datetime.fromisoformat(dtm.group(1)) if dtm else None
    if loc in vistos or (dt and (dt<=limite or dt>agora+timedelta(minutes=10))):
        removidas+=1;continue
    vistos.add(loc);manter.append(b)
cab=sn[:sn.find("  <url>")]
sn=cab+"".join(manter)+"</urlset>\n"
print("sitemap-news mantidas",len(manter),"removidas",removidas)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
