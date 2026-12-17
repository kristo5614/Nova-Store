<?php

namespace Drupal\nova_stock;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Entity\EntityTypeManagerInterface;
use Drupal\Core\Logger\LoggerChannelFactoryInterface;
use Drupal\node\NodeInterface;

/**
 * Stock de Nova Store.
 *
 * El stock vive en el campo field_stock del nodo "producto". Cada nodo tiene
 * una variación de Commerce con SKU NOVA-{nid} (la crea nova_pedidos).
 */
class StockManager {

  public function __construct(
    protected EntityTypeManagerInterface $entityTypeManager,
    protected LoggerChannelFactoryInterface $loggerFactory,
  ) {}

  /**
   * Nodo producto de una línea de pedido (o NULL).
   */
  public function nodoDeItem($item): ?NodeInterface {
    $variacion = $item->getPurchasedEntity();
    if (!$variacion || !method_exists($variacion, 'getSku')) {
      return NULL;
    }
    if (!preg_match('/^NOVA-(\d+)$/', (string) $variacion->getSku(), $m)) {
      return NULL;
    }
    $node = $this->entityTypeManager->getStorage('node')->loadUnchanged($m[1]);
    return ($node instanceof NodeInterface && $node->bundle() === 'producto' && $node->hasField('field_stock')) ? $node : NULL;
  }

  /**
   * Stock actual de un nodo.
   */
  public function stock(NodeInterface $node): int {
    return max(0, (int) $node->get('field_stock')->value);
  }

  /**
   * Cantidades pedidas por nodo: [nid => [nodo, cantidad]].
   */
  protected function cantidades(OrderInterface $order): array {
    $out = [];
    foreach ($order->getItems() as $item) {
      if ($node = $this->nodoDeItem($item)) {
        $nid = $node->id();
        $out[$nid] = [$node, ($out[$nid][1] ?? 0) + (int) $item->getQuantity()];
      }
    }
    return $out;
  }

  /**
   * Mensajes de error si algún producto del pedido supera el stock.
   */
  public function faltantes(OrderInterface $order): array {
    $errores = [];
    foreach ($this->cantidades($order) as [$node, $cantidad]) {
      $stock = $this->stock($node);
      if ($cantidad > $stock) {
        $errores[] = $stock > 0
          ? t('Solo quedan @n unidades de "@p". Ajusta la cantidad en tu carrito.', ['@n' => $stock, '@p' => $node->label()])
          : t('"@p" se agotó. Quítalo de tu carrito para continuar.', ['@p' => $node->label()]);
      }
    }
    return $errores;
  }

  /**
   * Descuenta (signo -1) o repone (signo +1) el stock de un pedido.
   *
   * Devuelve el detalle [nid => [antes, despues]].
   */
  public function mover(OrderInterface $order, int $signo): array {
    $detalle = [];
    foreach ($this->cantidades($order) as $nid => [$node, $cantidad]) {
      $antes = $this->stock($node);
      $despues = max(0, $antes + $signo * $cantidad);
      $node->set('field_stock', $despues);
      // Al guardar, nova_pedidos sincroniza la variación (sin stock = no disponible).
      $node->save();
      $detalle[$nid] = [$antes, $despues];
      $this->loggerFactory->get('nova_stock')->notice('Pedido @o: stock de "@p" @a → @d.', [
        '@o' => $order->id(),
        '@p' => $node->label(),
        '@a' => $antes,
        '@d' => $despues,
      ]);
    }
    return $detalle;
  }

}
