#!/usr/bin/env python3
# Atualiza matéria IPTU Gaivota (Pimentel) com texto oficial da Prefeitura enviado pelo Maikon 23/12 16:56
import json, re, subprocess
from pathlib import Path
BASE=Path(__file__).resolve().parent
SLUG="balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
html_path=BASE/"noticias"/f"{SLUG}.html"
h=html_path.read_text(encoding="utf-8")

corpo=[
"Atenção, contribuinte de Balneário Gaivota: a cobrança do IPTU 2027 começa em 1º de janeiro de 2027 no site oficial da Prefeitura e, presencialmente, em 4 de janeiro de 2027, no setor de Tributos. Quem se organizar pode aproveitar condições especiais para ficar em dia com o município.",
"Nos descontos da parcela única, a cota única tem 50% de desconto para pagamento de 1º a 29 de janeiro de 2027; 40% de desconto de 1º a 26 de fevereiro de 2027; e 30% de desconto de 1º a 26 de março de 2027.",
"As condições ampliadas valem até 29 de janeiro de 2027, conforme a Lei nº 1.158/2021.",
"Para quem prefere parcelar, há opções escalonadas conforme o valor do imposto.",
"Imposto que rende obras e serviços: cada centavo arrecadado com o IPTU volta para você e sua família em forma de mais desenvolvimento para Balneário Gaivota. É com esses recursos que o município investe diretamente em pavimentação, manutenção das vias, iluminação pública, saúde, educação, segurança e revitalização dos espaços urbanos e das praias.",
"O pagamento é feito nas agências credenciadas indicadas na própria guia de recolhimento, incluindo a Agência Lotérica de Balneário Gaivota.",
"O atendimento presencial é na Prefeitura de Balneário Gaivota, Avenida Guanabara, 452, bairro Turimar, para informações e retirada de boleto. Pela internet, o acesso é em www.balneariogaivota.sc.gov.br, na opção Meu IPTU. Informações pelos telefones (48) 3583-1408 e (48) 3583-1443, e pelo WhatsApp 48 7602-8158.",
"Por Jorge Pimentel — Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom.",
]

