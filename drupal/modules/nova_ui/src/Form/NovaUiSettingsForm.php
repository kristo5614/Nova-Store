<?php

namespace Drupal\nova_ui\Form;

use Drupal\Core\Form\ConfigFormBase;
use Drupal\Core\Form\FormStateInterface;

/**
 * Ajustes de Nova Store: WhatsApp y barra de anuncio.
 */
class NovaUiSettingsForm extends ConfigFormBase {

  public function getFormId() {
    return 'nova_ui_settings';
  }

  protected function getEditableConfigNames() {
    return ['nova_ui.settings'];
  }

  public function buildForm(array $form, FormStateInterface $form_state) {
    $config = $this->config('nova_ui.settings');
    $form['whatsapp_number'] = [
      '#type' => 'textfield',
      '#title' => $this->t('Número de WhatsApp'),
      '#description' => $this->t('Con código de país y sin "+" ni espacios. Ejemplo: 51946735619.'),
      '#default_value' => $config->get('whatsapp_number'),
      '#required' => TRUE,
    ];
    $form['whatsapp_message'] = [
      '#type' => 'textarea',
      '#rows' => 2,
      '#title' => $this->t('Mensaje predeterminado del botón flotante'),
      '#default_value' => $config->get('whatsapp_message'),
    ];
    $form['anuncio'] = [
      '#type' => 'textfield',
      '#maxlength' => 255,
      '#title' => $this->t('Barra de anuncio (parte superior)'),
      '#description' => $this->t('Se permite &lt;strong&gt;. Déjalo vacío para ocultarla.'),
      '#default_value' => $config->get('anuncio'),
    ];
    return parent::buildForm($form, $form_state);
  }

  public function validateForm(array &$form, FormStateInterface $form_state) {
    $numero = preg_replace('/\D+/', '', (string) $form_state->getValue('whatsapp_number'));
    if (strlen($numero) < 8 || strlen($numero) > 15) {
      $form_state->setErrorByName('whatsapp_number', $this->t('Ingresa un número válido con código de país.'));
    }
    $form_state->setValue('whatsapp_number', $numero);
  }

  public function submitForm(array &$form, FormStateInterface $form_state) {
    $this->config('nova_ui.settings')
      ->set('whatsapp_number', $form_state->getValue('whatsapp_number'))
      ->set('whatsapp_message', $form_state->getValue('whatsapp_message'))
      ->set('anuncio', $form_state->getValue('anuncio'))
      ->save();
    parent::submitForm($form, $form_state);
  }

}
