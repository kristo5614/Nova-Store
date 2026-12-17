<?php

namespace Drupal\nova_stripe\Plugin\Commerce\PaymentGateway;

use Drupal\commerce_order\Entity\OrderInterface;
use Drupal\commerce_payment\Attribute\CommercePaymentGateway;
use Drupal\commerce_payment\Exception\PaymentGatewayException;
use Drupal\commerce_payment\Plugin\Commerce\PaymentGateway\OffsitePaymentGatewayBase;
use Drupal\Core\Form\FormStateInterface;
use Drupal\Core\StringTranslation\TranslatableMarkup;
use Drupal\nova_stripe\PluginForm\StripeRedirectForm;
use Drupal\nova_stripe\StripeApi;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * Pasarela Stripe real de Nova Store (PaymentIntents + Payment Element).
 *
 * Flujo: checkout -> /stripe/pagar/{orden} (Payment Element, crea o reutiliza
 * un PaymentIntent) -> stripe.confirmPayment() -> Stripe vuelve a
 * /checkout/{orden}/payment/return?payment_intent=pi_... -> onReturn() consulta
 * el PaymentIntent en la API y registra el pago. El webhook
 * (/payment/notify/stripe) registra el pago aunque el cliente cierre la
 * ventana antes de volver.
 */
#[CommercePaymentGateway(
  id: "nova_stripe",
  label: new TranslatableMarkup("Stripe (Nova Store)"),
  display_label: new TranslatableMarkup("Tarjeta de crédito o débito"),
  forms: [
    "offsite-payment" => StripeRedirectForm::class,
  ],
  payment_method_types: ["credit_card"],
  credit_card_types: ["visa", "mastercard", "amex", "dinersclub", "discover", "jcb"],
  requires_billing_information: FALSE,
)]
class Stripe extends OffsitePaymentGatewayBase {

  /**
   * {@inheritdoc}
   */
  public function defaultConfiguration() {
    return [
      'publishable_key' => '',
      'secret_key' => '',
      'webhook_secret' => '',
    ] + parent::defaultConfiguration();
  }

  /**
   * {@inheritdoc}
   */
  public function buildConfigurationForm(array $form, FormStateInterface $form_state) {
    $form = parent::buildConfigurationForm($form, $form_state);
    $form['publishable_key'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Publishable key'),
      '#description' => $this->t('dashboard.stripe.com > Developers > API keys. En modo prueba empieza con pk_test_.'),
      '#default_value' => $this->configuration['publishable_key'],
      '#required' => TRUE,
    ];
    $form['secret_key'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Secret key'),
      '#description' => $this->t('Empieza con sk_test_ (prueba) o sk_live_ (producción). Debe ser del mismo modo que la publishable key.'),
      '#default_value' => $this->configuration['secret_key'],
      '#required' => TRUE,
    ];
    $form['webhook_secret'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Signing secret del webhook (opcional)'),
      '#description' => $this->t('whsec_... del endpoint @url con el evento payment_intent.succeeded.', [
        '@url' => $this->getNotifyUrl()->toString(),
      ]),
      '#default_value' => $this->configuration['webhook_secret'],
    ];
    return $form;
  }

  /**
   * {@inheritdoc}
   */
  public function validateConfigurationForm(array &$form, FormStateInterface $form_state) {
    parent::validateConfigurationForm($form, $form_state);
    $values = $form_state->getValue($form['#parents']);
    $pk = trim((string) $values['publishable_key']);
    $sk = trim((string) $values['secret_key']);
    $prefijo = $values['mode'] === 'live' ? 'live' : 'test';
    if (!str_starts_with($pk, "pk_$prefijo" . '_')) {
      $form_state->setError($form['publishable_key'], $this->t('La publishable key debe empezar con pk_@m_.', ['@m' => $prefijo]));
    }
    if (!preg_match("/^(sk|rk)_{$prefijo}_/", $sk)) {
      $form_state->setError($form['secret_key'], $this->t('La secret key debe empezar con sk_@m_.', ['@m' => $prefijo]));
    }
  }

  /**
   * {@inheritdoc}
   */
  public function submitConfigurationForm(array &$form, FormStateInterface $form_state) {
    parent::submitConfigurationForm($form, $form_state);
    if (!$form_state->getErrors()) {
      $values = $form_state->getValue($form['#parents']);
      foreach (['publishable_key', 'secret_key', 'webhook_secret'] as $k) {
        $this->configuration[$k] = trim((string) $values[$k]);
      }
    }
  }

  /**
   * Cliente de la API con la secret key configurada.
   */
  public function api(): StripeApi {
    return new StripeApi((string) $this->configuration['secret_key']);
  }

  /**
   * ¿Están las claves configuradas?
   */
  public function tieneClaves(): bool {
    return $this->configuration['publishable_key'] !== '' && $this->configuration['secret_key'] !== '';
  }

