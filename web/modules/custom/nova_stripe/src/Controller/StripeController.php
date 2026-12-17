<?php

namespace Drupal\nova_stripe\Controller;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Access\AccessResult;
use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Routing\TrustedRedirectResponse;
use Drupal\Core\Url;
use Drupal\nova_stripe\StripeApi;
use Symfony\Component\HttpFoundation\Request;

/**
 * Página de pago con Stripe Payment Element.
 */
class StripeController extends ControllerBase {

  /**
   * Acceso: token firmado, orden en checkout y pasarela Stripe elegida.
   */
  public function acceso(OrderInterface $commerce_order, Request $request) {
    $token = (string) $request->query->get('t');
    $gateway = $commerce_order->get('payment_gateway')->entity;
    $ok = $token !== ''
      && hash_equals(StripeApi::token($commerce_order->id()), $token)
      && $commerce_order->getState()->getId() === 'draft'
      && $gateway && $gateway->getPluginId() === 'nova_stripe';
    return AccessResult::allowedIf($ok)->setCacheMaxAge(0);
  }

  /**
   * Muestra la página de pago.
   */
  public function pagina(OrderInterface $commerce_order, Request $request) {
    /** @var \Drupal\nova_stripe\Plugin\Commerce\PaymentGateway\Stripe $plugin */
    $plugin = $commerce_order->get('payment_gateway')->entity->getPlugin();
    $config = $plugin->getConfiguration();
    $orden_id = $commerce_order->id();
    $retorno = Url::fromRoute('commerce_payment.checkout.return', ['commerce_order' => $orden_id, 'step' => 'payment'], ['absolute' => TRUE])->toString();
    $error = '';
    $pi = NULL;

    if (!$plugin->tieneClaves()) {
      $error = 'El pago con tarjeta no está disponible en este momento. Inténtalo más tarde o escríbenos por WhatsApp.';
    }
    else {
      try {
        $pi = $plugin->intentoParaOrden($commerce_order);
        if (in_array($pi['status'], ['succeeded', 'processing'], TRUE)) {
          return new TrustedRedirectResponse($retorno . '?payment_intent=' . $pi['id']);
        }
      }
      catch (\RuntimeException $e) {
        $this->getLogger('nova_stripe')->error($e->getMessage());
        $error = 'No pudimos iniciar el pago en este momento. Inténtalo nuevamente en unos minutos.';
      }
    }
    if ($request->query->get('redirect_status') === 'failed') {
      $error = 'El pago no fue aprobado. Revisa los datos o prueba con otra tarjeta.';
    }

    $items = [];
    foreach ($commerce_order->getItems() as $item) {
      $items[] = [
        'titulo' => $item->label(),
        'cantidad' => (int) $item->getQuantity(),
        'total' => $this->formatear($item->getTotalPrice()),
        'foto' => $this->foto($item),
      ];
    }

    return [
      '#theme' => 'nova_stripe_pagar',
      '#orden' => $orden_id,
      '#items' => $items,
      '#total' => $this->formatear($commerce_order->getBalance() ?? $commerce_order->getTotalPrice()),
      '#cancelar' => Url::fromRoute('commerce_payment.checkout.cancel', ['commerce_order' => $orden_id, 'step' => 'payment'])->toString(),
      '#error' => $error,
      '#modo' => $config['mode'] ?? 'test',
      '#correo' => (string) $commerce_order->getEmail(),
      '#listo' => (bool) $pi,
      '#attached' => [
        'library' => ['nova_stripe/pagar'],
        'drupalSettings' => ['novaStripe' => $pi ? [
          'pk' => $config['publishable_key'],
          'clientSecret' => $pi['client_secret'],
          'retorno' => $retorno,
          'correo' => (string) $commerce_order->getEmail(),
        ] : []],
      ],
      '#cache' => ['max-age' => 0],
    ];
  }

  /**
   * Formatea un precio como "S/ 39.00".
   */
  protected function formatear($precio): string {
    if (!$precio) {
      return '';
    }
    $simbolo = $precio->getCurrencyCode() === 'PEN' ? 'S/' : $precio->getCurrencyCode();
    return $simbolo . ' ' . number_format((float) $precio->getNumber(), 2, '.', ',');
  }

  /**
   * Foto del producto (imágenes del módulo nova_catalogo).
   */
  protected function foto($item): string {
    $variacion = $item->getPurchasedEntity();
    if (!$variacion || !$this->moduleHandler()->moduleExists('nova_catalogo')) {
      return '';
    }
    $base = \Drupal::service('extension.list.module')->getPath('nova_catalogo') . '/imagenes/';
    $candidatos = [];
    if ($variacion->hasField('field_nodo') && !$variacion->get('field_nodo')->isEmpty()) {
      $candidatos[] = $variacion->get('field_nodo')->target_id;
    }
    $nids = \Drupal::entityQuery('node')->accessCheck(FALSE)->condition('title', $item->label())->range(0, 1)->execute();
    foreach (array_merge($candidatos, array_values($nids)) as $nid) {
      if (file_exists(DRUPAL_ROOT . '/' . $base . (int) $nid . '.webp')) {
        return base_path() . $base . (int) $nid . '.webp';
      }
    }
    return '';
  }

}
