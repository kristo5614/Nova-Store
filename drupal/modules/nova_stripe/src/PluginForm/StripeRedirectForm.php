<?php

namespace Drupal\nova_stripe\PluginForm;

use Drupal\commerce_payment\PluginForm\PaymentOffsiteForm as BasePaymentOffsiteForm;
use Drupal\Core\Form\FormStateInterface;
use Drupal\Core\Url;
use Drupal\nova_stripe\StripeApi;

/**
 * Lleva al comprador a la página de pago con Stripe Payment Element.
 */
class StripeRedirectForm extends BasePaymentOffsiteForm {

  /**
   * {@inheritdoc}
   */
  public function buildConfigurationForm(array $form, FormStateInterface $form_state) {
    $form = parent::buildConfigurationForm($form, $form_state);
    $orden_id = $this->entity->getOrderId();
    $url = Url::fromRoute('nova_stripe.pagar', ['commerce_order' => $orden_id], ['absolute' => TRUE])->toString();
    return $this->buildRedirectForm($form, $form_state, $url, ['t' => StripeApi::token($orden_id)], self::REDIRECT_GET);
  }

}
