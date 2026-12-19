#!/usr/bin/env python3
"""Gera a seção de horóscopo do portal a partir de horoscopo.json.

Visual limpo (referência do Maikon, 19/12/2026): ícone do signo em
círculo, nome, datas, abas HOJE/AMANHÃ, texto nosso e botão
Compartilhar no Status em destaque (horoscopo-audio.js) e Enviar link discreto por signo. Sem widget nem marca de terceiro.

Uso: python3 gerar-horoscopo-html.py [--json horoscopo.json]
     [--amanha horoscopo-amanha.json] [--index horoscopo.html]
"""
import html as htmlmod
import re
import json
import sys
import urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

SECOES = [("Amor", "❤️", "amor"), ("Trabalho e dinheiro", "💼", "trabalho"),
          ("Saúde e sorte", "🍀", "saude")]

def frases(texto):
    return [f.strip() for f in re.split(r"(?<=[.!?])\s+", texto.strip()) if f.strip()]

def abertura_curta(texto):
    """Personalidade do signo + orientação do dia, sem o bloco comprido."""
    fs = frases(texto)
    if not fs:
        return ""
    out = fs[0]
    if len(fs) > 1 and ": " in fs[1]:
        orient = fs[1].split(": ", 1)[1].split(" — ")[0].strip().rstrip(".")
        if orient:
            out += " Hoje: " + orient[0].lower() + orient[1:] + "."
    return out

def texto_curto(texto, limite=200):
    """Primeiras frases até o limite: seção enxuta, sem cansar."""
    out = ""
    for f in frases(texto):
        if out and len(out) + 1 + len(f) > limite:
            break
        out = (out + " " + f).strip()
    return out or texto.strip()

def card(s, data_txt, painel='hoje'):
    abertura = abertura_curta(s.get("abertura", ""))
    share = urllib.parse.quote(
        f"{s['simbolo']} Horóscopo de {s['nome']} — {data_txt} no Portal LivreSom\n"
        f"{abertura}\nhttps://portal.livresom.com/horoscopo.html")
    parts = [f'    <article class="horo-card" id="signo-{painel}-{s["slug"]}">',
             '      <div class="horo-head">',
             f'        <div class="horo-icon" aria-hidden="true">{htmlmod.escape(s["simbolo"])}</div>',
             '        <div>',
             f'          <h3>{htmlmod.escape(s["nome"])}</h3>',
             f'          <p class="horo-dates">{htmlmod.escape(s["datas"])} · {htmlmod.escape(s["elemento"])}</p>',
             '        </div>',
             '      </div>',
             '      <div class="horo-audio-slot"></div>']
    if abertura:
        parts.append(f'      <p class="horo-abertura">{htmlmod.escape(abertura)}</p>')
    topicos = {t["rotulo"].split(" e ")[0]: t["texto"] for t in s.get("topicos", [])}
    for titulo, icone, classe in SECOES:
        texto = topicos.get(titulo.split(" e ")[0])
        if not texto:
            continue
        parts.append(f'      <section class="horo-sec horo-sec-{classe}">')
        parts.append(f'        <h4><span aria-hidden="true">{icone}</span> {titulo}</h4>')
        parts.append(f'        <p>{htmlmod.escape(texto_curto(texto))}</p>')
        parts.append('      </section>')
    if s.get("cor") and s.get("bicho"):
        parts.append('      <p class="horo-sorte">'
                     f'<span>🎨 {htmlmod.escape(s["cor"])}</span>'
                     f'<span>🔢 {s["numero_sorte"]}</span>'
                     f'<span>🐾 {htmlmod.escape(s["bicho"])}</span></p>')
    parts.append(f'      <a class="horo-share" href="https://wa.me/?text={share}" '
                 f'target="_blank" rel="noopener">🔗 Enviar link</a>')
    parts.append("    </article>")
    return parts

