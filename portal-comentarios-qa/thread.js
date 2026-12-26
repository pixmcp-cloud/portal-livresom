(async () => {
  const $=s=>document.querySelector(s), panel=$('.qa-social'), d=$('#qa-dialog');
  const picker=window.LivreSomReactions;
  if(!panel||!d||!picker)return;
  const canonical=$('link[rel=canonical]'), u=canonical?new URL(canonical.href):null;
  if(!u||u.origin!==location.origin||(u.pathname!==location.pathname&&!(u.pathname==='/salvetti-gaivota.html'&&location.pathname==='/noticias/salvetti-gaivota.html')))return;
  const path=u.pathname, api='/conta.php?action=comments&path='+encodeURIComponent(path);
  const login='/conta.php?action=login&next='+encodeURIComponent(path+'#comentarios');
  const text=$('#qa-write'), form=$('#qa-compose'), stateMsg=$('#qa-status'), list=$('#qa-comments'), expand=new Set();
  let data, reply=null, busy=false, saves, saving=false;
  const node=(tag,value,cls)=>{const e=document.createElement(tag);if(value!==undefined)e.textContent=value;if(cls)e.className=cls;return e;};
  const action=(label,fn,cls)=>{const b=node('button',label,cls);b.type='button';b.setAttribute('aria-label',label);b.addEventListener('click',fn);return b;};
  const msg=s=>stateMsg.textContent=s;
  async function json(url,body){
    const r=await fetch(url,{credentials:'same-origin',cache:'no-store',...(body?{method:'POST',body:new URLSearchParams(body)}:{})});
    const j=await r.json().catch(()=>({}));
    if(!r.ok)throw Error(typeof j.error==='string'?j.error:'Serviço indisponível.');
    return j;
  }
  const ago=t=>{const m=Math.max(0,Math.floor(Date.now()/60000-t/60));return m===0?'Agora':m<60?m+' min':m<1440?Math.floor(m/60)+' h':Math.floor(m/1440)+' d';};
  const voted=(id,v)=>submit(id?'vote':'article_vote',{id:id||'',vote:v},id?'':'Voto atualizado.');
  function icon(isDown){
    const ns='http://www.w3.org/2000/svg', s=document.createElementNS(ns,'svg'), path=document.createElementNS(ns,'path');
    for(const [k,v] of Object.entries({viewBox:'0 0 24 24',width:'17',height:'17',fill:'none',stroke:'currentColor','stroke-width':'1.65','stroke-linecap':'round','stroke-linejoin':'round','aria-hidden':'true'}))s.setAttribute(k,v);
    path.setAttribute('d','M7 20V9H4v11Zm0-10 4-6c.8-1.2 2.5-.6 2.5.8V9H19a2 2 0 0 1 2 2.4l-1.5 7a2 2 0 0 1-2 1.6H7');s.append(path);if(isDown)s.classList.add('qa-thumb-down');return s;
  }
  const reactions=$('#plc-reactions'), reactionList=$('#plc-reactions-list');
  function showReactions(r,title){
    $('#plc-reactions-title').textContent=title;
    reactionList.replaceChildren();
    for(const [dir,emoji,label] of picker.types){
      const part=node('section'), names=r?.[dir]??[];if(!names.length)continue;
      const heading=node('h3');heading.append(picker.art(dir),document.createTextNode(' '+label+' · '+names.length));part.append(heading);
      if(names.length){const ul=node('ul');ul.append(...names.map(name=>node('li',name)));part.append(ul);}
      else part.append(node('p','Nenhuma reação.'));
      reactionList.append(part);
    }
    if(!reactionList.children.length)reactionList.append(node('p','Ainda não há reações.'));reactions.showModal();
  }
  $('#plc-close-reactions').addEventListener('click',()=>reactions.close());
  $('#plc-open-reactions').addEventListener('click',()=>showReactions(data.articleReactions,'Reações à matéria'));
  const dateLabel=t=>new Date(t*1000).toLocaleString('pt-BR',{dateStyle:'short',timeStyle:'short'});
  function planBadge(c){const b=node('span',c.isVip?(c.isVipTrial?'VIP TESTE':'VIP'):'🆓 FREE','qa-plan-badge'+(c.isVip?' qa-plan-vip':''));return b;}
  function adminBadge(){
    const badge=node('span','🛡️ ADM','qa-admin-badge');badge.title='Administrador do Portal LivreSom';
    badge.style.cssText='display:inline-block;margin-left:6px;padding:2px 6px;border:1px solid currentColor;border-radius:999px;font-size:.72em;font-weight:700;vertical-align:middle';
    return badge;
  }
  function modMenu(c){
    const menu=node('details',undefined,'qa-moderation-menu'), label=node('summary','🛡️ Moderar');
    label.style.cursor='pointer';menu.append(label);
    if(c.status==='approved')menu.append(action('Ocultar',()=>{if(confirm('Ocultar este comentário da conversa?'))submit('hide',{id:c.id},'Comentário ocultado.');}));
    menu.append(action('Excluir',()=>{if(confirm('Excluir definitivamente este comentário e suas respostas?'))submit('delete',{id:c.id},'Comentário excluído.');}));
    if(c.canSilence)for(const [duration,label] of [['24h','24 horas'],['7d','7 dias']])menu.append(action('Silenciar '+label,()=>{if(confirm('Silenciar '+c.name+' por '+label+' nas interações do piloto?'))submit('silence',{id:c.id,duration},'Leitor silenciado.');}));
    return menu;
  }
  function row(c,root=c.id){
    const li=node('li',undefined,'qa-comment'), avatar=node('div',c.name.slice(0,1),'qa-avatar'), main=node('div',undefined,'qa-comment-main'),
      bubble=node('div',undefined,'qa-bubble'), actions=node('div',undefined,'qa-comment-actions');
    li.dataset.id=c.id;avatar.setAttribute('aria-hidden','true');
    const author=node('strong',c.name);if(c.isAdmin)author.append(adminBadge());else author.append(planBadge(c));bubble.append(author,node('p',c.body));actions.append(node('time',ago(c.created)));
    if(c.status==='pending')actions.append(node('span','Aguardando moderação · visível só para você e a moderação'));
    if(c.status==='approved'&&data.logged){
      const b=node('button',undefined,'qa-vote');b.type='button';b.dataset.vote='up';
      b.setAttribute('aria-pressed',String(!!c.vote));
      if(c.vote)b.append(picker.art(c.vote));else b.append(icon(false));
      if(c.up)b.append(node('span',String(c.up)));
      picker.bind(b,()=>c.vote,v=>voted(c.id,v),'Reagir ao comentário');actions.append(b);
      actions.append(action('Responder',()=>{reply={id:root,name:c.name};expand.add(root);composer();text.focus();}));
      if(c.canReport)actions.append(action('Denunciar',()=>submit('report',{id:c.id},'Denúncia recebida.')));
    }else if(c.up)actions.append(node('span',c.up+' curtida(s)'));
    if(c.up)actions.append(action('Ver reações',()=>showReactions(c.reactions,'Reações ao comentário')));
    if(data.admin&&c.status==='approved')actions.append(modMenu(c));
    main.append(bubble,actions);
    if(!c.parent&&c.status==='approved'){
      const children=[...data.comments,...data.pending].filter(x=>x.parent===c.id);
      if(children.length){
        const open=expand.has(c.id), group=node('ul',undefined,'qa-replies');group.id='plc-replies-'+c.id;group.hidden=!open;
        if(open)group.append(...children.map(x=>row(x,c.id)));
        const toggle=action(open?'Ocultar respostas':children.length===1?'Ver 1 resposta':'Ver '+children.length+' respostas',()=>{
          if(open)expand.delete(c.id);else expand.add(c.id);render();list.querySelector('[data-id="'+c.id+'"] .qa-replies-toggle')?.focus();
        },'qa-replies-toggle');toggle.setAttribute('aria-expanded',String(open));toggle.setAttribute('aria-controls',group.id);
        main.append(toggle,group);
      }
    }
    li.append(avatar,main);return li;
  }
  let paletteMode='';const palette=node('div',undefined,'qa-emoji-palette');palette.setAttribute('aria-label','Emojis para comentar');form.append(palette);
  function composer(){
    const mode=(data.vip||data.admin)?'vip':'free';if(mode!==paletteMode){paletteMode=mode;palette.replaceChildren();const icons=['👍','❤️','😂','😮','😢',...(mode==='vip'?['🤗','😡','🔥','👏','⭐','🥳','💎']:[])];for(const emoji of icons){const b=node('button',emoji);b.type='button';b.title='Inserir '+emoji;b.addEventListener('click',()=>{if(text.disabled)return;const start=text.selectionStart??text.value.length,end=text.selectionEnd??start;const next=text.value.slice(0,start)+emoji+text.value.slice(end);if(next.length>400)return;text.value=next;text.focus();text.setSelectionRange(start+emoji.length,start+emoji.length);composer();});palette.append(b);}}
    form.hidden=!data.logged;$('#qa-demo-login').hidden=data.logged;
    const me=$('#qa-me');if(me)me.textContent=(data.me||'L').slice(0,1).toUpperCase();
    if(reply&&!data.comments.some(x=>x.id===reply.id)){reply=null;}
    $('#qa-reply-to').hidden=!reply;$('#qa-reply-to span').textContent=reply?'Respondendo a '+reply.name:'';
    const muted=data.mutedUntil>Date.now()/1000;text.disabled=muted;
    text.placeholder=muted?'Silenciado até '+dateLabel(data.mutedUntil):reply?'Escreva uma resposta…':'Escreva um comentário…';
    $('#qa-send').disabled=muted||busy||!text.value.trim()||data.pending.length>0;
  }
  function render(){
    picker.setAllowed?.(data.allowedReactions);
    const up=$('#qa-up span'), count=$('#qa-open span');
    up.textContent=data.articleUp;up.hidden=!data.articleUp;count.textContent=data.total;count.hidden=!data.total;
    const summary=$('#plc-open-reactions');summary.hidden=!data.articleUp;summary.replaceChildren();
    if(data.articleUp){
      const leading=picker.types.filter(([dir])=>data.articleReactions?.[dir]?.length).sort((a,b)=>data.articleReactions[b[0]].length-data.articleReactions[a[0]].length).slice(0,3);
      for(const [dir] of leading)summary.append(picker.art(dir));
      summary.append(node('span',String(data.articleUp)));
    }
    const reactBtn=$('#qa-up');reactBtn.setAttribute('aria-pressed',String(!!data.articleVote));
    const glyph=reactBtn.querySelector('svg');let tag=reactBtn.querySelector('[data-emoji]');
    if(!tag){tag=node('span');tag.dataset.emoji='1';tag.setAttribute('aria-hidden','true');reactBtn.prepend(tag);}
    glyph.style.display=data.articleVote?'none':'';tag.hidden=!data.articleVote;tag.replaceChildren(...(data.articleVote?[picker.art(data.articleVote)]:[]));
    reactBtn.setAttribute('aria-label',data.articleVote?'Minha reação: '+picker.emoji(data.articleVote):'Curtir matéria');
    const roots=[...data.comments,...data.pending].filter(c=>!c.parent).sort((a,b)=>$('#qa-order').value==='top'?b.up-a.up||b.created-a.created:b.created-a.created);
    list.replaceChildren(...roots.map(x=>row(x)));$('#qa-empty').hidden=roots.length!==0;
    const q=$('#qa-queue');q.hidden=!data.admin;q.replaceChildren();
    if(data.admin){
      q.append(node('h3','Fila de moderação'));if(!data.queue.length)q.append(node('p','Nada aguardando revisão.'));
      for(const c of data.queue){
        const summary=node('p',c.name+' · '+c.body);if(c.isAdmin)summary.append(adminBadge());q.append(summary);
        const act=(label,op)=>action(label,()=>submit(op,{id:c.id},'Fila atualizada.'));
        if(c.status==='pending')q.append(act('Aprovar','approve'),act('Rejeitar','reject'));
        else q.append(act('Ocultar','hide'),act('Manter visível','dismiss'));
        q.append(modMenu(c));
      }
      const globalEntries=Object.entries(data.globalQueue||{});
      q.append(node('h3','Pendências em outras matérias'));
      if(!globalEntries.some(([p,n])=>p!==path&&n>0))q.append(node('p','Nenhuma pendência fora desta matéria.'));
      for(const [p,n] of globalEntries.filter(([p,n])=>p!==path&&n>0).slice(0,100)){
        const link=node('a',p.split('/').pop().replace(/\.html$/,'').replaceAll('-',' ')+' ('+n+')');
        link.href=p+'#comentarios';const line=node('p');line.append(link);q.append(line);
      }
      q.append(node('h3','Pessoas silenciadas'));
      if(!data.muted?.length)q.append(node('p','Nenhum leitor silenciado.'));
      for(const person of data.muted??[]){
        q.append(node('p',person.name+' · até '+dateLabel(person.until)));
        q.append(action('Retirar silêncio',()=>submit('unsilence',{id:person.id},'Silêncio retirado.')));
      }
    }
    composer();
  }
  async function reload(){data=await json(api);render();}
  async function submit(op,fields,success){
    if(busy)return;
    if(!data.logged){location.assign(login);return;}
    const focused=document.activeElement;
    busy=true;composer();if(d.open)msg('');
    try{
      const result=await json(api,{op,...fields,csrf:data.csrf});
      if(op==='add'){
        if(reply)expand.add(reply.id);
        reply=null;text.value='';
      }
      await reload();
      msg(result.status==='pending'?'Enviado para moderação.':success||'');
      if(!d.open)$('#qa-share-status').textContent=success||'';
      else if(fields.id&&op==='vote'){
        const dir=focused?.dataset.vote;
        if(dir)list.querySelector('[data-id="'+fields.id+'"] [data-vote="'+dir+'"]')?.focus();
      }
    }catch(e){if(d.open)msg(e.message);else $('#qa-share-status').textContent=e.message;}
    finally{busy=false;composer();}
  }
  async function refreshSave(){
    saves=await json('/conta.php?action=status');
    const b=$('#qa-save');b.setAttribute('aria-pressed',String(saves.favorites?.includes(path)??false));
    b.setAttribute('aria-label',saves.favorites?.includes(path)?'Remover dos salvos':'Salvar matéria');
  }
  try{await reload();}catch{return;} // A chave desligada deixa o Portal exatamente como estava.
  panel.hidden=false;document.body.dataset.portalCommentsActive='1';refreshSave().catch(()=>{});
  async function open(){
    if(!d.open){msg('');d.showModal();try{await reload();}catch(e){msg(e.message);}}
  }
  $('#qa-open').addEventListener('click',open);
  $('#qa-close').addEventListener('click',()=>d.close());
  d.addEventListener('click',e=>{if(e.target===d)d.close();});
  d.addEventListener('close',()=>{if(location.hash==='#comentarios')history.replaceState(null,'',location.pathname+location.search);$('#qa-open').focus();});
  $('#qa-demo-login').addEventListener('click',()=>location.assign(login));
  $('#qa-order').addEventListener('change',render);
  $('#qa-cancel-reply').addEventListener('click',()=>{reply=null;composer();text.focus();});
  text.addEventListener('input',composer);
  form.addEventListener('submit',e=>{e.preventDefault();if(text.value.trim())submit('add',{body:text.value,parent:reply?.id||''},'Comentário publicado.');});
  picker.bind($('#qa-up'),()=>data.articleVote,v=>voted('',v));
  $('#qa-save').addEventListener('click',async()=>{
    if(saving)return;saving=true;
    try{
      await refreshSave();if(!saves.logged_in){location.assign(login);return;}
      if(saves.favorites_available===false)throw Error('Favoritos indisponíveis agora.');
      const next=!saves.favorites?.includes(path);
      const j=await json('/conta.php?action=favorite',{csrf:saves.csrf,path,on:next?'1':'0'});
      if(j.saved!==next)throw Error('Não foi possível atualizar os salvos.');
      await refreshSave();
      $('#qa-share-status').textContent=next?'Matéria salva.':'Removida dos salvos.';
    }catch(e){$('#qa-share-status').textContent=e.message;}
    finally{saving=false;}
  });
  const shareArticle=async()=>{
    if(navigator.share){try{await navigator.share({title:document.querySelector('h1')?.textContent,url:u.href});return;}catch(e){if(e.name==='AbortError')return;}}
    try{await navigator.clipboard.writeText(u.href);$('#qa-share-status').textContent='Link copiado.';}
    catch{window.prompt('Copie o link da matéria:',u.href);}
  };
  $('#qa-share').addEventListener('click',shareArticle);
  // Sempre o símbolo universal, inclusive no botão já existente ao fim do texto.
  const articleRoot=panel.closest('article')||panel.closest('main');
  if(articleRoot)for(const a of articleRoot.querySelectorAll('.share-row a.whatsapp-share,a.cl-wpp-icone,a.report-share')){
    const svg=$('#qa-share svg').cloneNode(true);a.replaceChildren(svg);
    a.classList.add('pl-share-clean');a.setAttribute('aria-label','Compartilhar matéria');a.title='Compartilhar matéria';a.href=u.href;a.removeAttribute('target');
    a.addEventListener('click',e=>{e.preventDefault();shareArticle();});
  }

  if(location.hash==='#comentarios')open();
})();
