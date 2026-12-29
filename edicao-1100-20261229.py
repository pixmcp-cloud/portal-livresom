import json, subprocess, sys
from pathlib import Path
BASE = Path.home()/"workspace/portal-livresom"
SLUG = "balneario-gaivota-garota-verao-93-fm-desfile-30-dezembro-transmissao-gaiva-tv"
UPD = ("Atualização — 29/12/2026 hr11:00: amanhã, quarta-feira (30), Balneário Gaivota escolhe a Garota Verão 93 FM, "
       "com acompanhamento ao vivo no YouTube da Gaiva TV e show da Banda Plano B depois da escolha, segundo a Gaiva TV. "
       "O local e o horário do desfile seguem a confirmar com a organização, assim como a gratuidade para o público; "
       "o Portal LivreSom atualiza esta matéria assim que a organização divulgar esses dados.")
# noticias.json
cat = json.loads((BASE/"noticias.json").read_text())
assert cat[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
for it in cat:
    if it["slug"] == SLUG:
        assert not any("Banda Plano B" in p for p in it["corpo"]), "ja atualizado"
        it["subtitulo"] = "Escolha da Garota Verão 93 FM é amanhã (30), com transmissão ao vivo da Gaiva TV e show da Banda Plano B depois; local e horário a confirmar"
        it["resumo"] = "Garota Verão 93 FM em Balneário Gaivota é amanhã (30): transmissão ao vivo da Gaiva TV e show da Banda Plano B depois da escolha; local e horário a confirmar"
        it["fonte_nome"] = "Garota Verão 93 FM e Gaiva TV (22 e 29/12/2026)"
        it["audio"] = SLUG + "-v2.mp3"
        corpo = [p.replace("terça-feira, 30 de dezembro de 2026", "quarta-feira, 30 de dezembro de 2026") for p in it["corpo"]]
        # insere atualização após os cards (primeiro parágrafo do corpo é o texto; cards ficam no HTML)
        it["corpo"] = [UPD] + corpo
        break
else:
    raise SystemExit("slug nao encontrado")
(BASE/"noticias.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
# HTML
p = BASE/"noticias"/(SLUG+".html"); h = p.read_text()
assert "Banda Plano B" not in h
h = h.replace("Concurso de verão da Gaivota será transmitido ao vivo pelos canais da Gaiva TV; horário e local do desfile serão confirmados pela organização",
              "Escolha da Garota Verão 93 FM é amanhã (30), com transmissão ao vivo da Gaiva TV e show da Banda Plano B depois; local e horário a confirmar")
h = h.replace('"dateModified": "2026-12-22T18:00:00-03:00"', '"dateModified": "2026-12-29T11:00:00-03:00"')
h = h.replace(f'/audios/{SLUG}.mp3', f'/audios/{SLUG}-v2.mp3')
h = h.replace('<div class="pl-servico-card"><b>⏰ Horário</b><span>Será divulgado pela organização do concurso</span></div></div>',
              '<div class="pl-servico-card"><b>⏰ Horário</b><span>Será divulgado pela organização do concurso</span></div>'
              '<div class="pl-servico-card"><b>🎸 Banda Plano B</b><span>Show depois da escolha, segundo a Gaiva TV</span></div></div>')
h = h.replace("</div><p>Balneário Gaivota já tem data", f"</div><p>{UPD}</p>\n        <p>Balneário Gaivota já tem data")
h = h.replace("Quando: terça-feira, 30 de dezembro de 2026", "Quando: quarta-feira, 30 de dezembro de 2026")
h = h.replace("Fonte: Garota Verão 93 FM e Gaiva TV (22/12/2026)", "Fonte: Garota Verão 93 FM e Gaiva TV (22 e 29/12/2026)")
h = h.replace("<figcaption>Ginásio poliesportivo escolar com quadra demarcada e arquibancada. Imagem ilustrativa</figcaption>",
              "<figcaption>Passarela de verão ao entardecer em praia do sul catarinense. Imagem ilustrativa</figcaption>")
for bad in ["Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar", "&lt;style", "&lt;div", "&lt;h2"]:
    assert bad not in h, bad
assert h.count('name="portal:audio"') == 1
p.write_text(h)
# sitemap lastmod
s = BASE/"sitemap.xml"; t = s.read_text()
t = t.replace(f"<loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n    <lastmod>2026-12-22</lastmod>",
              f"<loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n    <lastmod>2026-12-29</lastmod>")
s.write_text(t)
# áudio: só o fato novo
bruto = Path("/tmp/garota-verao-v2-bruto.mp3"); mp3 = BASE/"audios"/(SLUG+"-v2.mp3")
texto = ("Atualização do Portal LivreSom. Amanhã, quarta-feira, dia 30 de dezembro, Balneário Gaivota escolhe a Garota Verão 93 FM, "
         "com acompanhamento ao vivo no YouTube da Gaiva TV e show da Banda Plano B depois da escolha, segundo a Gaiva TV. "
         "O local e o horário do desfile seguem a confirmar com a organização. "
         "Narração: repórter do Portal LivreSom.")
x = subprocess.run(["/opt/hatch/bin/tts","speak","--output",str(bruto),"--text-stdin","--language","pt_BR",
                    "--voice","avocado_v2:vdc_5723_pt_br_2324b424"],
                   input=texto.encode(), capture_output=True)
print("tts", x.stdout.decode()[:400], x.stderr.decode()[:200]); assert x.returncode == 0 and bruto.exists()
y = subprocess.run(["python3", str(Path.home()/"workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                   capture_output=True, text=True)
print(y.stdout, y.stderr); assert y.returncode == 0 and mp3.exists()
dur = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",str(mp3)]))
vol = subprocess.run(["ffmpeg","-i",str(mp3),"-af","volumedetect","-f","null","-"], capture_output=True, text=True).stderr
print("dur", dur, [l for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
ha = json.loads((BASE/"home-audio.json").read_text())
ha[SLUG] = {"seconds": round(dur,2), "src": f"/audios/{SLUG}-v2.mp3"}
(BASE/"home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n")
print("OK", mp3.stat().st_size)
