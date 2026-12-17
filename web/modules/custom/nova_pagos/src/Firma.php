<?php

namespace Drupal\nova_pagos;

use Drupal\Core\Site\Settings;

/**
 * Firmas HMAC para proteger la pasarela simulada.
 */
final class Firma {

  /**
   * Token de acceso a la página de pago de una orden.
   */
  public static function token(int|string $orden_id): string {
    return substr(hash_hmac('sha256', 'nova-mp-checkout:' . $orden_id, Settings::getHashSalt()), 0, 40);
  }

  /**
   * Firma el resultado de un pago.
   */
  public static function firmar(string ...$partes): string {
    return hash_hmac('sha256', 'nova-mp-retorno:' . implode('|', $partes), Settings::getHashSalt());
  }

  /**
   * Valida una firma.
   */
  public static function valida(string $firma, string ...$partes): bool {
    return hash_equals(self::firmar(...$partes), $firma);
  }

}
