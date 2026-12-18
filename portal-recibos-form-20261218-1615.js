/* Formulário do gerador de recibo de patrocínio — Portal LivreSom.
   Gerar SÓ no clique explícito em Gerar recibo (18/12/2026 16:05: a
   prévia/Enter gerou recibos fantasma). Enter não envia, clique duplo
   é travado e o token de idempotência do formulário impede duplicar.
   Arquivo externo versionado (18/12/2026): o JS inline era bloqueado pelo
   CSP da página e o celular ficava com permuta travada e resumo vazio.
   Digitar o % em dinheiro atualiza a permuta (100 − dinheiro, campo
   travado) e o resumo já descontando os 30% do Portal, ao vivo.
   Descrição por plano (18/12/2026 16:14): R$ 100 = rodapé + página
   simples; R$ 200 = rodapé, banner + página premium; personalizado
   escolhe a descrição nos botões de plano. */
(function () {
  'use strict';
  function init() {
    var inicio = document.getElementById('inicio');
    var venc = document.getElementById('vencimento');
    var prev = document.getElementById('divisao-preview');
    if (!prev) return;
    var valorInput = document.getElementById('valor');
    var pers = document.getElementById('valor-personalizado');
    var pctDin = document.getElementById('pct-dinheiro');
    var pctPerm = document.getElementById('pct-permuta');
    function brl(c) {
      return 'R$ ' + (c / 100).toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
    function parse(v) {
      v = (v || '').replace(/[^0-9.,]/g, '');
      if (v.indexOf(',') >= 0) v = v.replace(/\./g, '').replace(',', '.');
      var n = parseFloat(v);
      return isNaN(n) ? 0 : Math.round(n * 100);
    }
    function opcao() {
      var r = document.querySelector('input[name=valor_opcao]:checked');
      return r ? r.value : '200';
    }
    function total() {
      var o = opcao();
      return o === '100' ? 10000 : (o === '200' ? 20000 : parse(valorInput.value));
    }
    function clampPct(el) {
      var n = parseInt(el.value, 10);
      if (isNaN(n)) n = 0;
      return Math.max(0, Math.min(100, n));
    }
    var descPlano = document.getElementById('descricao-plano');
    var textosPlano = {
      simples: '<b>📄 Patrocínio de rodapé + página simples</b>' +
        'Descrição que vai no recibo: patrocínio de rodapé na coluna, sinalizado como patrocínio, ' +
        'com página simples do patrocinador no Portal, informações do negócio e botão de contato.',
      premium: '<b>⭐ Patrocínio de rodapé, banner + página premium</b>' +
        'Descrição que vai no recibo: patrocínio de rodapé e banner na coluna, sinalizado como patrocínio, ' +
        'com página premium exclusiva do patrocinador, botão de pedidos/contato e áudio da propaganda.'
    };
    function planoEscolhido() {
      var o = opcao();
      if (o === '100') return 'simples';
      if (o === '200') return 'premium';
      var r = document.querySelector('input[name=plano]:checked');
      return r ? r.value : 'premium';
    }
    function atualiza() {
      var o = opcao();
      pers.hidden = o !== 'personalizado';
      if (descPlano) descPlano.innerHTML = textosPlano[planoEscolhido()];
      valorInput.required = o === 'personalizado';
      var pd = clampPct(pctDin), pp = 100 - pd;
      pctPerm.value = pp;
      var c = total(), p = Math.round(c * 0.30), col = c - p;
      var perm = Math.round(col * pp / 100), colDin = col - perm;
      if (c > 0) {
        prev.innerHTML =
          '<div class="linha total"><span>Valor total do patrocínio</span><span>' + brl(c) + '</span></div>' +
          '<div class="linha"><span>− 30% do Portal (sempre em dinheiro)</span><span>' + brl(p) + '</span></div>' +
          '<div class="linha sobra"><span>Sobra pro colunista (70%)</span><span>' + brl(col) + '</span></div>' +
          '<div class="linha"><span>&nbsp;&nbsp;em dinheiro (' + pd + '%)</span><span>' + brl(colDin) + '</span></div>' +
          '<div class="linha"><span>&nbsp;&nbsp;em permuta (' + pp + '%, automático)</span><span>' + brl(perm) + '</span></div>';
      } else {
        prev.textContent = 'Informe o valor personalizado para ver o total já descontando os 30% do Portal.';
      }
    }
    document.querySelectorAll('input[name=valor_opcao]').forEach(function (r) {
      r.addEventListener('change', atualiza);
      r.addEventListener('click', atualiza);
    });
    document.querySelectorAll('input[name=plano]').forEach(function (r) {
      r.addEventListener('change', atualiza);
      r.addEventListener('click', atualiza);
    });
    ['input', 'change', 'keyup'].forEach(function (ev) {
      valorInput.addEventListener(ev, atualiza);
      pctDin.addEventListener(ev, atualiza);
    });
    inicio.addEventListener('change', function () {
      if (!inicio.value) return;
      var d = new Date(inicio.value + 'T12:00:00');
      d.setDate(d.getDate() + 30);
      venc.value = d.toISOString().slice(0, 10);
    });
    function marca(el, msg) {
      el.classList.add('invalido');
      el.setAttribute('aria-invalid', 'true');
      var e = document.getElementById('erro-' + el.id);
      if (e) { e.textContent = msg; e.classList.add('mostrar'); }
      return false;
    }
    function limpa(el) {
      el.classList.remove('invalido');
      el.removeAttribute('aria-invalid');
      var e = document.getElementById('erro-' + el.id);
      if (e) { e.textContent = ''; e.classList.remove('mostrar'); }
      return true;
    }
    function pctValido(el) {
      return el.value.trim() !== '' && /^\d{1,3}$/.test(el.value.trim()) && +el.value >= 0 && +el.value <= 100;
    }
    function validaCampo(el) {
      if (el.id === 'cliente') return el.value ? limpa(el) : marca(el, 'Escolha o patrocínio ativo publicado na coluna.');
      if (el.id === 'valor') {
        if (opcao() !== 'personalizado') return limpa(el);
        return parse(el.value) > 0 ? limpa(el) : marca(el, 'Informe um valor maior que zero, ex.: 350,00.');
      }
      if (el.id === 'pct-dinheiro') return pctValido(el) ? limpa(el) : marca(el, 'Percentual em dinheiro de 0% a 100%. A permuta completa sozinha.');
      if (el.id === 'inicio') return el.value ? limpa(el) : marca(el, 'Informe o início da vigência.');
      if (el.id === 'vencimento') {
        if (!el.value) return marca(el, 'Informe o vencimento.');
        if (inicio.value && el.value < inicio.value) return marca(el, 'O vencimento não pode ser antes do início da vigência.');
        if (inicio.value && (new Date(el.value) - new Date(inicio.value)) / 86400000 > 366) return marca(el, 'Vigência longa demais. Confira as datas.');
        return limpa(el);
      }
      return true;
    }
    var campos = [document.getElementById('cliente'), valorInput, pctDin, inicio, venc].filter(Boolean);
    campos.forEach(function (el) {
      el.addEventListener('input', function () { if (el.classList.contains('invalido')) validaCampo(el); });
      el.addEventListener('change', function () { if (el.classList.contains('invalido')) validaCampo(el); });
    });
    document.querySelectorAll('input[name=valor_opcao]').forEach(function (r) {
      r.addEventListener('change', function () { validaCampo(valorInput); });
    });
    var form = document.getElementById('form-recibo');
    var acao = document.getElementById('acao-form');
    function validaTudo() {
      var primeiro = null;
      campos.forEach(function (el) { if (!validaCampo(el) && !primeiro) primeiro = el; });
      if (primeiro) {
        primeiro.focus();
        primeiro.scrollIntoView({ behavior: 'smooth', block: 'center' });
        return false;
      }
      return true;
    }
    var enviado = false;
    function enviar(acaoNome, btn, rotulo) {
      if (enviado || !form) return;
      if (!validaTudo()) return;
      enviado = true;
      if (acao) acao.value = acaoNome;
      [document.getElementById('btn-visualizar'), document.getElementById('btn-gerar')].forEach(function (b) {
        if (b) b.disabled = true;
      });
      if (btn) btn.textContent = rotulo;
      form.submit();
    }
    /* Qualquer submit que não venha dos botões (Enter no teclado, reenvio)
       é barrado: nunca gera recibo sem clique explícito. */
    if (form) form.addEventListener('submit', function (ev) { ev.preventDefault(); });
    if (form) form.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' && ev.target && ev.target.tagName !== 'TEXTAREA') ev.preventDefault();
    });
    var btnVis = document.getElementById('btn-visualizar');
    if (btnVis && form) btnVis.addEventListener('click', function () {
      enviar('preview', btnVis, 'Abrindo prévia…');
    });
    var btnGerar = document.getElementById('btn-gerar');
    if (btnGerar && form) btnGerar.addEventListener('click', function () {
      enviar('create', btnGerar, 'Gerando…');
    });
    atualiza();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
