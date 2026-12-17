<?php

namespace Drupal\nova_cuenta\Controller;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Access\AccessResult;
use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Session\AccountInterface;
use Drupal\Core\Url;
use Drupal\nova_cuenta\Pedidos;

/**
 * Página "Mis pedidos" del cliente.
 */
class MisPedidosController extends ControllerBase {

  /**
   * Solo el dueño del pedido (y nunca un carrito sin checkout).
   */
  public function acceso(OrderInterface $commerce_order, AccountInterface $account) {
    $ok = $account->isAuthenticated()
      && (int) $commerce_order->getCustomerId() === (int) $account->id()
      && ($commerce_order->getState()->getId() !== 'draft' || Pedidos::esPendiente($commerce_order));
    return AccessResult::allowedIf($ok)->cachePerUser()->addCacheableDependency($commerce_order);
  }

  public function titulo(OrderInterface $commerce_order) {
    return 'Pedido #' . ($commerce_order->getOrderNumber() ?: $commerce_order->id());
  }

  /**
   * Pedidos del usuario actual.
   */
  protected function pedidosDelUsuario(): array {
    $storage = $this->entityTypeManager()->getStorage('commerce_order');
    $ids = $storage->getQuery()
      ->accessCheck(FALSE)
      ->condition('uid', $this->currentUser()->id())
      ->sort('order_id', 'DESC')
      ->range(0, 50)
      ->execute();
    $pedidos = [];
    foreach ($storage->loadMultiple($ids) as $order) {
      if ($order->getState()->getId() === 'draft' && !Pedidos::esPendiente($order)) {
        continue;
      }
      $pedidos[] = $order;
    }
    return $pedidos;
  }

  public function lista() {
    $filas = [];
    foreach ($this->pedidosDelUsuario() as $order) {
      $items = Pedidos::items($order);
      $filas[] = [
        'numero' => $order->getOrderNumber() ?: $order->id(),
        'fecha' => Pedidos::fecha($order),
        'estado' => Pedidos::estado($order),
        'total' => Pedidos::dinero($order->getTotalPrice()),
        'items' => $items,
        'resumen' => count($items) === 1 ? $items[0]['titulo'] : count($items) . ' productos',
        'url' => Url::fromRoute('nova_cuenta.pedido', ['commerce_order' => $order->id()])->toString(),
        'pagar' => Pedidos::esPendiente($order) ? Url::fromRoute('commerce_checkout.form', ['commerce_order' => $order->id()])->toString() : '',
      ];
    }
    return [
      '#theme' => 'nova_cuenta_pedidos',
      '#pedidos' => $filas,
      '#nombre' => $this->currentUser()->getDisplayName(),
      '#catalogo' => Url::fromUserInput('/catalogo')->toString(),
      '#cuenta' => Url::fromRoute('entity.user.edit_form', ['user' => $this->currentUser()->id()])->toString(),
      '#attached' => ['library' => ['nova_cuenta/cuenta']],
      '#cache' => ['max-age' => 0],
    ];
  }

  public function detalle(OrderInterface $commerce_order) {
    $estado = Pedidos::estado($commerce_order);
    $pasos = [
      ['Pedido recibido', 1],
      ['Pago confirmado', 2],
      ['Enviado / entregado', 3],
    ];
    $linea = [];
    foreach ($pasos as [$texto, $n]) {
      $linea[] = ['texto' => $texto, 'hecho' => $estado['paso'] >= $n && $estado['id'] !== 'canceled', 'actual' => $estado['paso'] === $n];
    }
    return [
      '#theme' => 'nova_cuenta_pedido',
      '#numero' => $commerce_order->getOrderNumber() ?: $commerce_order->id(),
      '#fecha' => Pedidos::fecha($commerce_order),
      '#estado' => $estado,
      '#linea' => $linea,
      '#items' => Pedidos::items($commerce_order),
      '#subtotal' => Pedidos::dinero($commerce_order->getSubtotalPrice()),
      '#total' => Pedidos::dinero($commerce_order->getTotalPrice()),
      '#correo' => (string) $commerce_order->getEmail(),
      '#volver' => Url::fromRoute('nova_cuenta.mis_pedidos')->toString(),
      '#pagar' => Pedidos::esPendiente($commerce_order) ? Url::fromRoute('commerce_checkout.form', ['commerce_order' => $commerce_order->id()])->toString() : '',
      '#attached' => ['library' => ['nova_cuenta/cuenta']],
      '#cache' => ['max-age' => 0],
    ];
  }

}
