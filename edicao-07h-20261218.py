#!/usr/bin/env python3
"""Edição horária das 07h de 18/12/2026 — Portal LivreSom (feed AMESC).
Matéria nova: Torres recebe R$ 100 mil do Estado para HIV/Aids (item 356 da
coleta, confirmado na Portaria SES 977/2026 e no Governo do RS).
Agenda: remove cards vencidos e entra a agenda de hoje (18/12)."""
import html as H, importlib.util, json, re, subprocess, sys
from pathlib import Path
from PIL import Image

BASE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("gp", BASE / "gerar-portal.py")
gp = importlib.util.module_from_spec(spec); spec.loader.exec_module(gp)

SLUG = "torres-recebe-100-mil-estado-prevencao-tratamento-hiv-aids"
IMG = SLUG + ".webp"
VOZ_SAUDE = "avocado_v2:qvd_03311"  # Peculiar Root

# --- capa foto-realista inédita, 1200x800, <=120 KB ---
src = next((BASE / "capas-raw-0700-20261218").glob("*.webp"))
dst = BASE / "images" / IMG
im = Image.open(src).convert("RGB")
w, h = im.size; alvo = 1200 / 800
if w / h > alvo:
    nw = int(h * alvo); x = (w - nw) // 2; im = im.crop((x, 0, x + nw, h))
else:
    nh = int(w / alvo); y = (h - nh) // 2; im = im.crop((0, y, w, y + nh))
im = im.resize((1200, 800), Image.LANCZOS)
for q in (82, 76, 70, 64, 58, 52, 46):
    im.save(dst, "WEBP", quality=q, method=6)
    if dst.stat().st_size <= 120_000:
        break
print("capa", dst.name, dst.stat().st_size)

artigo = {
 "slug": SLUG,
 "titulo": "Torres receberá R$ 100 mil do Estado para ampliar prevenção, diagnóstico e tratamento do HIV/Aids",
 "subtitulo": "Repasse extraordinário em parcela única, previsto para dezembro, faz parte de investimento de R$ 7,28 milhões em 65 municípios gaúchos prioritários",
 "resumo": "Torres está entre os 65 municípios contemplados com repasse extraordinário do Estado para ações de HIV/Aids e ISTs; valor para a cidade é de R$ 100 mil, com execução em 12 meses",
 "cidade": "Torres", "cidade_key": "torres", "cidades_keys": ["torres"],
 "categoria": "Saúde", "categoria_key": "saude",
 "data": "2026-12-18", "hora": "07:00",
 "imagem": IMG, "img_w": 1200, "img_h": 800,
 "imagem_credito": "Imagem ilustrativa", "imagem_tipo": "ilustrativa",
 "img_alt": "Profissional de saúde de costas, com jaleco branco e luvas azuis, preparando teste rápido em sala de atendimento de unidade de saúde",
 "fonte_nome": "Governo do Rio Grande do Sul e Secretaria Estadual da Saúde (Portaria SES nº 977/2026), com dados do Jornal do Mar",
 "fonte_url": "",
 "destaque": False, "secao": "grid", "ordem": 251,
 "label": "Saúde · Torres · 18/12, 07:00", "data_cat": "", "data_city": "",
 "corpo": [
  "⏳ Validade deste serviço: repasse previsto para dezembro de 2026, com prazo de execução de 12 meses a partir da transferência (Portaria SES nº 977/2026). Depois disso, confira a prestação de contas do município.",
  "Torres receberá R$ 100 mil do governo do Rio Grande do Sul para ampliar e qualificar as ações de prevenção, diagnóstico e assistência às pessoas que vivem com HIV/Aids e outras infecções sexualmente transmissíveis (ISTs). O repasse extraordinário, em parcela única do Fundo Estadual de Saúde ao Fundo Municipal de Saúde, foi autorizado pela Portaria SES nº 977/2026, assinada na segunda-feira (14) pela secretária estadual da Saúde, Arita Bergmann.",
  "Ao todo, o investimento estadual é de R$ 7,28 milhões, distribuídos entre 65 municípios prioritários. Os valores por cidade variam de R$ 50 mil a R$ 180 mil, em cinco faixas definidas pelo número de pessoas vivendo com HIV identificadas no Painel Integrado de Monitoramento do Cuidado do HIV e da Aids, do Ministério da Saúde, com dados de novembro de 2026. Torres, com 606 pessoas identificadas no painel, ficou na faixa de 479 a 719 pessoas, que corresponde ao repasse de R$ 100 mil, segundo o Jornal do Mar.",
  "De acordo com a Secretaria Estadual da Saúde, o objetivo é incentivar os municípios a intensificar o monitoramento e a busca ativa de pessoas que vivem com HIV, mas estão sem tratamento ou interromperam o acompanhamento, fortalecendo o vínculo com os serviços do Sistema Único de Saúde (SUS) e a continuidade do cuidado. No Rio Grande do Sul, das 92.312 pessoas identificadas nos sistemas de informação sobre HIV/Aids, 14.144 — 15,3% — não estavam em terapia antirretroviral, conforme o painel do Ministério da Saúde.",
  "O reforço chega em um momento de avanço no enfrentamento à doença no Estado: segundo o Boletim Epidemiológico de HIV e Aids 2026, do Ministério da Saúde, o coeficiente de mortalidade por Aids no Rio Grande do Sul caiu de 12,2 para 7,8 óbitos por 100 mil habitantes entre 2015 e 2025, redução de 36,1%. A taxa gaúcha, porém, ainda supera a média nacional, de 4,5 óbitos por 100 mil habitantes em 2025 — daí a prioridade de vincular as pessoas diagnosticadas ao cuidado e apoiar a continuidade do tratamento.",
  "A transferência dos recursos está prevista para este mês de dezembro, e a Prefeitura de Torres terá 12 meses, a partir do repasse, para executar o valor nas ações de prevenção, assistência e diagnóstico. O Portal LivreSom atualizará esta matéria assim que a Secretaria Municipal de Saúde de Torres divulgar como o recurso será aplicado na cidade."],
}

