# Automação editorial das colunas — como a Muse usa

Ordem do titular (16/12/2026): quando o colunista põe foto e matéria,
a página sai bem formatada e profissional, no padrão da Muse, com
timbre no final: **"Opinião e visão pessoal do colunista."**

## Fluxo foto + matéria → página formatada

1. O colunista escreve no editor profissional e a matéria é aprovada
   no painel (aprovar ainda não publica; o pacote aprovado é exportado
   — integração do Control Center, escopo técnico).
2. A Muse monta o pacote JSON com o conteúdo aprovado, sem inventar:
   `autor`, `titulo`, `subtitulo`, `texto` (parágrafos separados por
   linha em branco; `## ` vira subtítulo), `foto` (inédita, conferida),
   `legenda`, `credito`, `data`, `audio` (MP3 narrado SEMPRE na voz do Brasil e Mundo —
   Astonished Cello, `avocado_v2:vd2_suave_cello`, nunca voz padrão
   robótica; sino 3s + locução 1.15x, fechamento "Narração: repórter
   do Portal LivreSom.", conferindo o campo voice retornado pelo TTS), e opcionalmente `slug`, `numero`, `og`, `alt`.
3. Roda, sincronizada com a main mais recente:

   ```
   python3 tools/gerar-coluna.py pacote.json
   ```

4. O gerador, sem edição manual de HTML:
   - cria `<autor>/<slug>.html` no padrão homologado (cabeçalho
     idêntico, foto do colunista no byline, categoria, título,
     subtítulo, foto com legenda/crédito, texto formatado, player de
     áudio, coração de favorito automático, compartilhamento,
     patrocínio da coluna sinalizado com WhatsApp só ícone, botões
     Ler a coluna/Artigos, canonical/OG/JSON-LD);
   - timbra o final: "Opinião e visão pessoal do colunista." assinado;
   - insere o cartão no topo do feed "Ler a coluna" da página do
     autor (o catálogo "Artigos" lê esses cartões: nomes clicáveis,
     sem digitar) e remove o estado vazio;
   - atualiza "Última coluna" no card de `colunistas.html`;
   - registra o artigo em `colunas.json` (arquivo do colunista).
5. Validações do gerador: campos obrigatórios, foto existente e
   inédita (não repete foto de outra coluna), crédito obrigatório,
   áudio obrigatório, slug único (URL compartilhada nunca muda).
   Coluna fica fora do feed de notícias e do RSS regional.
6. Depois: gate completo (`editorial_municipal`,
   `portal_identity.py --check`, `verify_portal`, todos exit 0),
   Log Mestre, push sincronizado (nunca force push) e conferência
   ao vivo PC/tablet/mobile.

## Registro de colunistas

`colunas.json` guarda nome, nome da coluna, página e foto de cada
colunista e o arquivo de artigos publicados. Colunista novo entra
primeiro nesse registro (e ganha página/card pelo fluxo normal).
