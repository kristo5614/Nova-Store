<?php

namespace Drupal\nova_pagos\PluginForm;

use Drupal\commerce_payment\PluginForm\PaymentOffsiteForm as BasePaymentOffsiteForm;
use Drupal\Core\Form\FormStateInterface;
use Drupal\Core\Url;
use Drupal\nova_pagos\Firma;

/**
 * Redirige al comprador a la página de pago de Mercado Pago.
 */
class MercadoPagoRedirectForm extends BasePaymentOffsiteForm {

  /**
   * {@inheritdoc}
   */
  public function buildConfigurationForm(array $form, FormStateInterface $form_state) {
    $form = parent::buildConfigurationForm($form, $form_state);
    /** @var \Drupal\commerce_payment\Entity\PaymentInterface $payment */
    $payment = $this->entity;
    $orden_id = $payment->getOrderId();
    $url = Url::fromRoute('nova_pagos.checkout', ['commerce_order' => $orden_id], ['absolute' => TRUE])->toString();
    return $this->buildRedirectForm($form, $form_state, $url, ['t' => Firma::token($orden_id)], self::REDIRECT_GET);
  }

}
