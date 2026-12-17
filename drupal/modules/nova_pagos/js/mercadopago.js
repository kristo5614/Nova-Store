/**
 * @file
 * Interacción de la página de pago Mercado Pago (modo prueba).
 */
(function (Drupal, once) {
  'use strict';

  function marca(n) {
    if (/^4/.test(n)) { return 'VISA'; }
    if (/^(5[0-5]|2[2-7])/.test(n)) { return 'MASTERCARD'; }
    if (/^3[47]/.test(n)) { return 'AMEX'; }
    if (/^3(0[0-5]|[68])/.test(n)) { return 'DINERS'; }
    return '';
  }

  function luhn(n) {
    var s = 0, d = false;
    for (var i = n.length - 1; i >= 0; i--) {
      var x = +n[i];
      if (d) { x *= 2; if (x > 9) { x -= 9; } }
      s += x; d = !d;
    }
    return n.length >= 13 && s % 10 === 0;
  }

  Drupal.behaviors.novaMercadoPago = {
    attach: function (context) {
      once('mp', '.mp-pagina', context).forEach(function (pag) {
        var form = pag.querySelector('.mp-form');
        var metodo = form.querySelector('[name="metodo"]');
        var q = function (s) { return form.querySelector(s); };
        var tp = function (k) { return pag.querySelector('[data-tp="' + k + '"]'); };

        // Pestañas tarjeta / Yape.
        pag.querySelectorAll('.mp-tab').forEach(function (tab) {
          tab.addEventListener('click', function () {
            pag.querySelectorAll('.mp-tab').forEach(function (t) {
              t.classList.toggle('is-activo', t === tab);
              t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
            });
            metodo.value = tab.dataset.metodo;
            pag.querySelectorAll('.mp-panel').forEach(function (p) {
              p.hidden = p.dataset.panel !== tab.dataset.metodo;
            });
          });
        });

        // Formato y vista previa de la tarjeta.
        q('[name="numero"]').addEventListener('input', function (e) {
          var n = e.target.value.replace(/\D/g, '').slice(0, 19);
          var grupos = /^3[47]/.test(n) ? n.replace(/^(\d{0,4})(\d{0,6})(\d{0,5}).*/, '$1 $2 $3') : n.replace(/(\d{4})(?=\d)/g, '$1 ');
          e.target.value = grupos.trim();
          tp('numero').textContent = e.target.value || '•••• •••• •••• ••••';
          var m = marca(n);
          tp('marca').textContent = m;
          pag.querySelector('.mp-tarjeta-preview').dataset.marca = m.toLowerCase();
        });
        q('[name="titular"]').addEventListener('input', function (e) {
          e.target.value = e.target.value.toUpperCase();
          tp('titular').textContent = e.target.value || 'NOMBRE APELLIDO';
        });
        q('[name="vencimiento"]').addEventListener('input', function (e) {
          var v = e.target.value.replace(/\D/g, '').slice(0, 4);
          e.target.value = v.length > 2 ? v.slice(0, 2) + '/' + v.slice(2) : v;
          tp('venc').textContent = e.target.value || 'MM/AA';
        });
        ['cvv', 'celular', 'codigo', 'doc'].forEach(function (n) {
          q('[name="' + n + '"]').addEventListener('input', function (e) { e.target.value = e.target.value.replace(/\D/g, ''); });
        });

        // Autocompletar datos de prueba.
        var auto = pag.querySelector('.mp-autollenar');
        if (auto) {
          auto.addEventListener('click', function () {
            var datos = { numero: '5031755734530604', titular: 'APRO', vencimiento: '1130', cvv: '123', doc: '12345678' };
            Object.keys(datos).forEach(function (k) {
              var el = q('[name="' + k + '"]');
              el.value = datos[k];
              el.dispatchEvent(new Event('input'));
            });
            pag.querySelector('.mp-tab[data-metodo="tarjeta"]').click();
            q('[name="numero"]').focus();
          });
        }

        // Validación y envío con animación de "procesando".
        form.addEventListener('submit', function (e) {
          var esYape = metodo.value === 'yape';
          var ok = true;
          form.querySelectorAll(esYape ? '[data-req-yape]' : '[data-req]').forEach(function (el) {
            var v = el.value.trim();
            var valido = v !== '';
            if (el.name === 'numero') { valido = luhn(v.replace(/\D/g, '')); }
            if (el.name === 'vencimiento') { valido = /^(0[1-9]|1[0-2])\/\d{2}$/.test(v); }
            if (el.name === 'cvv') { valido = v.length >= 3; }
            if (el.name === 'celular') { valido = /^9\d{8}$/.test(v.replace(/\D/g, '')); }
            if (el.name === 'codigo') { valido = /^\d{6}$/.test(v); }
            el.closest('.mp-campo').classList.toggle('is-error', !valido);
            ok = ok && valido;
          });
          if (!ok) {
            e.preventDefault();
            var primero = form.querySelector('.is-error input');
            if (primero) { primero.focus(); }
            return;
          }
          e.preventDefault();
          pag.querySelector('.mp-pagar').classList.add('is-cargando');
          pag.querySelector('.mp-procesando').hidden = false;
          setTimeout(function () { form.submit(); }, 1800);
        });
      });
    }
  };
})(Drupal, once);
