<?php

namespace Drupal\nova_stock\EventSubscriber;

use Drupal\nova_stock\StockManager;
use Drupal\state_machine\Event\WorkflowTransitionEvent;
use Symfony\Component\EventDispatcher\EventSubscriberInterface;

/**
 * Descuenta stock al confirmarse (pagarse) un pedido y lo repone si se cancela.
 *
 * En Nova Store el pedido solo se "coloca" (transición place) cuando el pago
 * fue aprobado, así que place = pedido pagado.
 */
class StockSubscriber implements EventSubscriberInterface {

  public function __construct(protected StockManager $stock) {}

  public static function getSubscribedEvents(): array {
    return [
      'commerce_order.place.pre_transition' => ['alColocar'],
      'commerce_order.cancel.pre_transition' => ['alCancelar'],
    ];
  }

  public function alColocar(WorkflowTransitionEvent $event): void {
    $order = $event->getEntity();
    if ($order->getData('nova_stock_descontado')) {
      return;
    }
    $detalle = $this->stock->mover($order, -1);
    // pre_transition ocurre antes de guardar el pedido: el dato se guarda con él.
    $order->setData('nova_stock_descontado', $detalle ?: TRUE);
  }

  public function alCancelar(WorkflowTransitionEvent $event): void {
    $order = $event->getEntity();
    if (!$order->getData('nova_stock_descontado')) {
      return;
    }
    $this->stock->mover($order, 1);
    $order->unsetData('nova_stock_descontado');
  }

}
