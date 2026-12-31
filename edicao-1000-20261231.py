#!/usr/bin/env python3
"""Edição 10h 31/12/2026 — executa o coletor 09:21, sem revarrer.
1059 Balneário Gaivota: IPTU 2027 reforçado (50/40/30) + Taxa de Coleta de Lixo
2027 do SAMAE a partir de 04/01 — atualização na MESMA URL do IPTU.
Fonte primária conferida: Instagram oficial @prefeiturabalneariogaivota 31/12 09h19."""
import importlib.util, json, re, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
CSS=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#046a38);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
'.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
'@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo,lista):
    return CSS+f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'+''.join(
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
def dur(mp3):
    out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],
                       capture_output=True,text=True)
    vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],
                       capture_output=True,text=True).stderr
    print(mp3.name,[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()),3)

slug="balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"]=="telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados)==661,len(dados)
art=next(d for d in dados if d["slug"]==slug)
dados.remove(art)
assert "Taxa de Coleta de Lixo" not in " ".join(art["corpo"])

novos=[
 "Atualização — 31/12/2026 hr10:00: a Prefeitura de Balneário Gaivota reforçou nesta quinta-feira (31) o calendário do IPTU 2027 e trouxe a novidade para o contribuinte: os boletos da Taxa de Coleta de Lixo 2027, do SAMAE, estarão disponíveis a partir de 4 de janeiro na sede do serviço, no Bloco C da Prefeitura, e também poderão ser solicitados pelo WhatsApp (48) 7602-8154.",
 "O IPTU 2027 estará disponível a partir de 1º de janeiro de 2027 pelo site oficial do município, www.balneariogaivota.sc.gov.br, e o atendimento presencial para retirada dos boletos começa no dia 4 de janeiro, no Setor de Tributos, também no Bloco C da Prefeitura, na Avenida Guanabara, 452, bairro Turimar, segundo a Assessoria da Prefeitura de Balneário Gaivota.",
 "Os descontos para pagamento em cota única seguem os mesmos já anunciados: 50% de desconto de 1º a 29 de janeiro de 2027, 40% de desconto de 1º a 26 de fevereiro de 2027 e 30% de desconto de 1º a 26 de março de 2027, conforme a Lei Municipal nº 1.158/2021. Também haverá parcelamento, com opções escalonadas conforme o valor do imposto.",
 "Onde pagar: nas agências credenciadas indicadas na guia de recolhimento, na Secretaria de Indústria e Comércio, anexa à Secretaria de Esportes, no Centro, e na Agência Lotérica de Balneário Gaivota. Informações pelos telefones (48) 3583-1408 e (48) 3583-1443 e pelo WhatsApp (48) 7602-8158. A recomendação da Prefeitura é retirar o boleto pelo site oficial para evitar filas no atendimento presencial.",
]
art.update({
 "titulo":"IPTU 2027 em Balneário Gaivota: 50% de desconto na cota única até 29 de janeiro e taxa de lixo a partir de 4 de janeiro",
 "subtitulo":"Prefeitura reforçou nesta quinta-feira (31) o calendário: IPTU pelo site a partir de 1º de janeiro, atendimento presencial e boletos da Taxa de Coleta de Lixo do SAMAE a partir do dia 4",
 "resumo":"IPTU 2027 de Balneário Gaivota com 50% de desconto na cota única até 29 de janeiro, 40% até 26 de fevereiro e 30% até 26 de março; Taxa de Coleta de Lixo 2027 do SAMAE disponível a partir de 4 de janeiro",
 "label":"Serviço · Balneário Gaivota · 23/12, 11:50 · atualizado às 10:00 de 31/12",
 "ordem":max(d.get("ordem",0) for d in dados)+1,
 "audio":slug+"-v6.mp3",
 "fonte_nome":"Prefeitura de Balneário Gaivota (Decreto nº 094/2026, Calendário Fiscal 2027) e SAMAE",
})
art["fontes"]=art.get("fontes",[])+[{"titulo":"Assessoria da Prefeitura de Balneário Gaivota — IPTU 2027 e Taxa de Coleta de Lixo 2027 do SAMAE, 31/12/2026","slug_curto":"IPTU2027-02"}]
corpo_antigo=[p for p in art["corpo"] if not p.startswith("Por Jorge Pimentel") and not p.startswith("Por Maikon Cristian")]
art["corpo"]=novos+corpo_antigo+["Por Jorge Pimentel — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e do SAMAE. Narração: repórter do Portal LivreSom."]
audio(art["audio"],
 "Atualização do IPTU dois mil e vinte e sete em Balneário Gaivota. A Prefeitura reforçou nesta quinta-feira, trinta e um de dezembro, o calendário do imposto e trouxe a novidade para o contribuinte: os boletos da Taxa de Coleta de Lixo dois mil e vinte e sete, do S A M A E, estarão disponíveis a partir de quatro de janeiro na sede do serviço, no Bloco C da Prefeitura, e também poderão ser solicitados pelo WhatsApp quarenta e oito, sete seis zero dois, oito um cinco quatro. "
 "O IPTU estará disponível a partir de primeiro de janeiro pelo site oficial do município, e o atendimento presencial para retirada dos boletos começa no dia quatro de janeiro, no Setor de Tributos. "
 "Os descontos da cota única são cinquenta por cento até vinte e nove de janeiro, quarenta por cento até vinte e seis de fevereiro e trinta por cento até vinte e seis de março. Também haverá parcelamento conforme o valor do imposto. "
 "O pagamento pode ser feito nas agências credenciadas indicadas na guia, na Secretaria de Indústria e Comércio e na Agência Lotérica. Informações pelos telefones quarenta e oito, três cinco oito três, um quatro zero oito, e três cinco oito três, um quatro quatro três. "
 "Por Jorge Pimentel, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota e do S A M A E. Narração: repórter do Portal LivreSom.",
 "avocado_v2:vdc_5723_pt_br_2324b424")
