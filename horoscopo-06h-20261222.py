#!/usr/bin/env python3
"""Virada do horóscopo 22/12 (reaproveita áudios/vídeos gerados ontem) +
áudios de amanhã, 23/12/2026, voz Homespun Basket (avocado_v2:myrtle)."""
import json, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent

def dur(mp3):
    x = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(mp3)], capture_output=True, text=True)
    return round(float(x.stdout.strip()), 2)

def audio(mp3, texto):
    if mp3.exists():
        print("existe", mp3.name); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR",
                        "--voice", "avocado_v2:myrtle"],
                       input=texto, capture_output=True, text=True, timeout=900)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert "myrtle" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3, mp3.stat().st_size)

amanha = json.loads((BASE / "horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"] == "2026-12-23"
pasta = BASE / "audios/horoscopo/2026-12-23"; pasta.mkdir(parents=True, exist_ok=True)
signs = {}
for s in amanha["signos"]:
    partes = [f"Horóscopo do Portal LivreSom para quarta-feira, 23 de dezembro de 2026. {s['nome']}, de {s['datas']}. {s['abertura']}"]
    for t in s["topicos"]:
        partes.append(f"{t['rotulo']}: {t['texto']}")
    partes.append(f"Cor do dia: {s['cor']}. Número da sorte: {s['numero_sorte']}. Bicho do dia: {s['bicho']}.")
    partes.append("Narração: Madame Astra, taróloga do Portal LivreSom.")
    mp3 = pasta / f"{s['slug']}.mp3"
    audio(mp3, " ".join(partes))
    signs[s["slug"]] = {"src": f"/audios/horoscopo/2026-12-23/{s['slug']}.mp3", "seconds": dur(mp3)}

atual = json.loads((BASE / "horoscopo-audio.json").read_text(encoding="utf-8"))
# virada inicial (amanha=22) ou regeração dos áudios de 23 já virado
signs_hoje = atual["amanha"]["signs"] if atual["amanha"]["edition"] == "2026-12-22" else atual["signs"]
assert atual["edition"] in ("2026-12-21", "2026-12-22")
novo = {"edition": "2026-12-22", "signs": signs_hoje,
        "amanha": {"edition": "2026-12-23", "signs": signs}}
(BASE / "horoscopo-audio.json").write_text(
    json.dumps(novo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("horoscopo-audio.json virado: hoje 2026-12-22, amanha 2026-12-23")
