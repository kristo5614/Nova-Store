<?php

namespace Drupal\nova_pedidos\Form;

use Drupal\Core\Form\FormBase;
use Drupal\Core\Form\FormStateInterface;
use Drupal\node\NodeInterface;
use Symfony\Component\HttpKernel\Exception\NotFoundHttpException;

final class AgregarAlCarrito extends FormBase {

  public function getFormId(): string {
    return 'nova_agregar_al_carrito';
  }

  public function buildForm(array $form, FormStateInterface $form_state, ?NodeInterface $node = NULL): array {
    if (!$node || $node->bundle() !== 'producto' || !$node->isPublished()) {
      throw new NotFoundHttpException();
    }
    $form_state->set('producto_id', $node->id());
    $stock = (int) $node->get('field_stock')->value;
    $form['#cache']['max-age'] = 0;
    $form['producto'] = ['#plain_text' => $node->label()];
    if ($stock < 1) {
      $form['agotado'] = ['#plain_text' => 'Producto agotado'];
      return $form;
    }
    $form['cantidad'] = [
      '#type' => 'number',
      '#title' => 'Cantidad',
      '#min' => 1,
      '#max' => $stock,
      '#step' => 1,
      '#default_value' => 1,
      '#required' => TRUE,
    ];
    $form['actions']['#type'] = 'actions';
    $form['actions']['agregar'] = ['#type' => 'submit', '#value' => 'Agregar al carrito'];
    return $form;
  }

  private function datos(FormStateInterface $form_state): ?array {
    $gestor = \Drupal::entityTypeManager();
    $id = $form_state->get('producto_id');
    $node = $gestor->getStorage('node')->loadUnchanged($id);
    if (!$node || !$node->isPublished() || !$node->access('view')) {
      return NULL;
    }
    $variantes = $gestor->getStorage('commerce_product_variation')->loadByProperties(['sku' => 'NOVA-' . $id]);
    $variante = reset($variantes);
    if (!$variante || !$variante->isPublished() || !$variante->getStores()) {
      return NULL;
    }
    $tienda = $variante->getStores()[0];
    return [$node, $variante, $tienda];
  }

  public function validateForm(array &$form, FormStateInterface $form_state): void {
    $datos = $this->datos($form_state);
    if (!$datos) {
      $form_state->setErrorByName('cantidad', 'Este producto no está disponible');
      return;
    }
    [$node, $variante, $tienda] = $datos;
    $cart = \Drupal::service('commerce_cart.cart_provider')->getCart('default', $tienda);
    $yaAgregada = 0;
    foreach ($cart ? $cart->getItems() : [] as $item) {
      if ((string) $item->getPurchasedEntityId() === (string) $variante->id()) {
        $yaAgregada += (int) $item->getQuantity();
      }
    }
    $cantidad = (int) $form_state->getValue('cantidad');
    if ($cantidad < 1 || $yaAgregada + $cantidad > (int) $node->get('field_stock')->value) {
      $form_state->setErrorByName('cantidad', 'La cantidad supera el stock disponible');
    }
  }

  public function submitForm(array &$form, FormStateInterface $form_state): void {
    $datos = $this->datos($form_state);
    if (!$datos) {
      $this->messenger()->addError('Este producto no está disponible');
      return;
    }
    [, $variante, $tienda] = $datos;
    $provider = \Drupal::service('commerce_cart.cart_provider');
    $cart = $provider->getCart('default', $tienda) ?: $provider->createCart('default', $tienda);
    \Drupal::service('commerce_cart.cart_manager')->addEntity($cart, $variante, (string) (int) $form_state->getValue('cantidad'));
    $form_state->setRedirect('commerce_cart.page');
  }

}
