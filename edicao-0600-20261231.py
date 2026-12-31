#!/usr/bin/env python3
"""Edição 06h 31/12/2026 — Bom Dia AMESC, atualizações coletor 1053/1055/1056
mesma URL, horóscopo sem áudio. 1054 segurado apurar. Sem revarrer."""
import html as H, importlib.util, json, re, subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#046a38"):
    css=CSS.replace("#046a38",cor)
    return css+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:300]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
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
    return round(float(out.stdout.strip()),3)
VOZ="avocado_v2:vdc_5723_pt_br_2324b424"; VOZ_CLIMA="avocado_v2:vdc_5723"; VOZ_TRANSITO="avocado_v2:melody"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
print("catalogo antes",len(dados))
ordem_max=max(d.get("ordem",0) for d in dados)

# ---------- capa Bom Dia (programa premium, data grande) ----------
im=Image.open(BASE/"images/bom-dia-amesc-2026-12-30.webp").convert("RGB")
d=ImageDraw.Draw(im); d.rectangle([0,638,1200,800],fill=(4,18,38)); d.rectangle([0,638,1200,643],fill=(255,190,30))
fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",56)
fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",32)
t1="QUINTA  •  31/12/2026  •  06:00"; t2="Virada com temporais, BR-101 cheia e Réveillon na orla"
for t,f,y,c in [(t1,fb,662,(255,210,63)),(t2,fs,738,(255,255,255))]:
    w=d.textlength(t,font=f); d.text(((1200-w)/2,y),t,font=f,fill=c)
capa_b="bom-dia-amesc-2026-12-31.webp"; og_b="bom-dia-amesc-2026-12-31-og.jpg"
im.save(BASE/"images"/capa_b,quality=72)
im.crop((0,170,1200,800)).save(BASE/"images"/og_b,quality=85)
print(capa_b,(BASE/"images"/capa_b).stat().st_size)

