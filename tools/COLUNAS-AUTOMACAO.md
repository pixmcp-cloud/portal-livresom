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
   `legenda`, `credito`, `data`; opcionais: `slug`, `numero`, `og`, `alt`, `audio`.
   O MP3 revisado **não bloqueia** a publicação do texto: abaixo da foto,
   o player compartilhado usa provisoriamente a voz em português do aparelho.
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
   MP3 local validado quando fornecido, slug único (URL compartilhada nunca muda).
   Coluna fica fora do feed de notícias e do RSS regional.
6. Depois: gate completo (`editorial_municipal`,
   `portal_identity.py --check`, `verify_portal`, todos exit 0),
   Log Mestre, push sincronizado (nunca force push) e conferência
   ao vivo PC/tablet/mobile.

## Troca da narração pela Muse

Após revisar a narração definitiva na voz Brasil e Mundo (Astonished Cello,
com o padrão de produção aprovado), salve um MP3 versionado em `audios/` e rode:

```
python3 tools/gerar-coluna.py --atualizar-audio AUTOR SLUG audios/coluna-revisada-v2.mp3
```

Publique juntos o MP3 e o HTML alterado pelo comando. Só muda o metadado
de áudio: mesma página, botão, foto, texto, data e catálogo. Não regenere
o artigo com o mesmo slug. Se o MP3 não carregar, o leitor ainda pode usar
a voz em português do aparelho, quando compatível. Nenhuma voz provisória
é gerada ou enviada a um serviço externo pelo portal.

## Registro de colunistas

`colunas.json` guarda nome, nome da coluna, página e foto de cada
colunista e o arquivo de artigos publicados. Colunista novo entra
primeiro nesse registro (e ganha página/card pelo fluxo normal).
