#!/usr/bin/env python3
"""Virada do horóscopo 27/12 (reaproveita áudios/vídeos gerados ontem) +
áudios de amanhã, 28/12/2026, voz Homespun Basket (avocado_v2:myrtle)."""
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
    for tentativa in range(3):
        x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                            "--text-stdin", "--language", "pt_BR",
                            "--voice", "avocado_v2:myrtle"],
                           input=texto, capture_output=True, text=True, timeout=900)
        print(x.stdout.strip()[:300], flush=True)
        if x.returncode == 0 and bruto.exists():
            break
        print("falha tts", mp3.name, tentativa, x.stderr[:200], flush=True)
        bruto.unlink(missing_ok=True)
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert "myrtle" in x.stdout, x.stdout[:300]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink(); print("audio", mp3, mp3.stat().st_size, flush=True)

amanha = json.loads((BASE / "horoscopo-amanha.json").read_text(encoding="utf-8"))
assert amanha["data"] == "2026-12-28"
pasta = BASE / "audios/horoscopo/2026-12-28"; pasta.mkdir(parents=True, exist_ok=True)
def tarefa(s):
    partes = [f"Horóscopo do Portal LivreSom para segunda-feira, 28 de dezembro de 2026. {s['nome']}, de {s['datas']}. {s['abertura']}"]
    for t in s["topicos"]:
        partes.append(f"{t['rotulo']}: {t['texto']}")
    partes.append(f"Cor do dia: {s['cor']}. Número da sorte: {s['numero_sorte']}. Bicho do dia: {s['bicho']}.")
    partes.append("Narração: Madame Astra, taróloga do Portal LivreSom.")
    mp3 = pasta / f"{s['slug']}.mp3"
    audio(mp3, " ".join(partes))
    return s["slug"], {"src": f"/audios/horoscopo/2026-12-28/{s['slug']}.mp3", "seconds": dur(mp3)}

signs = dict(tarefa(s) for s in amanha["signos"])

atual = json.loads((BASE / "horoscopo-audio.json").read_text(encoding="utf-8"))
assert atual["edition"] == "2026-12-26" and atual["amanha"]["edition"] == "2026-12-27", atual["edition"]
novo = {"edition": "2026-12-27", "signs": atual["amanha"]["signs"],
        "amanha": {"edition": "2026-12-28", "signs": signs}}
(BASE / "horoscopo-audio.json").write_text(
    json.dumps(novo, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("horoscopo-audio.json virado: hoje 2026-12-27, amanha 2026-12-28")