slug_b="bom-dia-amesc-2026-12-31"
corpo_b=[
 "⏳ Validade deste serviço: quinta-feira, 31/12/2026. A previsão da Defesa Civil de Santa Catarina nº 364/2026, das 5h de quarta-feira (30), e o boletim nº 233/2026, das 10h de quarta-feira (30), valem para a virada do ano. Depois disso, confira a atualização mais recente.",
 "Bom dia, AMESC. Este é o serviço da manhã do Portal LivreSom para esta quinta-feira, 31 de dezembro de 2026, último dia do ano, com prioridade para Sombrio e Balneário Gaivota.",
 "Tempo na virada: segundo a Defesa Civil de Santa Catarina, na previsão nº 364/2026, a frente fria avança pelo estado nesta quinta-feira (31) com chuva e temporais em todas as regiões, atingindo as áreas de divisa com o Rio Grande do Sul já na madrugada e as demais regiões ao longo da manhã e da tarde. A princípio, a chuva cessa até a metade da noite, o Litoral segue com muitas nuvens, o risco é moderado para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos, e as máximas não passam de 30°C. O boletim nº 233/2026, das 10h de quarta-feira (30), também prevê temporais isolados nas tardes e noites de quinta-feira (31) e de sexta-feira (1º), com risco moderado. Em Araranguá, a Defesa Civil municipal alertou para chuva e temporais na virada, com risco de alagamentos, destelhamentos e interrupções de energia, segundo a POST TV. Quem vai para a orla deve acompanhar os boletins atualizados antes de sair. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Estrada: a Operação Ano Novo da Polícia Rodoviária Federal, a PRF, começa à 0h desta quinta-feira (31) e vai até as 23h59 de domingo (3), com fiscalização reforçada na BR-101. A concessionária Motiva Costeira espera mais de 1 milhão de passagens de veículos no trecho sul da BR-101, entre Paulo Lopes e Passo de Torres, entre quarta-feira (30) e segunda-feira (4), com maior movimento nesta quinta-feira (31), na sexta-feira (1º) e no domingo (3), quando são esperadas cerca de 221 mil passagens. Para fugir dos horários mais carregados, a concessionária recomenda viajar antes das 7h ou depois das 20h. O atendimento da Motiva Costeira funciona 24 horas pelo telefone gratuito 0800 255 5550.",
 "Réveillon hoje à noite: em Balneário Gaivota, na Terceira Avenida, a festa começa às 21h com o DJ Marlon Borges, às 22h sobe ao palco o show Novos Garotos, à meia-noite acontece a queima de fogos sem estampidos e às 00h10 começa o show de Elton & Éverton, segundo a Prefeitura. Em Torres, na Praia Grande, a festa gratuita começa às 20h e Os Paralamas do Sucesso se apresentam às 00h15. Em Passo de Torres, no campo à beira-mar Bellatorres, a Banda Indústria Nacional toca a partir das 23h, e quem tem sensibilidade auditiva pode retirar abafadores de ruído na ambulância do evento. Em Balneário Arroio do Silva, na área central, o show de Jonas & Thiago começa às 21h30, com fogos às 23h59 e Banda Matusa às 00h20.",
 "Sombrio hoje: a Prefeitura está em ponto facultativo nesta quinta-feira (31), conforme o calendário de fim de ano já publicado pelo Portal LivreSom, e o cinema da cidade fecha hoje e na sexta-feira (1º), reabrindo no sábado (2). Fogos com estampido são proibidos em Sombrio, em Balneário Gaivota e em toda Santa Catarina neste Réveillon.",
 "Manchete da madrugada: em Balneário Gaivota, depois do desfile do Garota Verão Rádio 93 FM na noite de quarta-feira (30), a festa seguiu na madrugada com a Banda Plano B, segundo o Gaivota em Foco. Até as 5h21 desta quinta-feira (31), o resultado oficial da corte de 2026 ainda não havia sido localizado nos canais oficiais checados pelo Portal LivreSom — a matéria do desfile será atualizada assim que a Prefeitura ou a Rádio 93 FM divulgarem os nomes.",
 "Praia: o relatório nº 5 de balneabilidade do Instituto do Meio Ambiente de Santa Catarina, o IMA, datado de terça-feira (29) com coletas de segunda-feira (28), mantém Balneário Gaivota com seis dos sete pontos próprios para banho; o único impróprio é o Ponto 02, em frente à Rua Espírito Santo. Com a chuva da virada, vale a recomendação do IMA de evitar banho de mar nas 24 a 48 horas após chuva intensa, principalmente perto de saídas de canais e galerias.",
 "Horóscopo: as previsões de Madame Astra para esta quinta-feira (31), com os 12 signos, já estão na página do horóscopo do Portal LivreSom, junto com as de amanhã, sexta-feira (1º).",
 "Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina, da Motiva Costeira, da PRF, das prefeituras da região e do IMA. Narração: repórter do Portal LivreSom."]
