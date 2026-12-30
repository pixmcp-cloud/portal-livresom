#!/usr/bin/env python3
"""Edição 14h 30/12/2026 — executa o coletor 13:21, sem revarrer.
1021 tempo INMET laranja/amarelo (atualizar mesma URL); 1020 Gaivota animais
segue apurar (sem confirmação oficial); 1022 é Tubarão, fora dos 17, ignorar."""
import json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
CSS = ('<style>.pl-servico-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin:14px 0 20px}'
 '.pl-servico-card{background:linear-gradient(145deg,#0a2a5e,#COR);border-radius:16px;padding:16px;color:#fff;box-shadow:0 8px 22px rgba(10,42,94,.25)}'
 '.pl-servico-card b{display:block;font-size:1.3rem;line-height:1.15;color:#ffd23f;margin-bottom:6px}'
 '.pl-servico-card span{font-size:.98rem;line-height:1.45}.pl-servico-titulo{font-size:1.25rem;margin:22px 0 4px}'
 '@media(max-width:640px){.pl-servico-cards{grid-template-columns:1fr}}</style>')
def cards(titulo, lista, cor="9a3412"):
    return CSS.replace("COR", cor) + f'<h2 class="pl-servico-titulo">{titulo}</h2><div class="pl-servico-cards">' + ''.join(
        f'<div class="pl-servico-card"><b>{t}</b><span>' + '<br>'.join(l) + '</span></div>' for t, l in lista) + '</div>'
def audio(nome, texto, voz):
    mp3 = BASE / "audios" / nome
    if mp3.exists():
        print("audio existe", nome); return
    bruto = mp3.with_name(".bruto-" + mp3.name)
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto), "--text-stdin",
                        "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", nome, x.stdout[:300]); assert x.returncode == 0 and bruto.exists(), x.stderr[:500]
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"), str(bruto), str(mp3)],
                       capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]; bruto.unlink(); print("audio", nome, mp3.stat().st_size)
