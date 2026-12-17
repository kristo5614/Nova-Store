<?php

namespace Drupal\nova_stripe;

use Drupal\Core\Site\Settings;
use GuzzleHttp\Exception\RequestException;

/**
 * Cliente mínimo de la API REST de Stripe (sin SDK, usa Guzzle de Drupal).
 */
final class StripeApi {

  const BASE = 'https://api.stripe.com/v1/';

  public function __construct(protected string $secretKey) {}

  /**
   * Llama a la API. Devuelve el JSON decodificado o lanza \RuntimeException.
   */
  public function request(string $method, string $path, array $params = [], ?string $idempotencia = NULL): array {
    if ($this->secretKey === '') {
      throw new \RuntimeException('Falta la Secret key de Stripe.');
    }
    $opciones = [
      'auth' => [$this->secretKey, ''],
      'headers' => ['Stripe-Version' => '2024-06-20'],
      'timeout' => 30,
    ];
    if ($idempotencia) {
      $opciones['headers']['Idempotency-Key'] = $idempotencia;
    }
    if ($params) {
      $opciones[$method === 'GET' ? 'query' : 'form_params'] = $params;
    }
    try {
      $respuesta = \Drupal::httpClient()->request($method, self::BASE . ltrim($path, '/'), $opciones);
    }
    catch (RequestException $e) {
      $cuerpo = $e->hasResponse() ? json_decode((string) $e->getResponse()->getBody(), TRUE) : NULL;
      $mensaje = $cuerpo['error']['message'] ?? $e->getMessage();
      throw new \RuntimeException('Stripe: ' . $mensaje, 0, $e);
    }
    return json_decode((string) $respuesta->getBody(), TRUE) ?: [];
  }

  /**
   * Verifica la cabecera Stripe-Signature de un webhook.
   */
  public static function firmaWebhookValida(string $payload, string $cabecera, string $secreto, int $tolerancia = 300): bool {
    if ($secreto === '' || $cabecera === '') {
      return FALSE;
    }
    $t = NULL;
    $firmas = [];
    foreach (explode(',', $cabecera) as $parte) {
      [$k, $v] = array_pad(explode('=', trim($parte), 2), 2, '');
      if ($k === 't') {
        $t = (int) $v;
      }
      elseif ($k === 'v1') {
        $firmas[] = $v;
      }
    }
    if (!$t || abs(time() - $t) > $tolerancia) {
      return FALSE;
    }
    $esperada = hash_hmac('sha256', $t . '.' . $payload, $secreto);
    foreach ($firmas as $f) {
      if (hash_equals($esperada, $f)) {
        return TRUE;
      }
    }
    return FALSE;
  }

  /**
   * Token HMAC de acceso a la página de pago de una orden.
   */
  public static function token(int|string $orden_id): string {
    return substr(hash_hmac('sha256', 'nova-stripe:' . $orden_id, Settings::getHashSalt()), 0, 40);
  }

}
