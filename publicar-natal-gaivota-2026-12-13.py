#!/usr/bin/env python3
import importlib.util, json, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("gp",BASE/"gerar-portal.py")
gp=importlib.util.module_from_spec(spec);spec.loader.exec_module(gp)
artigos,site=gp.carregar();alpha=artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha")
for a in artigos:a["destaque"]=False
alpha["destaque"]=True;alpha["ordem"]=99
slug="natal-dunas-encantadas-balneario-gaivota-papai-noel"
assert slug not in {a["slug"] for a in artigos}
titulo="Natal Dunas Encantadas ilumina Balneário Gaivota com Papai Noel, desfile e famílias na beira-mar"
sub="Portal LivreSom acompanhou a festa na Passarela Central; apresentador Jorge Pimentel agradeceu a presença do portal, com imagens e reportagem de Maikon Cristian"
corpo=[
"O Natal Dunas Encantadas tomou conta da beira-mar de Balneário Gaivota neste domingo (13). Famílias inteiras se reuniram na Passarela Central, na Avenida Beira Mar, para acompanhar a programação natalina do município, que começou no fim da tarde com recreação infantil e apresentações culturais e teve como ponto alto, às 20h, a chegada do Papai Noel e o acendimento das luzes de Natal.",
"O portal de entrada da cidade, todo iluminado e com o letreiro de Feliz Natal, virou cenário para as fotos do público. No desfile, personagens e renas animaram as crianças, e o palco montado na orla recebeu as apresentações da noite, com o painel do Natal Dunas Encantadas ao fundo e a criançada bem em frente, acompanhando tudo de perto.",
"Do palco, o apresentador do evento, Jorge Pimentel, agradeceu a presença do Portal LivreSom na cobertura da festa, reconhecendo o trabalho de divulgação do Natal de Balneário Gaivota para toda a região. A programação da noite previa ainda, às 20h30, o show da Banda Codinome Zé para fechar a celebração.",
"O Portal LivreSom esteve presente registrando tudo: as imagens e a reportagem são de Maikon Cristian, que acompanhou a festa no meio do público, mostrando de perto a iluminação, o desfile, o palco e a emoção das famílias gaivotenses na chegada do Papai Noel.",
"Por Maikon Cristian — Portal LivreSom. Imagens e reportagem: Maikon Cristian. Narração: repórter do Portal LivreSom."]
rec={"slug":slug,"titulo":titulo,"subtitulo":sub,"cidade":"Balneário Gaivota","cidade_key":"gaivota","categoria":"Cidade","categoria_key":"cidade","data":"2026-12-13","hora":"20:20","resumo":sub[:160],"imagem":"natal-dunas-encantadas-gaivota.webp","img_w":1200,"img_h":800,"imagem_credito":"Foto: Maikon Cristian / Portal LivreSom","imagem_tipo":"real","corpo":corpo,"fonte_nome":"Portal LivreSom — cobertura própria","fonte_url":"https://portal.livresom.com/noticias/"+slug+".html","destaque":False,"secao":"grid","ordem":94,"img_alt":"Palco do Natal Dunas Encantadas em Balneário Gaivota com público e crianças em frente, foto de Maikon Cristian","cidades_keys":["gaivota"],"label":"Cidade · Balneário Gaivota · 13/12, 20:20","data_cat":"","data_city":""}
artigos=[alpha,rec]+artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
home=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
texto=(titulo+". "+" ".join(corpo)).replace("Maikon","Máikon")
bruto=BASE/"audios"/f".bruto-{slug}.mp3";destino=BASE/"audios"/f"{slug}.mp3"
assert not destino.exists()
x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vd3_qvd_04433"],input=texto,capture_output=True,text=True,timeout=600)
print("TTS",x.returncode,x.stderr[:200]);assert x.returncode==0
y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(destino)],capture_output=True,text=True,timeout=300)
print(y.stdout,y.stderr[:200]);assert y.returncode==0;bruto.unlink()
dur=float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(destino)],capture_output=True,text=True).stdout)
home[slug]={"seconds":round(dur,2),"src":f"/audios/{slug}.mp3"}
html=gp.render_artigo(rec,artigos)
video='<h2>Assista: cobertura completa do Natal Dunas Encantadas</h2><video controls playsinline preload="metadata" poster="../images/natal-dunas-encantadas-gaivota.webp" style="width:100%;max-width:480px;display:block;margin:16px auto;border-radius:12px"><source src="../video/natal-dunas-encantadas-gaivota-2026-12-13.mp4" type="video/mp4">Seu navegador não suporta vídeo.</video><p><em>Imagens e reportagem: Maikon Cristian — Portal LivreSom.</em></p>'
html=html.replace("</article>",video+"</article>",1) if "</article>" in html else html.replace("</main>",video+"</main>",1)
assert "natal-dunas-encantadas-gaivota-2026-12-13.mp4" in html
(BASE/"noticias"/f"{slug}.html").write_text(html,encoding="utf-8")
(BASE/"home-audio.json").write_text(json.dumps(home,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
(BASE/"sitemap.xml").write_text(gp.render_sitemap(artigos),encoding="utf-8")
(BASE/"sitemap-news.xml").write_text(gp.render_sitemap_news(artigos),encoding="utf-8")
print("OK",len(artigos),round(dur,2))
