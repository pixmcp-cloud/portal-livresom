#!/usr/bin/env python3
"""Atualização 31/12/2026 18h: Decreto 13.226 prorroga desoneração até 31/01/2027.
Mesma URL, bloco datado, áudio novo só do fato novo (Astonished Cello)."""
import json, re, subprocess, urllib.parse
from pathlib import Path
BASE=Path(__file__).resolve().parent
SLUG="gasolina-sem-imposto-federal-ate-quinta-31-dezembro-preco-pode-subir-janeiro"
p=BASE/"brasil-e-mundo"/(SLUG+".html"); h=p.read_text(encoding="utf-8")
assert "13.226" not in h, "já atualizado"
TIT="Governo prorroga desoneração da gasolina até 31 de janeiro, mas desconto cai para R$ 0,79 por litro"
SUB="Decreto 13.226, publicado nesta quinta (31) no Diário Oficial, mantém o benefício em janeiro com alívio menor: PIS e Cofins voltam em parte, cerca de R$ 0,10 por litro de gasolina A, a Cide segue zerada e o etanol hidratado continua sem PIS e Cofins"
OLD_TIT="Gasolina sem imposto federal só até quinta (31): preço pode subir cerca de R$ 0,61 por litro em janeiro"
OLD_SUB="Desoneração que zera PIS, Cofins e Cide vence em 31 de dezembro e, até esta segunda (28), não saiu decreto de prorrogação; sem novo ato, os tributos voltam em 1º de janeiro, com repasse gradual até a bomba"
h=h.replace(OLD_TIT,TIT).replace(OLD_SUB,SUB)
h=h.replace('"dateModified": "2026-12-28T17:32:00-03:00"','"dateModified": "2026-12-31T18:00:00-03:00"')
h=h.replace(f'content="/audios/{SLUG}.mp3"',f'content="/audios/{SLUG}-v2.mp3"')
h=h.replace('<span class="section-label">Economia · 28/12, 17:32</span>',
            '<span class="section-label">Economia · 28/12, 17:32 · atualizado às 18:00 de 31/12</span>')
h=h.replace('<p class="artigo-data">28 de dezembro de 2026, às 17:32</p>',
            '<p class="artigo-data">28 de dezembro de 2026, às 17:32 · atualizado em 31 de dezembro de 2026, às 18:00</p>')
# whatsapp share text
h=re.sub(r'https://wa\.me/\?text=[^"]+',
         'https://wa.me/?text='+urllib.parse.quote(TIT+" — Portal LivreSom https://portal.livresom.com/brasil-e-mundo/"+SLUG+".html"),h,count=1)
CARDS=('<div class="pl-servico-cards">'
 '<div class="pl-servico-card"><b>⛽ Prorrogado até 31/01</b><span>Desoneração federal da gasolina e do etanol vale agora até 31 de janeiro de 2027, pelo Decreto 13.226</span></div>'
 '<div class="pl-servico-card"><b>💸 R$ 0,79 por litro</b><span>Novo desconto na gasolina A em janeiro, abaixo dos R$ 0,89 de dezembro, segundo a Fazenda</span></div>'
 '<div class="pl-servico-card"><b>🧾 Volta cerca de R$ 0,10</b><span>PIS e Cofins voltam em parte sobre a gasolina A; a Cide continua zerada até o fim de janeiro</span></div>'
 '<div class="pl-servico-card"><b>🌽 Etanol sem mudança</b><span>PIS e Cofins do etanol hidratado seguem zerados até 31 de janeiro</span></div></div>')