art_b={"slug":slug_b,"data":"2026-12-31","hora":"06:00","imagem":capa_b,"img_w":1200,"img_h":800,
 "imagem_tipo":"foto","fonte_url":"","destaque":False,"secao":"grid","ordem":ordem_max+1,
 "label":"Serviço · Sombrio · 31/12, 06:00","data_cat":"","data_city":"",
 "autor":"Maikon Cristian","autor_url":"/maikon.html","autor_foto":"/maikon-cristian-colunista-20261216-480.webp",
 "audio":slug_b+".mp3",
 "titulo":"Bom dia, AMESC: quinta (31) de virada com temporais, BR-101 cheia e Réveillon em Gaivota, Torres, Passo e Arroio — 31/12",
 "subtitulo":"Defesa Civil prevê chuva e temporais cessando até a metade da noite e máxima de 30°C; Motiva Costeira espera mais de 1 milhão de passagens na BR-101 Sul até segunda (4) e a orla tem festa a partir das 20h",
 "resumo":"Quinta (31) em Sombrio e Balneário Gaivota: virada com temporais e máxima de 30°C, BR-101 com mais de 1 milhão de passagens até segunda (4), Réveillon na Terceira Avenida às 21h e horóscopo de Madame Astra",
 "cidade":"Sombrio","cidade_key":"sombrio","cidades_keys":["sombrio","gaivota"],"categoria":"Serviço","categoria_key":"servico",
 "imagem_credito":"Arte do programa Bom dia AMESC — Portal LivreSom",
 "img_alt":"Arte premium do programa Bom dia AMESC do Portal LivreSom, edição de quinta-feira, 31 de dezembro de 2026, às 6h",
 "fonte_nome":"Defesa Civil de Santa Catarina, Motiva Costeira, PRF e prefeituras da região",
 "fontes":[{"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 364/2026, 30/12/2026 às 5h","slug_curto":"TEMPO2026-42"},
  {"titulo":"Defesa Civil de Santa Catarina — temporais isolados e chuva intensa entre as tardes e noites de quinta (31/12) e sexta-feira (01/01), boletim nº 233/2026","slug_curto":"TEMPO2026-50"},
  {"titulo":"Motiva Costeira — operação de Natal sem vítimas fatais e orientações para o Ano Novo na BR-101 Sul","slug_curto":"BR1012026-05"}],
 "corpo":corpo_b}
audio(art_b["audio"],
 "Bom dia, AMESC. Quinta-feira, trinta e um de dezembro de dois mil e vinte e seis, último dia do ano, serviço da manhã do Portal LivreSom, com prioridade para Sombrio e Balneário Gaivota. "
 "Tempo na virada: segundo a Defesa Civil de Santa Catarina, a frente fria avança pelo estado nesta quinta-feira com chuva e temporais, atingindo a divisa com o Rio Grande do Sul já na madrugada. A princípio, a chuva cessa até a metade da noite, o Litoral segue com muitas nuvens, o risco é moderado e as máximas não passam de trinta graus. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Estrada: a Operação Ano Novo da Polícia Rodoviária Federal começa à zero hora de hoje e vai até domingo, com fiscalização reforçada na B R cento e um. A Motiva Costeira espera mais de um milhão de passagens no trecho sul até segunda-feira, com maior movimento hoje, amanhã e no domingo. Para fugir dos horários mais carregados, viaje antes das sete da manhã ou depois das oito da noite. "
 "Réveillon hoje à noite: em Balneário Gaivota, na Terceira Avenida, a festa começa às nove da noite com o D J Marlon Borges, às dez tem Novos Garotos, fogos sem estampidos à meia-noite e Elton e Éverton a partir de zero hora e dez. Em Torres, na Praia Grande, a festa gratuita começa às oito da noite e Os Paralamas do Sucesso tocam às zero hora e quinze. Em Passo de Torres, a Banda Indústria Nacional toca a partir das onze da noite. No Arroio do Silva, Jonas e Thiago a partir das nove e meia da noite. "
 "Em Sombrio, a Prefeitura está em ponto facultativo hoje e o cinema fecha hoje e amanhã, reabrindo no sábado. "
 "Na Gaivota, depois do desfile do Garota Verão na noite de quarta-feira, a festa seguiu na madrugada com a Banda Plano B. O resultado oficial da corte ainda não foi localizado nos canais oficiais, e a matéria será atualizada assim que os nomes forem divulgados. "
 "As previsões de Madame Astra para hoje, com os doze signos, já estão na página do horóscopo do Portal LivreSom. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",VOZ)
