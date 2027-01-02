import json, re
from pathlib import Path
BASE=Path(__file__).resolve().parent
slug="sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
# fonte curta
import subprocess, sys
subprocess.run([sys.executable,"tools/fonte_curta.py","registrar","TEMPO2027-06",
 "INMET — aviso amarelo de tempestade (perigo potencial) para sábado, 02/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota",
 "https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-al-ba-ce-go-02-01-2027-56958/",slug],cwd=BASE,check=True)
p=BASE/"noticias"/f"{slug}.html"; h=p.read_text(encoding="utf-8")
assert "hr10:00" not in h
h=h.replace(f"/audios/{slug}-v23.mp3",f"/audios/{slug}-v24.mp3")
cards=('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
'.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#0a4d8c);border:1px solid rgba(212,175,55,.55);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
'.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#f5d67b;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.45}'
'.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>'
'<h2 class="pl-servico-titulo">⛈️ Aviso amarelo do INMET neste sábado (2) — até as 23h59</h2>'
'<div class="pl-servico-cards">'
'<div class="pl-servico-card"><b>🟡 Perigo potencial</b><span>Aviso amarelo de tempestade do INMET<br>Sombrio e Balneário Gaivota na lista de municípios</span></div>'
'<div class="pl-servico-card"><b>🌧️ Chuva e vento</b><span>20 a 30 mm/h ou até 50 mm no dia<br>Ventos de 40 a 60 km/h e possível granizo</span></div>'
'<div class="pl-servico-card"><b>⏳ Validade</b><span>Até as 23h59 deste sábado (2)<br>Depois disso, considere encerrado</span></div>'
'<div class="pl-servico-card"><b>📞 Emergência</b><span>Defesa Civil: 199<br>Corpo de Bombeiros: 193</span></div></div>')
texto=('<p>Atualização — 02/01/2027 hr10:00: o Instituto Nacional de Meteorologia (INMET) mantém aviso amarelo de tempestade, de perigo potencial, para este sábado (2) até as 23h59, incluindo Sombrio e Balneário Gaivota na lista de municípios. A previsão do aviso é de chuva entre 20 e 30 milímetros por hora, ou até 50 milímetros no dia, ventos de 40 a 60 quilômetros por hora e possibilidade de granizo, com baixo risco de corte de energia, queda de galhos de árvores e alagamentos.</p>'
'<p>Os registros do aviso divergem em dois pontos: o registro do INMET indica início às 9h de hoje e lista 295 municípios catarinenses, enquanto reportagens que citam o instituto e a Agência Brasil falam em validade desde a meia-noite e em 21 estados; o registro do aviso também inclui o Rio Grande do Sul entre os estados, ao contrário dessas reportagens. O ponto comum, confirmado na lista de municípios, é a inclusão de Sombrio e Balneário Gaivota e o fim da validade às 23h59 de hoje. A Defesa Civil de Santa Catarina, na previsão das 5h já publicada nesta matéria, mantém chuva persistente no Litoral e risco moderado a alto de alagamentos e enxurradas em parte do Litoral Sul.</p>'
'<p>Não se abrigue debaixo de árvores durante rajadas de vento, não atravesse ruas ou pontes alagadas e evite aparelhos eletrônicos ligados à tomada durante a tempestade. Para receber alertas da Defesa Civil por SMS, envie o CEP para 40199. Em emergência, ligue para a Defesa Civil pelo 199 ou para o Corpo de Bombeiros pelo 193. ⏳ Validade deste aviso: sábado, 02/01/2027, até as 23h59 (INMET). Depois disso, considere encerrado e confira a atualização mais recente. O histórico desta matéria, com as previsões anteriores, segue abaixo.</p>\n        ')
anchor='<div class="artigo-corpo">'
i=h.index(anchor)+len(anchor)
h=h[:i]+"\n        "+cards+texto+h[i:]
# fonte no bloco Fontes
li=('<li><span class="pl-fonte-titulo">INMET — aviso amarelo de tempestade (perigo potencial) para sábado, 02/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota</span><br>'
'<a href="https://fonte.livresom.com/TEMPO2027-06" target="_blank" rel="nofollow noopener">fonte.livresom.com/TEMPO2027-06</a></li>')
assert "TEMPO2027-06" not in h
h=h.replace("</ul></section>",li+"</ul></section>",1)
p.write_text(h,encoding="utf-8")
# noticias.json
np=BASE/"noticias.json"; d=json.loads(np.read_text(encoding="utf-8"))
for x in d:
    if x["slug"]==slug:
        x["label"]="Clima · Sombrio · 28/12, 12:00 · atualizado às 10:00 de 02/01"
        x["resumo"]="Tempo em Sombrio e Balneário Gaivota: INMET mantém aviso amarelo de tempestade neste sábado (2) até as 23h59, com chuva de até 50 mm no dia e ventos de 40 a 60 km/h; Defesa Civil mantém risco moderado a alto de alagamentos em parte do Litoral Sul — emergência: 199 e 193"
        x["audio"]=f"{slug}-v24.mp3"
        x.setdefault("fontes",[]).append({"titulo":"INMET — aviso amarelo de tempestade (perigo potencial) para sábado, 02/01/2027, até as 23h59, incluindo Sombrio e Balneário Gaivota","slug_curto":"TEMPO2027-06"})
np.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
# home-audio
hp=BASE/"home-audio.json"; t=hp.read_text(encoding="utf-8").replace(f"{slug}-v23.mp3",f"{slug}-v24.mp3"); hp.write_text(t,encoding="utf-8")
print("ok",len(d))
