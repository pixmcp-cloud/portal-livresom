# IndexNow — Portal LivreSom

Chave pública (por design do protocolo, não é segredo): `1528e142cb6345889b5e4a2acf0d9076`
Arquivo de verificação na raiz: https://portal.livresom.com/1528e142cb6345889b5e4a2acf0d9076.txt
(conteúdo = a própria chave; NÃO apagar — os buscadores reconferem).

## Passo exato para a rotina de edição (a cada edição publicada)

Depois de publicar a edição (commit na main + deploy confirmado ao vivo),
rodar UMA vez com as URLs das matérias novas da edição:

```bash
python3 tools/indexnow-ping.py --slugs <slug-novo-1> <slug-novo-2> ...
# ou com URLs completas:
python3 tools/indexnow-ping.py https://portal.livresom.com/noticias/<slug>.html
```

O script faz `POST https://api.indexnow.org/indexnow` com JSON
`{"host": "portal.livresom.com", "key": "1528e142cb6345889b5e4a2acf0d9076", "keyLocation": "https://portal.livresom.com/1528e142cb6345889b5e4a2acf0d9076.txt", "urlList": [...]}`.
Resposta esperada: HTTP 200 ou 202. Registrar o resultado no Log Mestre da edição.
Não pingar URLs antigas em massa nem repetir o mesmo ping a cada hora — só as
matérias novas de cada edição (e a home, se a edição for especial).