bloco_b=cards("🌅 Bom dia, AMESC — quinta-feira, 31/12/2026, às 06:00",[
 ("⛈️ Virada com temporais",["Frente fria hoje, chuva cessando até metade da noite","Máxima de 30°C (Defesa Civil nº 364/2026)"]),
 ("🚗 BR-101 Sul",["Mais de 1 milhão de passagens até segunda (4)","Viaje antes das 7h ou depois das 20h"]),
 ("🎆 Gaivota, 21h",["Terceira Avenida: DJ Marlon Borges e Novos Garotos","Fogos sem estampidos à meia-noite"]),
 ("🎸 Torres, 20h",["Praia Grande, gratuito","Os Paralamas do Sucesso às 00h15"]),
 ("🎤 Passo e Arroio",["Passo de Torres: Indústria Nacional às 23h","Arroio do Silva: Jonas & Thiago às 21h30"]),
 ("🏛️ Sombrio hoje",["Prefeitura em ponto facultativo","Cinema fechado hoje e amanhã, reabre dia 2"]),
 ("👑 Garota Verão",["Desfile ontem, Plano B na madrugada","Resultado oficial ainda não divulgado"]),
 ("🔮 Horóscopo",["Madame Astra: os 12 signos de hoje e de amanhã","Na página do horóscopo do Portal LivreSom"])])

novos=[(art_b,bloco_b,og_b)]
for art,_,_ in novos: assert art["slug"] not in {d["slug"] for d in dados}
for i,(art,_,_) in enumerate(novos): dados.insert(1+i,art)
for art,bloco,og in novos:
    pagina=gp.render_artigo(art,dados)
    ancora="<p>"+art["corpo"][0][:40]; assert ancora in pagina,ancora
    pagina=pagina.replace(ancora,bloco+ancora,1)
    pagina=pagina.replace(f"https://portal.livresom.com/images/{art['imagem']}",f"https://portal.livresom.com/images/{og}")
    pagina=re.sub(r'(<meta property="og:image:height" content=")\d+(">)',r'\g<1>630\g<2>',pagina)
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in pagina,marca
    assert pagina.count('name="portal:audio"')==1
    (BASE/"noticias"/f"{art['slug']}.html").write_text(pagina,encoding="utf-8")
    print("pagina",art["slug"],len(pagina))

# ---------- atualizações mesma URL ----------
def atualizar(slug,paras,label,audio_nome,voz,audio_texto,bloco,fonte_nova=None):
    d=next(e for e in dados if e["slug"]==slug)
    if not d["corpo"][0].startswith(paras[0][:40]): d["corpo"]=paras+d["corpo"]
    d["label"]=label; d["audio"]=audio_nome
    if fonte_nova and not any(f.get("slug_curto")==fonte_nova["slug_curto"] for f in d.get("fontes",[])):
        d.setdefault("fontes",[]).append(fonte_nova)
    audio(audio_nome,audio_texto,voz)
    p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
    h=re.sub(r'content="/audios/[^"]+\.mp3"',f'content="/audios/{audio_nome}"',h,count=1)
    h=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2026-12-31T06:00:00-03:00\g<2>',h)
    if paras[0][:40] not in h:
        marca='<div class="artigo-corpo">'; assert marca in h
        h=h.replace(marca,marca+"\n        "+bloco+"".join(f"<p>{t}</p>\n        " for t in paras),1)
    if fonte_nova and fonte_nova["slug_curto"] not in h:
        li=(f'<li><span class="pl-fonte-titulo">{H.escape(fonte_nova["titulo"])}</span><br>'
            f'<a href="https://fonte.livresom.com/{fonte_nova["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_nova["slug_curto"]}</a></li>')
        if "</ul></section>" in h:
            h=h.replace("</ul></section>",li+"</ul></section>",1)
        else:
            sec=('<section class="pl-fontes"><h2>Fontes</h2><ul>'+li+'</ul></section>')
            h=h.replace("</article>",sec+"</article>",1) if "</article>" in h else h
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2"):
        assert marca not in h,marca
    assert h.count('name="portal:audio"')==1
    p.write_text(h,encoding="utf-8"); print("atualizado",slug,len(h))

