#!/usr/bin/env python3
"""Gera a seção de horóscopo do portal a partir de horoscopo.json.

Visual limpo (referência do Maikon, 19/12/2026): ícone do signo em
círculo, nome, datas, abas HOJE/AMANHÃ, texto nosso e botão
Compartilhar no WhatsApp por signo. Sem widget nem marca de terceiro.

Uso: python3 gerar-horoscopo-html.py [--json horoscopo.json]
     [--amanha horoscopo-amanha.json] [--index horoscopo.html]
"""
import html as htmlmod
import json
import sys
import urllib.parse
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

def card(s, data_txt):
    share = urllib.parse.quote(
        f"♈ Horóscopo de {s['nome']} — {data_txt} no Portal LivreSom\n"
        f"{s.get('abertura','')}\nhttps://portal.livresom.com/horoscopo.html")
    parts = ['    <article class="horo-card">',
             f'      <div class="horo-icon" aria-hidden="true">{htmlmod.escape(s["simbolo"])}</div>',
             f'      <h3>{htmlmod.escape(s["nome"])}</h3>',
             f'      <p class="horo-dates">{htmlmod.escape(s["datas"])} · {htmlmod.escape(s["elemento"])}</p>']
    if s.get("abertura"):
        parts.append(f'      <p class="horo-abertura">{htmlmod.escape(s["abertura"])}</p>')
    for t in s.get("topicos", []):
        parts.append(f'      <p class="horo-topic"><strong>{htmlmod.escape(t["rotulo"])}:</strong> '
                     f'{htmlmod.escape(t["texto"])}</p>')
    if s.get("cor") and s.get("bicho"):
        parts.append('      <p class="horo-topic"><strong>Cor do dia:</strong> '
                     f'{htmlmod.escape(s["cor"])} · <strong>Número da sorte:</strong> '
                     f'{s["numero_sorte"]} · <strong>Bicho do dia:</strong> '
                     f'{htmlmod.escape(s["bicho"])}</p>')
    parts.append(f'      <a class="horo-share" href="https://wa.me/?text={share}" '
                 f'target="_blank" rel="noopener">Compartilhar</a>')
    parts.append("    </article>")
    return parts

def grid(data, data_txt):
    parts = ['  <div class="horo-grid">']
    for s in data["signos"]:
        parts += card(s, data_txt)
    parts.append("  </div>")
    return parts

def build_section(data, amanha=None):
    hoje = datetime.now(ZoneInfo('America/Sao_Paulo'))
    data_txt = hoje.strftime("%d/%m/%Y")
    parts = ["<!-- HOROSCOPO-INICIO -->",
             '<section id="horoscopo" class="horoscope-section">',
             '  <h2 class="section-title"><span>Horóscopo do dia</span> '
             f'<span class="horo-date">{data_txt}</span></h2>']
    ceu = data.get("ceu_do_dia", {}).get("resumo")
    if ceu:
        parts.append(f'  <p class="horo-ceu">{htmlmod.escape(ceu)}</p>')
    if amanha:
        parts.append('  <div class="horo-tabs" role="tablist">'
                     '<button type="button" role="tab" aria-selected="true" data-horo-tab="hoje">HOJE</button>'
                     '<button type="button" role="tab" aria-selected="false" data-horo-tab="amanha">AMANHÃ</button></div>')
        parts.append('  <div data-horo-panel="hoje">')
        parts += grid(data, data_txt)
        parts.append('  </div>')
        amanha_txt = (hoje + timedelta(days=1)).strftime("%d/%m/%Y")
        parts.append('  <div data-horo-panel="amanha" hidden>')
        ceu_a = amanha.get("ceu_do_dia", {}).get("resumo")
        if ceu_a:
            parts.append(f'  <p class="horo-ceu">{htmlmod.escape(ceu_a)}</p>')
        parts += grid(amanha, amanha_txt)
        parts.append('  </div>')
        parts.append("""  <script>
  document.querySelectorAll('[data-horo-tab]').forEach(function(b){
    b.addEventListener('click',function(){
      document.querySelectorAll('[data-horo-tab]').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});
      document.querySelectorAll('[data-horo-panel]').forEach(function(p){p.hidden=p.dataset.horoPanel!==b.dataset.horoTab});
    });
  });
  </script>""")
    else:
        parts += grid(data, data_txt)
    parts.append('  <p class="source">Previsão da taróloga do Portal LivreSom, a partir do '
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
