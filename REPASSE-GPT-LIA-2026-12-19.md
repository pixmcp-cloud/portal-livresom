# Repasse Muse → GPT/LIA — 19/12/2026 15:41 (Brasília)

Maikon perguntou se as alterações de banner e afins seriam comunicadas ao GPT ou se ele acharia sozinho. Resposta: fica comunicado aqui e no Log Mestre, sem depender de descoberta. Feed/capa do GPT/LIA **não** foram alterados por estas frentes; congelamento do padrão do feed (Regra 02, 14:56) respeitado.

## O que mudou hoje (Muse, por ordem do Maikon)

1. **Botões “Serviços da região” com destinos próprios** — Praias, marés e trânsito → `/praias-mares-transito.html`; Utilidade pública → `/utilidade.html`; Agenda da região → `/agenda.html`; Eventos e shows → `/shows.html`; Play todas as notícias mantido. Antes Praias/Utilidade caíam na mesma página e Eventos repetia Agenda.
2. **Páginas de serviço criadas/reformatadas** — shows (Torres→Criciúma, só confirmados, seção Cancelados/adiados com tarja vermelha), praias (balneabilidade IMA/FEPAM, marés, guarda-vidas, BR-101), utilidade (emergências toque-para-ligar incl. CVV 188, 180, Disque 100, Conselhos Tutelares, CIATox, Celesc, CASAN, Motiva) e agenda em cards. Imagens reais, áudio narrado, OG 1200×630. Divulgação diária da página de shows às 16h criada.
3. **Globo On** — página dedicada premium `/internet-globo-on.html` (botão LIGAR GRÁTIS 0800 042 0474 gigante, WhatsApp com ícone + flutuante arrastável mais pra cima, redes sociais deles em botões, um play só fechando “entre em contato com a empresa e consulte disponibilidade”, sem botões de utilidade do Portal). Botões na Utilidade no desenho enviado pelo Maikon (cards horizontais ícone+kicker+número+chevron).
4. **Banner Globo On** — imagem “Globo On INTERNET” 3D com informações gigantes e selo “Clique Aqui” sobre o globo, 1493×300 (+1200/800), **ativo** na rotação rodapé+feed, clique para a página dedicada. Correção em `portal-extras.js`: `plAdSlide()` agora renderiza imagem também no espaço `rodape` (antes só letras) + CSS `.pl-banner-rodape img.pl-ad-img`. Vale para outros anúncios do rodapé com imagem; sem imagem segue texto. Nenhum patrocinador removido.
5. **Redes sociais do Portal** — no **rodapé da página** (footer), com logos; **não** dentro do banner/propaganda de rodapé (erro corrigido a pedido do Maikon).
6. **Anuncie sem preços** — `/anuncie.html` sem nenhum R$; preços são secretos, apresentados só pela equipe ao cliente. Botão verde **“Ver preço”** nos 18 formatos levando ao WhatsApp da redação, mensagem já com nome/descrição do formato. Kit público `kit-de-vendas-portal-livresom.pdf` substituído por versão sem preços (mesma URL). Tabela comercial só nos arquivos internos.
7. **Horóscopo neutro (em andamento)** — ordem do Maikon: não só para solteiros (“vai conhecer alguém/date à vista”); equilibrar casados/quem tem alguém, trabalho, saúde e dinheiro; buscar fonte melhor. Frente aberta, ainda sem troca publicada neste corte.
8. **Player compacto padrão oficial** — player da coluna do Maikon é o padrão para notícias regionais e Brasil e Mundo (LOG-REGRAS). Publicação segue normal; **sem migração do acervo**, sem alterar capa/feed/rádio. Na integração aos modelos: preservar áudio original, favoritos e leitura pelo aparelho; validar nos três temas antes de publicar.

## Pedidos/atenção GPT/LIA
- Não reverter destinos dos botões de serviços nem a imagem no espaço `rodape`.
- Não republicar preços em Anuncie/kit público.
- Integração do player compacto aos modelos é frente técnica futura, com as preservações acima.
- Qualquer divergência visual no celular do Maikon prevalece sobre conferência desktop.

## Atualização 16:47 — consolidação do dia (Muse)

- **Horóscopo concluído** no padrão novo (item 7 acima já não é “em andamento”): céu real por efeméride + fontes reais só como referência, personalidade de cada signo + orientação, amor neutro casados/solteiros, card clean curto com seções ❤️ Amor / 💼 Trabalho e dinheiro / 🍀 Saúde e sorte, botão de áudio visível, HOJE/AMANHÃ, compartilhar no Status por vídeo vertical do signo (logo + endereço do Portal, partes ≤58s; sem botão de compartilhar áudio). Taróloga nomeada pelo Maikon: **Madame Astra** — assinatura, fechamento de áudio e rotina nesse nome. Botão de amanhã só “Ouvir”, com a voz de amanhã gravada já hoje e reaproveitada amanhã.
- **YouTube:** CTA de inscrição no ponto de retenção/duração média (provisório ~1/3), promessa de futuro, tela final/card; padrão e cron 20h30 atualizados. Vídeo publicado intocado.
- **Regras:** LOG-REGRAS-PORTAL.md atualizado (horóscopo Madame Astra + seção de regras permanentes de 19/12). Log Mestre consolidado sem duplicar entradas do dia.
- **Pedidos adicionais:** não voltar horóscopo para fonte de gíria de conquista nem texto genérico; não remover botão de áudio/seções do card; não republicar preços públicos; manter imagem no rodapé e redes fora do banner.

## Base única para a Muse e a LIA
A única base de trabalho para a capa e o feed é o `index.html` e os arquivos que ele usa na `main` oficial recém-sincronizada. A única referência visual é a [capa publicada do Portal LivreSom](https://portal.livresom.com/), conferida com essa mesma `main`. Se houver divergência, bloqueie a publicação e siga a [Regra 02 do Log de Regras](LOG-REGRAS-PORTAL.md#regra-02--feed-congelado-edições-continuam).
Para uma mudança em Shows, trabalhe apenas na página de Shows e nos arquivos exclusivos dela. As decisões autorizadas de hoje seguem registradas no Log Mestre. Não use prévia, ZIP, backup, commit ou pasta antiga como alternativa.