slug_c="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
atualizar(slug_c,[
 "Atualização — 31/12/2026 hr06:00: a Defesa Civil de Araranguá alertou para chuva e temporais na virada do ano, com risco de alagamentos, destelhamentos e interrupções de energia, segundo a POST TV. O aviso local reforça o panorama já publicado nesta matéria: a frente fria avança por Santa Catarina nesta quinta-feira (31) com chuva e temporais, cessando a princípio até a metade da noite, com o Litoral sob muitas nuvens e máximas de até 30°C, segundo a previsão nº 364/2026 da Defesa Civil de Santa Catarina; e o boletim nº 233/2026 prevê temporais isolados nas tardes e noites de quinta-feira (31) e de sexta-feira (1º), com risco moderado.",
 "Para Sombrio, Balneário Gaivota, Passo de Torres e Torres, quem vai passar a virada na orla deve acompanhar os boletins atualizados da Defesa Civil e das prefeituras antes de sair e evitar áreas alagadas. Validade deste aviso: virada de 31/12/2026 para 01/01/2027. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. O histórico desta matéria, com as previsões anteriores, segue abaixo."],
 "Clima · Sombrio · 28/12, 12:00 · atualizado às 06:00 de 31/12",slug_c+"-v17.mp3",VOZ_CLIMA,
 "Atualização do Portal LivreSom sobre o tempo na virada do ano em Sombrio e Balneário Gaivota, quinta-feira, trinta e um de dezembro, às seis horas. "
 "A Defesa Civil de Araranguá alertou para chuva e temporais na virada, com risco de alagamentos, destelhamentos e interrupções de energia, segundo a POST TV. "
 "O aviso reforça o panorama já publicado: a frente fria avança por Santa Catarina nesta quinta-feira com chuva e temporais, cessando a princípio até a metade da noite, com máximas de até trinta graus, segundo a Defesa Civil de Santa Catarina. "
 "Quem vai passar a virada na orla deve acompanhar os boletins atualizados antes de sair e evitar áreas alagadas. Em emergência, Defesa Civil pelo cento e noventa e nove e Bombeiros pelo cento e noventa e três. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("⛈️ Virada do ano — alerta local e previsão estadual (31/12)",[
  ("⚠️ Araranguá",["Defesa Civil municipal alerta para a virada","Risco de alagamentos e destelhamentos"]),
  ("🎆 Quinta (31)",["Chuva e temporais, cessando até metade da noite","Máximas de até 30°C"]),
  ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"])],cor="#9a3412"),
 fonte_nova={"titulo":"POST TV — Defesa Civil de Araranguá alerta para chuva e temporais na virada do ano, 30/12/2026","slug_curto":"TEMPO2026-51"})

