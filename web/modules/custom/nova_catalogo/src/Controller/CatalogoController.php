<?php

namespace Drupal\nova_catalogo\Controller;

use Drupal\Core\Controller\ControllerBase;
use Symfony\Component\HttpFoundation\JsonResponse;

/**
 * Página pública y API de solo lectura para la tienda.
 */
final class CatalogoController extends ControllerBase {

  /**
   * Datos para ambas salidas; únicamente productos publicados.
   */
  private function productos(): array {
    $request = \Drupal::request();
    $busqueda = $request->query->get('q', '');
    $categoria = $request->query->get('categoria', '');
    $talla = $request->query->get('talla', '');
    $busqueda = is_string($busqueda) ? mb_substr(trim($busqueda), 0, 80) : '';
    $categoria = is_string($categoria) && ctype_digit($categoria) ? $categoria : '';
    $talla = is_string($talla) ? mb_substr(trim($talla), 0, 20) : '';

    $storage = \Drupal::entityTypeManager()->getStorage('node');
    $query = $storage->getQuery()
      ->accessCheck(TRUE)
      ->condition('type', 'producto')
      ->condition('status', 1)
      ->sort('title', 'ASC')
      ->range(0, 100);
    if ($busqueda !== '') {
      $query->condition('title', $busqueda, 'CONTAINS');
    }
    if ($categoria !== '') {
      $query->condition('field_categoria.target_id', (int) $categoria);
    }
    if ($talla !== '') {
      $query->condition('field_talla.value', $talla);
    }

    $ids = $query->execute();
    $nodes = $storage->loadMultiple($ids);
    $productos = [];
    foreach ($nodes as $node) {
      $precio = (float) ($node->get('field_precio')->value ?? 0);
      $promocion = (bool) ($node->get('field_promocion')->value ?? FALSE);
      $precio_promo = $node->get('field_precio_promocional')->value;
      $stock = (int) ($node->get('field_stock')->value ?? 0);
      $categoria_nombre = '';
      if (!$node->get('field_categoria')->isEmpty()) {
        $terminos = $node->get('field_categoria')->referencedEntities();
        $categoria_nombre = $terminos ? reset($terminos)->label() : '';
      }
      $imagen = '';
      if (!$node->get('field_imagen')->isEmpty()) {
        $archivos = $node->get('field_imagen')->referencedEntities();
        if ($archivos) {
          $imagen = \Drupal::service('file_url_generator')->generateString(reset($archivos)->getFileUri());
        }
      }
      $imagenNova = nova_catalogo_imagen($node->label());
      if ($imagenNova !== NULL) {
        $imagen = $imagenNova;
      }

      $productos[] = [
        'id' => (int) $node->id(),
        'nombre' => $node->label(),
        'categoria' => $categoria_nombre,
        'color' => (string) ($node->get('field_color')->value ?? ''),
        'talla' => (string) ($node->get('field_talla')->value ?? ''),
        'precio' => $precio,
        'precio_formato' => number_format($precio, 2),
        'stock' => $stock,
        'disponible' => $stock > 0,
        'promocion' => $promocion,
        'precio_promocional' => ($promocion && $precio_promo !== NULL) ? (float) $precio_promo : NULL,
        'precio_promocional_formato' => ($promocion && $precio_promo !== NULL) ? number_format((float) $precio_promo, 2) : '',
        'imagen' => $imagen,
        'url' => $node->toUrl('canonical')->toString(),
      ];
    }
    return $productos;
  }

  /**
   * Página pública /catalogo.
   */
  public function lista(): array {
    $request = \Drupal::request();
    $q = $request->query->get('q', '');
    $categoria_actual = $request->query->get('categoria', '');
    $categorias = [];
    foreach (\Drupal::entityTypeManager()->getStorage('taxonomy_term')->loadTree('categorias') as $term) {
      $categorias[] = ['id' => (string) $term->tid, 'nombre' => $term->name];
    }
    return [
      '#theme' => 'nova_catalogo',
      '#productos' => $this->productos(),
      '#categorias' => $categorias,
      '#busqueda' => is_string($q) ? mb_substr($q, 0, 80) : '',
      '#categoria_actual' => is_string($categoria_actual) ? $categoria_actual : '',
      '#attached' => ['library' => ['nova_catalogo/estilos']],
      '#cache' => [
        'contexts' => ['url.query_args:q', 'url.query_args:categoria', 'url.query_args:talla', 'user.permissions'],
        'tags' => ['node_list', 'taxonomy_term_list'],
      ],
    ];
  }

  /**
   * API pública de lectura para n8n: /api/nova/productos?q=...&talla=...
   */
  public function api(): JsonResponse {
    $productos = $this->productos();
    return new JsonResponse([
      'tienda' => 'Nova Store',
      'total' => count($productos),
      'productos' => $productos,
    ], 200, ['Cache-Control' => 'no-store']);
  }
}
