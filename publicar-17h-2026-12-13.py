#!/usr/bin/env python3
"""Edição 17h 13/12/2026: mulher de 67 anos reanimada após afogamento em piscina no bairro Imigrantes, Criciúma.
Fonte: Vitrine do Sul, com informações do portal Engeplus e do Corpo de Bombeiros. Reescrita própria."""
import importlib.util, json, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos,site=gp.carregar()
slug="mulher-67-anos-afogamento-piscina-imigrantes-criciuma"
assert slug not in {a["slug"] for a in artigos}
alpha=artigos[0]; assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"]=False
alpha["destaque"]=True; alpha["ordem"]=99
titulo="Mulher de 67 anos é reanimada após afogamento em piscina no bairro Imigrantes, em Criciúma"
sub="Vítima estava inconsciente e sem sinais vitais; circulação voltou após cerca de 40 minutos de manobras e ela foi levada ao Hospital São José"
rec={"slug":slug,"titulo":titulo,"subtitulo":sub,"cidade":"Criciúma","cidade_key":"criciuma",
"categoria":"Saúde","categoria_key":"saude","data":"2026-12-13","hora":"17:00","resumo":sub[:160],
"imagem":"afogamento-piscina-imigrantes-criciuma.webp","img_w":1200,"img_h":800,
"imagem_credito":"Imagem ilustrativa","imagem_tipo":"ilustrativa",
"corpo":[
"Uma mulher de 67 anos foi atendida após se afogar em uma piscina no bairro Imigrantes, em Criciúma, na tarde deste domingo, 13 de dezembro. A ocorrência foi registrada por volta das 13h20 e mobilizou o Corpo de Bombeiros, o Samu e o serviço aeromédico.",
"Segundo os bombeiros, a mulher estava inconsciente e sem sinais vitais quando as equipes chegaram ao local. Confirmada a parada cardiorrespiratória, os socorristas iniciaram as manobras de reanimação, com uso de desfibrilação durante o atendimento.",
"A circulação voltou após cerca de 40 minutos de trabalho das equipes, ainda de acordo com os bombeiros. Depois de estabilizada, a mulher foi levada pelo Samu ao Hospital São José, com acompanhamento da equipe aeromédica. O estado de saúde dela após a internação não foi divulgado.",
"Em caso de afogamento, a orientação é retirar a pessoa da água apenas se isso for seguro, acionar imediatamente o Corpo de Bombeiros pelo 193 ou o Samu pelo 192 e iniciar as manobras de reanimação até a chegada do socorro.",
"Por Maikon Cristian — Portal LivreSom, com informações do Vitrine do Sul, do portal Engeplus e do Corpo de Bombeiros. Narração: repórter do Portal LivreSom."],
"fonte_nome":"Vitrine do Sul, com informações do portal Engeplus e do Corpo de Bombeiros",
"fonte_url":"https://www.vitrinedosul.com.br/noticia/6318/idosa-e-levada-ao-hospital-apos-afogamento-em-piscina-em-criciuma-cn-63995",
"destaque":False,"secao":"grid","ordem":89,"img_alt":"Socorristas do Samu e dos bombeiros de costas ao lado de piscina residencial com maca e desfibrilador, imagem ilustrativa do afogamento em Criciúma","cidades_keys":["criciuma"],
"label":"Saúde · Criciúma · 13/12, 17:00","data_cat":"","data_city":""}
artigos=[alpha,rec]+artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("registros",len(artigos))
home=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
texto=(rec["titulo"]+". "+" ".join(rec["corpo"])).replace("Maikon","Máikon")
bruto=BASE/"audios"/f".bruto-{slug}.mp3"; destino=BASE/"audios"/f"{slug}.mp3"
x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:qvd_03311"],input=texto,capture_output=True,text=True,timeout=600)
print("TTS",x.returncode,x.stderr[:200],flush=True); assert x.returncode==0 and bruto.exists()
y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(destino)],capture_output=True,text=True,timeout=300)
print(y.stdout.strip(),y.stderr[:200],flush=True); assert y.returncode==0
bruto.unlink()
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(destino)],capture_output=True,text=True).stdout)
home[slug]={"seconds":round(dur,2),"src":f"/audios/{slug}.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(home,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(destino.name,destino.stat().st_size,round(dur,2))
html=gp.render_artigo(rec,artigos); assert html.count('name="portal:audio"')==1
(BASE/"noticias"/f"{slug}.html").write_text(html,encoding="utf-8")
(BASE/"sitemap.xml").write_text(gp.render_sitemap(artigos),encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(gp.render_sitemap_news(artigos),encoding="utf-8")
print("CONCLUIDO")
