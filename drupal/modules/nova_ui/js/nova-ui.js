/**
 * @file
 * Nova Store: carrito en la cabecera, barra de anuncio y botones de
 * WhatsApp por producto. El número viene de drupalSettings.novaUi.
 */
(function (Drupal, drupalSettings, once) {
  'use strict';

  var WA_ICON = '<svg viewBox="0 0 32 32" aria-hidden="true" fill="currentColor"><path d="M16.04 3C9.4 3 4 8.4 4 15.04c0 2.12.55 4.19 1.6 6.02L4 29l8.12-1.57a12 12 0 0 0 3.92.66h.01C22.68 28.09 28 22.69 28 16.05 28 9.4 22.68 3 16.04 3Zm0 22.9h-.01c-1.24 0-2.46-.33-3.52-.96l-.25-.15-4.82.93.96-4.68-.16-.26a9.9 9.9 0 0 1-1.52-5.24c0-5.48 4.46-9.94 9.33-9.94 5.48 0 9.93 4.46 9.93 9.94 0 5.48-4.46 9.94-9.94 10.36Zm5.45-7.44c-.3-.15-1.77-.87-2.04-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.26-.46-2.4-1.48-.89-.79-1.49-1.77-1.66-2.07-.17-.3-.02-.46.13-.61.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.62-.92-2.22-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.22 3.08.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.23 1.36.2 1.87.12.57-.08 1.77-.72 2.02-1.42.25-.7.25-1.3.17-1.42-.07-.13-.27-.2-.57-.35Z"/></svg>';
  var CART_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 7h12l-1 13H7L6 7Z"/><path d="M9 7V6a3 3 0 0 1 6 0v1"/></svg>';

  function waLink(texto) {
    var cfg = drupalSettings.novaUi || {};
    return 'https://wa.me/' + (cfg.whatsapp || '') + '?text=' + encodeURIComponent(texto);
  }

  Drupal.behaviors.novaUi = {
    attach: function (context) {
      // 0) Contador del carrito: el bloque de Commerce puede llegar después (BigPipe).
      var countEl = document.querySelector('.cart-block--summary__count');
      var pillCount = document.querySelector('.nova-cart-pill__count');
      if (countEl && pillCount) {
        pillCount.textContent = parseInt(countEl.textContent.replace(/\D+/g, ' ').trim(), 10) || 0;
      }
      // 1) Carrito en la cabecera (reemplaza la columna lateral de Olivero).
      once('nova-cart', '.site-header__inner__container', context).forEach(function (cont) {
        var countEl = document.querySelector('.cart-block--summary__count');
        var n = countEl ? (parseInt(countEl.textContent, 10) || 0) : 0;
        var a = document.createElement('a');
        a.href = (drupalSettings.path ? drupalSettings.path.baseUrl : '/') + 'cart';
        a.className = 'nova-cart-pill';
        a.setAttribute('aria-label', Drupal.t('Carrito: @n productos', { '@n': n }));
        a.innerHTML = CART_ICON + '<span class="nova-cart-pill__text">' + Drupal.t('Carrito') + '</span><span class="nova-cart-pill__count">' + n + '</span>';
        var nav = cont.querySelector('#header-nav');
        if (nav && window.matchMedia('(min-width: 75rem)').matches) {
          nav.appendChild(a);
          nav.style.display = 'flex';
          nav.style.alignItems = 'center';
        }
        else {
          a.classList.add('nova-cart-pill--mobile');
          a.querySelector('.nova-cart-pill__text').remove();
          cont.style.position = 'relative';
          cont.appendChild(a);
        }
      });

      // 2) Barra de anuncio superior.
      once('nova-topbar', 'body', context).forEach(function (body) {
        var cfg = drupalSettings.novaUi || {};
        if (!cfg.anuncio) { return; }
        var bar = document.createElement('div');
        bar.className = 'nova-topbar';
        bar.innerHTML = cfg.anuncio;
        var wrap = document.querySelector('.dialog-off-canvas-main-canvas') || body;
        wrap.insertBefore(bar, wrap.firstChild);
      });

      // 3) Botón "Consultar por WhatsApp" en cada tarjeta del catálogo.
      once('nova-wa-card', '.nova-tarjeta', context).forEach(function (card) {
        var comprar = card.querySelector('.nova-comprar, .nova-agotado-btn');
        var titulo = card.querySelector('h2');
        var nombre = titulo ? titulo.textContent.trim() : '';
        var acciones = document.createElement('div');
        acciones.className = 'nova-acciones-tarjeta';
        if (comprar) {
          comprar.parentNode.insertBefore(acciones, comprar);
          acciones.appendChild(comprar);
        }
        else {
          card.appendChild(acciones);
        }
        var wa = document.createElement('a');
        wa.className = 'nova-wa-mini';
        wa.href = waLink('Hola Nova Store, me interesa el producto: ' + nombre + '. ¿Está disponible?');
        wa.target = '_blank';
        wa.rel = 'noopener';
        wa.title = Drupal.t('Consultar por WhatsApp');
        wa.setAttribute('aria-label', Drupal.t('Consultar @p por WhatsApp', { '@p': nombre }));
        wa.innerHTML = WA_ICON;
        acciones.appendChild(wa);
      });
    }
  };
})(Drupal, drupalSettings, once);
