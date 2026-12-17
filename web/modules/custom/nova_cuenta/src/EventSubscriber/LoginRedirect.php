<?php

namespace Drupal\nova_cuenta\EventSubscriber;

use Drupal\Core\Routing\RouteMatchInterface;
use Drupal\Core\Session\AccountInterface;
use Drupal\Core\Url;
use Symfony\Component\EventDispatcher\EventSubscriberInterface;
use Symfony\Component\HttpFoundation\RedirectResponse;
use Symfony\Component\HttpKernel\Event\ExceptionEvent;
use Symfony\Component\HttpKernel\Exception\AccessDeniedHttpException;
use Symfony\Component\HttpKernel\KernelEvents;

/**
 * Un visitante sin sesión que abre "Mis pedidos" va a iniciar sesión.
 */
class LoginRedirect implements EventSubscriberInterface {

  public function __construct(
    protected AccountInterface $currentUser,
    protected RouteMatchInterface $routeMatch,
  ) {}

  public static function getSubscribedEvents(): array {
    return [KernelEvents::EXCEPTION => ['alDenegar', 100]];
  }

  public function alDenegar(ExceptionEvent $event): void {
    if (!$event->getThrowable() instanceof AccessDeniedHttpException || $this->currentUser->isAuthenticated()) {
      return;
    }
    $ruta = (string) $event->getRequest()->attributes->get('_route');
    if (!str_starts_with($ruta, 'nova_cuenta.')) {
      return;
    }
    $destino = $event->getRequest()->getPathInfo();
    $url = Url::fromRoute('user.login', [], ['query' => ['destination' => $destino]])->toString();
    $event->setResponse(new RedirectResponse($url));
  }

}
