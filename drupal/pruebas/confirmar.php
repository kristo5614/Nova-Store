<?php
// Confirma por API (modo test) el PaymentIntent del pedido con la tarjeta de prueba pm_card_visa.
// Uso: sudo -u www-data env ORDEN=15 vendor/bin/drush scr confirmar.php
$orden = \Drupal::entityTypeManager()->getStorage('commerce_order')->load((int) getenv('ORDEN'));
$plugin = $orden->get('payment_gateway')->entity->getPlugin();
$pi = $orden->getData('nova_stripe')['pi'];
$r = $plugin->api()->request('POST', 'payment_intents/' . $pi . '/confirm', [
  'payment_method' => 'pm_card_visa',
  'return_url' => 'http://localhost/checkout/' . $orden->id() . '/payment/return',
]);
echo 'PI=' . $r['id'] . ' status=' . $r['status'] . ' monto=' . $r['amount'] . ' ' . $r['currency'] . PHP_EOL;