def dur(mp3):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                         capture_output=True, text=True)
    vol = subprocess.run(["ffmpeg", "-i", str(mp3), "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    print(mp3.name, [l.strip() for l in vol.splitlines() if "mean_volume" in l or "max_volume" in l])
    return round(float(out.stdout.strip()), 3)
def travas(pagina):
    for marca in ("Ouça esta notícia", "Usar leitura do aparelho", "Recomeçar",
                  "&lt;style", "&lt;div", "&lt;h2", "inteligência artificial"):
        assert marca not in pagina, marca
    assert pagina.count('name="portal:audio"') == 1

dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert len(dados) == 647, len(dados)
slug = "sombrio-balneario-gaivota-calor-39-graus-quarta-30-virada-ano-tempo"
item = next(d for d in dados if d["slug"] == slug)
UPD = ("Atualização — 30/12/2026 hr14:00: o Instituto Nacional de Meteorologia (INMET) mantém nesta quarta-feira (30) "
 "dois avisos de tempestade com severidades diferentes na região, ambos válidos até as 23h59 de hoje. O alerta laranja "
 "(perigo), em vigor desde as 9h05, inclui sete cidades da cobertura do Portal — Jacinto Machado, Morro Grande, Passo de "
 "Torres, Praia Grande, São João do Sul, Timbé do Sul e Turvo — entre os 26 municípios catarinenses do aviso, com chuva "
 "de 30 a 60 milímetros por hora, acumulados de 50 a 100 milímetros no dia, rajadas de vento de 60 a 100 quilômetros por "
 "hora e queda de granizo. Já Sombrio e Balneário Gaivota seguem no alerta amarelo (perigo potencial), das 9h às 23h59, "
 "com chuva de 20 a 30 milímetros por hora ou até 50 milímetros no dia, vento de 40 a 60 quilômetros por hora e "
 "possibilidade de granizo. Ou seja: o risco maior nesta tarde e noite está nas sete cidades do laranja; em Sombrio e na "
 "Gaivota o aviso vigente é o amarelo, somado ao calor de 38°C a 40°C e aos temporais da tarde até a madrugada de quinta "
 "(31) já informados pela Defesa Civil de Santa Catarina. ⏳ Validade dos avisos do INMET: até as 23h59 desta quarta-feira "
 "(30/12/2026); depois disso, considere encerrados e confira a atualização mais recente. Em rajadas de vento, não se "
 "abrigue debaixo de árvores nem perto de fiação caída e não atravesse áreas alagadas. Em emergência, Defesa Civil pelo "
 "199 e Bombeiros pelo 193.")
assert UPD[:40] not in " ".join(item["corpo"])
item["corpo"] = [UPD] + item["corpo"]
item["subtitulo"] = ("INMET mantém alerta laranja de tempestade até as 23h59 de hoje (30) em Jacinto Machado, Morro Grande, "
 "Passo de Torres, Praia Grande, São João do Sul, Timbé do Sul e Turvo; Sombrio e Balneário Gaivota seguem no amarelo, "
 "com calor de até 40°C")
item["resumo"] = ("Alerta laranja do INMET até as 23h59 de hoje (30) em 7 cidades da AMESC, com chuva forte, vento de até "
 "100 km/h e granizo; Sombrio e Balneário Gaivota estão no amarelo")
item["label"] = re.sub(r"atualizado às [^·]+de \d\d/\d\d", "atualizado às 14:00 de 30/12", item["label"])
for k in ["jacinto-machado", "morro-grande", "passo-de-torres", "praia-grande",
          "sao-joao-do-sul", "timbe-do-sul", "turvo"]:
    if k not in item["cidades_keys"]:
        item["cidades_keys"].append(k)
audio_antigo = item["audio"]
item["audio"] = slug + "-v12.mp3"
fontes = [
 {"titulo": "INMET — alerta laranja (perigo) de tempestade para quarta-feira (30), das 9h05 às 23h59, 26 municípios de SC",
  "slug_curto": "TEMPO2026-45",
  "url": "https://clickfato.com/inmet-emite-alerta-laranja-de-tempestades-para-todo-o-rio-grande-do-sul-e-parte-de-santa-catarina-30-12"},
 {"titulo": "INMET — alerta amarelo (perigo potencial) de tempestade para quarta-feira (30), das 9h às 23h59",
  "slug_curto": "TEMPO2026-46",
  "url": "https://radaralerta.com.br/clima/aviso-tempestade-perigo-potencial-ms-pr-rs-sc-30-12-2026-56927/"}]
for f in fontes:
    if f["slug_curto"] not in {x["slug_curto"] for x in item.get("fontes", [])}:
        item.setdefault("fontes", []).append({"titulo": f["titulo"], "slug_curto": f["slug_curto"]})
audio(item["audio"],
 "Atualização do Portal LivreSom. O INMET mantém nesta quarta-feira, dia trinta, dois avisos de tempestade na região, válidos até as vinte e três horas e cinquenta e nove minutos de hoje. "
 "O alerta laranja, de perigo, inclui sete cidades da nossa cobertura: Jacinto Machado, Morro Grande, Passo de Torres, Praia Grande, São João do Sul, Timbé do Sul e Turvo, com chuva de trinta a sessenta milímetros por hora, rajadas de vento de sessenta a cem quilômetros por hora e queda de granizo. "
 "Já Sombrio e Balneário Gaivota seguem no alerta amarelo, de perigo potencial, com chuva de vinte a trinta milímetros por hora, vento de quarenta a sessenta quilômetros por hora e possibilidade de granizo, somado ao calor de até quarenta graus. "
 "Em rajadas de vento, não se abrigue debaixo de árvores nem perto de fiação caída e não atravesse áreas alagadas. Em emergência, Defesa Civil pelo um nove nove e Bombeiros pelo um nove três. "
 "Narração: repórter do Portal LivreSom.", "avocado_v2:vdc_5723")
p = BASE / "noticias" / (slug + ".html"); h = p.read_text(encoding="utf-8")
assert UPD[:40] not in h
h = re.sub(r'"dateModified": "[^"]+"', '"dateModified": "2026-12-30T14:00:00-03:00"', h, count=1)
assert audio_antigo in h
h = h.replace("/audios/" + audio_antigo, "/audios/" + item["audio"])
bloco = cards("⛈️ Alerta laranja do INMET hoje (30) até as 23h59 — veja a sua cidade", [
 ("🟠 Alerta laranja (perigo)", ["Jacinto Machado, Morro Grande,", "Passo de Torres, Praia Grande,", "São João do Sul, Timbé do Sul e Turvo"]),
 ("🌧️ No laranja", ["Chuva de 30 a 60 mm/h", "Acumulado de 50 a 100 mm no dia", "Vento de 60 a 100 km/h e granizo"]),
 ("🟡 Alerta amarelo", ["Sombrio e Balneário Gaivota", "Chuva de 20 a 30 mm/h", "Vento de 40 a 60 km/h e granizo"]),
 ("⏳ Validade", ["Até as 23h59 de hoje,", "quarta-feira (30/12/2026)", "Emergência: 199 e 193"])], cor="9a3412")
ancora = '<div class="artigo-corpo">'; assert ancora in h
h = h.replace(ancora, ancora + "\n        " + bloco + f"<p>{UPD}</p>", 1)
for f in fontes:
    li = (f'<li><span class="pl-fonte-titulo">{f["titulo"]}</span><br>'
          f'<a href="https://fonte.livresom.com/{f["slug_curto"]}" target="_blank" rel="nofollow noopener">fonte.livresom.com/{f["slug_curto"]}</a></li>')
    assert "</ul></section>" in h
    h = h.replace("</ul></section>", li + "</ul></section>", 1)
travas(h); p.write_text(h, encoding="utf-8"); print("atualizada", slug, item["label"])
# atualização vigente logo depois da Alpha fixada
dados.remove(item); dados.insert(1, item)
(BASE / "noticias.json").write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("catalogo", len(dados), "alpha1", dados[0]["slug"], "segunda", dados[1]["slug"])
for f in fontes:
    r = subprocess.run(["python3", "tools/fonte_curta.py", "registrar", f["slug_curto"], f["titulo"], f["url"], slug],
                       cwd=BASE, capture_output=True, text=True)
    print("fonte", f["slug_curto"], r.stdout.strip(), r.stderr.strip()); assert r.returncode == 0
ha = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))
ha[slug] = {"seconds": dur(BASE / "audios" / item["audio"]), "src": f"/audios/{item['audio']}"}
print("home-audio", slug, ha[slug])
(BASE / "home-audio.json").write_text(json.dumps(ha, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
sm = re.sub(r'(<loc>https://portal\.livresom\.com/noticias/' + slug + r'\.html</loc>\s*<lastmod>)[^<]+',
            r'\g<1>2026-12-30', sm)
(BASE / "sitemap.xml").write_text(sm, encoding="utf-8")
print("sitemap ok")
print("OK edicao 14h")
