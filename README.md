# Nova Store

Tienda en línea de moda y accesorios construida con **Drupal 11** y **Drupal Commerce 3**, desplegada en AWS EC2. Incluye pasarela de pago con **Stripe** (modo prueba), un **chatbot** de atención hecho en **n8n**, contacto por **WhatsApp**, cuentas de cliente con seguimiento de pedidos, panel de pedidos para el administrador y control de stock.

## Arquitectura

| Servidor | Función | Software |
|---|---|---|
| `servidor-pruebas` | Tienda | Ubuntu, Apache, PHP 8.3, PostgreSQL, Drupal 11 + Commerce 3 |
| `nuevo` | Chatbot | Ubuntu, Docker, n8n, Caddy (HTTPS con sslip.io) |

- El widget de chat de la tienda envía los mensajes al webhook del flujo `drupal` de n8n.
- n8n consulta el catálogo por la red privada (`/api/nova/productos`) y responde con un agente que usa Google Gemini.
- Los pagos con tarjeta van directo a Stripe con el Payment Element; Drupal confirma el pago consultando la API de Stripe.

## Estructura del repositorio

```
drupal/
  modules/            Módulos propios (van en web/modules/custom/)
  pruebas/            Scripts de prueba de compra de punta a punta
  scripts/            Script auxiliar para mostrar stock en el catálogo
n8n/
  workflow-drupal.json   Flujo del chatbot (sin credenciales)
  docker-compose.yml     n8n en Docker (valores de ejemplo)
  Caddyfile              Proxy inverso HTTPS (valores de ejemplo)
  .env.example           Variables de entorno de ejemplo
docs/
  NOTAS_TECNICAS.md   Detalle técnico de cada módulo y de las pruebas
manuales/
  Manual_Instalacion_Nova_Store.docx
  Manual_Configuracion_Nova_Store.docx
  Manual_Uso_Nova_Store.docx
  Manual_Consultas_SQL_Nova_Store.docx
  consultas_nova_store.sql
  fuente/             Scripts e imágenes para regenerar los manuales
```

## Módulos de Drupal

| Módulo | Qué hace |
|---|---|
| `nova_ui` | Diseño global (paleta, cabecera, pie), botón flotante y por producto de WhatsApp. Ajustes en `/admin/config/system/nova-store`. |
| `nova_stripe` | Pasarela Stripe real para Commerce: PaymentIntents, Payment Element y webhook `/payment/notify/stripe`. |
| `nova_pagos` | Pasarela Mercado Pago simulada (tarjeta y Yape), para demostraciones. Desactivada por defecto. |
| `nova_cuenta` | Registro de clientes y página `/mis-pedidos` con el estado de cada pedido. |
| `nova_admin_pedidos` | Panel `/admin/nova/pedidos`: filtrar pedidos, marcarlos como enviados o cancelarlos. |
| `nova_stock` | Muestra el stock y lo descuenta al confirmarse el pago; lo repone al cancelar. |

## Instalación (resumen)

La guía completa está en `manuales/Manual_Instalacion_Nova_Store.docx`.

### Tienda (Drupal)

```bash
sudo apt-get install -y apache2 postgresql php8.3 php8.3-{pgsql,gd,xml,mbstring,curl,zip} composer
composer create-project drupal/recommended-project:^11 /var/www/catalogo-ia
cd /var/www/catalogo-ia
composer require drush/drush drupal/commerce
# Instalar Drupal desde el navegador (PostgreSQL) y luego copiar los módulos:
sudo cp -r <repo>/drupal/modules/nova_* web/modules/custom/
sudo chown -R www-data:www-data web/modules/custom
sudo -u www-data vendor/bin/drush en nova_ui nova_stripe nova_cuenta nova_admin_pedidos nova_stock -y
sudo -u www-data vendor/bin/drush cr
```

Claves de Stripe (modo prueba) en **Comercio > Configuración > Pasarelas de pago > Stripe**, o por terminal:

```bash
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.publishable_key 'pk_test_...' -y
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.secret_key 'sk_test_...' -y
```

Las claves nunca se guardan en el código: quedan en la configuración de Drupal.

### Chatbot (n8n)

```bash
sudo apt-get install -y docker.io docker-compose-v2 caddy
mkdir -p ~/n8n && cp <repo>/n8n/docker-compose.yml <repo>/n8n/.env.example ~/n8n/
cd ~/n8n && cp .env.example .env   # completar N8N_HOST y N8N_ENCRYPTION_KEY
sudo docker compose up -d
sudo cp <repo>/n8n/Caddyfile /etc/caddy/Caddyfile   # cambiar el dominio
sudo systemctl reload caddy
```

En el editor de n8n: **Import from file** con `n8n/workflow-drupal.json`, crear la credencial de Google Gemini, ajustar en el nodo Chat Trigger el origen permitido (URL de la tienda) y activar el flujo. La URL del webhook se configura en el widget de chat de la tienda.

## Pruebas de pago

Con Stripe en modo prueba: tarjeta `4242 4242 4242 4242`, cualquier fecha futura y cualquier CVC. No se realizan cobros reales.