  /**
   * Crea o reutiliza el PaymentIntent de la orden y lo devuelve.
   */
  public function intentoParaOrden(OrderInterface $order): array {
    $saldo = $order->getBalance() ?? $order->getTotalPrice();
    $monto = (int) $this->minorUnitsConverter->toMinorUnits($saldo);
    $moneda = strtolower($saldo->getCurrencyCode());
    $datos = $order->getData('nova_stripe', []);

    if (!empty($datos['pi'])) {
      $pi = $this->api()->request('GET', 'payment_intents/' . $datos['pi']);
      $editable = in_array($pi['status'], ['requires_payment_method', 'requires_confirmation', 'requires_action'], TRUE);
      if ($pi['status'] === 'succeeded' || $pi['status'] === 'processing') {
        return $pi;
      }
      if ($editable && $pi['currency'] === $moneda) {
        if ((int) $pi['amount'] !== $monto) {
          $pi = $this->api()->request('POST', 'payment_intents/' . $pi['id'], ['amount' => $monto]);
        }
        return $pi;
      }
    }

    $pi = $this->api()->request('POST', 'payment_intents', [
      'amount' => $monto,
      'currency' => $moneda,
      'automatic_payment_methods' => ['enabled' => 'true'],
      'description' => 'Nova Store · Pedido #' . $order->id(),
      'receipt_email' => (string) $order->getEmail() ?: NULL,
      'metadata' => [
        'order_id' => $order->id(),
        'tienda' => 'Nova Store',
      ],
    ], 'nova-' . $order->id() . '-' . $monto . '-' . $order->getChangedTime());
    $order->setData('nova_stripe', ['pi' => $pi['id']] + $datos);
    $order->save();
    return $pi;
  }

  /**
   * Registra en Commerce un PaymentIntent cobrado (una sola vez).
   */
  public function registrarPago(OrderInterface $order, array $pi): void {
    $storage = $this->entityTypeManager->getStorage('commerce_payment');
    if ($storage->loadByProperties(['remote_id' => $pi['id']])) {
      return;
    }
    $monto = $this->minorUnitsConverter->fromMinorUnits((int) $pi['amount'], strtoupper($pi['currency']));
    $storage->create([
      'state' => $pi['status'] === 'succeeded' ? 'completed' : 'authorization',
      'amount' => $monto,
      'payment_gateway' => $this->parentEntity->id(),
      'order_id' => $order->id(),
      'remote_id' => $pi['id'],
      'remote_state' => $pi['status'],
    ])->save();
  }

  /**
   * {@inheritdoc}
   */
  public function onReturn(OrderInterface $order, Request $request) {
    $pi_id = (string) $request->query->get('payment_intent');
    if (!preg_match('/^pi_[A-Za-z0-9]+$/', $pi_id)) {
      throw new PaymentGatewayException('No pudimos verificar tu pago. Inténtalo nuevamente.');
    }
    try {
      $pi = $this->api()->request('GET', 'payment_intents/' . $pi_id);
    }
    catch (\RuntimeException $e) {
      \Drupal::logger('nova_stripe')->error($e->getMessage());
      throw new PaymentGatewayException('No pudimos verificar tu pago. Inténtalo nuevamente.');
    }
    if ((string) ($pi['metadata']['order_id'] ?? '') !== (string) $order->id()) {
      throw new PaymentGatewayException('No pudimos verificar tu pago. Inténtalo nuevamente.');
    }
    if (!in_array($pi['status'], ['succeeded', 'processing'], TRUE)) {
      throw new PaymentGatewayException('El pago no fue aprobado. Revisa los datos de tu tarjeta o prueba con otra.');
    }
    $this->registrarPago($order, $pi);
    $this->messenger()->addStatus($this->t('¡Pago aprobado! Gracias por tu compra.'));
  }

  /**
   * {@inheritdoc}
   */
  public function onCancel(OrderInterface $order, Request $request) {
    $this->messenger()->addMessage($this->t('Cancelaste el pago. Puedes revisar tu pedido y volver a intentarlo cuando quieras.'));
  }

  /**
   * {@inheritdoc}
   *
   * Webhook: /payment/notify/stripe (evento payment_intent.succeeded).
   */
  public function onNotify(Request $request) {
    $payload = $request->getContent();
    if (!StripeApi::firmaWebhookValida($payload, (string) $request->headers->get('Stripe-Signature'), (string) $this->configuration['webhook_secret'])) {
      return new Response('Firma no válida', 400);
    }
    $evento = json_decode($payload, TRUE);
    if (($evento['type'] ?? '') === 'payment_intent.succeeded') {
      // Se vuelve a consultar el PaymentIntent en la API (fuente de verdad).
      $pi = $this->api()->request('GET', 'payment_intents/' . $evento['data']['object']['id']);
      $order_id = $pi['metadata']['order_id'] ?? NULL;
      $order = $order_id ? $this->entityTypeManager->getStorage('commerce_order')->load($order_id) : NULL;
      if ($order && $pi['status'] === 'succeeded') {
        $this->registrarPago($order, $pi);
      }
    }
    return new Response('ok', 200);
  }

}
