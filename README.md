# Nova Store

Tienda en línea de moda y accesorios hecha con **Drupal 11**, **Drupal Commerce 3** y **PostgreSQL**. Es el proyecto completo tal como corre en el servidor (AWS EC2, Ubuntu + Apache + PHP 8.3): código propio, configuración exportada, imágenes de productos y una base de datos de ejemplo.

Funciones principales:

- Catálogo de productos con stock visible, carrito y checkout.
- Pago con tarjeta mediante **Stripe** (modo prueba).
- Botón de **WhatsApp** flotante y por producto.
- **Chatbot** conectado a un flujo de n8n.
- Cuentas de cliente con seguimiento de pedidos (`/mis-pedidos`).
- Panel de pedidos para el administrador (`/admin/nova/pedidos`).

## Estructura

```
composer.json / composer.lock   Dependencias (Drupal core, Commerce, Drush)
config/sync/                    Configuración exportada del sitio (drush cex)
database/nova_store.sql.gz      Base de datos de ejemplo, sin contraseñas ni claves
web/modules/custom/             Módulos propios de Nova Store
web/sites/default/files/        Imágenes de los productos
web/sites/default/settings.example.php   Plantilla de settings.php
```

## Módulos propios

| Módulo | Qué hace |
|---|---|
| `nova_catalogo` | Catálogo público (`/catalogo`) y API de productos (`/api/nova/productos`) que consume el chatbot. |
| `nova_pedidos` | Página de compra `/comprar/{id}` y formulario para agregar al carrito. |
| `nova_ui` | Diseño de toda la tienda (paleta, cabecera, pie) y WhatsApp. Ajustes en `/admin/config/system/nova-store`. |
| `nova_chat` | Widget de chat de n8n en las páginas públicas. |
| `nova_stripe` | Pasarela Stripe: PaymentIntents, Payment Element y webhook `/payment/notify/stripe`. |
| `nova_pagos` | Pasarela Mercado Pago simulada (tarjeta y Yape). Queda desactivada. |
| `nova_cuenta` | Registro de clientes y página "Mis pedidos" con el estado de cada pedido. |
| `nova_admin_pedidos` | Panel del administrador: filtrar pedidos, marcarlos como enviados o cancelarlos. |
| `nova_stock` | Muestra el stock y lo descuenta al confirmarse el pago; lo repone al cancelar. |

## Instalación

Requisitos: Ubuntu 24.04, Apache 2.4, PHP 8.3, PostgreSQL 16 y Composer 2.

### 1. Paquetes del servidor

```bash
sudo apt-get update
sudo apt-get install -y apache2 postgresql libapache2-mod-php8.3 \
  php8.3-{cli,pgsql,gd,xml,mbstring,curl,zip,intl,bcmath} composer unzip git
sudo a2enmod rewrite
```

### 2. Código

```bash
sudo git clone https://github.com/kristo5614/Nova-Store.git /var/www/catalogo-ia
sudo chown -R ubuntu:www-data /var/www/catalogo-ia
cd /var/www/catalogo-ia
composer install --no-dev
```

En `/etc/apache2/sites-available/000-default.conf` poner `DocumentRoot /var/www/catalogo-ia/web` y `AllowOverride All` para ese directorio. Luego `sudo systemctl reload apache2`.

### 3. Base de datos

```bash
sudo -u postgres psql -c "CREATE USER catalogo_nova WITH PASSWORD '<contraseña>';"
sudo -u postgres createdb -O catalogo_nova catalogo_ia
gunzip -c database/nova_store.sql.gz | sudo -u postgres psql -q catalogo_ia
sudo -u postgres psql -d catalogo_ia -c "GRANT ALL ON ALL TABLES IN SCHEMA public TO catalogo_nova; GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO catalogo_nova;"
```

### 4. settings.php

```bash
cp web/sites/default/settings.example.php web/sites/default/settings.php
# Completar usuario, contraseña y hash_salt
sudo mkdir -p web/sites/default/files
sudo chown -R www-data:www-data web/sites/default/files
```

### 5. Contraseña del administrador y caché

La base de ejemplo no trae contraseñas. Se asigna una nueva al usuario `admin`:

```bash
sudo -u www-data vendor/bin/drush upwd admin '<nueva-contraseña>'
sudo -u www-data vendor/bin/drush cr
```

Para instalar desde cero en lugar de usar el dump: instalar Drupal con el perfil estándar en PostgreSQL y luego `drush cim -y` (en ese caso, primero hay que igualar el UUID del sitio al de `config/sync/system.site.yml`).

### 6. Stripe (modo prueba)

Las claves no están en el repositorio. Se cargan en **Comercio > Configuración > Pasarelas de pago > Stripe** o por terminal:

```bash
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.publishable_key 'pk_test_...' -y
sudo -u www-data vendor/bin/drush cset commerce_payment.commerce_payment_gateway.stripe configuration.secret_key 'sk_test_...' -y
```

Tarjeta de prueba: `4242 4242 4242 4242`, cualquier fecha futura y cualquier CVC.

### 7. Chatbot

En `web/modules/custom/nova_chat/js/nova-chat.js` reemplazar `IP-N8N-CON-GUIONES` por la dirección pública del servidor de n8n (por ejemplo `18-212-244-184.sslip.io`) y ejecutar `drush cr`. En n8n, el nodo Chat Trigger del flujo debe permitir el origen de la tienda (`http://<IP de la tienda>`).

## Datos de ejemplo

La base incluye 15 productos, algunos pedidos de prueba y cuentas de cliente de ejemplo (`cliente.demo2`, `cliente3`). Los correos se reemplazaron por direcciones `@example.com` y las contraseñas se quitaron.
