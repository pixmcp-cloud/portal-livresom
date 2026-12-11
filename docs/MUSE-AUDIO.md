# Portal LivreSom — contrato de publicação de áudio (Muse)

1. Antes de editar, sincronize a branch main oficial e leia LOG-MESTRE-PORTAL.md. Preserve o layout, páginas anteriores e recursos homologados.
2. Produza uma narração fiel ao texto final da reportagem, em português brasileiro, com a identidade sonora aprovada. Não acrescente fatos nem vozes de terceiros sem direitos. O áudio é conteúdo editorial produzido pelo Muse, não uma chamada de TTS do portal.
3. Exporte um MP3 válido, recomendado mono, 44,1 ou 24 kHz, 48–96 kb/s, volume uniforme, sem música que prejudique a compreensão. Limite de publicação: 20 MiB por arquivo. Confira duração e decodificação (por exemplo ffprobe e ffmpeg), escute nomes, números e localidades.
4. Para uma matéria noticias/exemplo.html, grave audios/exemplo.mp3 no mesmo repositório. Adicione no head da página exatamente uma declaração:
   ```html
   <meta name="portal:audio" content="/audios/exemplo.mp3">
   ```
   Use o slug da própria página, sem espaços, sem links externos. Para uma revisão de áudio, use exemplo-v2.mp3, exemplo-v3.mp3 etc. Atualize a declaração somente depois de preparar o novo arquivo. Se houver cópias da mesma matéria (como Salvetti), atualize ambas coerentemente.
5. Mantenha /leitor-noticias.css?v=3 e /leitor-noticias.js?v=3 (ou a versão vigente no Git). O player é inserido abaixo do título, sem autoplay, com controle de tempo, volume, pausa, reinício e velocidade. Se faltar a declaração, mantém-se a voz do aparelho. Se o arquivo falhar, a interface oferece a voz nativa; o leitor precisa tocar para iniciar. Não inserir player duplicado.
6. Publique MP3, HTML, registro de noticias.json, imagens e demais arquivos editoriais necessários no mesmo conjunto de mudanças. Não altere o manifesto de proteção, scripts ou layout para atualizar notícias. Execute python tools/verify_portal.py antes do commit; valide também o MP3 com um decodificador real, pois o guard apenas confere caminho, presença, tamanho e cabeçalho.
7. Após publicação, confira HTTPS, tipo audio/mpeg (ou equivalente), reprodução, busca na linha do tempo e fallback em celular. Registre data/hora, slug, duração, arquivo e resultado no Log Mestre. Não prometa armazenamento ou tráfego ilimitado; monitore a hospedagem.
8. Se não houver narração pronta, publique normalmente sem meta portal:audio. Nunca use arquivo fictício, áudio de outra reportagem ou narração de teste no portal.

## Catálogo de áudio da home
Após adicionar ou corrigir MP3, execute python tools/build_home_audio.py com ffprobe disponível e inclua home-audio.json no commit editorial. Alternativamente, acrescente somente a entrada do slug, com src igual ao meta portal:audio e seconds obtido da duração real do MP3. Nunca estime ou repita duração fictícia. Preserve entradas anteriores e os scripts/estilos protegidos. A home consulta o metadado individual ao tocar quando a entrada ainda não existe.
