"""Normaliza unicamente imports do player em matérias internas; nunca altera o feed."""
import argparse
from pathlib import Path
from portal_player_noticia import CSS,JS,OLD_REF,compact_news_player

def paginas(root):
    files=list((root/'noticias').glob('*.html'))+list((root/'brasil-e-mundo').glob('*.html'))+list(root.glob('*/coluna-*.html'))+[root/'salvetti-gaivota.html']
    for p in sorted(set(files)):
        if not p.is_file():continue
        h=p.read_bytes().decode('utf-8')
        if '<meta property="og:type" content="article">' not in h:continue # alias de redirecionamento
        if '<link rel="canonical" href="https://portal.livresom.com/' not in h:raise ValueError('Matéria sem canônica oficial: '+str(p))
        yield p,h

def check_artigos(root):
    errors=[]
    for p,h in paginas(root):
        if h.count(CSS)!=1 or h.count(JS)!=1 or OLD_REF.search(h):
            errors.append('Matéria deve importar diretamente o player compacto: '+str(p.relative_to(root)))
    return errors

def normalizar(root,write=False):
    changes=[]
    for p,h in paginas(root):
        n=compact_news_player(h)
        if n.count(CSS)!=1 or n.count(JS)!=1 or OLD_REF.search(n):raise ValueError('Import inconsistente: '+str(p))
        if n!=h:changes.append((p,n))
    if write:
        for p,n in changes:p.write_bytes(n.encode('utf-8'))
    return changes

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    ap=argparse.ArgumentParser();ap.add_argument('--write',action='store_true',help='aplica exclusivamente os imports');args=ap.parse_args()
    changes=normalizar(root,args.write);print(f'{len(changes)} matéria(s) com imports legados'+(' corrigidos' if args.write else ''))
    if not args.write and changes:raise SystemExit(1)
