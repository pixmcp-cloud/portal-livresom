#!/usr/bin/env python3
# Complemento aprovado pelo Maikon 23/12 17h26: seção econômica na matéria IPTU 2027 (Pimentel), mesma URL.
import json, subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
BASE = Path(__file__).resolve().parent
SLUG = "balneario-gaivota-iptu-2027-calendario-cobranca-1-janeiro-desconto-cota-unica"
agora = datetime.now(ZoneInfo("America/Sao_Paulo"))
hora = agora.strftime("%H:%M")
TITULO = "Incentivo fiscal pode impulsionar a economia local"
PARAS = [
 "A política de descontos pode representar também um diferencial competitivo para Balneário Gaivota. Ao reduzir o custo de manutenção de imóveis para quem se enquadra nas condições, o município pode se tornar mais atraente para novos moradores, investidores e empresas interessadas em se instalar na cidade.",
 "A chegada de novos negócios e famílias tende a ampliar a demanda por comércio, serviços, construção civil e empregos, criando condições para o fortalecimento da economia local. A antecipação de receitas pode ainda facilitar o planejamento da gestão municipal.",
 "Esses são possíveis efeitos econômicos da política fiscal, não resultados já comprovados; a expansão efetiva dependerá da infraestrutura, do ambiente empresarial, da arrecadação e de outros fatores.",
]
html_path = BASE / "noticias" / f"{SLUG}.html"
h = html_path.read_text(encoding="utf-8")
assert TITULO not in h, "seção já presente"
assert "Publicidade" in h and "Jorge Pimentel" in h and "IPTU2027-01" in h
ancora = "revitalização dos espaços urbanos e das praias.</p>"
assert h.count(ancora) == 1
bloco = ancora + f'\n        <h2 class="pl-servico-titulo">📈 {TITULO}</h2>' + "".join(f"\n        <p>{p}</p>" for p in PARAS)
h = h.replace(ancora, bloco)
h = h.replace("atualizado 23/12, 16:56", f"atualizado 23/12, {hora}")
h = h.replace('"dateModified": "2026-12-23T16:56:00-03:00"', f'"dateModified": "2026-12-23T{hora}:00-03:00"')
h = h.replace(f"{SLUG}-v4.mp3", f"{SLUG}-v5.mp3")
assert "55%" not in h and "60%" not in h
html_path.write_text(h, encoding="utf-8")

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
rec = [d for d in dados if d["slug"] == SLUG][0]
assert rec["autor"] == "Jorge Pimentel"
i = next(i for i, p in enumerate(rec["corpo"]) if p.startswith("Imposto que rende obras"))
rec["corpo"] = rec["corpo"][:i+1] + [TITULO] + PARAS + rec["corpo"][i+1:]
rec["label"] = f"Serviço · Balneário Gaivota · 23/12, 11:50 · atualizado 23/12, {hora}"
rec["audio"] = f"{SLUG}-v5.mp3"
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("html+json ok", hora)

texto_audio = (
"IPTU 2027 em Balneário Gaivota: 50% de desconto na cota única; cobrança começa em 1º de janeiro. "
"Atenção, contribuinte de Balneário Gaivota: a cobrança do I P T U 2027 começa em 1º de janeiro de 2027 no site oficial da Prefeitura e, presencialmente, em 4 de janeiro de 2027, no setor de Tributos. "
"Nos descontos da parcela única, a cota única tem 50% de desconto para pagamento de 1º a 29 de janeiro de 2027; 40% de desconto de 1º a 26 de fevereiro de 2027; e 30% de desconto de 1º a 26 de março de 2027. "
"As condições ampliadas valem até 29 de janeiro de 2027, conforme a Lei número 1.158, de 2021. "
"Para quem prefere parcelar, há opções escalonadas conforme o valor do imposto. "
f"{TITULO}. " + " ".join(PARAS) + " "
"O pagamento é feito nas agências credenciadas indicadas na própria guia de recolhimento, incluindo a Agência Lotérica de Balneário Gaivota. "
"O atendimento presencial é na Prefeitura, Avenida Guanabara, 452, bairro Turimar, para informações e retirada de boleto. "
"Pela internet, o acesso é no site oficial da Prefeitura, na opção Meu I P T U. "
"Informações pelos telefones: 48, 3583-1408 e 48, 3583-1443, e pelo WhatsApp 48, 7602-8158. "
"Por Jorge Pimentel, Portal LivreSom, com informações da Prefeitura de Balneário Gaivota. Narração: repórter do Portal LivreSom."
)
bruto = Path("/tmp/iptu-v5-bruto.mp3"); saida = BASE / "audios" / f"{SLUG}-v5.mp3"
x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin", "--language", "pt_BR",
                    "--voice", "avocado_v2:vdc_5723_pt_br_2324b424"], input=texto_audio.encode(), capture_output=True)
print("tts", x.returncode, x.stdout[:200], x.stderr[:300]); assert x.returncode == 0 and bruto.exists()
assert b"avocado_v2:vdc_5723_pt_br_2324b424" in x.stdout
x = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(saida)],
                   capture_output=True, text=True)
print("prefixo", x.returncode, x.stdout[-300:], x.stderr[-300:]); assert x.returncode == 0 and saida.exists()
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(saida)],
                     capture_output=True, text=True)
dur = float(out.stdout.strip()); print("duracao", dur)
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[SLUG] = {"seconds": round(dur, 3), "src": f"/audios/{SLUG}-v5.mp3"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("audio ok", saida.stat().st_size)
