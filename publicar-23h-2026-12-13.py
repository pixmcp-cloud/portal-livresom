#!/usr/bin/env python3
"""Edição 23h 13/12/2026: Polícia Civil de Araranguá alerta para golpe com
clonagem de voz por IA — item 167 da coleta, fonte Vitrine do Sul (alerta da
Polícia Civil, 08/12/2026) conferida na página. Voz Polícia: Stalwart Gong.
Também remove da agenda os 4 cards de 13/12 já encerrados (validade)."""
import importlib.util, json, re, subprocess
from pathlib import Path
BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)
artigos, site = gp.carregar()
alpha = artigos[0]
assert alpha["slug"].startswith("telemensagem-alpha") and alpha.get("fixado") is True
for a in artigos: a["destaque"] = False
alpha["destaque"] = True; alpha["ordem"] = 99
by = {a["slug"]: a for a in artigos}

slug = "policia-civil-ararangua-alerta-golpe-voz-clonada-inteligencia-artificial"
titulo = ("Polícia Civil de Araranguá alerta para golpe com voz clonada por "
          "inteligência artificial")
sub = ("Criminosos imitam a voz de familiares em áudios que simulam acidentes e "
       "emergências para pedir dinheiro com urgência; orientação é confirmar por outro canal")
rec = {"slug": slug, "titulo": titulo, "subtitulo": sub,
 "cidade": "Araranguá", "cidade_key": "ararangua",
 "categoria": "Polícia", "categoria_key": "policia",
 "data": "2026-12-13", "hora": "23:00", "resumo": sub[:160],
 "imagem": "golpe-voz-clonada-ia-policia-civil-ararangua.webp", "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "corpo": [
  "A Polícia Civil de Araranguá emitiu um alerta sobre um golpe que usa inteligência artificial para imitar vozes conhecidas. Criminosos enviam áudios a familiares e amigos das vítimas simulando acidentes ou outras emergências, com pedidos de dinheiro feitos com urgência. O contato inicial, segundo a polícia, pode vir de ligações de números desconhecidos.",
  "A orientação é desconfiar de qualquer pedido de dinheiro ou de segredo recebido por áudio ou mensagem, mesmo quando a voz parece ser de um parente próximo. Antes de pagar qualquer valor, a recomendação é confirmar a situação por outro meio de contato — ligando para o número já conhecido da pessoa ou falando com outro familiar.",
  "A Polícia Civil também recomenda não compartilhar dados pessoais, códigos de verificação ou senhas, e manter ativada a verificação em duas etapas do WhatsApp, que dificulta o sequestro da conta usada para aplicar o golpe.",
  "Quem já fez um pagamento ou transferência deve avisar o banco imediatamente, guardar os registros das ligações, mensagens e comprovantes e registrar boletim de ocorrência em uma delegacia ou pela Delegacia Virtual de Santa Catarina. O alerta foi divulgado pela Polícia Civil de Araranguá e vale para toda a região da AMESC: na dúvida, pare, confirme por outro canal e só depois tome qualquer decisão.",
  "Por Maikon Cristian — Portal LivreSom, com informações da Polícia Civil de Araranguá, via Vitrine do Sul. Narração: repórter do Portal LivreSom."],
 "fonte_nome": "Vitrine do Sul (alerta da Polícia Civil de Araranguá)",
 "fonte_url": "https://www.vitrinedosul.com.br/noticia/5661/policia-civil-de-ararangua-alerta-para-golpe-com-clonagem-de-voz-por-ia-cn-48995",
 "destaque": False, "secao": "grid", "ordem": 96,
 "img_alt": "Homem idoso preocupado segurando celular junto ao ouvido em casa",
 "cidades_keys": ["ararangua"],
 "label": "Polícia · Araranguá · 13/12, 23:00",
 "data_cat": "", "data_city": ""}

assert slug not in by
artigos = [alpha, rec] + artigos[1:]
gp.NOTICIAS_JSON.write_text(json.dumps(artigos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("registros", len(artigos))
home = json.loads((BASE / "home-audio.json").read_text(encoding="utf-8"))

def narrar(rec_, voz, trocas):
    slug_ = rec_["slug"]
    texto = (rec_["titulo"] + ". " + " ".join(rec_["corpo"])).replace("Maikon", "Máikon")
    for k, v in trocas: texto = texto.replace(k, v)
    bruto = BASE / "audios" / f".bruto-{slug_}.mp3"
    destino = BASE / "audios" / f"{slug_}.mp3"
    assert not destino.exists(), destino
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", voz],
                       input=texto, capture_output=True, text=True, timeout=600)
    print("TTS", slug_, x.returncode, x.stderr[:200], flush=True)
    assert x.returncode == 0 and bruto.exists()
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(destino)], capture_output=True, text=True, timeout=300)
    print(y.stdout.strip(), y.stderr[:200], flush=True); assert y.returncode == 0
    bruto.unlink()
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(destino)],
                               capture_output=True, text=True).stdout)
    home[slug_] = {"seconds": round(dur, 2), "src": f"/audios/{slug_}.mp3"}
    html = gp.render_artigo(rec_, artigos)
    assert html.count('name="portal:audio"') == 1 and f"{slug_}.mp3" in html
    (BASE / "noticias" / f"{slug_}.html").write_text(html, encoding="utf-8")
    print(destino.name, destino.stat().st_size, round(dur, 2), flush=True)

narrar(rec, "avocado_v2:vdc_5723_pt_br_2324b424", [("AMESC", "Amesc")])

(BASE / "home-audio.json").write_text(json.dumps(home, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
(BASE / "sitemap.xml").write_text(gp.render_sitemap(artigos), encoding="utf-8")
(BASE / "sitemap-news.xml").write_text(gp.render_sitemap_news(artigos), encoding="utf-8")

# Agenda: remover cards de 13/12/2026 já encerrados (REGRA-VALIDADE)
agenda = (BASE / "agenda.html").read_text(encoding="utf-8")
novo, n = re.subn(r'<div class="pl-card" data-validade-ate="2026-12-13">.*?</div>\n?', "", agenda, flags=re.S)
print("agenda cards 13/12 removidos:", n)
assert n == 4
(BASE / "agenda.html").write_text(novo, encoding="utf-8")
print("CONCLUIDO")
