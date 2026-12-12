# Google News / Discover — regras das edições (12/12/2026)

Auditoria de 12/12/2026. Vale para toda edição do Portal LivreSom.

## sitemap-news.xml (Google News)
- Só as **últimas 48 horas**, no máximo **1.000 URLs**.
- `news:publication_date` é a data/hora **original** da matéria — nunca
  requentar matéria antiga com data nova para voltar ao sitemap.
- Matéria que sai das 48h continua no `sitemap.xml` geral e na página
  permanente; só sai do sitemap de notícias.
- `render_sitemap_news()` em `gerar-portal.py` já filtra 48h/1.000.
  A cada edição, regenerar e publicar junto com o `noticias.json`
  (mesmo commit), conferindo ao vivo a contagem e a data mais antiga.

## Imagem de capa (Discover)
- Capa com **pelo menos 1200 px de largura** sempre que a foto original
  permitir; `max-image-preview:large` já vai no head das matérias novas.
- `tools/otimizar-imagem.py` preserva 1200 px dentro do teto de 120 KB
  (aceita qualidade até q35 antes de reduzir a largura) e avisa quando
  a foto original é menor que 1200 px — foto pequena nunca é ampliada.
- Preferir foto real >= 1200 px na apuração. `img_w`/`img_h` do
  noticias.json devem ser as dimensões reais do arquivo servido.

## Autor e expediente
- Assinatura ligada a `/autor-maikon-cristian.html`; o JSON-LD
  NewsArticle das matérias novas traz `author.url` para essa página.
- Propriedade, responsável e princípios editoriais: `/expediente.html`.
