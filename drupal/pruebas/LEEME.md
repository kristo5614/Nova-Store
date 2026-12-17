# Pruebas de punta a punta (en el servidor)

Copiar esta carpeta a /tmp/nova2/test/ (compra.py la lee desde ahí) y, desde /var/www/catalogo-ia:

1. `python3 compra.py x <usuario> <correo> <clave> <nid>`: crea la cuenta por /user/register, agrega 1 unidad del producto <nid>, pasa el checkout y abre la página de pago. Imprime el número de pedido (ORDEN).
2. `sudo -u www-data env ORDEN=<n> vendor/bin/drush scr confirmar.php`: confirma el pago por la API de Stripe (modo test, tarjeta pm_card_visa). Imprime el id pi_...
3. `python3 retorno.py <pi_...>`: vuelve al checkout como lo haría Stripe; el pedido queda pagado y el stock baja.
