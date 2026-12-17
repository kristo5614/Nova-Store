/**
 * @file
 * Monta el Payment Element de Stripe con la paleta de Nova Store.
 */
(function (Drupal, drupalSettings, once) {
  'use strict';

  Drupal.behaviors.novaStripe = {
    attach(context) {
      const cfg = drupalSettings.novaStripe;
      once('nova-stripe', '.ns-form', context).forEach((form) => {
        if (!cfg || !cfg.pk || typeof Stripe === 'undefined') {
          return;
        }
        const alerta = document.querySelector('.ns-alerta');
        const boton = form.querySelector('.ns-pagar');
        const mostrar = (msg) => { alerta.textContent = msg; alerta.hidden = !msg; };
        const css = getComputedStyle(document.documentElement);
        const color = (v, d) => (css.getPropertyValue(v).trim() || d);

        const stripe = Stripe(cfg.pk, { locale: 'es-419' });
        const elements = stripe.elements({
          clientSecret: cfg.clientSecret,
          fonts: [{ cssSrc: 'https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap' }],
          appearance: {
            theme: 'stripe',
            variables: {
              colorPrimary: color('--nv-accent', '#b9563c'),
              colorText: color('--nv-ink', '#1d1a17'),
              colorBackground: '#fffdf9',
              colorDanger: '#a3261b',
              colorTextSecondary: '#6f665d',
              fontFamily: '"Plus Jakarta Sans", system-ui, sans-serif',
              borderRadius: '12px',
              spacingUnit: '4px',
            },
            rules: {
              '.Input': { border: '1px solid #e8e0d4', boxShadow: 'none' },
              '.Input:focus': { borderColor: color('--nv-accent', '#b9563c'), boxShadow: '0 0 0 3px rgba(185, 86, 60, .15)' },
              '.Tab': { border: '1px solid #e8e0d4' },
              '.Tab--selected': { borderColor: color('--nv-accent', '#b9563c') },
              '.Label': { fontWeight: '600' },
            },
          },
        });
        const pe = elements.create('payment', {
          layout: 'tabs',
          defaultValues: { billingDetails: { email: cfg.correo || '' } },
        });
        pe.mount('#ns-payment-element');
        pe.on('ready', () => { boton.disabled = false; });

        form.addEventListener('submit', async (e) => {
          e.preventDefault();
          if (boton.disabled) {
            return;
          }
          boton.disabled = true;
          boton.classList.add('is-cargando');
          mostrar('');
          const { error } = await stripe.confirmPayment({
            elements,
            confirmParams: { return_url: cfg.retorno },
          });
          // Solo llega aquí si hubo error; si no, Stripe redirige a return_url.
          mostrar(error.type === 'card_error' || error.type === 'validation_error'
            ? error.message
            : 'No se pudo procesar el pago. Inténtalo nuevamente.');
          boton.disabled = false;
          boton.classList.remove('is-cargando');
        });
      });
    },
  };
})(Drupal, drupalSettings, once);
