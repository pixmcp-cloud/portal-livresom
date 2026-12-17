#!/usr/bin/env python3
"""Atualização 03:35: Trump veta lei dos arquivos Epstein (mesma URL das 01:35)."""
import html as H, json, re, subprocess
from pathlib import Path
BASE = Path.home() / "workspace/portal-livresom"
SLUG = "lei-arquivos-epstein-vira-lei-meia-noite-trump-cogita-veto"
NOVO_TITULO = "Trump veta lei que forçava a divulgação de mais arquivos de Epstein"
NOVO_SUB = "Veto foi anunciado pela galeria de imprensa da Câmara na noite de quarta-feira; texto havia sido aprovado quase por unanimidade no Congresso"
BLOCO = ("Atualização — 17/12/2026, às 03:35: o presidente dos Estados Unidos, Donald Trump, vetou a lei que obrigaria o "
         "Departamento de Justiça a forçar a divulgação de mais registros relacionados ao criminoso sexual condenado Jeffrey Epstein, "
         "informou a galeria de imprensa da Câmara dos Representantes na noite de quarta-feira (16). Com o veto, o texto aprovado "
         "quase por unanimidade pelo Congresso não entra em vigor automaticamente à meia-noite, como ocorreria sem a manifestação do presidente.")
page_path = BASE / "brasil-e-mundo" / f"{SLUG}.html"
html = page_path.read_text(encoding="utf-8")
assert "Atualização — 17/12/2026, às 03:35" not in html
# título/subtítulo na página (title, og, twitter, h1, subtítulo, JSON-LD headline/description)
old_title = re.search(r"<h1>(.*?)</h1>", html, re.S).group(1)
old_sub = re.search(r'<p class="artigo-subtitulo">(.*?)</p>', html, re.S).group(1)
html = html.replace(old_title, H.escape(NOVO_TITULO))
html = html.replace(old_sub, H.escape(NOVO_SUB))
# bloco datado no topo do corpo
html = html.replace('<div class="artigo-corpo">', '<div class="artigo-corpo">\n        <p><strong>' + H.escape(BLOCO) + "</strong></p>", 1)
# áudio novo -v2
html = html.replace(f"/audios/{SLUG}.mp3", f"/audios/{SLUG}-v2.mp3")
page_path.write_text(html, encoding="utf-8")
# brasil-mundo.json
dados = json.loads((BASE / "brasil-mundo.json").read_text(encoding="utf-8"))
for d in dados:
    if d["slug"] == SLUG:
        d["titulo"] = NOVO_TITULO; d["subtitulo"] = NOVO_SUB
        d["audio"] = f"/audios/{SLUG}-v2.mp3"; d["fonte"] = "Reuters, CNN e Câmara dos Representantes dos EUA"
        d["fonte_url"] = "https://www.reuters.com/world/trump-vetoes-legislation-requiring-release-epstein-files-2026-12-17/"
(BASE / "brasil-mundo.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
# card na área
area = (BASE / "brasil-e-mundo.html").read_text(encoding="utf-8")
area = area.replace(H.unescape(old_title), NOVO_TITULO).replace(old_title, H.escape(NOVO_TITULO))
area = area.replace(H.unescape(old_sub), NOVO_SUB).replace(old_sub, H.escape(NOVO_SUB))
(BASE / "brasil-e-mundo.html").write_text(area, encoding="utf-8")
# TTS -v2 com corpo completo atualizado
corpo = re.findall(r'<div class="artigo-corpo">(.*?)</div>', html, re.S)[0]
paras = [H.unescape(re.sub(r"<[^>]+>", "", p)).strip() for p in re.findall(r"<p>(.*?)</p>", corpo, re.S)]
paras = [p for p in paras if p and not p.startswith("Por Maikon Cristian")]
texto = NOVO_TITULO + ". " + " ".join(paras) + " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom."
dst = BASE / "audios" / f"{SLUG}-v2.mp3"; bruto = dst.with_name(".bruto-" + dst.name)
x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                    "--language", "pt_BR", "--voice", "avocado_v2:vd2_suave_cello"],
                   input=texto, capture_output=True, text=True, timeout=900)
print("tts epstein", x.stdout[:300], flush=True)
assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(dst)],
                   capture_output=True, text=True, timeout=300)
assert y.returncode == 0, y.stderr[:400]
bruto.unlink(); print("audio epstein v2", dst.stat().st_size)
