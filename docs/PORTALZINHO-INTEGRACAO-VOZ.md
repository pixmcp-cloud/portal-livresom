# Portalzinho — voz direta (QA)
O MediaRecorder guarda somente os chunks da sessão em memória. Clique para gravar, o gráfico mede o áudio real, e ao parar a gravação (inclusive limite de 60 segundos), o blob original é encaminhado uma única vez ao adaptador, que o converte para WAV PCM16 mono 16 kHz antes de enviar. Não há player, URL temporária, persistência ou upload de arquivo por outra via.

## Contrato do adaptador da Muse
Disponibilizar **antes do primeiro clique** `window.PortalzinhoMuse.sendVoice = async ({audio, mimeType, signal}) => { ... }`.
- `audio`: Blob original capturado no navegador (WebM/MP4/Ogg), convertido pelo adaptador para WAV PCM16 mono 16 kHz. Multipart sem base64.
- `signal`: AbortSignal propagado para a requisição, para fechar o painel sem aguardar.
- A implementação deve conectar a rota real do Portal, por backend autorizado; não embutir chaves no frontend. Preferir POST multipart/form-data e HTTPS.
- Retornar `{accepted: true, transcript: "Pergunta realmente transcrita", text: "Resposta real com informação confirmada"}` somente depois de transcrição e resposta confirmadas. Em caso de falha, rejeitar a promessa ou retornar `{accepted: false}`.
- A aplicação apresenta envio confirmado apenas quando `accepted === true`. Sem adaptador, mostra claramente que capturou, mas não transmitiu.
- Não há resposta de áudio nem transcrição simulada no QA.

Teste local: `node tests/voice-direct.test.mjs`. GLB V7b preservado byte a byte.

## Conta e histórico (QA 26/12/2026)
- Banner público; perguntas exigem sessão PHP autenticada existente (`ls_current`) e X-LS-CSRF.
- GET /portalzinho-api.php?action=history retorna apenas histórico da conta atual, data/hora, contador/limite e token CSRF, sem cache; HTTP 401 sem login.
- POST com texto/voz valida a sessão e CSRF antes de qualquer chamada à Muse. Mantém o limite existente de 10 perguntas, agora por conta (dia de São Paulo), com reserva atômica. HTTP 429 para limite.
- Arquivos privados, fora de public_html, em `livresom-login-qa-20261216/portalzinho-history`, nome hash do sub; arquivo e lock 0600, diretório 0700. Histórico de 30 dias, até 300 registros, removidos os antigos quando a conta acessa o recurso. Não guarda e-mail, nome, IP ou gravações.
- Histórico de voz só é confirmado após transcrição real e resposta. Falha remove a reserva da conta/dia; não cria histórico falso e não consome pergunta.
- O navegador não persiste histórico/CSRF em localStorage, apaga dados do dialog ao fechar e reconsulta a sessão. A política de privacidade inclui o novo tratamento.
- Publicação depende de revisão pela Muse do proxy e teste com sessão real de QA. O armazenamento privado e a conta real não são acessados nos testes isolados.

- Perguntas explicitamente comparativas sobre o Portalzinho/portais recebem os bordões aprovados localmente; o retorno inclui fixedPhrase=melhor_portal ou concorrencia. Notícias que mencionem concorrentes não são desviadas para bordão, e todo pedido continua exigindo sessão/cota/histórico.

## Bordões e preferência de conversa (26/12)
- Pedidos próprios de estilo, como “conversa comigo usando bastante emoji”, devolvem “Beleza!” apenas quando aceitos e aplicam a preferência nas perguntas seguintes da mesma conversa. A escolha tem enum restrito e não altera nenhuma regra editorial. Reinicia ao abrir/fechar ou mudar a conta; sem armazenamento adicional.
- Pedidos explícitos de ações externas como pagar, publicar, apagar e enviar a WhatsApp/Instagram/e-mail recebem “Isso eu não posso fazer.”; perguntas sobre notícias continuam no fluxo da Muse.
- Limite diário real: “Hoje você esgotou seu limite de perguntas. Volte amanhã! Tchau!”. Preserva os limites atuais: 10 para leitor e 1.000 para administrador conforme ordem simultânea de Maikon à Muse. Futuro plano de assinantes: 100/dia, ainda não implementado, com controle de abuso, tokens e duração.
- Após pelo menos quatro respostas bem-sucedidas, convite ao Instagram somente com sinal editorial conservador allowPromo=true, uma vez por sessão, nunca em assuntos sensíveis/urgentes, erros, sem conexão, gravação ou limite. Texto: “E aí, já seguiu o Portal LivreSom no Instagram? Segue lá, vai, dá uma moral!”.
- As novas frases nesta etapa estão em texto. A voz Tibble Tink e as novas gravações dependem de MP3 efetivamente disponíveis; não simular áudio ou gastar créditos para regenerar.

