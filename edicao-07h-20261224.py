#!/usr/bin/env python3
"""Edição 07h quinta 24/12/2026 — atualização da matéria do tempo na mesma
URL (item 738 da coleta das 06:21: lista nominal do aviso amarelo de
tempestade do INMET inclui Sombrio e Balneário Gaivota, válido hoje até
23h59). Item 739 (Criciúma) segue apurar/guardar pela cota de 10%.
Sem matéria nova nesta hora."""
import importlib.util, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
VOZ_CLIMA = "avocado_v2:vdc_5723"  # Solemn Pillar
SLUG = "defesa-civil-aviso-temporais-sexta-sabado-sombrio-gaivota-35-graus"

def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    tts_texto = (texto.replace("Maikon", "Máikon")
                 .replace("do INMET", "do Instituto Nacional de Meteorologia, I N M E T", 1)
                 .replace("INMET", "I N M E T"))
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=tts_texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:200]); assert x.returncode == 0 and bruto.exists(), x.stderr[:400]
    assert voz in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", nome, mp3.stat().st_size)

def travas(pagina, slug):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2"):
        assert marca not in pagina, (slug, marca)
    assert pagina.count('name="portal:audio"') == 1, slug
    print("travas zeradas:", slug)

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
tempo = next(d for d in dados if d["slug"] == SLUG)
bloco = ("Atualização — 24/12/2026 hr07:00: Sombrio e Balneário Gaivota estão na lista de municípios do "
 "aviso amarelo (perigo potencial) de tempestade do INMET válido para esta quinta-feira (24), véspera de "
 "Natal, até as 23h59. O aviso foi publicado na segunda-feira (21), às 21h, e vale desde quarta-feira "
 "(23); são 1.395 municípios na área do aviso em sete estados. Os riscos potenciais são chuva de 20 a 30 "
 "milímetros por hora ou até 50 milímetros no dia, ventos de 40 a 60 quilômetros por hora e queda de "
 "granizo, com baixo risco de corte de energia, queda de galhos de árvores e alagamentos. O aviso amarelo "
 "de hoje se soma ao calor forte previsto pela Defesa Civil de Santa Catarina para esta quinta (24) e para "
 "o Natal (25), com máximas de 36°C a 39°C podendo passar de 40°C no Litoral, e ao aviso laranja (perigo) "
 "de tempestade do INMET para o sábado (26), das 0h às 23h59, também incluindo Sombrio e Balneário "
 "Gaivota. A orientação para hoje é não se abrigar debaixo de árvores em caso de rajadas de vento, evitar "
 "aparelhos eletrônicos ligados à tomada e manter a hidratação no calor. Em emergência, ligue 199, da "
 "Defesa Civil, ou 193, dos Bombeiros; para receber alertas por SMS da Defesa Civil, envie o CEP para 40199.")
if not any(p.startswith("Atualização — 24/12/2026 hr07:00") for p in tempo["corpo"]):
    tempo["corpo"][0] = ("⏳ Validade deste alerta: aviso amarelo (perigo potencial) de tempestade do INMET "
     "nesta quinta (24), véspera de Natal, até as 23h59, incluindo Sombrio e Balneário Gaivota; calor forte "
     "nesta quinta (24) e no Natal (25), com máximas de 36°C a 39°C podendo passar de 40°C no Litoral, "
     "segundo a Defesa Civil de Santa Catarina (previsão nº 358/2026, de 24/12 às 5h); frente fria e tempo "
     "instável no sábado (26), com aviso laranja (perigo) de tempestade do INMET no sábado, das 0h às "
     "23h59. Depois disso, considere encerrado e confira a atualização mais recente.")
    tempo["corpo"].insert(1, bloco)
    tempo["label"] = "Clima · Sombrio e Balneário Gaivota · 24/12, 07:00"
    tempo["fonte_nome"] = ("Defesa Civil de Santa Catarina, previsão nº 358/2026 de 24/12/2026 às 5h; "
                           "INMET, aviso amarelo de tempestade válido até 24/12 às 23h59 e aviso laranja "
                           "de sábado (26); MET Norway")
    if not any(f.get("slug_curto") == "TEMPO2026-02" for f in tempo.get("fontes", [])):
        tempo["fontes"] = tempo.get("fontes", []) + [
            {"titulo": "INMET — aviso amarelo de tempestade válido até 24/12/2026 às 23h59",
             "slug_curto": "TEMPO2026-02"}]
    tempo["audio"] = tempo["slug"] + "-v22.mp3"
    audio(tempo["audio"], tempo["titulo"] + ". " + tempo["corpo"][0] + " " + bloco +
          " Por Maikon Cristian — Portal LivreSom, com informações da Defesa Civil de Santa Catarina e do "
          "INMET. Narração: repórter do Portal LivreSom.", VOZ_CLIMA)
print("tempo atualizado, audio", tempo["audio"])

pagina = gp.render_artigo(tempo, dados)
pagina = re.sub(r'("dateModified": ")[^"]+', r"\g<1>2026-12-24T07:00:00-03:00", pagina, count=1)
travas(pagina, SLUG)
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina tempo", len(pagina))
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados), [d["slug"] for d in dados[:3]])
