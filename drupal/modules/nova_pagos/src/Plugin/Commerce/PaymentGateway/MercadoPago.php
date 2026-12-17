<?php

namespace Drupal\nova_pagos\Plugin\Commerce\PaymentGateway;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\commerce_payment\Attribute\CommercePaymentGateway;
use Drupal\commerce_payment\Exception\PaymentGatewayException;
use Drupal\commerce_payment\Plugin\Commerce\PaymentGateway\OffsitePaymentGatewayBase;
use Drupal\Core\Form\FormStateInterface;
use Drupal\Core\StringTranslation\TranslatableMarkup;
use Drupal\nova_pagos\Firma;
use Drupal\nova_pagos\PluginForm\MercadoPagoRedirectForm;
use Symfony\Component\HttpFoundation\Request;

/**
 * Pasarela Mercado Pago de Nova Store (modo prueba, sin cobros reales).
 */
#[CommercePaymentGateway(
  id: "nova_mercadopago",
  label: new TranslatableMarkup("Mercado Pago (Nova Store, modo prueba)"),
  display_label: new TranslatableMarkup("Mercado Pago"),
  forms: [
    "offsite-payment" => MercadoPagoRedirectForm::class,
  ],
  payment_method_types: ["credit_card"],
  credit_card_types: ["visa", "mastercard", "amex", "dinersclub"],
  requires_billing_information: FALSE,
)]
class MercadoPago extends OffsitePaymentGatewayBase {

  /**
   * {@inheritdoc}
   */
  public function defaultConfiguration() {
    return [
      'public_key' => 'TEST-00000000-0000-0000-0000-000000000000',
      'access_token' => '',
    ] + parent::defaultConfiguration();
  }

  /**
   * {@inheritdoc}
   */
  public function buildConfigurationForm(array $form, FormStateInterface $form_state) {
    $form = parent::buildConfigurationForm($form, $form_state);
    $form['public_key'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Public key de Mercado Pago'),
      '#description' => $this->t('Credencial de prueba (empieza con TEST-) desde Tus integraciones > Credenciales en mercadopago.com.pe/developers.'),
      '#default_value' => $this->configuration['public_key'],
    ];
    $form['access_token'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Access token'),
      '#description' => $this->t('Se guarda en la configuración. En esta versión de demostración no se usa para cobrar.'),
      '#default_value' => $this->configuration['access_token'],
    ];
    return $form;
  }

  /**
   * {@inheritdoc}
   */
  public function submitConfigurationForm(array &$form, FormStateInterface $form_state) {
    parent::submitConfigurationForm($form, $form_state);
    if (!$form_state->getErrors()) {
      $values = $form_state->getValue($form['#parents']);
      $this->configuration['public_key'] = trim((string) $values['public_key']);
      $this->configuration['access_token'] = trim((string) $values['access_token']);
    }
  }

  /**
   * {@inheritdoc}
   */
  public function onReturn(OrderInterface $order, Request $request) {
    $estado = (string) $request->query->get('estado');
    $pago_id = (string) $request->query->get('pago_id');
    $metodo = (string) $request->query->get('metodo');
    $firma = (string) $request->query->get('firma');

    if (!Firma::valida($firma, (string) $order->id(), $pago_id, $estado, $metodo)) {
      throw new PaymentGatewayException('Firma de Mercado Pago no válida.');
    }
    if ($estado !== 'approved') {
      throw new PaymentGatewayException('Mercado Pago rechazó el pago.');
    }

    $storage = $this->entityTypeManager->getStorage('commerce_payment');
    if ($storage->loadByProperties(['remote_id' => $pago_id, 'order_id' => $order->id()])) {
      return;
    }
    $payment = $storage->create([
      'state' => 'completed',
      'amount' => $order->getBalance() ?? $order->getTotalPrice(),
      'payment_gateway' => $this->parentEntity->id(),
      'order_id' => $order->id(),
      'remote_id' => $pago_id,
      'remote_state' => $estado . ':' . $metodo,
    ]);
    $payment->save();
    $order->setData('nova_mercadopago', [
      'pago_id' => $pago_id,
      'metodo' => $metodo,
      'modo' => $this->getMode(),
    ]);
    $this->messenger()->addStatus($this->t('¡Pago aprobado por Mercado Pago! Operación @id.', ['@id' => $pago_id]));
  }

  /**
   * {@inheritdoc}
   */
  public function onCancel(OrderInterface $order, Request $request) {
    $this->messenger()->addMessage($this->t('Cancelaste el pago en Mercado Pago. Puedes revisar tu pedido y volver a intentarlo cuando quieras.'));
  }

}
