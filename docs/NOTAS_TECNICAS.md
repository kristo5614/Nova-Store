# Nova Store: notas técnicas del rediseño, WhatsApp y pasarela (16-dic-2026)

Servidor: servidor-pruebas (Drupal 11.x + Commerce 3.3.14, PHP 8.3, Apache), ruta /var/www/catalogo-ia, usuario ubuntu (EC2 Instance Connect). IP pública cambia en cada reinicio del lab.

## Qué se agregó
Dos módulos nuevos en `web/modules/custom/` (código en `drupal/modules/` de este repositorio):

1. **nova_ui** (diseño global + WhatsApp)
   - `css/nova-ui.css`: paleta y estilos de toda la tienda. Colores en variables `:root` (`--nv-bg` crema #faf7f2, `--nv-ink` #1d1a17, `--nv-accent` terracota #b9563c). Cambiar ahí cambia toda la tienda. Fuentes Fraunces y Plus Jakarta Sans (Google Fonts).
   - `js/nova-ui.js`: pone el carrito como botón en la cabecera, barra de anuncio superior y botón de WhatsApp en cada tarjeta del catálogo.
   - `nova_ui.module`: pie de página (hook_page_bottom), botón flotante de WhatsApp, textos en español del carrito, mensaje de "¡Gracias por tu compra!", foto del producto en /comprar/{id}.
   - Pantalla de ajustes: **/admin/config/system/nova-store** (menú Configuración > Sistema). Ahí se cambia el **número de WhatsApp** (hoy 51946735619, con código de país y sin +), el mensaje predeterminado y la barra de anuncio. Config: `nova_ui.settings`.
   - El botón flotante verde y los botones por producto abren `https://wa.me/51946735619?text=...` con el nombre del producto.
2. **nova_pagos** (Mercado Pago, modo prueba/simulado)
   - Plugin de pasarela de Commerce `nova_mercadopago` (clase `Drupal\nova_pagos\Plugin\Commerce\PaymentGateway\MercadoPago`), tipo "offsite redirect". Entidad de pasarela: `mercado_pago` (etiqueta en checkout: "Mercado Pago · Tarjeta o Yape"). Se administra en **/admin/commerce/config/payment-gateways**.
   - Página de pago propia: **/mercadopago/checkout/{orden}** (plantilla `templates/nova-pagos-checkout.html.twig`, `css/mercadopago.css`, `js/mercadopago.js`): pestañas Tarjeta / Yape, vista previa de tarjeta, validación (Luhn, vencimiento, CVV), animación "Procesando…". Acceso protegido con token HMAC de la orden.
   - **Es simulada**: no llama a la API de Mercado Pago ni cobra. Las credenciales (campos Public key y Access token de la pasarela) se guardan pero hoy no se usan. Para cobros reales habría que implementar la llamada a la API (Checkout Pro / Bricks) con credenciales reales de mercadopago.com.pe/developers.
   - Datos de prueba (también aparecen en un desplegable en la página de pago): Mastercard 5031 7557 3453 0604, Visa 4009 1753 3280 6176, Amex 3711 803032 57522; vence 11/30; CVV 123 (Amex 1234); titular `APRO` = aprobado, `OTHE` = rechazado. Yape: celular 987654321 y código 123456 = aprobado, 000000 = rechazado.
   - Al aprobar, el pago queda registrado en Commerce como "completed" (remote_id `MP-TEST-...`) y se muestra la página "Completo".
   - Pago de prueba original ("Pago de prueba", example_onsite) sigue disponible como segunda opción.

## Otros cambios
- Tema Olivero sigue activo; no se modificó el tema, todo va en los módulos. `olivero.settings` base_primary_color sin cambios efectivos.
- Símbolo de moneda PEN configurado como `S/`.
- Chatbot n8n intacto (`nova_chat`); solo se le pusieron colores nuevos por CSS (botón oscuro, burbuja terracota). Probado: responde.
- Los archivos `nova_catalogo` y `nova_pedidos` no se tocaron.

## Comandos usados
```
cd /var/www/catalogo-ia
sudo tar xzf nova.tgz -C web/modules/custom
sudo chown -R www-data:www-data web/modules/custom/nova_ui web/modules/custom/nova_pagos
sudo -u www-data vendor/bin/drush en nova_ui nova_pagos -y
sudo -u www-data vendor/bin/drush cset commerce_price.commerce_currency.PEN symbol 'S/' -y
sudo -u www-data vendor/bin/drush cr
```
Tras editar CSS/JS: subir el número `version:` en `nova_ui.libraries.yml` y `drush cr`.

## Respaldos (en ~/backup_nova_20261216-0028 del servidor)
`modules_custom.bak.tgz` (todos los módulos custom antes del cambio), `db_antes.sql.gz` (base de datos), `olivero.settings.bak.yml`.
Para volver atrás: `drush pmu nova_ui nova_pagos` y borrar las carpetas.

## Pruebas realizadas
Catálogo, producto, carrito, checkout como invitado, pago con tarjeta APRO (aprobado), Yape 000000 (rechazado, mensaje de error) y Yape 123456 (aprobado), página "Gracias por tu compra". Quedan 2 pedidos de prueba en Commerce (pedidos #2 y #3, cliente.demo@example.com).

---

# Stripe real (17-dic-2026)

Módulo nuevo **nova_stripe** en `web/modules/custom/nova_stripe` (código en `drupal/modules/nova_stripe/`). Integración **real** con la API de Stripe, escrita a mano (sin SDK ni composer: usa el cliente HTTP Guzzle que ya trae Drupal). Hoy en **modo test** (claves `pk_test_`/`sk_test_`); Stripe no abre cuentas a negocios de Perú, así que es para la demo.

## Cómo funciona
1. Checkout de Commerce > el cliente elige "Tarjeta de crédito o débito (Stripe)" (pasarela `stripe`, plugin `nova_stripe`, tipo offsite).
2. Se le lleva a **/stripe/pagar/{orden}?t=token** (token HMAC de la orden). El servidor crea (o reutiliza/actualiza el monto de) un **PaymentIntent** por API (`POST /v1/payment_intents`, monto en céntimos, moneda de la orden, `metadata.order_id`, clave de idempotencia). El id `pi_...` queda en `order.data.nova_stripe.pi`.
3. La página monta el **Payment Element** de Stripe.js (`https://js.stripe.com/v3/`) con la paleta crema/tinta/terracota (Appearance API, fuente Plus Jakarta Sans). Los datos de la tarjeta van directo a Stripe; Drupal nunca los ve.
4. `stripe.confirmPayment()` cobra (incluye 3D Secure si el banco lo pide) y Stripe redirige a `/checkout/{orden}/payment/return?payment_intent=pi_...`.
5. `onReturn()` vuelve a consultar el PaymentIntent en la API (no confía en la URL), comprueba que `metadata.order_id` sea el pedido y `status = succeeded`, y registra el pago en Commerce (`remote_id = pi_...`, estado completed). Si falla, Commerce vuelve al paso de pago con el error.
6. **Webhook opcional**: `http://<IP>/payment/notify/stripe`, evento `payment_intent.succeeded`, firma verificada con el *signing secret* (`whsec_...`). Registra el pago aunque el cliente cierre la ventana. Como la IP cambia en cada reinicio del lab, hay que actualizar la URL en Stripe si se usa.

## Archivos
- `src/StripeApi.php`: cliente REST mínimo (auth con la secret key, `Stripe-Version: 2024-06-20`), verificación de firma de webhooks, token de acceso.
- `src/Plugin/Commerce/PaymentGateway/Stripe.php`: plugin (claves, validación de prefijos pk_test/sk_test según modo, crear PaymentIntent, onReturn, onNotify).
- `src/PluginForm/StripeRedirectForm.php`, `src/Controller/StripeController.php`, `templates/nova-stripe-pagar.html.twig`, `css/stripe.css`, `js/stripe.js`.
- `config/install/commerce_payment.commerce_payment_gateway.stripe.yml`: pasarela `stripe` (peso -10, primera en la lista).

## Configurar claves
**/admin/commerce/config/payment-gateways** > Stripe > Editar: Publishable key (`pk_test_...`), Secret key (`sk_test_...`), modo Test. O por terminal:
```
cd /var/www/catalogo-ia
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.publishable_key 'pk_test_...' -y
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.secret_key 'sk_test_...' -y
sudo -u www-data vendor/bin/drush cr
```
Para producción: cambiar modo a Live y poner claves `pk_live_`/`sk_live_` (requiere HTTPS y cuenta Stripe activada).

## Tarjetas de prueba (Stripe)
4242 4242 4242 4242 aprobada · 4000 0000 0000 0002 rechazada · 4000 0000 0000 9995 fondos insuficientes · 4000 0025 0000 3155 pide 3D Secure. Cualquier fecha futura y CVC de 3 dígitos. Los pagos se ven en dashboard.stripe.com/test/payments.

## Instalación y respaldo
Respaldo previo en `~/backup_stripe_20261217-0438` del servidor (módulos custom, composer.json/lock, base de datos). Instalado con `drush en nova_stripe -y` y `drush cr`. Para quitarlo: `drush pmu nova_stripe` (borra la pasarela `stripe`).

## Estado al 17-dic-2026 (11:30, hora de Lima)
- Claves de prueba de la cuenta Stripe (país EE. UU.) configuradas en la pasarela `stripe`.
- **Stripe es la única pasarela activa**: `mercado_pago` y `nova_pago_prueba` quedaron desactivadas (status false), no borradas. Para reactivarlas: `drush cset commerce_payment.commerce_payment_gateway.mercado_pago status true -y`.
- Prueba real contra la API: PaymentIntent de S/ 109.00 (PEN) confirmado con la tarjeta de prueba Visa 4242 → `succeeded` → pago registrado en Commerce como completed. Se ve en dashboard.stripe.com/test/payments. Los pedidos de prueba (#11 y #12) se borraron después.
- Corrección aplicada: conversión a céntimos con `$this->minorUnitsConverter->toMinorUnits()`.
- IPs de esta sesión del lab: servidor-pruebas 54.227.122.230, n8n 18.212.244.184 (18-212-244-184.sslip.io). Actualizados: nova-chat.js, Caddyfile, docker-compose.yml y allowedOrigins del workflow (respaldo de la base de n8n en el volumen, `database.sqlite.bak.<fecha>`). Chatbot probado: responde.

---

# Limpieza, cuentas de clientes, pedidos del admin y stock (17-dic-2026)

Respaldo previo: `~/backup_pedidos_20261217-1200` en el servidor (`modules_custom.tgz`, `db.sql.gz`, `nova-catalogo.html.twig.bak`).

## 1. Textos de desarrollo quitados (lo que ve el cliente)
- Página de pago (`nova_stripe`): sin insignia "Modo prueba", sin desplegable de tarjetas de prueba, sin "Stripe" en títulos ni mensajes. Errores genéricos para el cliente (el detalle técnico va al registro `nova_stripe`).
- Pasarela: etiqueta del checkout "Tarjeta de crédito o débito" (config `commerce_payment.commerce_payment_gateway.stripe` > `display_label`).
- `nova_ui`: pie "Aceptamos tarjetas de crédito y débito" (VISA, Mastercard, Amex, Diners), sin "Mercado Pago/Yape" ni "Hecho con Drupal Commerce"; barra de anuncio "Paga seguro con tarjeta"; enlace "Mis pedidos" en el pie.
- Revisado con curl: inicio, catálogo, ficha, /comprar, carrito, login, registro, checkout y "Mis pedidos" ya no muestran Stripe, prueba, 4242, Mercado Pago ni Yape. No hay comentarios HTML (twig debug apagado).
- Ojo: en el servidor `nova_ui/css/nova-ui.css`, `js/nova-ui.js` y `nova_ui.libraries.yml` son más nuevos que la copia de esta carpeta; no se tocaron.

## 2. Módulo `nova_cuenta` (clientes)
- Registro abierto: `user.settings` register = visitors, sin verificación por correo (no hay servidor de correo). Al desinstalar vuelve a admin_only.
- Checkout: el paso de login permite invitado, iniciar sesión o crear cuenta (`allow_registration`).
- **/mis-pedidos**: pedidos del usuario con foto, fecha, total y estado. **/mis-pedidos/{id}**: detalle con línea de tiempo (Pedido recibido → Pago confirmado → Enviado/entregado). Solo el dueño puede verlo. Sin sesión redirige a /user/login.
- Menú de cuenta: "Mis pedidos" (con sesión), "Crear cuenta" e "Iniciar sesión" (sin sesión). Tras registrarse o iniciar sesión va a /mis-pedidos. Formularios de login/registro con el diseño de la tienda.
- Estados que se muestran (`src/Pedidos.php`, compartido con el admin): draft = Pendiente de pago (solo si llegó al paso de pago), fulfillment = Pagado · en preparación, completed = Enviado / entregado, canceled = Cancelado.

## 3. Módulo `nova_admin_pedidos` (administrador)
- **/admin/nova/pedidos** (menú Administración > "Pedidos Nova Store"), solo rol administrator + permiso "administer commerce_order".
- Tarjetas resumen por estado y total vendido, filtro por estado, búsqueda por nº de pedido o correo, tabla con nº, cliente, fecha, productos, total y estado, paginado de 20.
- **/admin/nova/pedidos/{id}**: productos, pagos (método, estado, referencia), cliente, botones "Marcar como enviado" y "Cancelar pedido" (cancelar repone el stock).
- Al instalar cambia el flujo del tipo de pedido a `order_fulfillment` (draft → fulfillment al pagar → completed al enviar). Los pedidos viejos que ya estaban "completed" se ven como Enviado.

## 4. Módulo `nova_stock`
- El stock vive en `field_stock` del nodo producto (variación SKU `NOVA-{nid}`).
- Se muestra en el catálogo ("12 disponibles", "¡Últimas 3 unidades!", "¡Última unidad!"), en la ficha del producto y en /comprar/{id}. El catálogo se parcheó en `nova_catalogo/templates/nova-catalogo.html.twig` (script `drupal/scripts/nova_catalogo_patch_stock.py`).
- Descuento automático: evento `commerce_order.place.pre_transition` (el pedido solo se coloca cuando el pago fue aprobado). Guarda `nova_stock_descontado` en el pedido para no descontar dos veces. Al cancelar repone. Registro en el log `nova_stock`.
- Evitar sobreventa: /comprar ya limitaba la cantidad; ahora además cada paso del checkout valida el stock. Con stock 0 la variación queda no disponible y el catálogo muestra "Agotado".

## Prueba hecha (17-dic, 12:25 hora de Lima)
- Cuenta nueva por /user/register (`cliente.demo2`, cliente.demo2@example.com).
- Compra de 1 "Cartera Cruzada Beige" (nid 10), pedido id 15 / nº 7, S/ 75.00, pago confirmado por API de Stripe en modo test.
- **Stock antes: 2 → después: 1** (log: `Pedido 15: stock de "Cartera Cruzada Beige" 2 → 1`). El catálogo muestra "¡Última unidad!".
- /mis-pedidos del cliente: "Pagado · en preparación". Admin: filtro "Pagado" muestra el #7; "Marcar como enviado" lo pasó a "Enviado / entregado".
- Un cliente sin rol admin recibe 403 en /admin/nova/pedidos.
- Scripts de la prueba en `drupal/pruebas/`.

## Para quitar
`drush pmu nova_admin_pedidos nova_cuenta nova_stock` (restaura flujo de pedidos y registro solo-admin) y restaurar `nova-catalogo.html.twig` desde el respaldo.
