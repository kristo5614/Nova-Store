<?php

namespace Drupal\nova_pagos\Controller;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Access\AccessResult;
use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Routing\TrustedRedirectResponse;
use Drupal\Core\Url;
use Drupal\nova_pagos\Firma;
use Symfony\Component\HttpFoundation\Request;

/**
 * Página de pago de Mercado Pago (modo prueba) y su procesamiento.
 *
 * Tarjetas de prueba (igual que el sandbox oficial de Mercado Pago Perú):
 *  - Mastercard 5031 7557 3453 0604, Visa 4009 1753 3280 6176,
 *    Amex 3711 803032 57522. Vencimiento 11/30, CVV 123 (Amex 1234).
 *  - Titular "APRO" (o cualquier nombre) = aprobado; "OTHE" = rechazado.
 * Yape de prueba: celular 9 dígitos que empiece con 9 y código de
 * aprobación de 6 dígitos (000000 = rechazado).
 */
class MercadoPagoController extends ControllerBase {

  /**
   * Acceso: token firmado de la orden y orden aún en checkout.
   */
  public function acceso(OrderInterface $commerce_order, Request $request) {
    $token = (string) ($request->query->get('t') ?? $request->request->get('t'));
    $ok = $token !== ''
      && hash_equals(Firma::token($commerce_order->id()), $token)
      && $commerce_order->getState()->getId() === 'draft'
      && $commerce_order->get('payment_gateway')->entity
      && $commerce_order->get('payment_gateway')->entity->getPluginId() === 'nova_mercadopago';
    return AccessResult::allowedIf($ok)->setCacheMaxAge(0);
  }

  /**
   * Muestra la página de pago.
   */
  public function pagina(OrderInterface $commerce_order, Request $request) {
    $gateway = $commerce_order->get('payment_gateway')->entity;
    $config = $gateway->getPlugin()->getConfiguration();
    $items = [];
    foreach ($commerce_order->getItems() as $item) {
      $items[] = [
        'titulo' => $item->label(),
        'cantidad' => (int) $item->getQuantity(),
        'total' => $this->formatear($item->getTotalPrice()),
        'foto' => $this->foto($item),
      ];
    }
    $errores = [
      'rechazado' => 'Pago rechazado por Mercado Pago. Revisa los datos o prueba con otro medio de pago.',
      'datos' => 'Revisa los datos ingresados: hay campos incompletos o no válidos.',
    ];
    $error = (string) $request->query->get('error');

    return [
      '#theme' => 'nova_pagos_checkout',
      '#orden' => $commerce_order->id(),
      '#items' => $items,
      '#total' => $this->formatear($commerce_order->getBalance() ?? $commerce_order->getTotalPrice()),
      '#accion' => Url::fromRoute('nova_pagos.procesar', ['commerce_order' => $commerce_order->id()])->toString(),
      '#token' => Firma::token($commerce_order->id()),
      '#cancelar' => Url::fromRoute('commerce_payment.checkout.cancel', ['commerce_order' => $commerce_order->id(), 'step' => 'payment'])->toString(),
      '#error' => $errores[$error] ?? '',
      '#modo' => $config['mode'] ?? 'test',
      '#clave_publica' => $config['public_key'] ?? '',
      '#correo' => (string) $commerce_order->getEmail(),
      '#attached' => ['library' => ['nova_pagos/checkout']],
      '#cache' => ['max-age' => 0],
    ];
  }

  /**
   * Procesa el pago simulado y vuelve a Drupal Commerce.
   */
  public function procesar(OrderInterface $commerce_order, Request $request) {
    $orden_id = (string) $commerce_order->id();
    $metodo = $request->request->get('metodo') === 'yape' ? 'yape' : 'tarjeta';
    $volver = fn(string $error) => new TrustedRedirectResponse(Url::fromRoute('nova_pagos.checkout', ['commerce_order' => $orden_id], [
      'absolute' => TRUE,
      'query' => ['t' => Firma::token($orden_id), 'error' => $error],
    ])->toString());

    if ($metodo === 'tarjeta') {
      $numero = preg_replace('/\D+/', '', (string) $request->request->get('numero'));
      $titular = strtoupper(trim((string) $request->request->get('titular')));
      $venc = (string) $request->request->get('vencimiento');
      $cvv = preg_replace('/\D+/', '', (string) $request->request->get('cvv'));
      if (!$this->luhn($numero) || !preg_match('#^(0[1-9]|1[0-2])\s*/\s*(\d{2})$#', $venc, $m) || strlen($cvv) < 3 || $titular === '') {
        return $volver('datos');
      }
      $vence = \DateTime::createFromFormat('!Y-m', '20' . $m[2] . '-' . $m[1]);
      if (!$vence || $vence->modify('last day of this month') < new \DateTime('today')) {
        return $volver('datos');
      }
      $estado = in_array($titular, ['OTHE', 'CONT', 'CALL', 'FUND', 'SECU', 'EXPI', 'FORM'], TRUE) ? 'rejected' : 'approved';
    }
    else {
      $celular = preg_replace('/\D+/', '', (string) $request->request->get('celular'));
      $codigo = preg_replace('/\D+/', '', (string) $request->request->get('codigo'));
      if (!preg_match('/^9\d{8}$/', $celular) || strlen($codigo) !== 6) {
        return $volver('datos');
      }
      $estado = $codigo === '000000' ? 'rejected' : 'approved';
    }

    if ($estado !== 'approved') {
      return $volver('rechazado');
    }

    $pago_id = 'MP-TEST-' . date('ymd') . random_int(100000, 999999);
    $url = Url::fromRoute('commerce_payment.checkout.return', ['commerce_order' => $orden_id, 'step' => 'payment'], [
      'absolute' => TRUE,
      'query' => [
        'estado' => $estado,
        'pago_id' => $pago_id,
        'metodo' => $metodo,
        'firma' => Firma::firmar($orden_id, $pago_id, $estado, $metodo),
      ],
    ])->toString();
    return new TrustedRedirectResponse($url);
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
    if (!$variacion) {
      return '';
    }
    $base = \Drupal::service('extension.list.module')->getPath('nova_catalogo') . '/imagenes/';
    $candidatos = [];
    if ($variacion->hasField('field_nodo') && !$variacion->get('field_nodo')->isEmpty()) {
      $candidatos[] = $variacion->get('field_nodo')->target_id;
    }
    $nids = \Drupal::entityQuery('node')->accessCheck(FALSE)->condition('title', $item->label())->range(0, 1)->execute();
    $candidatos = array_merge($candidatos, array_values($nids));
    foreach ($candidatos as $nid) {
      if (file_exists(DRUPAL_ROOT . '/' . $base . (int) $nid . '.webp')) {
        return base_path() . $base . (int) $nid . '.webp';
      }
    }
    return '';
  }

  /**
   * Algoritmo de Luhn.
   */
  protected function luhn(string $n): bool {
    if (strlen($n) < 13 || strlen($n) > 19) {
      return FALSE;
    }
    $suma = 0;
    $doble = FALSE;
    for ($i = strlen($n) - 1; $i >= 0; $i--) {
      $d = (int) $n[$i];
      if ($doble) {
        $d *= 2;
        if ($d > 9) {
          $d -= 9;
        }
      }
      $suma += $d;
      $doble = !$doble;
    }
    return $suma % 10 === 0;
  }

}
