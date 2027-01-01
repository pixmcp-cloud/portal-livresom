#!/usr/bin/env python3
"""Edição 11h 01/01/2027 — executa o coletor 10:21, itens 1096 (Torres) e
1097 (tempo), atualizações na mesma URL. Sem revarrer (decisão Maikon 28/12)."""
import html as H, json, re, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#7c2d12);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista,cor="#7c2d12"):
    css=CSS.replace("#7c2d12",cor)
    return css+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>'+'<br>'.join(l)+'</span></div>' for t,l in lista)+'</div>'
def audio(nome,texto,voz):
    mp3=BASE/"audios"/nome
    if mp3.exists(): print("audio existe",nome);return
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice",voz],
                     input=texto,capture_output=True,text=True,timeout=900)
    print("tts",nome,x.stdout[:400]);assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert voz in x.stdout,"voz divergente no retorno do TTS"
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
assert len(dados)==671,len(dados)

def atualizar(slug,paras,label,resumo,audio_nome,audio_texto,voz,bloco,fonte_nova):
    d=next(e for e in dados if e["slug"]==slug)
    if not d["corpo"][0].startswith(paras[0][:40]): d["corpo"]=paras+d["corpo"]
    d["label"]=label; d["audio"]=audio_nome; d["resumo"]=resumo
    if fonte_nova and not any(f.get("slug_curto")==fonte_nova["slug_curto"] for f in d.get("fontes",[])):
        d.setdefault("fontes",[]).append(fonte_nova)
    audio(audio_nome,audio_texto,voz)
    p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
    h=re.sub(r'content="/audios/[^"]+\.mp3"',f'content="/audios/{audio_nome}"',h,count=1)
    h=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2027-01-01T11:00:00-03:00\g<2>',h)
    if paras[0][:40] not in h:
        marca='<div class="artigo-corpo">'; assert marca in h
        h=h.replace(marca,marca+"\n        "+bloco+"".join(f"<p>{t}</p>\n        " for t in paras),1)
    if fonte_nova and fonte_nova["slug_curto"] not in h:
        li=(f'<li><span class="pl-fonte-titulo">{H.escape(fonte_nova["titulo"])}</span><br>'
            f'<a href="https://fonte.livresom.com/{fonte_nova["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{fonte_nova["slug_curto"]}</a></li>')
        assert "</ul></section>" in h
        h=h.replace("</ul></section>",li+"</ul></section>",1)
    for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial"):
        assert marca not in h,marca
    assert h.count('name="portal:audio"')==1
    p.write_text(h,encoding="utf-8"); print("atualizado",slug,len(h))

slug_tempo="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
atualizar(slug_tempo,[
 "⏳ Validade deste alerta: sexta-feira, 01/01/2027, com tendência para sábado (2) e domingo (3), segundo a previsão nº 001/2027 da Defesa Civil de Santa Catarina, elaborada às 5h de hoje. Depois disso, considere encerrado e confira a atualização mais recente.",
 "Atualização — 01/01/2027 hr11:00: Sombrio, Balneário Gaivota e o Litoral Sul estão na área de temporais isolados nesta sexta-feira (1º), primeiro dia de 2027. Na previsão nº 001/2027, elaborada às 5h pelo meteorologista Eduardo Cho-Luck, a Defesa Civil de Santa Catarina informa que o dia começou com temporais isolados e chuva intermitente em boa parte do estado, com chuva entre o Planalto Sul e o Litoral Sul nas primeiras horas, e que à tarde os temporais voltam a ganhar força, especialmente na metade leste.",
 "O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos, com temperaturas máximas entre 25°C e 30°C. O aviso amarelo de tempestade do INMET para esta sexta-feira (1º) segue válido até as 23h59. Quem for à praia deve sair da água ao primeiro sinal de trovão e evitar áreas alagadas. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193.",
 "Para sábado (2), a Defesa Civil prevê circulação marítima no litoral catarinense, com chuva desde a madrugada no Litoral Norte, no Baixo Vale do Itajaí e na Grande Florianópolis e risco moderado a pontualmente alto de alagamentos e enxurradas pontuais nessas áreas; à tarde, temporais muito isolados entre o Grande Oeste e os Planaltos, com máximas de até 31°C onde houver maior abertura de nuvens. No domingo (3), a circulação marítima continua no litoral, com chuva e variação de nuvens ao longo do dia. O histórico desta matéria, com as previsões anteriores, segue abaixo."],
 "Clima · Sombrio · 28/12, 12:00 · atualizado às 11:00 de 01/01",
 "Tempo em Sombrio e Balneário Gaivota nesta sexta (1º): Defesa Civil, na previsão nº 001/2027 das 5h, prevê temporais isolados e risco moderado a pontualmente alto; aviso amarelo do INMET até as 23h59 — emergência: 199 e 193",
 slug_tempo+"-v20.mp3",
 "Atualização do tempo em Sombrio e Balneário Gaivota, sexta-feira, primeiro de janeiro de dois mil e vinte e sete, às onze horas. "
 "Na previsão número zero zero um de dois mil e vinte e sete, elaborada às cinco horas da manhã, a Defesa Civil de Santa Catarina prevê temporais isolados nesta sexta-feira, com chuva entre o Planalto Sul e o Litoral Sul nas primeiras horas e temporais ganhando força à tarde, especialmente na metade leste do estado. "
 "O risco é moderado a pontualmente alto para alagamentos, queda de galhos e árvores, atingimento da rede elétrica e destelhamentos, com máximas entre vinte e cinco e trinta graus. O aviso amarelo de tempestade do I N M E T segue válido até as vinte e três horas e cinquenta e nove minutos de hoje. "
 "Quem for à praia deve sair da água ao primeiro sinal de trovão. Em emergência, Defesa Civil pelo cento e noventa e nove e Corpo de Bombeiros pelo cento e noventa e três. "
 "Para sábado, circulação marítima no litoral catarinense, com chuva desde a madrugada no Litoral Norte, no Baixo Vale do Itajaí e na Grande Florianópolis. "
 "Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723",
 cards("⛈️ Tempo nesta sexta-feira (1º) — Sombrio, Gaivota e AMESC",[
  ("🌧️ Hoje",[ "Temporais isolados, ganhando força à tarde","Risco moderado a pontualmente alto (Defesa Civil)"]),
  ("🌡️ Temperatura",["Máximas entre 25°C e 30°C","Aviso amarelo do INMET até as 23h59"]),
  ("🏖️ Na praia",["Sair da água ao primeiro trovão","Evitar áreas alagadas"]),
  ("📞 Emergência",["Defesa Civil: 199","Corpo de Bombeiros: 193"]),
  ("🌦️ Sábado (2)",["Circulação marítima no litoral","Chuva no Litoral Norte, Vale do Itajaí e Grande Florianópolis"])],cor="#0a4d8c"),
 {"titulo":"Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 001/2027, 01/01/2027 às 5h: temporais isolados e risco moderado a pontualmente alto nesta sexta-feira (1º)","slug_curto":"TEMPO2027-01"})

