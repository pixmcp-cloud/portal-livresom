/* Portal LivreSom: edições diárias e filtros editoriais. */
(function(){
'use strict';
const $=id=>document.getElementById(id),zone='America/Sao_Paulo';
// Mais Lidas com medição própria (plano estratégico Maikon 14/12/2026 23:17):
// cada abertura de matéria conta 1 leitura no servidor (dedupe por leitor/dia
// no mais-lidas-api.php); ranking só aparece com dados reais, nunca inventado.
(function(){const m=location.pathname.match(/^\/noticias\/([a-z0-9-]+)\.html$/);if(!m)return;
try{if(sessionStorage.getItem('pl-lida-'+m[1]))return;sessionStorage.setItem('pl-lida-'+m[1],'1')}catch(e){}
const body=JSON.stringify({slug:m[1]});
if(navigator.sendBeacon)navigator.sendBeacon('/mais-lidas-api.php',new Blob([body],{type:'application/json'}));
else fetch('/mais-lidas-api.php',{method:'POST',headers:{'Content-Type':'application/json'},body,keepalive:true}).catch(()=>{});})();
if(!$('ed-picker'))return;
const today=()=>{const p=new Intl.DateTimeFormat('en-CA',{timeZone:zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date());return ['year','month','day'].map(k=>p.find(x=>x.type===k).value).join('-')};
const shift=(date,delta)=>{const d=new Date(date+'T12:00:00Z');d.setUTCDate(d.getUTCDate()+delta);return d.toISOString().slice(0,10)};
// Linha da data do cabeçalho (ordens Maikon 14/12/2026): "AMESC · dia da semana, DD/MM/AAAA"
// + a data comemorativa principal do dia — TODO dia tem uma; quando caem várias,
// vale a de maior sentido comercial/popular/cívico (móveis calculadas têm prioridade).
const PL_DATAS_ANO=[["Ano Novo", "Dia Mundial do Introvertido", "Dia Nacional da Abreugrafia", "Dia Mundial do Braille", "Dia Nacional da Tipografia", "Dia de Reis", "Dia do Leitor", "Dia do Fotógrafo", "Dia do Fico", "Dia Nacional do Leitor Mirim", "Dia Internacional do Obrigado", "Dia Nacional do Bombeiro Civil", "Dia Nacional do Calendário", "Dia dos Enfermos", "Dia Mundial do Compositor", "Dia do Cortador de Cana-de-Açúcar", "Dia dos Tribunais de Contas", "Dia Internacional do Riso", "Dia do Cabeleireiro", "Dia do Farmacêutico", "Dia Mundial da Religião", "Dia contra a Intolerância Religiosa", "Dia Nacional da Medicina Integrativa", "Dia da Previdência Social", "Dia do Carteiro", "Dia Nacional da Bossa Nova", "Dia do Orador", "Dia do Portuário", "Dia Nacional da Visibilidade Trans", "Dia da Saudade", "Dia Mundial do Mágico"], ["Dia do Publicitário", "Dia de Iemanjá", "Dia do Advogado Trabalhista", "Dia Mundial de Combate ao Câncer", "Dia do Datiscopista", "Dia do Agente de Defesa Ambiental", "Dia Nacional do Gráfico", "Dia do Quadro do Magistério", "Dia do Zelador", "Dia do Atleta Profissional", "Dia Mundial do Enfermo", "Dia Nacional do Designer de Interiores", "Dia Mundial do Rádio", "Dia Mundial do Amor", "Dia de Luta contra o Câncer Infantil", "Dia do Repórter", "Dia Mundial do Gato", "Dia Nacional de Combate ao Alcoolismo", "Dia do Esportista", "Dia de Combate às Drogas", "Dia Nacional do Imigrante Italiano", "Dia do Auxiliar de Serviços Gerais", "Dia Nacional do Rotary", "Dia da Primeira Constituição Republicana", "Dia Nacional do Agronegócio", "Dia do Comediante", "Dia Nacional do Livro Didático", "Dia Mundial das Doenças Raras", "Dia Mundial das Doenças Raras"], ["Dia do Turismo", "Dia Nacional do Turismo", "Dia Mundial da Vida Selvagem", "Dia Mundial da Obesidade", "Dia do Filatelista", "Dia Internacional do Optometrista", "Dia do Fuzileiro Naval", "Dia Internacional da Mulher", "Dia Mundial do DJ", "Dia do Telefone", "Dia Mundial da Infância", "Dia do Bibliotecário", "Dia Mundial do Rim", "Dia do Vendedor de Livros", "Dia do Consumidor", "Dia de Conscientização Climática", "Dia de São Patrício", "Dia do DeMolay", "Dia Nacional do Artesão", "Dia Internacional da Felicidade", "Dia contra a Discriminação Racial", "Dia Mundial da Água", "Dia Mundial da Meteorologia", "Dia Mundial de Combate à Tuberculose", "Dia da Constituição do Império", "Dia do Cacau", "Dia Mundial do Teatro", "Dia do Revisor", "Dia Mundial do Piano", "Dia Mundial da Juventude", "Dia Nacional da Saúde e Nutrição"], ["Dia da Mentira", "Dia Internacional do Livro Infantil", "Dia Mundial do Autismo", "Dia Nacional do Parkinsoniano", "Dia do Propagandista Farmacêutico", "Dia Mundial da Atividade Física", "Dia Mundial da Saúde", "Dia Mundial de Combate ao Câncer", "Dia Nacional do Aço", "Dia da Engenharia", "Dia do Infectologista", "Dia do Hino Nacional Brasileiro", "Dia do Jovem", "Dia Pan-Americano", "Dia Mundial do Desenhista", "Dia Mundial da Voz", "Dia Nacional do Livro Infantil", "Dia Nacional do Livro Infantil", "Dia dos Povos Indígenas", "Dia do Diplomata", "Dia de Tiradentes", "Dia do Descobrimento do Brasil", "Dia Mundial do Livro", "Dia Nacional da Libras", "Dia do Contabilista", "Dia do Goleiro", "Dia da Empregada Doméstica", "Dia Nacional da Educação", "Dia Internacional da Dança", "Dia Nacional da Mulher"], ["Dia do Trabalhador", "Dia Nacional do Ex-Combatente", "Dia Mundial da Liberdade de Imprensa", "Dia do Calculista Estrutural", "Dia Nacional das Comunicações", "Dia do Cartógrafo", "Dia do Oftalmologista", "Dia Internacional da Cruz Vermelha", "Dia Mundial das Aves Migratórias", "Dia da Cozinheira", "Dia Nacional do Reggae", "Dia do Enfermeiro", "Dia da Abolição da Escravatura", "Dia do Seguro", "Dia do Assistente Social", "Dia do Gari", "Dia Mundial das Telecomunicações", "Dia Internacional dos Museus", "Dia do Defensor Público", "Dia Nacional do Pedagogo", "Dia da Língua Nacional", "Dia do Apicultor", "Dia Mundial da Tartaruga", "Dia do Telegrafista", "Dia da Indústria", "Dia Nacional de Combate ao Glaucoma", "Dia do Profissional Liberal", "Dia Mundial do Hambúrguer", "Dia do Estatístico", "Dia do Geólogo", "Dia Mundial sem Tabaco"], ["Dia Mundial do Leite", "Dia Internacional da Prostituta", "Dia Mundial da Bicicleta", "Dia das Crianças Vítimas de Agressão", "Dia Mundial do Meio Ambiente", "Dia Nacional do Teste do Pezinho", "Dia da Liberdade de Imprensa", "Dia Mundial dos Oceanos", "Dia do Porteiro", "Dia da Artilharia", "Dia da Marinha Brasileira", "Dia dos Namorados", "Dia de Santo Antônio", "Dia Mundial do Doador de Sangue", "Dia contra a Violência à Pessoa Idosa", "Dia da Unidade Nacional", "Dia Mundial de Combate à Desertificação", "Dia do Químico", "Dia Nacional do Cinema Brasileiro", "Dia do Revendedor", "Dia Mundial do Skate", "Dia do Orquidófilo", "Dia do Atleta Olímpico", "Dia de São João", "Dia do Imigrante", "Dia Internacional de Combate às Drogas", "Dia Nacional do Vôlei", "Dia Internacional do Orgulho LGBT", "Dia de São Pedro", "Dia do Caminhoneiro"], ["Dia do Hospital", "Dia do Bombeiro Brasileiro", "Dia contra a Discriminação Racial", "Dia Internacional do Cooperativismo", "Dia Mundial do Biquíni", "Dia da Criação do IBGE", "Dia Mundial do Chocolate", "Dia do Padeiro", "Dia da Revolução Constitucionalista", "Dia da Pizza", "Dia Mundial da População", "Dia do Engenheiro Florestal", "Dia Mundial do Rock", "Dia Nacional do Enfermo", "Dia Nacional dos Clubes", "Dia do Comerciante", "Dia de Proteção às Florestas", "Dia Nacional do Trovador", "Dia Nacional do Futebol", "Dia do Amigo", "Dia Nacional do Garimpeiro", "Dia do Cientista Social", "Dia do Guarda Rodoviário", "Dia Nacional do Suinocultor", "Dia do Colono e Motorista", "Dia dos Avós", "Dia de Prevenção de Acidentes de Trabalho", "Dia do Agricultor", "Dia Nacional da Identificação Civil", "Dia Internacional da Amizade", "Dia do Vira-Lata"], ["Dia do Selo", "Dia Mundial da Amamentação", "Dia do Tintureiro", "Dia do Padre", "Dia Nacional da Saúde", "Dia do Chefe de Escoteiros", "Dia Nacional do Documentário Brasileiro", "Dia Nacional de Combate ao Colesterol", "Dia Internacional dos Povos Indígenas", "Dia Nacional da Solidariedade Cristã", "Dia do Advogado", "Dia Nacional das Artes", "Dia do Economista", "Dia de Combate à Poluição", "Dia dos Solteiros", "Dia do Filósofo", "Dia do Patrimônio Histórico", "Dia do Estagiário", "Dia Mundial da Fotografia", "Dia do Vizinho", "Dia Nacional da Habitação", "Dia do Folclore", "Dia do Artista", "Dia Nacional da Infância", "Dia do Soldado", "Dia Internacional da Igualdade da Mulher", "Dia do Corretor de Imóveis", "Dia Nacional do Voluntariado", "Dia Nacional de Combate ao Fumo", "Dia Nacional da Esclerose Múltipla", "Dia do Nutricionista"], ["Dia do Caixeiro Viajante", "Dia do Repórter Fotográfico", "Dia do Biólogo", "Dia Mundial da Saúde Sexual", "Dia da Amazônia", "Dia do Alfaiate", "Independência do Brasil", "Dia Mundial da Alfabetização", "Dia do Administrador", "Dia Mundial de Prevenção do Suicídio", "Dia Nacional do Cerrado", "Dia Nacional da Recreação", "Dia do Agrônomo", "Dia Nacional do Frevo", "Dia do Cliente", "Dia de Proteção da Camada de Ozônio", "Dia do Transportador de Carga", "Dia Nacional da Televisão", "Dia Nacional do Teatro", "Dia do Gaúcho", "Dia da Árvore", "Dia Nacional da Fauna", "Dia Internacional da Língua de Sinais", "Dia do Soldador", "Dia Nacional do Trânsito", "Dia de São Cosme e Damião", "Dia Mundial do Turismo", "Dia Mundial de Combate à Raiva", "Dia Mundial do Coração", "Dia da Secretária"], ["Dia Internacional das Pessoas Idosas", "Dia Internacional da Não Violência", "Dia do Dentista", "Dia Mundial dos Animais", "Dia da Promulgação da Constituição de 1988", "Dia Nacional do Prefeito", "Dia do Compositor Brasileiro", "Dia do Nordestino", "Dia Mundial dos Correios", "Dia de Luta contra a Violência à Mulher", "Dia Nacional de Prevenção da Obesidade", "Dia das Crianças", "Dia Nacional do Fisioterapeuta", "Dia Nacional da Pecuária", "Dia dos Professores", "Dia Mundial da Alimentação", "Dia do Eletricista", "Dia do Médico", "Dia Nacional de Inovação", "Dia do Arquivista", "Dia Nacional do Contato", "Dia do Paraquedista", "Dia do Aviador", "Dia das Nações Unidas", "Dia Nacional da Saúde Bucal", "Dia do Trabalhador da Construção Civil", "Dia Mundial do Patrimônio Audiovisual", "Dia do Servidor Público", "Dia Nacional do Livro", "Dia do Comércio", "Halloween"], ["Dia de Todos os Santos", "Dia de Finados", "Dia da Instituição do Voto Feminino", "Dia do Inventor", "Dia Nacional da Cultura", "Dia Nacional do Riso", "Dia Nacional da Alfabetização", "Dia Mundial do Urbanismo", "Dia Nacional do Hoteleiro", "Dia Nacional de Combate à Surdez", "Dia dos Supermercados", "Dia do Diretor de Escola", "Dia Mundial da Gentileza", "Dia Nacional da Alfabetização", "Proclamação da República", "Dia Nacional dos Ostomizados", "Dia Internacional dos Estudantes", "Dia Nacional de Combate à Tuberculose", "Dia da Bandeira", "Dia da Consciência Negra", "Dia Nacional da Homeopatia", "Dia do Músico", "Dia de Combate ao Câncer Infantojuvenil", "Dia Mundial do Doador de Sangue", "Dia contra a Violência à Mulher", "Dia Nacional de Ação de Graças", "Dia Nacional de Combate ao Câncer", "Dia do Técnico de Segurança do Trabalho", "Dia Nacional da Onça-Pintada", "Dia do Síndico"], ["Dia Mundial de Luta contra a AIDS", "Dia Nacional do Samba", "Dia das Pessoas com Deficiência", "Dia da Propaganda", "Dia Internacional do Voluntário", "Dia de São Nicolau", "Dia Nacional da Assistência Social", "Dia da Família", "Dia Nacional do Fonoaudiólogo", "Dia Internacional dos Direitos Humanos", "Dia do Arquiteto e Urbanista", "Dia Internacional da Neutralidade", "Dia do Marinheiro", "Dia Nacional do Ministério Público", "Dia do Jardineiro", "Dia do Reservista", "Dia Nacional do Design Gráfico", "Dia Internacional dos Migrantes", "Dia Nacional da Aromaterapia", "Dia do Mecânico", "Dia do Atleta", "Dia Nacional da Consciência Ecológica", "Dia do Vizinho", "Véspera de Natal", "Natal", "Dia da Lembrança", "Dia de Preparação para Epidemias", "Dia do Salva-Vidas", "Dia Internacional da Diversidade Biológica", "Dia da Esperança", "Réveillon"]];
function plDataComemorativa(y,m,d){
 const dia=(a,b,c)=>Date.UTC(a,b-1,c),hoje=dia(y,m,d);
 const a=y%19,b=Math.floor(y/100),c=y%100,dd2=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-dd2-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,n=Math.floor((a+11*h+22*l)/451),mesP=Math.floor((h+l-7*n+114)/31),diaP=((h+l-7*n+114)%31)+1;
 const pascoa=dia(y,mesP,diaP),dif=Math.round((hoje-pascoa)/864e5);
 const nth=(mm,wd,nthN)=>{const primeiro=new Date(dia(y,mm,1)).getUTCDay();return m===mm&&d===1+((wd-primeiro+7)%7)+(nthN-1)*7};
 const ultimo=(mm,wd)=>{const ultimoDia=new Date(dia(y,mm+1,0)).getUTCDate(),ultimoWd=new Date(dia(y,mm,ultimoDia)).getUTCDay();return m===mm&&d===ultimoDia-((ultimoWd-wd+7)%7)};
 if(nth(5,0,2))return 'Dia das Mães';
 if(nth(8,0,2))return 'Dia dos Pais';
 if(dif===0)return 'Páscoa';
 if(dif===-2)return 'Sexta-feira Santa';
 if(dif===-47||dif===-48)return 'Carnaval';
 if(dif===60)return 'Corpus Christi';
 if(ultimo(11,5))return 'Black Friday';
 return PL_DATAS_ANO[m-1][d-1];
}
function plLinhaData(y,m,d){
 const semana=new Intl.DateTimeFormat('pt-BR',{timeZone:'UTC',weekday:'long'}).format(new Date(Date.UTC(y,m-1,d,12)));
 const data=String(d).padStart(2,'0')+'/'+String(m).padStart(2,'0')+'/'+y;
 const comem=plDataComemorativa(y,m,d);
 return 'AMESC · '+semana+', '+data+(comem?' · '+comem:'');
}
const label=date=>new Intl.DateTimeFormat('pt-BR',{timeZone:zone,weekday:'long',day:'2-digit',month:'long',year:'numeric'}).format(new Date(date+'T12:00:00Z'));
const validDate=d=>typeof d==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(d)&&!isNaN(Date.parse(d+'T12:00:00Z'))&&new Date(d+'T12:00:00Z').toISOString().slice(0,10)===d;
let current=today(),day=current,cat='todas',city='todas',records=[],bySlug=new Map(),loaded=false,ticker=[],idx=0,loading=false;
if(location.hash==='#videos'||location.hash==='#tv-amesc')location.replace('/videos.html'+location.hash);if(location.hash==='#horoscopo')location.replace('/horoscopo.html');if(location.hash==='#tempo')location.replace('/tempo.html');
const q=new URLSearchParams(location.search).get('dia');if(validDate(q)&&q<=current)day=q;
const requestedCategory=new URLSearchParams(location.search).get('categoria');if(['politica','amesc','policia','esporte','escolas'].includes(requestedCategory))cat=requestedCategory;
const nav=[...document.querySelectorAll('.main-nav .nav-link[data-filter]')],select=$('city-select'),headline=document.querySelector('.headline'),grid=$('news-grid'),schools=$('escolas'),latest=document.querySelector('.sidebar .latest'),note=$('filter-note'),breaking=$('breaking-text');
function slug(el){for(const a of el.querySelectorAll('a[href]')){const u=new URL(a.getAttribute('href'),location.href);if(u.origin!==location.origin)continue;const p=u.pathname.match(/^\/(?:noticias\/)?([a-z0-9-]+)\.html$/);if(p&&bySlug.has(p[1]))return p[1]}return null}
const category=(rec,el)=>el?.dataset.cat||rec.data_cat|| (rec.secao==='escolas'?'escolas':rec.categoria_key==='policia'?'policia':rec.categoria_key==='esporte'?'esporte':rec.cidade_key==='torres'?'torres':'amesc');
const isPolitics=rec=>rec.categoria_key==='politica'||rec.data_cat==='politica'||String(rec.categoria||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase()==='politica';
function matches(rec,el){return !!rec&&rec.data===day&&(city==='todas'||window.PortalMunicipios.belongs(rec,city))&&(cat==='todas'||(cat==='politica'?isPolitics(rec):category(rec,el)===cat))}
function hide(el,yes){if(el)el.classList.toggle('hidden',yes)}
function create(tag,txt,cls){const e=document.createElement(tag);if(txt!==undefined)e.textContent=txt;if(cls)e.className=cls;return e}
function addMissing(){if(!grid)return;const existing=new Set([...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')].map(slug));for(const rec of records){if(existing.has(rec.slug))continue;const a=create('article',undefined,'news-card ed-extra'),body=create('div',undefined,'news-body'),meta=create('p',rec.categoria+' · '+rec.cidade+' · '+rec.data.split('-').reverse().join('/'),'news-meta'),h=create('h3'),link=create('a',rec.titulo);a.dataset.slug=rec.slug;a.dataset.cat=category(rec);a.dataset.city=rec.cidade_key||'regiao';link.href=window.PortalMunicipios.url(rec);h.append(link);body.append(meta,h,create('p',rec.resumo||''));const img=rec.imagem;if(typeof img==='string'&&/^[a-zA-Z0-9_.-]+\.(?:jpg|jpeg|png|webp)$/i.test(img)&&!img.includes('..')){const f=create('figure',undefined,'news-thumb'),im=create('img');im.src='/images/'+img;im.alt=rec.img_alt||rec.titulo;im.loading='lazy';im.addEventListener('error',()=>f.remove());f.append(im);a.append(f);if(rec.imagem_credito)a.append(create('p',rec.imagem_credito,'img-caption'))}a.append(body);grid.append(a)}}
// Selo editorial: somente apresentação; categoria vem do registro original.
function normalizeTheme(v){return String(v||'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().toLowerCase()}
function decorateTheme(card,rec){
 if(!rec||!rec.categoria)return;
 const meta=card.querySelector('.news-meta,.section-label');
 if(!meta||meta.querySelector('.pl-category-badge'))return;
 const label=String(rec.categoria).trim(),key=normalizeTheme(label);
 if(!label)return;
 const original=meta.textContent.trim(),parts=original.split(' · ');
 if(normalizeTheme(parts[0])===key)parts.shift();
 const rest=parts.join(' · ');
 const badge=create('span',label,'pl-category-badge');
 badge.dataset.theme=key.replace(/[^a-z0-9]+/g,'-');
 meta.classList.add('pl-category-meta');
 meta.replaceChildren(badge);
 if(rest)meta.append(document.createTextNode(' · '+rest));
}
function refreshTheme(card){if(card)decorateTheme(card,bySlug.get(slug(card)))}
const themeObserver=new MutationObserver(changes=>{
 const cards=new Set();
 for(const m of changes){
  const el=m.target.nodeType===1?m.target:m.target.parentElement;
  const card=el?.closest('.headline,.news-card');if(card)cards.add(card);
  for(const n of m.addedNodes){if(n.nodeType!==1)continue;if(n.matches('.headline,.news-card'))cards.add(n);for(const k of n.querySelectorAll('.headline,.news-card'))cards.add(k)}
 }
 for(const card of cards)refreshTheme(card);
});
for(const target of [$('home-content'),$('pl-busca-grade')])if(target)themeObserver.observe(target,{childList:true,subtree:true,characterData:true});
function decorate(main){
 for(const el of main){
  const rec=bySlug.get(slug(el));if(!rec)continue;
  const body=el.querySelector('.headline-body,.news-card-body,.news-body')||el;
  const lead=el.classList.contains('headline')?body.querySelector('.headline-lead'):[...body.children].find(e=>e.tagName==='P'&&!e.matches('.source,.byline,.img-caption,.news-meta'));
  if(lead)lead.classList.add('home-summary');
  // Hide only duplicate lengthy paragraphs in the feed, preserve source HTML and article pages.
  if(el.classList.contains('headline')){for(const p of body.querySelectorAll('.headline-lead'))p.hidden=p!==lead;
   let flag=body.querySelector('.home-archive-notice');if(!flag){flag=create('p','', 'home-archive-notice');body.prepend(flag)}flag.hidden=day===current;flag.textContent='Notícia de '+label(day)+' · consulte avisos atuais na aba Tempo.';
  }
  if(!body.querySelector('.home-actions')){const link=body.querySelector('h1 a,h3 a');if(link){const a=create('a','Ler notícia'),b=create('a','▶ Ouvir notícia','home-listen'),wrap=create('div',undefined,'home-actions');a.href=link.href;b.href=link.href+'#pl-audio';wrap.append(a,b);body.append(wrap)}}
  window.PortalHomeAudio?.decorate(el,rec,body,body.querySelector('.home-actions'));
  decorateTheme(el,rec);
 }
}

// Letreiro mobile da linha da data (ordem Maikon 14/12/2026): se não couber no
// celular, corre da direita pra esquerda suave; pausa em toque/hover/foco.
function plLetreiroData(){
 const box=document.querySelector('#inicio .masthead-date'),track=box&&box.querySelector('.pl-date-track');
 if(!box||!track)return;
 track.querySelector('.pl-date-clone')?.remove();box.classList.remove('pl-marquee');
 if(innerWidth>768||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
 if(track.scrollWidth<=box.clientWidth)return;
 const clone=document.createElement('span');clone.className='pl-date-clone';clone.setAttribute('aria-hidden','true');
 for(const el of [...track.children]){const c=el.cloneNode(true);c.removeAttribute('id');c.querySelectorAll('[id]').forEach(x=>x.removeAttribute('id'));if(c.tagName==='BUTTON'){c.tabIndex=-1;c.removeAttribute('aria-controls')}clone.append(c)}
 track.append(clone);box.classList.add('pl-marquee');
}
addEventListener('resize',plLetreiroData);
// Temperatura atual ao lado do AMESC (ordem Maikon 14/12/2026 20:25):
// "🌡 XX°C · AMESC · dia da semana, data · data comemorativa". Fonte MET Norway
// via /tempo-api.php (Sombrio, cache do servidor); valor da hora corrente,
// cache local de 1h, atualização a cada virada de hora. Se a fonte falhar,
// omite — nunca inventar temperatura.
function plTemperaturaAtual(cb){
 const H=3600000,hora=Math.floor(Date.now()/H);
 try{const c=JSON.parse(localStorage.getItem('pl-temp-sombrio')||'null');if(c&&c.h===hora&&Number.isFinite(c.v)){cb(c.v);return}}catch(e){}
 fetch('/tempo-api.php?city=sombrio',{signal:AbortSignal.timeout?AbortSignal.timeout(12000):undefined}).then(r=>{if(!r.ok)throw 0;return r.json()}).then(data=>{
  const ts=data&&data.properties&&data.properties.timeseries;if(!Array.isArray(ts))throw 0;
  const agora=Date.now();let melhor=null;
  for(const row of ts){const t=Date.parse(row.time),v=row.data&&row.data.instant&&row.data.instant.details&&row.data.instant.details.air_temperature;
   if(Number.isFinite(t)&&Number.isFinite(v)&&t<=agora+30*60000&&(!melhor||t>melhor.t))melhor={t,v};}
  if(!melhor||agora-melhor.t>3*H)throw 0;
  const v=Math.round(melhor.v);
  try{localStorage.setItem('pl-temp-sombrio',JSON.stringify({h:hora,v}))}catch(e){}
  cb(v);
 }).catch(()=>{});
}
function plTemperaturaHora(cb){plTemperaturaAtual(cb);let ultima=Math.floor(Date.now()/3600000);setInterval(()=>{const h=Math.floor(Date.now()/3600000);if(h!==ultima){ultima=h;plTemperaturaAtual(cb)}},60000);}

// Temperatura no INÍCIO da linha, antes do AMESC (decisão final Maikon 14/12/2026 20:26).
(function(){const track=document.querySelector('#inicio .masthead-date .pl-date-track');if(!track)return;
let el=track.querySelector('.pl-temp');
plTemperaturaHora(v=>{if(!el){el=document.createElement('span');el.className='pl-temp';el.style.whiteSpace='nowrap';track.insertBefore(el,track.firstChild)}
 el.textContent='🌡 '+v+'°C · ';el.title='Temperatura atual em Sombrio (MET Norway)';plLetreiroData();});})();


// Feed infinito com data sempre à mostra (ordem Maikon 15/12/2026 23:13):
// no feed principal as matérias de todos os dias aparecem em ordem, com faixa
// separadora por dia (Hoje/Ontem/data por extenso) fixa ao rolar (sticky).
// Idempotente: só reordena/insere quando a assinatura da grade muda.
let plFeedAssinatura='';
function plRotuloDia(data){
 const base=label(data);
 const cap=base.charAt(0).toUpperCase()+base.slice(1);
 if(data===current)return 'Hoje — '+cap;
 if(data===shift(current,-1))return 'Ontem — '+cap;
 return cap;
}
function plSeparadoresFeed(ativo){
 if(!grid)return;
 if(!ativo){
  grid.querySelectorAll(':scope > .pl-dia-sep').forEach(e=>e.remove());
  plFeedAssinatura='';
  return;
 }
 const cards=[...grid.querySelectorAll(':scope > .news-card')].filter(el=>bySlug.get(slug(el)));
 const ordenados=[...cards].sort((a,b)=>{
  const ra=bySlug.get(slug(a)),rb=bySlug.get(slug(b));
  if(!!ra.fixado!==!!rb.fixado)return ra.fixado?-1:1;
  if(ra.data!==rb.data)return ra.data<rb.data?1:-1;
  const ha=ra.hora||'',hb=rb.hora||'';
  if(ha!==hb)return ha<hb?1:-1;
  return (rb.ordem||0)-(ra.ordem||0);
 });
 const assinatura=ordenados.map(el=>slug(el)).join('|')+'@'+current;
 if(assinatura===plFeedAssinatura&&grid.querySelector(':scope > .pl-dia-sep'))return;
 plFeedAssinatura=assinatura;
 grid.querySelectorAll(':scope > .pl-dia-sep').forEach(e=>e.remove());
 let diaAtual=null;
 for(const el of ordenados){
  const rec=bySlug.get(slug(el));
  if(!rec.fixado&&rec.data!==diaAtual){
   diaAtual=rec.data;
   const sep=create('div',plRotuloDia(rec.data),'pl-dia-sep');
   sep.dataset.dia=rec.data;
   sep.setAttribute('role','heading');
   sep.setAttribute('aria-level','3');
   grid.append(sep);
  }
  grid.append(el);
 }
}

function render(){const dateEl=$('data-hoje');if(dateEl){dateEl.textContent=plLinhaData(+day.slice(0,4),+day.slice(5,7),+day.slice(8,10)).replace('AMESC · ','');dateEl.title=label(day);}$('ed-date').textContent=(day===current?'Hoje · ':'Arquivo · ')+label(day);$('ed-picker').max=current;$('ed-picker').value=day;$('ed-next').disabled=day>=current;$('ed-today').disabled=day===current;
// Banner Web Rádio só na página inicial (ordem Maikon 14/12/2026 21:12):
// some em editoria, cidade, arquivo e busca; mini-player continua tocando.
const plRadioBanner=document.querySelector('#inicio .pl-web-radio.pl-radio-banner');if(plRadioBanner){const buscaAtiva=!!($('pl-busca-input')?.value||'').trim();plRadioBanner.hidden=!(cat==='todas'&&city==='todas'&&day===current&&!buscaAtiva)}
const plCapa=$('pl-editoria-capa');if(plCapa){const capas={policia:['capa-policia-oficial-maikon-20261214','Portal LivreSom — Polícia: segurança, investigação, ocorrências e operações'],politica:['capa-politica-oficial-maikon-20261214','Portal LivreSom — Política: cobertura, análises, bastidores e debates'],esporte:['capa-esporte-oficial-maikon-20261214-v4','Portal LivreSom — Esporte profissional e amador: futebol, campeonatos, bastidores e informação']};const c=capas[cat];if(c){const im=$('pl-editoria-capa-img');im.src='/'+c[0]+'-1200.webp';im.srcset='/'+c[0]+'-800.webp 800w, /'+c[0]+'-1200.webp 1200w, /'+c[0]+'.webp 1752w';im.sizes='(max-width:768px) 100vw, (max-width:1024px) 992px, 1200px';im.alt=c[1];plCapa.hidden=false;const og=document.querySelector('meta[property="og:image"]');if(og)og.content='https://portal.livresom.com/'+c[0]+'-og.jpg'}else plCapa.hidden=true}window.PLJogos?.toggle(cat==='esporte')
syncLed();if(!loaded)return;const main=[...document.querySelectorAll('.headline,#news-grid .news-card,#escolas .news-card')];const plFeedPrincipal=cat==='todas'&&city==='todas'&&day===current&&!($('pl-busca-input')?.value||'').trim();for(const el of main){const rec=bySlug.get(slug(el));const naGrade=!!el.closest('#news-grid');hide(el,rec?.fixado?!plFeedPrincipal:(plFeedPrincipal&&naGrade?!rec:!matches(rec,el)))}plSeparadoresFeed(plFeedPrincipal);if(schools)hide(schools,!schools.querySelector('.news-card:not(.hidden)'));if(latest){for(const item of latest.querySelectorAll('.latest-list li'))hide(item,!matches(bySlug.get(slug(item)),item));hide(latest,!latest.querySelector('.latest-list li:not(.hidden)'))}
decorate(main);const count=records.filter(r=>matches(r,main.find(el=>slug(el)===r.slug)));window.PortalHomeAudio?.setSelection?.([day,cat,city].join('|'),count.map(r=>r.slug));window.PortalHomeAudio?.reconcile();const stamp=$('pl-last-update');if(stamp){const latestHour=records.filter(r=>r.data===day&&typeof r.hora==='string'&&/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(r.hora)).map(r=>r.hora).sort().pop();stamp.textContent=latestHour?'atualizado às '+latestHour:''}$('ed-count').textContent=plFeedPrincipal?(count.length?count.length+' notícias de hoje — role para ver os dias anteriores, separados por data.':'Role para ver as notícias dos dias anteriores, separadas por data.'):(count.length?count.length+' notícias nesta edição.':'Nenhuma notícia nesta edição com os filtros selecionados. Veja o dia anterior ou altere a data.');if(latest){const t=latest.querySelector('.section-title span');if(t)t.textContent=day===current?'Últimas notícias':'Notícias do arquivo'}if(note){note.textContent=(cat==='politica'?'POLÍTICA · Santa Catarina, Governo Federal e decisões relevantes para a região. ':'')+(count.length?'':'Nenhuma notícia para esta seleção.');note.hidden=!note.textContent.trim()}
const empty=$('home-empty');if(empty){empty.hidden=!!count.length;$('home-empty-title').textContent=day===current?'Ainda não há notícias nesta seleção':'Nenhuma notícia nesta seleção';$('home-empty-text').textContent='Escolha outra cidade ou consulte as edições anteriores.';}
 const bar=breaking?.closest('.breaking');if(bar){bar.hidden=!count.length;const lab=bar.querySelector('.breaking-label');if(lab)lab.textContent=day===current?'ÚLTIMAS':'ARQUIVO';}
 if(grid)hide(grid,!grid.querySelector('.news-card:not(.hidden)'));ticker=count.map(r=>r.titulo);idx=0;if(breaking)breaking.textContent=ticker[0]||'Nenhuma notícia nesta edição';document.documentElement.dataset.edReady='1';nav.forEach(b=>{const a=b.dataset.filter===cat;b.classList.toggle('active',a);b.setAttribute('aria-pressed',String(a))});document.querySelector('.main-nav a[href="#escolas"]')?.classList.toggle('active',cat==='escolas');if(select)select.value=city;plLetreiroData();
}
function setDay(d){if(!validDate(d)||d>current)return;day=d;const u=new URL(location.href);if(d===current)u.searchParams.delete('dia');else u.searchParams.set('dia',d);history.replaceState(null,'',u);render()}
let plMaisLidasFeito=false;
function plMaisLidas(){if(plMaisLidasFeito)return;const bloco=$('pl-mais-lidas'),lista=$('pl-mais-lidas-lista');if(!bloco||!lista)return;plMaisLidasFeito=true;
fetch('/mais-lidas-api.php',{cache:'no-cache'}).then(r=>r.ok?r.json():null).then(d=>{
 const itens=(d&&Array.isArray(d.itens)?d.itens:[]).filter(i=>bySlug.has(i.slug)&&i.leituras>0).slice(0,5);
 if(itens.length<3)return; // sem medição suficiente, bloco continua oculto
 lista.replaceChildren(...itens.map(i=>{const li=create('li'),a=create('a',bySlug.get(i.slug).titulo);a.href='/noticias/'+i.slug+'.html';li.append(a,create('span',' · '+i.leituras+(i.leituras===1?' leitura':' leituras'),'pl-mais-lidas-n'));return li}));
 bloco.hidden=false;
}).catch(()=>{})}
async function fetchNews(){if(loading)return;loading=true;try{const r=await fetch('/noticias.json',{cache:'no-cache',signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error();const d=await r.json();if(!Array.isArray(d)||!d.length||d.some(x=>!validDate(x.data)||!/^[a-z0-9-]+$/.test(x.slug)||typeof x.titulo!=='string')||new Set(d.map(x=>x.slug)).size!==d.length)throw Error();window.PortalHomeAudio?.refresh();records=d;bySlug=new Map(d.map(x=>[x.slug,x]));
// Nunca tela vazia (plano 14/12/2026 23:17): se hoje ainda não tem edição
// (madrugada/virada), abre na última edição com notícias.
if(!new URLSearchParams(location.search).get('dia')&&day===current&&!records.some(r=>r.data===current&&!r.fixado)){const ultima=records.filter(r=>!r.fixado).map(r=>r.data).sort().pop();if(ultima&&ultima<current)day=ultima}document.querySelectorAll('.ed-extra').forEach(e=>e.remove());addMissing();loaded=true;render();plMaisLidas();document.querySelectorAll('#pl-busca-grade .news-card').forEach(refreshTheme)}catch(e){if(!loaded){$('ed-count').textContent='Não foi possível carregar o arquivo. Atualize a página para tentar novamente.';if(breaking)breaking.textContent='Arquivo temporariamente indisponível'}}finally{loading=false}}
function clock(){const t=today();if(t!==current){const follow=day===current;current=t;if(follow)setDay(t);else render();fetchNews()}}
$('ed-prev').addEventListener('click',()=>setDay(shift(day,-1)));$('ed-next').addEventListener('click',()=>setDay(shift(day,1)));$('ed-today').addEventListener('click',()=>setDay(current));$('ed-picker').addEventListener('change',e=>setDay(e.target.value));
document.querySelector('.main-nav a[href="#escolas"]')?.addEventListener('click',e=>{e.preventDefault();cat='escolas';city='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})});
function syncCategoryURL(){const u=new URL(location.href);if(cat!=='todas')u.searchParams.set('categoria',cat);else u.searchParams.delete('categoria');history.replaceState(null,'',u)}
function resetHome(e){
 e?.preventDefault();cat='todas';city='todas';day=current;
 const u=new URL(location.href);for(const key of ['categoria','dia','busca'])u.searchParams.delete(key);u.hash='';history.replaceState(null,'',u);
 const search=$('pl-busca-input'),clear=$('pl-busca-limpar');if(search&&search.value){search.value='';if(clear)clear.click();search.blur()}
 render();window.scrollTo({top:0,behavior:'auto'});
}
nav.forEach(b=>b.addEventListener('click',e=>{if(b.dataset.filter==='todas'){resetHome(e);return}cat=b.dataset.filter;city='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})}));
document.querySelector('.masthead .logo[href="#inicio"]')?.addEventListener('click',resetHome);
// Links HTTPS universais: fallback normal em qualquer dispositivo.
// Android Chrome: encaminhamento explícito ao Instagram instalado, com fallback HTTPS.
for(const a of document.querySelectorAll('[data-pl-instagram]'))a.addEventListener('click',e=>{
 if(e.defaultPrevented||e.button!==0||e.ctrlKey||e.metaKey||e.shiftKey||e.altKey)return;
 const ua=navigator.userAgent;
 if(/Android/i.test(ua)&&/Chrome\//i.test(ua)&&!/(; wv\)|Instagram|FBAN|FBAV|EdgA|OPR|SamsungBrowser)/i.test(ua)){
  e.preventDefault();
  location.href='intent://www.instagram.com/portal.livresom/#Intent;scheme=https;package=com.instagram.android;S.browser_fallback_url='+encodeURIComponent(a.href)+';end';
 }
});
select?.addEventListener('change',()=>{city=select.value;cat='todas';syncCategoryURL();render();$('noticias')?.scrollIntoView({behavior:'smooth'})});
$('home-previous')?.addEventListener('click',()=>setDay(shift(day,-1)));
$('home-latest')?.addEventListener('click',()=>{cat='todas';city='todas';syncCategoryURL();const ultima=records.filter(r=>!r.fixado).map(r=>r.data).sort().pop();if(ultima)day=ultima<=current?ultima:current;render();$('noticias')?.scrollIntoView({behavior:'smooth'})});
const archiveToggle=$('pl-date-toggle'),archiveControls=$('pl-archive-controls');
archiveToggle?.addEventListener('click',()=>{if(!archiveControls)return;archiveControls.hidden=!archiveControls.hidden;archiveToggle.setAttribute('aria-expanded',String(!archiveControls.hidden));if(!archiveControls.hidden)$('ed-picker')?.focus()});
 let tickerPaused=matchMedia('(prefers-reduced-motion: reduce)').matches;
 const br=breaking?.closest('.breaking');if(br){const b=create('button',tickerPaused?'▶':'Ⅱ','breaking-toggle');b.type='button';b.setAttribute('aria-label',tickerPaused?'Retomar manchetes':'Pausar manchetes');b.addEventListener('click',()=>{tickerPaused=!tickerPaused;b.textContent=tickerPaused?'▶':'Ⅱ';b.setAttribute('aria-label',tickerPaused?'Retomar manchetes':'Pausar manchetes')});br.append(b)}
 const led=$('led-track');if(led)led.innerHTML+=led.innerHTML;
const ledWrap=led?.closest('.led-ticker')||led?.parentElement?.parentElement;const ledStamp=(led?.textContent||'').match(/ATUALIZADO EM (\d{2})\/(\d{2})/i);function syncLed(){if(ledWrap){const same=ledStamp&&current.slice(5)===ledStamp[2]+'-'+ledStamp[1]&&day===current;ledWrap.hidden=!same;ledWrap.style.display=same?'':'none'}}
if(ledWrap){const b=create('button','Ⅱ','led-toggle');b.type='button';b.setAttribute('aria-label','Pausar letreiro');b.addEventListener('click',()=>{const paused=ledWrap.classList.toggle('led-paused');b.textContent=paused?'▶':'Ⅱ';b.setAttribute('aria-label',paused?'Retomar letreiro':'Pausar letreiro')});ledWrap.append(b)}
setInterval(()=>{if(!tickerPaused&&breaking&&ticker.length){idx=(idx+1)%ticker.length;breaking.textContent=ticker[idx]}},6000);setInterval(clock,1000);setInterval(fetchNews,300000);document.addEventListener('visibilitychange',()=>{if(!document.hidden){clock();fetchNews()}});
render();fetchNews();
async function mini(){try{const r=await fetch('/tempo-api.php?city=sombrio',{signal:AbortSignal.timeout(15000)}),d=await r.json();if(!r.ok||d.portal_stale)throw Error();const floor=Math.floor(Date.now()/3600000)*3600000,x=d.properties.timeseries.find(x=>Date.parse(x.time)>=floor);if(!x||Date.parse(x.time)>floor+3600000)throw Error();const t=x.data.instant.details.air_temperature;if(!Number.isFinite(t))throw Error();if($('mini-temp'))$('mini-temp').textContent=Math.round(t)+'°C';if($('mini-cond'))$('mini-cond').textContent='Previsão · Sombrio'}catch(e){if($('mini-temp'))$('mini-temp').textContent='—';if($('mini-cond'))$('mini-cond').textContent='Tempo indisponível · Sombrio'}}
if($('mini-temp')){mini();setInterval(mini,1800000);}
})();