def grid(data, data_txt, painel='hoje'):
    parts = ['  <div class="horo-grid">']
    for s in data["signos"]:
        parts += card(s, data_txt, painel)
    parts.append("  </div>")
    return parts

def build_section(data, amanha=None):
    hoje = datetime.now(ZoneInfo('America/Sao_Paulo'))
    data_txt = hoje.strftime("%d/%m/%Y")
    parts = ["<!-- HOROSCOPO-INICIO -->",
             '<section id="horoscopo" class="horoscope-section">',
             '  <h2 class="section-title"><span>Horóscopo do dia</span> '
             f'<span class="horo-date">{data_txt}</span></h2>']
    ceu = data.get("ceu_do_dia", {}).get("lua")
    if ceu:
        parts.append(f'  <p class="horo-ceu">🌙 {htmlmod.escape(ceu)}</p>')
    nav = ['  <nav class="horo-nav" aria-label="Escolha seu signo">']
    for s in data["signos"]:
        nav.append(f'    <a href="#signo-hoje-{s["slug"]}"><span aria-hidden="true">{htmlmod.escape(s["simbolo"])}</span>{htmlmod.escape(s["nome"])}</a>')
    nav.append('  </nav>')
    parts += nav
    if amanha:
        parts.append('  <div class="horo-tabs" role="tablist">'
                     '<button type="button" role="tab" aria-selected="true" data-horo-tab="hoje">HOJE</button>'
                     '<button type="button" role="tab" aria-selected="false" data-horo-tab="amanha">AMANHÃ</button></div>')
        parts.append('  <div data-horo-panel="hoje">')
        parts += grid(data, data_txt)
        parts.append('  </div>')
        amanha_txt = (hoje + timedelta(days=1)).strftime("%d/%m/%Y")
        parts.append('  <div data-horo-panel="amanha" hidden>')
        ceu_a = amanha.get("ceu_do_dia", {}).get("lua")
        if ceu_a:
            parts.append(f'  <p class="horo-ceu">🌙 {htmlmod.escape(ceu_a)}</p>')
        parts += grid(amanha, amanha_txt, 'amanha')
        parts.append('  </div>')
        parts.append("""  <script>
  document.querySelectorAll('[data-horo-tab]').forEach(function(b){
    b.addEventListener('click',function(){
      document.querySelectorAll('[data-horo-tab]').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});
      document.querySelectorAll('[data-horo-panel]').forEach(function(p){p.hidden=p.dataset.horoPanel!==b.dataset.horoTab});
    });
  });
  document.querySelectorAll('.horo-nav a').forEach(function(a){
    a.addEventListener('click',function(){
      document.querySelector('[data-horo-tab="hoje"]').click();
    });
  });
  </script>""")
    else:
        parts += grid(data, data_txt)
    parts.append('  <p class="source">Previsão de Madame Astra, taróloga do Portal LivreSom, a partir do '
                 'céu do dia calculado por efeméride e conferido em fontes do dia · '
                 f'atualizado em {data_txt}</p>')
    parts.append("</section>")
    parts.append("<!-- HOROSCOPO-FIM -->")
    return "\n".join(parts)

def main():
    def arg(nome, padrao=None):
        return sys.argv[sys.argv.index(nome)+1] if nome in sys.argv else padrao
    with open(arg("--json", "horoscopo.json"), encoding="utf-8") as f:
        data = json.load(f)
    amanha = None
    if arg("--amanha"):
        with open(arg("--amanha"), encoding="utf-8") as f:
            amanha = json.load(f)
    index_path = arg("--index", "horoscopo.html")
    with open(index_path, encoding="utf-8") as f:
        page = f.read()
    start = page.index("<!-- HOROSCOPO-INICIO -->")
    end = page.index("<!-- HOROSCOPO-FIM -->") + len("<!-- HOROSCOPO-FIM -->")
    page = page[:start] + build_section(data, amanha) + page[end:]
    with open(index_path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"OK: horóscopo de {len(data['signos'])} signos inserido em {index_path}")

if __name__ == "__main__":
    main()
