#!/usr/bin/env python3
"""Edição 13h segunda 28/12/2026 — item 902 da coleta das 12:21:
atualização da matéria do tempo das 12h na mesma URL com o aviso
nº 230/2026 da Defesa Civil SC (temporais isolados 28 a 30/12).
Itens 901/903/904 seguem em apuração, sem publicar."""
import importlib.util, json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
SLUG = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
VOZ_CLIMA = "avocado_v2:vdc_5723"

CARDS_CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#14532d,#0a2a5e);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.25rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.35}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, itens):
    c = CARDS_CSS + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">'
    for b, s in itens:
        c += f'<div class="pl-servico-card"><b>{b}</b><span>{s}</span></div>'
    return c + '</div>'

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
art = next(d for d in dados if d["slug"] == SLUG)
assert "230/2026" not in " ".join(art["corpo"]), "ja atualizado"

atualizacao = ("Atualização — 28/12/2026, às 13h00: a Defesa Civil de Santa Catarina publicou o aviso nº 230/2026, "
 "elaborado às 10h25 desta segunda-feira (28) pelos meteorologistas Pedro Souza e Eduardo Cho-Luck, reforçando os "
 "temporais isolados entre segunda (28) e quarta-feira (30). Segundo o aviso, o risco é moderado nas áreas em amarelo "
 "do mapa e baixo nas áreas em verde para destelhamentos, danos na rede elétrica, queda de galhos e árvores e "
 "alagamentos, com temporais típicos de verão principalmente nas tardes e noites em todas as regiões do estado, "
 "incluindo o sul catarinense. O órgão pede que a população acompanhe os boletins diários, diante das atualizações "
 "constantes dos modelos. Segue vigente também o alerta amarelo de tempestade do INMET até as 23h59 de terça-feira (29). "
 "Em caso de temporal, não fique embaixo de árvores nem perto de fiação caída; para receber alertas por SMS, envie o CEP "
 "para 40199. Emergências: Defesa Civil 199 e Bombeiros 193.")
art["corpo"].insert(2, atualizacao)
art["fontes"].append({"titulo": "Defesa Civil SC — aviso nº 230/2026: temporais isolados de segunda (28) a quarta (30)",
                      "slug_curto": "TEMPO2026-34"})
art["audio"] = SLUG + "-v2.mp3"

# áudio novo só com o fato novo (regra de atualização)
mp3 = BASE / "audios" / art["audio"]
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = ("Atualização do tempo para Sombrio e Balneário Gaivota. " + atualizacao
             .replace("40199", "quatro zero um nove nove").replace("199", "um nove nove")
             .replace("193", "um nove três").replace("230/2026", "duzentos e trinta, de dois mil e vinte e seis")
             + " Narração: repórter do Portal LivreSom.")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_CLIMA],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert "vdc_5723" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3.name, mp3.stat().st_size)

pagina = gp.render_artigo(art, dados)
ancora = "<p>Sombrio e Balneário Gaivota terão"
assert ancora in pagina
pagina = pagina.replace(ancora, cards("🌡️ Calor e virada — Sombrio e Balneário Gaivota", [
   ("⛈️ Temporais até quarta (30)", "Defesa Civil SC, aviso nº 230/2026: risco moderado nas áreas em amarelo e baixo nas verdes"),
   ("Quarta (30): até 39°C", "Epagri/Ciram prevê máximas de 32 a 39 graus; Piter Scheuer indica até 40 no sul"),
   ("Terça (29)", "Muitas nuvens, chuva a qualquer momento e temporais à tarde e à noite"),
   ("Virada (31)", "Predomínio de tempo seco, sem descartar pancadas isoladas"),
   ("⚠️ Alerta amarelo", "INMET: tempestade até as 23h59 de terça (29); SMS com o CEP para 40199"),
 ]) + ancora, 1)
pagina = pagina.replace(f"https://portal.livresom.com/images/{SLUG}.webp",
                        f"https://portal.livresom.com/images/{SLUG}-og.jpg")
for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
              "&lt;style", "&lt;div", "&lt;h2"):
    assert marca not in pagina, marca
assert pagina.count('name="portal:audio"') == 1
assert "230/2026" in pagina and "TEMPO2026-34" in pagina
pagina = pagina.replace('"dateModified": "2026-12-28T12:00:00-03:00"',
                        '"dateModified": "2026-12-28T13:00:00-03:00"')
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
ha[SLUG] = {"seconds": round(float(out.stdout.strip()), 3), "src": f"/audios/{art['audio']}"}
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("home-audio", ha[SLUG])