h=re.sub(r'<div class="pl-servico-cards">.*?</div></div>',CARDS,h,count=1,flags=re.S)
BLOCO=('        <h2>Atualização das 18h de quinta-feira, 31 de dezembro de 2026</h2>\n'
 '        <p>O governo federal prorrogou a desoneração dos tributos federais sobre a gasolina e o etanol hidratado até 31 de janeiro de 2027, mas com desconto menor para a gasolina. A prorrogação está no Decreto 13.226, de 30 de dezembro de 2026, publicado nesta quinta-feira (31) no Diário Oficial da União. Com isso, não acontece a volta integral dos impostos que estava prevista para 1º de janeiro, quando venceria o Decreto 13.200.</p>\n'
 '        <p>Em janeiro, o abatimento na gasolina A, o combustível vendido pelas refinarias antes da mistura com o etanol anidro, cai de R$ 0,89 para R$ 0,79 por litro, informou o Ministério da Fazenda. A diferença é a volta parcial do PIS/Pasep e da Cofins, que somam cerca de R$ 0,10 por litro de gasolina A. A Cide-Combustíveis continua com alíquota zero até 31 de janeiro, como consta do texto do decreto no Planalto. Para o etanol hidratado, o vendido direto na bomba, não há mudança: PIS e Cofins seguem zerados até o fim de janeiro, para manter a vantagem do biocombustível frente à gasolina, segundo a Fazenda.</p>\n'
 '        <p>Na prática, o motorista não deve esperar a alta de cerca de R$ 0,61 por litro que a volta integral dos tributos poderia causar na gasolina comum. O efeito da volta parcial tende a ser bem menor e gradual, conforme os estoques das distribuidoras e dos postos forem renovados, e o preço final continua dependendo também de refinarias, etanol, frete, margens e ICMS estadual. A Fazenda estima impacto fiscal de R$ 1,78 bilhão com a prorrogação, abaixo dos R$ 2 bilhões projetados na configuração anterior. O novo prazo termina em 31 de janeiro de 2027: qualquer continuidade depois disso depende de novo decreto.</p>\n'
 '        <h2>O que estava previsto até aqui</h2>\n')
anchor='        <p>A gasolina está sem imposto federal só até quinta-feira (31).'
assert anchor in h
h=h.replace(anchor,BLOCO+anchor,1)
# fontes novas no bloco final
def fonte(curta,titulo,url):
    r=subprocess.run(["python3","tools/fonte_curta.py","registrar",curta,titulo,url,SLUG],cwd=BASE,capture_output=True,text=True)
    print("fonte",curta,r.stdout.strip(),r.stderr.strip()); assert r.returncode==0
fonte("COMBUSTIVEL2026-04","Planalto — Decreto 13.226/2026: Cide da gasolina zerada até 31 de janeiro de 2027",
      "https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/decreto/d5060.htm")
fonte("COMBUSTIVEL2026-05","Reuters — Ministério da Fazenda confirma redução da desoneração da gasolina para R$ 0,79 até 31 de janeiro",
      "https://www.reuters.com/pt/brasil/OTTVOAVDYJIGLDOHEVJ7GUYZRA-2026-12-31/")
fonte("COMBUSTIVEL2026-06","UOL Economia — Governo prorroga desoneração da gasolina até 31 de janeiro e reduz desconto",
      "https://economia.uol.com.br/noticias/redacao/2026/12/31/governo-prorroga-desoneracao-da-gasolina-ate-31-de-janeiro-e-reduz-desconto.ghtm")
novas=('<li><span class="pl-fonte-titulo">Planalto — Decreto 13.226/2026: Cide da gasolina zerada até 31 de janeiro de 2027</span><br>'
 '<a href="https://fonte.livresom.com/COMBUSTIVEL2026-04" target="_blank" rel="nofollow noopener">fonte.livresom.com/COMBUSTIVEL2026-04</a></li>'
 '<li><span class="pl-fonte-titulo">Reuters — Ministério da Fazenda confirma redução da desoneração da gasolina para R$ 0,79 até 31 de janeiro</span><br>'
 '<a href="https://fonte.livresom.com/COMBUSTIVEL2026-05" target="_blank" rel="nofollow noopener">fonte.livresom.com/COMBUSTIVEL2026-05</a></li>'
 '<li><span class="pl-fonte-titulo">UOL Economia — Governo prorroga desoneração da gasolina até 31 de janeiro e reduz desconto</span><br>'
 '<a href="https://fonte.livresom.com/COMBUSTIVEL2026-06" target="_blank" rel="nofollow noopener">fonte.livresom.com/COMBUSTIVEL2026-06</a></li>')