# --- áudio: voz Saúde + sino 3s + locução imediata 1,15x ---
mp3 = BASE / "audios" / f"{SLUG}.mp3"
if not mp3.exists():
    bruto = mp3.with_name(".bruto-" + mp3.name)
    texto = (artigo["titulo"] + ". " + " ".join(artigo["corpo"][1:]) +
             " Por Máikon Cristian, Portal LivreSom. Narração: repórter do Portal LivreSom.")
    x = subprocess.run(["/opt/hatch/bin/tts", "speak", "--output", str(bruto),
                        "--text-stdin", "--language", "pt_BR", "--voice", VOZ_SAUDE],
                       input=texto, capture_output=True, text=True, timeout=900)
    print("tts", x.stdout[:300])
    assert x.returncode == 0 and bruto.exists(), (x.returncode, x.stderr[:400])
    assert VOZ_SAUDE in x.stdout, "voz retornada diferente da oficial de Saúde"
    y = subprocess.run(["python3", str(Path.home() / "workspace/scripts/prefixar-sinal-portal.py"),
                        str(bruto), str(mp3)], capture_output=True, text=True, timeout=300)
    assert y.returncode == 0, y.stderr[:400]
    bruto.unlink()
print("audio", mp3.name, mp3.stat().st_size)

# --- noticias.json: Alpha 1º, matéria nova logo depois ---
dados = json.loads((BASE / "noticias.json").read_text(encoding="utf-8"))
assert dados[0]["slug"] == "telemensagem-alpha-homenagem-ao-vivo-criancas-amesc"
assert all(d["slug"] != SLUG for d in dados), "slug já existe"
dados.insert(1, artigo)
(BASE / "noticias.json").write_text(
    json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("noticias.json", len(dados))

# --- página individual (template homologado, identidade via render_artigo) ---
pagina = gp.render_artigo(artigo, dados)
assert pagina.count('name="portal:audio"') == 1
(BASE / "noticias" / f"{SLUG}.html").write_text(pagina, encoding="utf-8")
print("pagina", len(pagina))

# --- sitemaps: inserir entradas sem regenerar o arquivo inteiro ---
sm = (BASE / "sitemap.xml").read_text(encoding="utf-8")
assert SLUG not in sm
entrada = ("  <url>\n"
           f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
           "    <lastmod>2026-12-18</lastmod>\n"
           "    <changefreq>daily</changefreq>\n"
           "    <priority>0.8</priority>\n  </url>\n")
(BASE / "sitemap.xml").write_text(sm.replace("</urlset>", entrada + "</urlset>", 1), encoding="utf-8")

sn = (BASE / "sitemap-news.xml").read_text(encoding="utf-8")
assert SLUG not in sn
entrada_n = ("  <url>\n"
             f"    <loc>https://portal.livresom.com/noticias/{SLUG}.html</loc>\n"
             "    <news:news>\n      <news:publication>\n"
             "        <news:name>Portal LivreSom</news:name>\n"
             "        <news:language>pt</news:language>\n      </news:publication>\n"
             "      <news:publication_date>2026-12-18T07:00:00-03:00</news:publication_date>\n"
             f"      <news:title>{H.escape(artigo['titulo'])}</news:title>\n"
             "      <news:keywords>Torres, Saúde</news:keywords>\n"
             "    </news:news>\n  </url>\n")
marca = '  <url>\n    <loc>https://portal.livresom.com/noticias/bom-dia-amesc-2026-12-18.html</loc>'
assert marca in sn
(BASE / "sitemap-news.xml").write_text(sn.replace(marca, entrada_n + marca, 1), encoding="utf-8")
print("sitemaps ok")

# --- agenda: fora vencidos, dentro hoje (18/12) ---
ag = (BASE / "agenda.html").read_text(encoding="utf-8")
for vencido in ("2026-12-16", "2026-12-17"):
    ag, n = re.subn(r'<div class="pl-card" data-validade-ate="' + vencido + r'">.*?</div>\n?', "", ag)
    print("agenda removidos", vencido, n)
hoje = (
 '<div class="pl-card" data-validade-ate="2026-12-18"><p><span class="pl-data">18/12/2026 (sexta), 10h</span> — '
 '<strong>Entrega da ordem de serviço da reforma geral do CEI Criança Feliz</strong>, da Raizeira, no gabinete da prefeita Gislaine, em Sombrio.</p>'
 '<p class="pl-fonte">Fonte: Prefeitura de Sombrio — <a href="/noticias/sombrio-prefeita-gislaine-entrega-ordem-servico-reforma-cei-crianca-feliz-raizeira.html">matéria do Portal</a></p></div>\n'
 '<div class="pl-card" data-validade-ate="2026-12-18"><p><span class="pl-data">18/12/2026 (sexta), 14h</span> — '
 '<strong>Inauguração do Família Acolhedora</strong> de Balneário Gaivota, no Turimar.</p>'
 '<p class="pl-fonte">Fonte: Prefeitura de Balneário Gaivota — <a href="/noticias/balneario-gaivota-inaugura-familia-acolhedora-sexta-turimar.html">matéria do Portal</a></p></div>\n'
 '<div class="pl-card" data-validade-ate="2026-12-18"><p><span class="pl-data">18/12/2026 (sexta), 19h e 20h</span> — '
 '<strong>Desfile de Natal da Grande Santa Luzia (19h) e entrega da Praça da Resistência Democrática (20h)</strong>, na Santa Luzia, em Criciúma.</p>'
 '<p class="pl-fonte">Fonte: Prefeitura de Criciúma — <a href="/noticias/praca-santa-luzia-criciuma.html">matéria do Portal</a></p></div>\n')
cab = "<h2>📅 Agenda — próximos eventos</h2>\n"
assert cab in ag and "18/12/2026 (sexta), 10h" not in ag
ag = ag.replace(cab, cab + hoje, 1)
ag = ag.replace("Validade conferida em 16/12/2026", "Validade conferida em 18/12/2026")
(BASE / "agenda.html").write_text(ag, encoding="utf-8")
print("agenda ok")
