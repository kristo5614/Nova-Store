<?php

namespace Drupal\nova_admin_pedidos\Form;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\Core\Form\FormBase;
use Drupal\Core\Form\FormStateInterface;

/**
 * Botones para avanzar el estado de un pedido (enviar / cancelar).
 */
class CambiarEstadoForm extends FormBase {

  public function getFormId() {
    return 'nova_admin_pedidos_cambiar_estado';
  }

  /**
   * Transiciones permitidas y su texto.
   */
  protected function textos(): array {
    return [
      'fulfill' => ['Marcar como enviado', 'button--primary', 'El pedido quedó marcado como enviado.'],
      'cancel' => ['Cancelar pedido', 'button--danger', 'El pedido fue cancelado y el stock se repuso.'],
    ];
  }

  public function buildForm(array $form, FormStateInterface $form_state, ?OrderInterface $order = NULL) {
    $form_state->set('order_id', $order->id());
    $disponibles = $order->getState()->getTransitions();
    $form['acciones'] = ['#type' => 'actions'];
    foreach ($this->textos() as $id => [$texto, $clase]) {
      if (isset($disponibles[$id])) {
        $form['acciones'][$id] = [
          '#type' => 'submit',
          '#value' => $texto,
          '#name' => 'nova_' . $id,
          '#attributes' => ['class' => [$clase]] + ($id === 'cancel' ? ['onclick' => 'return confirm("¿Cancelar este pedido? El stock se repondrá.");'] : []),
        ];
      }
    }
    if (count($form['acciones']) === 1) {
      $form['nada'] = ['#markup' => '<p class="nap-muted">Este pedido no tiene acciones pendientes.</p>'];
    }
    return $form;
  }

  public function submitForm(array &$form, FormStateInterface $form_state) {
    $order = \Drupal::entityTypeManager()->getStorage('commerce_order')->load($form_state->get('order_id'));
    $boton = $form_state->getTriggeringElement()['#name'] ?? '';
    $id = str_replace('nova_', '', $boton);
    $transiciones = $order ? $order->getState()->getTransitions() : [];
    if (!isset($this->textos()[$id], $transiciones[$id])) {
      $this->messenger()->addError('Esta acción ya no está disponible para el pedido.');
      return;
    }
    $order->getState()->applyTransitionById($id);
    $order->save();
    $this->messenger()->addStatus($this->textos()[$id][2]);
  }

}