slug_t="reveillon-torres-paralamas-fogos-sem-estampido-100-decibeis"
atualizar(slug_t,[
 "Atualização — 01/01/2027 hr11:00: a Praia Grande, em Torres, amanheceu limpa depois da festa da virada, e o trânsito foi liberado às 6h desta sexta-feira (1º), segundo a Prefeitura de Torres, que divulgou a informação às 9h48. A liberação ocorreu antes do horário previsto no esquema de bloqueios divulgado anteriormente, que valia até as 8h na orla e no Centro.",
 "A ponte pênsil entre Torres e Passo de Torres reabriu às 7h, conforme o esquema já publicado nesta matéria, e volta a fechar às 22h de hoje até as 7h de sábado (2). Motoristas devem respeitar a sinalização local. A estimativa oficial de público da virada ainda não foi divulgada; esta matéria será atualizada com o balanço oficial, se sair. O histórico desta matéria, com a programação completa, segue abaixo."],
 "Eventos · Torres · 11/12, 18:00 · atualizado às 11:00 de 01/01",
 "Réveillon de Torres: Praia Grande amanhece limpa e trânsito é liberado às 6h após a virada, segundo a Prefeitura; ponte pênsil reabriu às 7h e fecha às 22h",
 slug_t+"-v12.mp3",
 "Atualização do Réveillon de Torres, sexta-feira, primeiro de janeiro de dois mil e vinte e sete, às onze horas. "
 "Segundo a Prefeitura de Torres, a Praia Grande amanheceu limpa depois da festa da virada e o trânsito foi liberado às seis horas da manhã de hoje, antes do horário previsto no esquema de bloqueios divulgado anteriormente, que valia até as oito horas na orla e no Centro. "
 "A ponte pênsil entre Torres e Passo de Torres reabriu às sete horas e volta a fechar às vinte e duas horas de hoje, até as sete horas de sábado. Motoristas devem respeitar a sinalização local. "
 "A estimativa oficial de público da virada ainda não foi divulgada. Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424",
 cards("🌅 Torres depois da virada — manhã de sexta-feira (1º)",[
  ("🏖️ Praia limpa",["Praia Grande limpa após a festa","Segundo a Prefeitura de Torres"]),
  ("🚗 Trânsito liberado",["Liberação às 6h de hoje","Antes dos bloqueios previstos até as 8h"]),
  ("🌉 Ponte pênsil",["Reabriu às 7h de hoje","Fecha às 22h até as 7h de sábado (2)"]),
  ("⏳ Balanço oficial",["Estimativa de público ainda não divulgada","Atualização nesta matéria quando sair"])],cor="#7c2d12"),
 {"titulo":"Prefeitura de Torres — praia limpa e trânsito liberado às 6h após o Réveillon na Praia Grande, 01/01/2027","slug_curto":"REVEILLON2027-01"})

(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("catalogo",len(dados),"alpha1",dados[0]["slug"])
fonte("TEMPO2027-01","Defesa Civil de Santa Catarina — previsão para os próximos 5 dias nº 001/2027, 01/01/2027 às 5h: temporais isolados e risco moderado a pontualmente alto nesta sexta-feira (1º)",
 "https://defesacivil.sc.gov.br/previsao-para-os-proximos-5-dias-01-01-3/",slug_tempo)
fonte("REVEILLON2027-01","Prefeitura de Torres — praia limpa e trânsito liberado às 6h após o Réveillon na Praia Grande, 01/01/2027",
 "https://www.instagram.com/stories/prefeituratorres/4065016071981228514",slug_t)
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
for s in [slug_tempo,slug_t]:
    nome=next(e["audio"] for e in dados if e["slug"]==s)
    ha[s]={"seconds":dur(BASE/"audios"/nome),"src":f"/audios/{nome}"}
    print("home-audio",s,ha[s])
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
for s in (slug_tempo,slug_t):
    sm=re.sub(r'('+re.escape(s)+r'\.html</loc>\s*<lastmod>)[^<]*(</lastmod>)',r'\g<1>2027-01-01\g<2>',sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap ok")
print("OK edicao 11h 01/01/2027")