slug_br="sombrio-balneario-gaivota-br-101-operacao-ano-novo-prf-31-dezembro-3-janeiro"
atualizar(slug_br,[
 "Atualização — 31/12/2026 hr06:00: a concessionária Motiva Costeira espera mais de 1 milhão de passagens de veículos no trecho sul da BR-101, entre Paulo Lopes e Passo de Torres, entre quarta-feira (30) e segunda-feira (4), segundo o balanço oficial da concessionária. Os dias de maior movimento devem ser esta quinta-feira (31), a sexta-feira (1º) e o domingo (3), quando são esperadas cerca de 221 mil passagens nas praças de pedágio. Para evitar os horários de maior concentração, a Motiva Costeira recomenda programar a viagem para antes das 7h ou depois das 20h e usar os meios eletrônicos de pagamento nas praças de pedágio.",
 "Na operação de Natal, entre 23 e 27 de dezembro, a concessionária registrou 887.076 passagens pelas praças de pedágio da BR-101 Sul, sem vítimas fatais no trecho administrado. As equipes de inspeção de tráfego, socorro mecânico e atendimento médico funcionam 24 horas, e quem precisar de auxílio pode acionar a Motiva Costeira pelo telefone gratuito 0800 255 5550. A Operação Ano Novo da PRF, detalhada abaixo, vai da 0h desta quinta-feira (31) às 23h59 de domingo (3)."],
 "Trânsito · Sombrio · 29/12, 18:00 · atualizado às 06:00 de 31/12",slug_br+"-v2.mp3",VOZ_TRANSITO,
 "Atualização do Portal LivreSom sobre a B R cento e um Sul no Ano Novo, quinta-feira, trinta e um de dezembro, às seis horas. "
 "A concessionária Motiva Costeira espera mais de um milhão de passagens de veículos no trecho sul, entre Paulo Lopes e Passo de Torres, entre quarta-feira e segunda-feira. Os dias de maior movimento devem ser hoje, amanhã e o domingo, com cerca de duzentas e vinte e uma mil passagens no domingo. "
 "Para evitar os horários mais carregados, programe a viagem para antes das sete da manhã ou depois das oito da noite. "
 "Na operação de Natal, foram oitocentas e oitenta e sete mil e setenta e seis passagens, sem vítimas fatais no trecho administrado. O atendimento funciona vinte e quatro horas pelo telefone gratuito zero oitocentos, duzentos e cinquenta e cinco, cinco mil quinhentos e cinquenta. "
 "Por Máikon Cristian, Portal LivreSom, com informações da Motiva Costeira. Narração: repórter do Portal LivreSom.",
 cards("🚗 BR-101 Sul no Ano Novo — Motiva Costeira (31/12 a 04/01)",[
  ("🚙 Mais de 1 milhão",["Passagens esperadas de 30/12 a 04/01","Picos: quinta (31), sexta (1º) e domingo (3)"]),
  ("🕖 Melhor horário",["Viaje antes das 7h ou depois das 20h","Domingo (3): cerca de 221 mil passagens"]),
  ("📞 Atendimento 24h",["Motiva Costeira: 0800 255 5550","Inspeção, socorro mecânico e médico"])],cor="#7c2d12"),
 fonte_nova={"titulo":"Motiva Costeira — operação de Natal sem vítimas fatais e orientações para o Ano Novo na BR-101 Sul","slug_curto":"BR1012026-05"})

slug_gv="balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
atualizar(slug_gv,[
 "Atualização — 31/12/2026 hr06:00: depois do desfile do Garota Verão Rádio 93 FM na noite de quarta-feira (30), em Balneário Gaivota, a festa seguiu na madrugada com a Banda Plano B no comando, segundo o Gaivota em Foco. Até as 5h21 desta quinta-feira (31), o resultado oficial da corte de 2026 ainda não havia sido localizado nos canais oficiais checados pelo Portal LivreSom — os nomes de rainha e princesas serão publicados nesta mesma matéria assim que a Prefeitura ou a Rádio 93 FM divulgarem o resultado oficial.",
 "A programação de verão continua hoje à noite na Terceira Avenida, com o Réveillon a partir das 21h, fogos sem estampidos à meia-noite e show de Elton & Éverton a partir das 00h10, segundo a Prefeitura. O histórico desta matéria, com as divulgações anteriores do desfile, segue abaixo."],
 "Verão · Balneário Gaivota · 22/12, 18:00 · atualizado às 06:00 de 31/12",slug_gv+"-v4.mp3",VOZ,
 "Atualização do Portal LivreSom sobre o Garota Verão em Balneário Gaivota, quinta-feira, trinta e um de dezembro, às seis horas. "
 "Depois do desfile na noite de quarta-feira, a festa seguiu na madrugada com a Banda Plano B, segundo o Gaivota em Foco. "
 "Até o início desta manhã, o resultado oficial da corte de dois mil e vinte e seis ainda não havia sido localizado nos canais oficiais checados pelo Portal LivreSom. Os nomes serão publicados nesta mesma matéria assim que a Prefeitura ou a Rádio noventa e três F M divulgarem o resultado. "
 "A programação continua hoje à noite na Terceira Avenida, com o Réveillon a partir das nove da noite e fogos sem estampidos à meia-noite. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 cards("👑 Garota Verão em Balneário Gaivota — noite de quarta-feira (30)",[
  ("🎤 Plano B na madrugada",["Festa seguiu após o desfile","Segundo o Gaivota em Foco"]),
  ("⏳ Resultado oficial",["Corte de 2026 ainda não divulgada","Atualização nesta matéria quando sair"]),
  ("🎆 Hoje à noite",["Réveillon na Terceira Avenida, às 21h","Fogos sem estampidos à meia-noite"])],cor="#9a3412"),
 fonte_nova={"titulo":"Gaivota em Foco — festa do Garota Verão segue na madrugada com a Banda Plano B, 31/12/2026","slug_curto":"GAROTAVERAO2026-02"})

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"],"bomdia2",dados[1]["slug"])
fonte("BR1012026-05","Motiva Costeira — operação de Natal sem vítimas fatais e orientações para o Ano Novo na BR-101 Sul",
 "https://rodovias.motiva.com.br/costeira/noticias/2026/dezembro/motiva-costeira-encerra-operacao-de-natal-sem-vitimas-fatais-e-r/",slug_br)
