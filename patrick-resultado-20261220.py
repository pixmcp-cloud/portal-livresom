#!/usr/bin/env python3
"""Atualiza a matéria do Franco com o resultado: Patrick Teixeira nocauteia Binho de Jesus (20/12/2026). Mesma URL."""
import html as H, importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / ".gerar-portal-remoto-tmp.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_ESPORTE = "avocado_v2:vdc_13210_pt_br"
SLUG = "patrick-teixeira-sombrio-volta-ringue-domingo-binho-de-jesus-mercadao-sp"

def audio(slug, titulo, corpo, voz, sufixo="-v2"):
    nome = slug + sufixo + ".mp3"; mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return nome
    bruto = mp3.with_name(".bruto-" + nome)
    texto = titulo + ". " + " ".join(corpo).replace("⏳ ", "")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200])
    assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, "voz divergente: " + x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size); return nome

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = next(d for d in dados if d["slug"] == SLUG)

update = ("Atualização — 20/12/2026, 22h53: Patrick Teixeira, de Sombrio, venceu Carmelito “Binho” de Jesus por nocaute aos 2min17s do terceiro round, na luta principal do FMS Fight Night 13, neste domingo (20), no Mercadão de São Paulo, segundo a cobertura do Globo Esporte, com imagens do Canal Combate. O ex-campeão mundial da WBO dominou o combate desde o primeiro round, controlando a distância e o volume de golpes; no terceiro, encurralou Binho, castigou a linha de cintura e, restando 45 segundos para o fim do round, o adversário sentiu a sequência, se dobrou e o árbitro encerrou a luta. Com a vitória, Patrick chegou a 37 vitórias e cinco derrotas na carreira, com 28 triunfos por nocaute, e sinalizou aceitar uma luta com Esquiva Falcão, medalha de prata nos Jogos Olímpicos. A matéria original, publicada na manhã deste domingo, segue abaixo.")
if not art["corpo"][0].startswith("Atualização — 20/12/2026, 22h53"):
    art["corpo"] = [update] + [c for c in art["corpo"] if not c.startswith("⏳ Validade")]
art["titulo"] = "Patrick Teixeira, de Sombrio, nocauteia Binho de Jesus no 3º round e vence a luta principal em São Paulo"
art["subtitulo"] = "Ex-campeão mundial da WBO encerrou o combate aos 2min17s do terceiro round, no Mercadão, e chegou a 37 vitórias na carreira"
art["resumo"] = "Patrick Teixeira, de Sombrio, nocauteou Carmelito “Binho” de Jesus aos 2min17s do 3º round neste domingo (20), no Mercadão de São Paulo, na luta principal do FMS Fight Night 13"
art["label"] = "Esporte · Sombrio · 20/12, 11:35 · atualizado 20/12, 22:53"
art["fonte_nome"] = "Fight Music Show e Globo Esporte"
art["audio"] = audio(SLUG, art["titulo"], art["corpo"], VOZ_ESPORTE)

(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

CSS = """<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}.pl-servico-card{background:linear-gradient(145deg,#0b3d91,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}.pl-servico-card b{display:block;font-size:1.35rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>"""
def grupo(tit, cards):
    return f'<h2 class="pl-servico-titulo">{H.escape(tit)}</h2><div class="pl-servico-cards">' + "".join(
        f'<div class="pl-servico-card"><b>{H.escape(b)}</b><span>{H.escape(s)}</span></div>' for b, s in cards) + "</div>"

cards = CSS + grupo("🥊 FMS Fight Night 13 — luta principal, neste domingo (20)", [
 ("🏆 Patrick Teixeira venceu", "Nocaute sobre Carmelito “Binho” de Jesus"),
 ("⏱️ 2min17s do 3º round", "Binho sentiu a sequência na linha de cintura e o árbitro encerrou a luta"),
 ("📍 Mercadão de São Paulo", "Luta principal do FMS Fight Night 13, do Fight Music Show"),
 ("📺 Combate e Globoplay", "Transmissão do evento neste domingo"),
 ("37 vitórias e 5 derrotas", "28 triunfos por nocaute na carreira do sombriense"),
 ("👀 Próximo passo", "Patrick sinalizou aceitar uma luta com Esquiva Falcão")])

pagina = gp.render_artigo(art, dados)
assert pagina.count('name="portal:audio"') == 1, SLUG
idx = pagina.find("</p>", pagina.find(art["corpo"][0][:40])); assert idx > 0
pagina = pagina[:idx+4] + cards + pagina[idx+4:]
(BASE / "noticias" / (SLUG + ".html")).write_text(pagina, encoding="utf-8")
print("pagina ok", len(pagina))
print("OK")
