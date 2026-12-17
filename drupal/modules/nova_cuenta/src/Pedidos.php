<?php

namespace Drupal\nova_cuenta;

use Drupal\commerce_order\Entity\OrderInterface;

/**
 * Utilidades compartidas para mostrar pedidos (clientes y administrador).
 */
class Pedidos {

  /**
   * Estados visibles: clave => [etiqueta, clase CSS, paso de la línea de tiempo].
   */
  public static function estados(): array {
    return [
      'draft' => ['Pendiente de pago', 'pendiente', 1],
      'validation' => ['En revisión', 'pendiente', 2],
      'fulfillment' => ['Pagado · en preparación', 'pagado', 2],
      'completed' => ['Enviado / entregado', 'enviado', 3],
      'canceled' => ['Cancelado', 'cancelado', 0],
    ];
  }

  public static function estado(OrderInterface $order): array {
    $id = $order->getState()->getId();
    [$etiqueta, $clase, $paso] = self::estados()[$id] ?? [(string) $order->getState()->getLabel(), 'pendiente', 1];
    return ['id' => $id, 'etiqueta' => $etiqueta, 'clase' => $clase, 'paso' => $paso];
  }

  public static function dinero($precio): string {
    if (!$precio) {
      return '';
    }
    $simbolo = $precio->getCurrencyCode() === 'PEN' ? 'S/' : $precio->getCurrencyCode();
    return $simbolo . ' ' . number_format((float) $precio->getNumber(), 2, '.', ',');
  }

  public static function fecha(OrderInterface $order): string {
    $ts = $order->getPlacedTime() ?: $order->getChangedTime();
    return \Drupal::service('date.formatter')->format($ts, 'custom', 'd/m/Y H:i');
  }

  public static function foto(string $titulo): string {
    if (function_exists('nova_catalogo_imagen')) {
      return (string) nova_catalogo_imagen($titulo);
    }
    return '';
  }

  /**
   * Líneas del pedido listas para la plantilla.
   */
  public static function items(OrderInterface $order): array {
    $items = [];
    foreach ($order->getItems() as $item) {
      $items[] = [
        'titulo' => $item->label(),
        'cantidad' => (int) $item->getQuantity(),
        'unitario' => self::dinero($item->getUnitPrice()),
        'total' => self::dinero($item->getTotalPrice()),
        'foto' => self::foto($item->label()),
      ];
    }
    return $items;
  }

  /**
   * Un pedido de checkout aún sin pagar (no un simple carrito).
   */
  public static function esPendiente(OrderInterface $order): bool {
    return $order->getState()->getId() === 'draft'
      && in_array((string) $order->get('checkout_step')->value, ['review', 'payment'], TRUE);
  }

}