fonte("TEMPO2026-51","POST TV — Defesa Civil de Araranguá alerta para chuva e temporais na virada do ano, 30/12/2026",
 "https://post.tv.br/2026/12/30/defesa-civil-de-ararangua-alerta-para-chuva-e-temporais-na-virada-do-ano/",slug_c)
fonte("GAROTAVERAO2026-02","Gaivota em Foco — festa do Garota Verão segue na madrugada com a Banda Plano B, 31/12/2026",
 "https://www.instagram.com/reel/DhmQnyGB4c8/",slug_gv)

ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_b,slug_c,slug_br,slug_gv]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")

# ---------- horóscopo sem áudio ----------
amanha=json.loads((BASE/"horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"]=="2026-12-31",amanha["data"]
(BASE/"horoscopo.json").write_text(json.dumps(amanha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
r=subprocess.run(["python3","scripts/buscar-horoscopo.py","--data","2027-01-01","--out","horoscopo-amanha.json"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("buscar-horoscopo 01/01",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
r=subprocess.run(["python3","scripts/gerar-horoscopo-html.py","--json","horoscopo.json","--amanha","horoscopo-amanha.json","--index","horoscopo.html"],
                 cwd=BASE,capture_output=True,text=True,timeout=300)
print("gerar-horoscopo-html",r.stdout[-300:],r.stderr[-300:]); assert r.returncode==0
hp=BASE/"horoscopo.html"; h=hp.read_text(encoding="utf-8")
if "pl-horoscopo-sem-audio" not in h:
    h=h.replace("</head>",'<style id="pl-horoscopo-sem-audio">.horo-audio-slot,.horo-audio{display:none!important}</style></head>',1)
hp.write_text(h,encoding="utf-8")
assert "31/12/2026" in h and "Madame Astra" in h
print("horoscopo ok",len(h))

# ---------- sitemaps ----------
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8"); sn=(BASE/"sitemap-news.xml").read_text(encoding="utf-8")
for art,_,_ in novos:
    u=f"https://portal.livresom.com/noticias/{art['slug']}.html"
    if u not in sm:
        sm=sm.replace("</urlset>",f"  <url>\n    <loc>{u}</loc>\n    <lastmod>2026-12-31</lastmod>\n    <changefreq>daily</changefreq>\n    <priority>0.8</priority>\n  </url>\n</urlset>",1)
    entrada=("  <url>\n" f"    <loc>{u}</loc>\n    <news:news>\n      <news:publication>\n"
     "        <news:name>Portal LivreSom</news:name>\n        <news:language>pt</news:language>\n"
     "      </news:publication>\n      <news:publication_date>2026-12-31T06:00:00-03:00</news:publication_date>\n"
     f"      <news:title>{H.escape(art['titulo'])}</news:title>\n"
     f"      <news:keywords>{art['cidade']}, {art['categoria']}</news:keywords>\n    </news:news>\n  </url>\n")
    idx=sn.find("  <url>"); assert idx>0
    if u not in sn: sn=sn[:idx]+entrada+sn[idx:]
for s in (slug_c,slug_br,slug_gv):
    sm=re.sub(r'('+re.escape(s)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2026-12-31\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(sn,encoding="utf-8")
print("sitemaps ok")