dados.insert(1,art)
pagina=gp.render_artigo(art,dados)
bloco=cards("💰 IPTU 2027 e taxa de lixo em Balneário Gaivota — o que muda",[
 ("🗑️ Taxa de lixo 2027",["Boletos do SAMAE a partir de 04/01/2027","Sede no Bloco C da Prefeitura ou WhatsApp (48) 7602-8154"]),
 ("💸 50% na cota única",["De 01/01 a 29/01/2027","40% até 26/02 e 30% até 26/03/2027"]),
 ("💻 IPTU pelo site",["A partir de 01/01/2027 em www.balneariogaivota.sc.gov.br","Presencial desde 04/01 no Setor de Tributos, Bloco C"]),
 ("🏦 Onde pagar",["Agências credenciadas da guia","Secretaria de Indústria e Comércio e Agência Lotérica"])])
ancora="<p>"+novos[0][:40];assert ancora in pagina
pagina=pagina.replace(ancora,bloco+ancora,1)
pagina=re.sub(r'("dateModified": ")[^"]+(")',r'\g<1>2026-12-31T10:00:00-03:00\g<2>',pagina)
for marca in ("Ouça esta notícia","Usar leitura do aparelho","Recomeçar","&lt;style","&lt;div","&lt;h2","inteligência artificial","Jorge Luiz Pimentel"):
    assert marca not in pagina,marca
assert pagina.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(pagina,encoding="utf-8")
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("pagina/catalogo",len(pagina),len(dados),[d["slug"] for d in dados[:3]])
r=subprocess.run(["python3","tools/fonte_curta.py","registrar","IPTU2027-02",
 "Assessoria da Prefeitura de Balneário Gaivota — IPTU 2027 e Taxa de Coleta de Lixo 2027 do SAMAE, 31/12/2026",
 "https://www.instagram.com/p/DhnNjOwB2QF/",slug],cwd=BASE,capture_output=True,text=True)
print("fonte",r.stdout.strip(),r.stderr.strip());assert r.returncode==0
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[slug]={"seconds":dur(BASE/"audios"/art["audio"]),"src":f"/audios/{art['audio']}"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("home-audio",ha[slug])
sm=(BASE/"sitemap.xml").read_text(encoding="utf-8")
u=f"https://portal.livresom.com/noticias/{slug}.html"
sm=re.sub(r"(<loc>"+re.escape(u)+r"</loc>\s*<lastmod>)[^<]+",r"\g<1>2026-12-31",sm)
(BASE/"sitemap.xml").write_text(sm,encoding="utf-8")
print("sitemap lastmod ok")