cards = """<style>.pl-pub-selo{display:inline-block;font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:#5b6b7a;border:1px solid #c3ced8;border-radius:999px;padding:3px 12px;margin:2px 0 14px}.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d5c,#0e7490);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(8,80,110,.25)}.pl-servico-card b{display:block;font-size:1.2rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
cards += """<h2 class="pl-servico-titulo">🎟️ Descontos na cota única</h2><div class="pl-servico-cards">"""
cards += """<div class="pl-servico-card"><b>50% de desconto</b><span>Pagamento de 01/01 a 29/01/2027</span></div>"""
cards += """<div class="pl-servico-card"><b>40% de desconto</b><span>Pagamento de 01/02 a 26/02/2027</span></div>"""
cards += """<div class="pl-servico-card"><b>30% de desconto</b><span>Pagamento de 01/03 a 26/03/2027</span></div>"""
cards += """<div class="pl-servico-card"><b>⭐ Condições ampliadas</b><span>Até 29/01/2027, conforme a Lei nº 1.158/2021</span></div></div>"""
cards += """<h2 class="pl-servico-titulo">📅 Quando e onde resolver</h2><div class="pl-servico-cards">"""
cards += """<div class="pl-servico-card"><b>💻 01/01/2027</b><span>Cobrança começa no site oficial da Prefeitura — opção Meu IPTU</span></div>"""
cards += """<div class="pl-servico-card"><b>🏛️ 04/01/2027</b><span>Atendimento presencial no setor de Tributos</span></div>"""
cards += """<div class="pl-servico-card"><b>🧾 Parcelamento</b><span>Opções escalonadas conforme o valor do imposto</span></div>"""
cards += """<div class="pl-servico-card"><b>🏦 Onde pagar</b><span>Agências credenciadas indicadas na guia e Agência Lotérica de Balneário Gaivota</span></div></div>"""
cards += """<h2 class="pl-servico-titulo">📍 Atendimento e informações</h2><div class="pl-servico-cards">"""
cards += """<div class="pl-servico-card"><b>Prefeitura</b><span>Av. Guanabara, 452, Turimar — informações e retirada de boleto</span></div>"""
cards += """<div class="pl-servico-card"><b>🌐 Site oficial</b><span>www.balneariogaivota.sc.gov.br — Meu IPTU</span></div>"""
cards += """<div class="pl-servico-card"><b>📞 Telefones</b><span>(48) 3583-1408 / 3583-1443</span></div>"""
cards += """<div class="pl-servico-card"><b>💬 WhatsApp</b><span>48 7602-8158</span></div></div>"""

# substituir corpo: do <div class="artigo-corpo"> até antes de <style>.pl-fontes
arte = """<h2 class="pl-servico-titulo">📢 Arte oficial da Prefeitura</h2><figure style="margin:12px 0 20px"><img src="/images/balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica-20261223-2.webp" alt="Arte oficial da Prefeitura de Balneário Gaivota: Atenção Contribuinte, a cobrança do IPTU inicia em 01/01/2027" loading="lazy" style="width:100%;height:auto;border-radius:16px"><figcaption style="font-size:.9rem;opacity:.8;margin-top:6px">Arte oficial: Prefeitura de Balneário Gaivota/Divulgação</figcaption></figure>"""
novo_corpo = '<div class="artigo-corpo">\n        ' + cards + "".join(f"<p>{p}</p>\n        " for p in corpo[:-1]) + arte + f"<p>{corpo[-1]}</p>\n    </div>\n    "
h2, n = re.subn(r'<div class="artigo-corpo">.*?</div>\s*(?=<style>\.pl-fontes)', novo_corpo, h, count=1, flags=re.S)
assert n==1, n
h=h2
# nota de correção coerente com oficial
h=re.sub(r'<p class="correcao".*?</p>',
 '<p class="correcao" style="font-size:.92rem;color:#5b6b7a;border-left:3px solid #c3ced8;padding-left:10px;margin:10px 0">Correção e atualização (23/12, 16h56): esta matéria foi atualizada com o texto oficial da Prefeitura de Balneário Gaivota sobre o IPTU 2027. O desconto na cota única é de 50% para pagamento até 29 de janeiro de 2027.</p>', h, count=1, flags=re.S)
h=h.replace("atualizado 23/12, 16:40","atualizado 23/12, 16:56")
h=h.replace('"dateModified": "2026-12-23T11:50:00-03:00"','"dateModified": "2026-12-23T16:56:00-03:00"')
# resumo/meta sem parcelamento 8x (oficial: escalonado)
h=h.replace("parcelamento em até 8 vezes","parcelamento escalonado conforme o valor do imposto")
# áudio v4
h=h.replace(f"{SLUG}-v3.mp3", f"{SLUG}-v4.mp3")
assert "55%" not in h and "60%" not in h
assert "Publicidade" in h and "IPTU2027-01" in h
html_path.write_text(h,encoding="utf-8")

# noticias.json
dados=json.loads((BASE/"noticias.json").read_text(encoding="utf-8"))
rec=[d for d in dados if d["slug"]==SLUG][0]
rec["corpo"]=corpo
rec["resumo"]="IPTU 2027 de Balneário Gaivota com 50% de desconto na cota única até 29 de janeiro, parcelamento escalonado conforme o valor do imposto e guia pelo site oficial a partir de 1º de janeiro"
rec["label"]="Serviço · Balneário Gaivota · 23/12, 11:50 · atualizado 23/12, 16:56"
rec["audio"]=f"{SLUG}-v4.mp3"
(BASE/"noticias.json").write_text(json.dumps(dados,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("html+json ok", len(dados))

# TTS: siglas lidas como sigla; telefones agrupados
texto_audio = (
"IPTU 2027 em Balneário Gaivota: 50% de desconto na cota única; cobrança começa em 1º de janeiro. "
"Atenção, contribuinte de Balneário Gaivota: a cobrança do I P T U 2027 começa em 1º de janeiro de 2027 no site oficial da Prefeitura e, presencialmente, em 4 de janeiro de 2027, no setor de Tributos. "
"Nos descontos da parcela única, a cota única tem 50% de desconto para pagamento de 1º a 29 de janeiro de 2027; 40% de desconto de 1º a 26 de fevereiro de 2027; e 30% de desconto de 1º a 26 de março de 2027. "
"As condições ampliadas valem até 29 de janeiro de 2027, conforme a Lei número 1.158, de 2021. "
"Para quem prefere parcelar, há opções escalonadas conforme o valor do imposto. "
"O pagamento é feito nas agências credenciadas indicadas na própria guia de recolhimento, incluindo a Agência Lotérica de Balneário Gaivota. "
"O atendimento presencial é na Prefeitura, Avenida Guanabara, 452, bairro Turimar, para informações e retirada de boleto. "
"Pela internet, o acesso é no site oficial da Prefeitura, na opção Meu I P T U. "
"Informações pelos telefones: 48, 3583-1408 e 48, 3583-1443, e pelo WhatsApp 48, 7602-8158. "
"Por Jorge Pimentel, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."
)
bruto=Path("/tmp/iptu-v4-bruto.mp3"); saida=BASE/"audios"/f"{SLUG}-v4.mp3"
x=subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR","--voice","avocado_v2:vdc_5723_pt_br_2324b424"],input=texto_audio.encode(),capture_output=True)
print("tts",x.returncode,x.stdout[:200],x.stderr[:300]); assert x.returncode==0 and bruto.exists()
x=subprocess.run(["python3",str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"),str(bruto),str(saida)],capture_output=True,text=True)
print("prefixo",x.returncode,x.stdout[-300:],x.stderr[-300:]); assert x.returncode==0 and saida.exists()
# duração home-audio
out=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(saida)],capture_output=True,text=True)
dur=float(out.stdout.strip()); print("duracao",dur)
ha=json.loads((BASE/"home-audio.json").read_text(encoding="utf-8"))
ha[SLUG]={"seconds":round(dur,3),"src":f"/audios/{SLUG}-v4.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(ha,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("audio ok",saida.stat().st_size)