## Reconhecimento de voz — 26/12 16h09 BRT
- Teste real individual autorizado pelo Maikon: amostra sintética local PCM16 mono 16kHz, 2,875s, serviço Meta Muse Voice Transcribe 1.0. HTTP 402 billing_not_configured, sem transcrição. Não repetir automaticamente, não cadastrar pagamento nem alterar plano. Nenhum segredo armazenado no código ou log.
- ASR dedicado: endpoint oficial /v1/asr/transcribe, uma chamada por gravação válida; a transcrição entra no mesmo fluxo editorial e respeita estilo/conta. Falha (inclusive 402, áudio inaudível, WAV inválido, erro ou limite global) retorna erro explícito e estorna somente a reserva da própria conta/dia; sucesso é definitivo.
- Proteção de gasto global: habilitação explicitamente OFF por padrão; para uso real após faturamento válido, exige PORTALZINHO_ASR_ENABLED=1 e PORTALZINHO_ASR_DAILY_SECONDS (cap diário aprovado). Nenhuma ativação automática a partir de chave existente. Ao faltar flag/cap/chave, microfone fica indisponível com aviso; texto, 3D, cotas 10/1000 e bordões continuam. Não contar falha como pergunta.
- QA local PHP8.3 e Chromium mobile com mocks, sem nova chamada paga: WAV estéreo 48k → PCM16 mono 16k, uma transmissão ao soltar, sucesso válido, 402 e falhas com estorno, isolamento, preferências de texto/voz, 1.000 perguntas para ADM, 10 gratuitas, promo e cota preservados.

## Reconhecimento pelo navegador — arquitetura ativa (26/12 16h15)
- Por ordem de Maikon, o botão usa SpeechRecognition ou webkitSpeechRecognition em pt-BR; essa opção substitui o envio de áudio para o ASR pago. Envia exclusivamente texto final pela rota normal de pergunta, preservando login, CSRF, contexto, preferências e cotas por conta. O endpoint ASR anterior permanece desativado e não é chamado pelo botão.
- Reconhecimento padrão do navegador, sem forçar APIs experimentais nem baixar pacotes de idioma. Em navegadores com reconhecimento online, o próprio navegador pode processar o áudio externamente, informado na política de privacidade. Se não compatível ou se falhar, opção escrita sem contabilizar pergunta.
- Pressionar inicia o reconhecimento; soltar solicita resultado final, dispara uma única submissão textual e exibe a transcrição. Se o navegador encerrar ao detectar silêncio antes de soltar, aguarda soltura; nunca usa só resultado provisório, nunca envia um arquivo. Cancelamento/fechamento, permissão negada, falha de rede, fala vazia, texto acima de 300 caracteres e callbacks após cancelamento não geram POST. Limite de 60s.
- Indicador no palco representa eventos reais de fala detectada, não um gráfico inventado de amplitude. Sem MediaRecorder paralelo, áudio não armazenado ou enviado pelo Portal, silêncio absoluto enquanto o leitor fala.
- A disponibilização depende do navegador e o teste real do microfone do Android precisa ser homologado pelo usuário, ainda que QA isolada com resultados simulados valide o fluxo. Não considerar a IA textual ou voz de resposta real homologada por esse teste.

## 26/12 16h29 — toque alternativo e reação
- Toque breve inicia escuta e segundo toque envia; manter pressionado e soltar continua funcionando. A pose original `gravando` (mão em concha no ouvido, inclinação e variante vermelha) começa imediatamente ao pressionar, antes da confirmação do navegador; status mostra Preparando microfone até efetivamente ouvir. Depois de soltar/terminar, estado pensativo. Se navegador não dispõe de reconhecimento direto, oferece teclado e ditado do sistema, quando disponível. Nunca envia resultado parcial, áudio ou pergunta vazia.
- Onze avisos curtos e distintos em sequência após resposta aceita, sempre antes do texto, incluindo “Escrevi sua resposta aqui embaixo”, “Tá aí a sua resposta”, “Respondi você. Está aqui embaixo”, “A resposta é essa aí”, “Claro, respondido”. Voz provisória somente se navegador oferecer voz local em português e conexão permitir; não gera créditos nem usa áudio da Meta. Voz definitiva do mascote ainda depende das gravações oficiais. Nenhuma fala durante captura.
- QA Chromium mobile: toque breve, segundo toque, toque sustentado via CDP, atraso simulado de permissão/início, estado vermelho imediato, alternância de frases, cancelamento/quota e texto sem áudio aprovados. Homologar voz e gesto 3D no Android real.
