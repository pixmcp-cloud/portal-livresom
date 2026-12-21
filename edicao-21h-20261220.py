#!/usr/bin/env python3
"""Edição das 21h de 20/12/2026: desfecho handebol Criciúma (524) + abertura Noite do Panetone Turvo (525), mesmas URLs."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_ESPORTE = "avocado_v2:vdc_13210_pt_br"
VOZ_PADRAO = "avocado_v2:vdc_5723_pt_br_2324b424"

def audio(slug, titulo, corpo, voz, sufixo=""):
    nome = slug + sufixo + ".mp3"; mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return nome
    bruto = mp3.with_name(".bruto-" + nome)
    texto = titulo + ". " + " ".join(corpo).replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", slug, x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz divergente: " + x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size); return nome

HAN = "handebol-feminino-criciuma-semifinal-liga-nacional-pinheiros"
TUR = "turvo-noite-panetone-20-dezembro-salao-paroquial"
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"

han = next(d for d in dados if d["slug"] == HAN)
han_update = ("Atualização — 20/12/2026 hr21:00: o handebol feminino de Criciúma conquistou no sábado (19), na Arena Niterói, no Rio de Janeiro, o bronze inédito da Liga Nacional, ao vencer Cascavel por 26 a 25 na prorrogação, depois do empate em 21 a 21 no tempo normal. Cascavel foi para o intervalo vencendo por 13 a 10, as criciumenses empataram em 19 a 19 a seis minutos do fim e viraram com dois gols seguidos de Andressa, eleita a melhor jogadora da partida, mas Falcão empatou para Cascavel a menos de dez segundos do fim. No tempo extra, Rainnye Rodriges marcou o gol do 26 a 25 e garantiu a primeira medalha de Criciúma na Liga Nacional, segundo o Portal Conexão Sul e o Olimpíada Todo Dia. Na semifinal, na quinta-feira (17), Criciúma havia perdido para o Pinheiros por 25 a 18; na final, o Clube Português venceu o Pinheiros por 28 a 21 e ficou com o título. Em 2026, somando as categorias sub-21 e adulto, o grupo de Criciúma fechou o ano com sete pódios, sendo seis ouros e o bronze da Liga Nacional.")
if not han["corpo"][0].startswith("Atualização — 20/12/2026 hr21:00"):
    han["corpo"] = [han_update] + han["corpo"]
han["titulo"] = "Criciúma vence Cascavel por 26 a 25 na prorrogação e fica com o bronze inédito da Liga Nacional de Handebol"
han["subtitulo"] = "Medalha inédita veio no sábado (19), na Arena Niterói, com gol de Rainnye Rodriges no tempo extra; Andressa foi a melhor jogadora da partida"
han["resumo"] = "O handebol feminino de Criciúma venceu Cascavel por 26 a 25 na prorrogação, no sábado (19), na Arena Niterói, e conquistou o bronze inédito da Liga Nacional"
han["label"] = "Esporte · Criciúma · 11/12, 15:00 · atualizado 20/12, 21:00"
han["audio"] = audio(HAN, han["titulo"], han["corpo"], VOZ_ESPORTE, sufixo="-v2")

tur = next(d for d in dados if d["slug"] == TUR)
tur_update = ("Atualização — 20/12/2026 hr21:00: a Noite do Panetone, encerramento do Turvo Sonhos de Natal 2026, começou na noite deste domingo (20) no Salão Paroquial de Turvo, com abertura da Banda Fanfarra João Colodel, segundo os registros oficiais da Prefeitura de Turvo publicados entre 19h52 e 20h19. A programação anunciada para as 19h50 incluía apresentações culturais, contação de histórias, show dos Sanfoneiros do Sul e o sorteio da campanha Compre Aqui. O Portal LivreSom atualizará esta matéria com o resultado do sorteio assim que a Prefeitura divulgar os ganhadores.")
if not tur["corpo"][0].startswith("Atualização — 20/12/2026 hr21:00"):
    # validade vencida sai do topo: evento é hoje, em andamento
    tur["corpo"] = [tur_update] + [c for c in tur["corpo"] if not c.startswith("⏳ Validade")]
tur["titulo"] = "Turvo encerra o Sonhos de Natal com a Noite do Panetone neste domingo no Salão Paroquial"
tur["subtitulo"] = "Encerramento começou com a Banda Fanfarra João Colodel; programação tem Sanfoneiros do Sul e sorteio da campanha Compre Aqui"
tur["resumo"] = "A Noite do Panetone começou neste domingo (20) no Salão Paroquial de Turvo, encerrando o Sonhos de Natal 2026, com fanfarra, atrações culturais e sorteio do Compre Aqui"
tur["label"] = "Cultura · Turvo · 12/12, 21:00 · atualizado 20/12, 21:00"
tur["audio"] = audio(TUR, tur["titulo"], tur["corpo"], VOZ_PADRAO, sufixo="-v2")

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

CSS = """<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
def grupo(tit, cards):
    return f'<h2 class="pl-servico-titulo">{H.escape(tit)}</h2><div class="pl-servico-cards">' + "".join(
        f'<div class="pl-servico-card"><b>{H.escape(b)}</b><span>{H.escape(s)}</span></div>' for b, s in cards) + "</div>"

cards_han = CSS + grupo("🤾 Liga Nacional de Handebol — Final Four feminino", [
 ("🥉 Bronze inédito", "Criciúma 26 x 25 Cascavel, na prorrogação (21 a 21 no tempo normal)"),
 ("Sábado (19), 15h30", "Disputa do terceiro lugar na Arena Niterói, no Rio de Janeiro"),
 ("Rainnye Rodriges", "Marcou o gol do 26 a 25 no tempo extra"),
 ("Andressa", "Eleita a melhor jogadora da partida"),
 ("Semifinal", "Pinheiros 25 x 18 Criciúma, na quinta-feira (17)"),
 ("Final", "Clube Português 28 x 21 Pinheiros — título do Português")])
cards_tur = CSS + grupo("🎄 Noite do Panetone — Turvo, neste domingo (20)", [
 ("📍 Salão Paroquial", "Encerramento do Turvo Sonhos de Natal 2026"),
 ("🕢 A partir das 19h50", "Abertura com a Banda Fanfarra João Colodel"),
 ("🎭 Atrações", "Apresentações culturais e contação de histórias"),
 ("🪗 Sanfoneiros do Sul", "Show na programação da noite"),
 ("🎁 Compre Aqui", "Sorteio da campanha — ganhadores serão atualizados nesta matéria")])

for art, cards in ((han, cards_han), (tur, cards_tur)):
    pagina = gp.render_artigo(art, dados)
    assert pagina.count('name="portal:audio"') == 1, art["slug"]
    idx = pagina.find("</p>", pagina.find(art["corpo"][0][:40])); assert idx > 0, art["slug"]
    pagina = pagina[:idx+4] + cards + pagina[idx+4:]
    (BASE / "noticias" / (art["slug"] + ".html")).write_text(pagina, encoding="utf-8")
    print("pagina ok", art["slug"], len(pagina))
print("OK")