assert "</ul></section>" in h
h=h.replace("</ul></section>",novas+"</ul></section>",1)
h=h.replace('<p class="source fonte-box">Fonte: Contábeis, CG em Foco e AT3 Notícias, com o Decreto 13.200/2026 e a Portaria MF 3.832/2026</p>',
            '<p class="source fonte-box">Fonte: Decreto 13.226/2026 no Planalto, Ministério da Fazenda via Reuters e UOL Economia; texto original com Contábeis, CG em Foco e AT3 Notícias</p>')
p.write_text(h,encoding="utf-8")
# brasil-mundo.json
bm=json.loads((BASE/"brasil-mundo.json").read_text(encoding="utf-8"))
for x in bm:
    if x["slug"]==SLUG:
        x["titulo"]=TIT; x["subtitulo"]=SUB; x["audio"]=f"/audios/{SLUG}-v2.mp3"
        x["fonte"]="Decreto 13.226/2026 no Planalto, Ministério da Fazenda via Reuters e UOL Economia"
        x["fonte_url"]="https://www.planalto.gov.br/ccivil_03/_ato2004-2006/2004/decreto/d5060.htm"
(BASE/"brasil-mundo.json").write_text(json.dumps(bm,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# card na área + sitemap
for fn in ["brasil-e-mundo.html"]:
    t=(BASE/fn).read_text(encoding="utf-8")
    if OLD_TIT in t: (BASE/fn).write_text(t.replace(OLD_TIT,TIT),encoding="utf-8"); print(fn,"card atualizado")
s=(BASE/"sitemap.xml").read_text(encoding="utf-8")
s2=re.sub(r'(gasolina-sem-imposto-federal-ate-quinta-31-dezembro-preco-pode-subir-janeiro\.html</loc>\s*<lastmod>)2026-12-28',r'\g<1>2026-12-31',s)
assert s2!=s; (BASE/"sitemap.xml").write_text(s2,encoding="utf-8")
# áudio novo só do fato novo
mp3=BASE/"audios"/(SLUG+"-v2.mp3")
if not mp3.exists():
    texto=("Atualização do Portal LivreSom. O governo federal prorrogou a desoneração dos tributos federais "
     "sobre a gasolina e o etanol até trinta e um de janeiro de dois mil e vinte e sete, mas com desconto menor. "
     "A prorrogação está no Decreto treze mil duzentos e vinte e seis, publicado nesta quinta-feira, dia trinta e um, "
     "no Diário Oficial da União. Em janeiro, o abatimento na gasolina A cai de oitenta e nove para setenta e nove "
     "centavos por litro, segundo o Ministério da Fazenda: o PIS e a Cofins voltam em parte, cerca de dez centavos "
     "por litro, e a Cide continua zerada. No etanol hidratado, nada muda: PIS e Cofins seguem zerados até o fim de "
     "janeiro. Com isso, não acontece a volta integral dos impostos prevista para o dia primeiro. O novo prazo "
     "termina em trinta e um de janeiro. Narração: repórter do Portal LivreSom.")
    bruto=mp3.with_name(".bruto-"+mp3.name)
    x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                      "--voice","avocado_v2:vd2_suave_cello"],input=texto,capture_output=True,text=True,timeout=900)
    print("tts",x.stdout[:400]); assert x.returncode==0 and bruto.exists(),x.stderr[:500]
    assert "avocado_v2:vd2_suave_cello" in x.stdout,"voz divergente"
    y=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(mp3)],
                     capture_output=True,text=True,timeout=300)
    assert y.returncode==0,y.stderr[:400]; bruto.unlink()
print("audio",mp3.stat().st_size)
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)],capture_output=True,text=True)
vol=subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"],capture_output=True,text=True).stderr
print("dur",out.stdout.strip(),[l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
assert h.count('name="portal:audio"')==1
print("ok",len(h))
