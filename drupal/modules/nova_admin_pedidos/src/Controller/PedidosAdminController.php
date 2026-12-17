<?php

namespace Drupal\nova_admin_pedidos\Controller;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Url;
use Drupal\nova_cuenta\Pedidos;
use Symfony\Component\HttpFoundation\Request;

/**
 * Pedidos de la tienda para el administrador.
 */
class PedidosAdminController extends ControllerBase {

  const POR_PAGINA = 20;

  public function titulo(OrderInterface $commerce_order) {
    return 'Pedido #' . ($commerce_order->getOrderNumber() ?: $commerce_order->id());
  }

  /**
   * Consulta base: pedidos reales (sin carritos que no llegaron al pago).
   */
  protected function consulta() {
    $query = $this->entityTypeManager()->getStorage('commerce_order')->getQuery()->accessCheck(FALSE);
    $o = $query->orConditionGroup()
      ->condition('state', 'draft', '<>')
      ->condition('checkout_step', ['review', 'payment'], 'IN');
    return $query->condition($o);
  }

  public function lista(Request $request) {
    $estados = Pedidos::estados();
    $estado = (string) $request->query->get('estado', '');
    $estado = isset($estados[$estado]) ? $estado : '';
    $buscar = mb_substr(trim((string) $request->query->get('q', '')), 0, 80);

    // Resumen por estado.
    $resumen = [];
    $vendido = 0.0;
    $storage = $this->entityTypeManager()->getStorage('commerce_order');
    foreach ($estados as $id => [$etiqueta, $clase]) {
      $n = (int) $this->consulta()->condition('state', $id)->count()->execute();
      if ($n || in_array($id, ['draft', 'fulfillment', 'completed'], TRUE)) {
        $resumen[] = ['id' => $id, 'etiqueta' => $etiqueta, 'clase' => $clase, 'n' => $n,
          'url' => Url::fromRoute('nova_admin_pedidos.lista', [], ['query' => ['estado' => $id]])->toString(),
          'activo' => $estado === $id];
      }
    }
    $pagados = $this->consulta()->condition('state', ['fulfillment', 'completed'], 'IN')->execute();
    foreach ($storage->loadMultiple($pagados) as $o) {
      $vendido += (float) ($o->getTotalPrice() ? $o->getTotalPrice()->getNumber() : 0);
    }

    // Listado filtrado.
    $query = $this->consulta()->sort('order_id', 'DESC');
    if ($estado !== '') {
      $query->condition('state', $estado);
    }
    if ($buscar !== '') {
      $grupo = $query->orConditionGroup()->condition('mail', $buscar, 'CONTAINS');
      if (ctype_digit($buscar)) {
        $grupo->condition('order_id', (int) $buscar)->condition('order_number', $buscar);
      }
      $query->condition($grupo);
    }
    $query->pager(self::POR_PAGINA);
    $filas = [];
    foreach ($storage->loadMultiple($query->execute()) as $order) {
      $cliente = $order->getCustomer();
      $productos = [];
      foreach ($order->getItems() as $item) {
        $productos[] = (int) $item->getQuantity() . ' × ' . $item->label();
      }
      $filas[] = [
        'numero' => $order->getOrderNumber() ?: $order->id(),
        'cliente' => ($cliente && !$cliente->isAnonymous()) ? $cliente->getDisplayName() : 'Invitado',
        'correo' => (string) $order->getEmail(),
        'fecha' => Pedidos::fecha($order),
        'total' => Pedidos::dinero($order->getTotalPrice()),
        'estado' => Pedidos::estado($order),
        'productos' => $productos,
        'url' => Url::fromRoute('nova_admin_pedidos.detalle', ['commerce_order' => $order->id()])->toString(),
      ];
    }

    $opciones = ['' => 'Todos los estados'];
    foreach ($estados as $id => [$etiqueta]) {
      $opciones[$id] = $etiqueta;
    }
    return [
      '#theme' => 'nova_admin_pedidos',
      '#filtro' => [
        'accion' => Url::fromRoute('nova_admin_pedidos.lista')->toString(),
        'opciones' => $opciones,
        'estado' => $estado,
        'q' => $buscar,
      ],
      '#resumen' => ['estados' => $resumen, 'todos' => (int) $this->consulta()->count()->execute(), 'vendido' => 'S/ ' . number_format($vendido, 2, '.', ',')],
      '#filas' => $filas,
      '#pager' => ['#type' => 'pager'],
      '#attached' => ['library' => ['nova_admin_pedidos/admin']],
      '#cache' => ['max-age' => 0],
    ];
  }

  public function detalle(OrderInterface $commerce_order) {
    $cliente = $commerce_order->getCustomer();
    $pagos = [];
    foreach ($this->entityTypeManager()->getStorage('commerce_payment')->loadMultipleByOrder($commerce_order) as $pago) {
      $gw = $pago->getPaymentGateway();
      $pagos[] = [
        'metodo' => $gw ? $gw->label() : '',
        'estado' => (string) $pago->getState()->getLabel(),
        'monto' => Pedidos::dinero($pago->getAmount()),
        'referencia' => (string) $pago->getRemoteId(),
        'fecha' => $pago->getCompletedTime() ? \Drupal::service('date.formatter')->format($pago->getCompletedTime(), 'custom', 'd/m/Y H:i') : '',
      ];
    }
    return [
      '#theme' => 'nova_admin_pedido',
      '#numero' => $commerce_order->getOrderNumber() ?: $commerce_order->id(),
      '#fecha' => Pedidos::fecha($commerce_order),
      '#estado' => Pedidos::estado($commerce_order),
      '#cliente' => [
        'nombre' => ($cliente && !$cliente->isAnonymous()) ? $cliente->getDisplayName() : 'Invitado (sin cuenta)',
        'correo' => (string) $commerce_order->getEmail(),
        'ip' => (string) $commerce_order->getIpAddress(),
      ],
      '#items' => Pedidos::items($commerce_order),
      '#subtotal' => Pedidos::dinero($commerce_order->getSubtotalPrice()),
      '#total' => Pedidos::dinero($commerce_order->getTotalPrice()),
      '#pagos' => $pagos,
      '#acciones' => $this->formBuilder()->getForm('Drupal\nova_admin_pedidos\Form\CambiarEstadoForm', $commerce_order),
      '#volver' => Url::fromRoute('nova_admin_pedidos.lista')->toString(),
      '#commerce' => $commerce_order->toUrl()->toString(),
      '#attached' => ['library' => ['nova_admin_pedidos/admin']],
      '#cache' => ['max-age' => 0],
    ];
  }

}
