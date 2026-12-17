import sys; sys.path.insert(0, '/tmp/build')
from lib import Doc
from common import F, IMG, tabla_direcciones, tabla_instancias, referencias

d = Doc('MANUAL DE INSTALACIÓN DEL SISTEMA NOVA STORE: TIENDA VIRTUAL EN DRUPAL 11 CON ASISTENTE CONVERSACIONAL, PASARELA DE PAGOS Y CONTACTO POR WHATSAPP EN AWS')

d.h1('INTRODUCCIÓN')
d.p('El presente manual describe, paso a paso, la instalación de Nova Store, una tienda virtual de calzado, carteras y accesorios construida sobre Drupal 11 y desplegada en Amazon Web Services (AWS). El documento forma parte de un conjunto de tres manuales: el de instalación, que se presenta aquí; el de configuración, que explica cómo ajustar cada componente una vez instalado; y el de uso, dirigido a clientes y administradores de la tienda.')
d.p('La instalación abarca dos servidores. En el primero se instalan Apache, PHP, PostgreSQL, Drupal 11, los módulos propios del proyecto, Drupal Commerce, la pasarela de pagos Mercado Pago en modo de prueba y el botón de contacto por WhatsApp. En el segundo se instalan Docker, n8n y Caddy, que dan soporte al asistente conversacional que responde consultas con Google Gemini a partir de los datos reales del catálogo.')
d.p('Cada capítulo indica los comandos que deben ejecutarse y el resultado esperado. Al final se incluye una lista de verificación para confirmar que la instalación quedó completa y una sección con los problemas más frecuentes y su solución.')

d.h1('CAPÍTULO I: GENERALIDADES')
d.h2('1.1. Objetivo del manual')
d.p('Guiar al responsable técnico en la instalación completa de Nova Store sobre dos instancias de Amazon EC2, desde la creación de los servidores hasta la publicación de la tienda con su asistente conversacional, su pasarela de pagos de prueba y su enlace de contacto por WhatsApp.')
d.h2('1.2. Alcance')
d.p('El manual cubre la infraestructura en AWS Academy Learner Lab, el software base de cada servidor, la instalación de Drupal 11 y Drupal Commerce, los módulos propios nova_catalogo, nova_chat, nova_pedidos, nova_ui y nova_pagos, y la instalación de n8n con HTTPS. La pasarela Mercado Pago se instala únicamente para demostración: funciona en modo de prueba y no realiza cobros reales.')
d.h2('1.3. Destinatarios')
d.p('Está dirigido a desarrolladores o administradores de sistemas con conocimientos básicos de Linux, de la consola de AWS y de la línea de comandos. No se requiere experiencia previa con Drupal ni con n8n, porque cada paso se explica con sus comandos.')
d.h2('1.4. Convenciones')
d.p('Los comandos se muestran en recuadros grises con letra de ancho fijo y se ejecutan en la instancia indicada en el texto. Los valores entre los signos < y > deben reemplazarse por los datos propios de la instalación.')

d.h1('CAPÍTULO II: ARQUITECTURA DEL SISTEMA')
d.h2('2.1. Componentes')
d.p('El sistema se distribuye en dos instancias de Amazon EC2 ubicadas en la región N. Virginia (us-east-1). La primera aloja la tienda: Drupal 11 se ejecuta sobre Apache y PHP 8.3, y PostgreSQL almacena los productos, la configuración y los pedidos. La segunda aloja el asistente: n8n se ejecuta en un contenedor Docker y Caddy publica el servicio mediante HTTPS.')
d.p('Fuera de AWS intervienen tres servicios externos. Google Gemini redacta las respuestas del asistente, Mercado Pago procesa los pagos en su entorno de pruebas y WhatsApp recibe las conversaciones que el cliente inicia desde el botón de contacto. La Figura 1 muestra la relación entre los componentes principales.')
d.figure('Arquitectura de Nova Store en AWS', f'{IMG}/arquitectura.png')
tabla_instancias(d)
d.h2('2.2. Flujo de una compra')
d.p('El cliente agrega productos al carrito y continúa al proceso de compra de Drupal Commerce. Al elegir Mercado Pago · Tarjeta o Yape, la pasarela redirige al cliente a la página Pago seguro con Mercado Pago (/mercadopago/checkout/{pedido}), protegida con un token propio del pedido. Allí el cliente paga con tarjeta o con Yape; en esta entrega el pago es simulado en modo de prueba. Cuando el pago es aprobado, Drupal registra el pago como completado y muestra la página de confirmación.')
d.h2('2.3. Flujo del asistente')
d.p('Cuando el cliente escribe en el chat, el widget envía el mensaje al webhook HTTPS de n8n. El agente del flujo consulta la ruta /api/nova/productos de Drupal por la red privada de AWS, Gemini redacta la respuesta con esos datos y n8n la devuelve al widget.')

d.h1('CAPÍTULO III: REQUISITOS')
d.h2('3.1. Requisitos de hardware y servicios')
d.table('Recursos de cada instancia', ['Recurso', 'Tienda (Drupal)', 'Asistente (n8n)'],
        [['Sistema operativo', 'Ubuntu 24.04 LTS', 'Ubuntu 24.04 LTS'],
         ['Tipo de instancia sugerido', 't3.small o superior', 't3.small o superior'],
         ['Almacenamiento EBS', '20 GB', '20 GB'],
         ['Puertos de entrada', '22 (SSH), 80 (HTTP)', '22 (SSH), 80 y 443 (HTTPS)']],
        [2800, 2852, 2852], 'El puerto 80 de la instancia de n8n solo se usa para que Caddy obtenga el certificado.')
d.h2('3.2. Requisitos de software')
d.table('Software requerido por instancia', ['Instancia', 'Software'],
        [['Tienda (Drupal)', 'Apache 2 con mod_rewrite, PHP 8.3 con las extensiones pgsql, mbstring, xml, curl, gd, intl, zip y bcmath, PostgreSQL, Composer y Drush'],
         ['Asistente (n8n)', 'Docker Engine, Docker Compose y Caddy']],
        [2400, 6104])
d.h2('3.3. Cuentas y credenciales necesarias')
d.ul(['Cuenta de AWS Academy con acceso a Learner Lab.',
      'Clave de API de Google Gemini, que se registrará en las credenciales de n8n.',
      'Opcionalmente, una cuenta de Mercado Pago Developers con credenciales de prueba (Public Key y Access Token), que se registran en la pasarela; la demostración funciona sin ellas porque el pago es simulado.',
      f'Número de WhatsApp del comercio con código de país; en esta entrega, {F["wa_num"]}.'])

d.h1('CAPÍTULO IV: INSTALACIÓN DE LA INFRAESTRUCTURA EN AWS')
d.h2('4.1. Inicio del laboratorio')
d.ol(['Ingresar a AWS Academy, abrir el curso y entrar a Learner Lab.',
      'Pulsar Start Lab y esperar a que el indicador AWS se muestre en verde.',
      'Pulsar AWS para abrir la consola y verificar que la región seleccionada sea N. Virginia (us-east-1).'])
d.h2('4.2. Creación de las instancias EC2')
d.ol(['En el servicio EC2, elegir Launch instance.',
      'Asignar el nombre servidor-pruebas, elegir la imagen Ubuntu Server 24.04 LTS, el tipo de instancia y un disco de 20 GB.',
      'En Network settings, crear o seleccionar el grupo de seguridad launch-wizard-1 con las reglas de la Tabla 4.',
      'Lanzar la instancia y repetir el procedimiento para la segunda instancia, con el nombre nuevo.',
      'Anotar las direcciones IP públicas y privadas de ambas instancias.'])
d.table('Reglas de entrada del grupo de seguridad', ['Tipo', 'Puerto', 'Origen', 'Uso'],
        [['SSH', '22', 'IP del administrador o rango de EC2 Instance Connect', 'Administración'],
         ['HTTP', '80', '0.0.0.0/0', 'Tienda y validación del certificado'],
         ['HTTPS', '443', '0.0.0.0/0', 'Webhook y editor de n8n']],
        [1300, 1100, 3600, 2504], 'PostgreSQL (5432) y n8n (5678) no se abren al exterior.')
d.h2('4.3. Conexión a las instancias')
d.p('Para administrar cada servidor se selecciona la instancia en la consola, se pulsa Connect y se elige EC2 Instance Connect con el usuario ubuntu. También puede usarse SSH con el par de claves del laboratorio:')
d.code(['ssh -i labsuser.pem ubuntu@<IP pública>'])

d.h1('CAPÍTULO V: INSTALACIÓN DE LA TIENDA')
d.h2('5.1. Instalación de Apache, PHP y PostgreSQL')
d.p('En la instancia servidor-pruebas se actualizan los repositorios, se instalan los paquetes y se habilita el módulo de reescritura de Apache:')
d.code(['sudo apt-get update',
        'sudo apt-get install -y apache2 postgresql composer \\',
        '  libapache2-mod-php php-cli php-pgsql php-mbstring php-xml \\',
        '  php-curl php-gd php-intl php-zip php8.3-bcmath',
        'sudo a2enmod rewrite',
        'php -v && psql --version && composer --version'])
d.p('Cada comando de verificación debe mostrar la versión instalada. La extensión bcmath es obligatoria para Drupal Commerce.')
d.h2('5.2. Creación de la base de datos')
d.p('Se crea el usuario catalogo_nova y la base de datos catalogo_ia. La contraseña se define al ejecutar el comando y no debe escribirse en la documentación. Luego se habilita la extensión pg_trgm, que Drupal usa en las búsquedas.')
d.code(['sudo -u postgres createuser --pwprompt catalogo_nova',
        'sudo -u postgres createdb -O catalogo_nova catalogo_ia',
        'sudo -u postgres psql -d catalogo_ia -c "CREATE EXTENSION pg_trgm;"'])
d.h2('5.3. Instalación de Drupal 11')
d.p('El proyecto se crea con Composer en /var/www/catalogo-ia y se añade Drush, la herramienta de línea de comandos de Drupal:')
d.code(['sudo mkdir -p /var/www/catalogo-ia && sudo chown ubuntu:www-data /var/www/catalogo-ia',
        'composer create-project drupal/recommended-project:^11 /var/www/catalogo-ia',
        'cd /var/www/catalogo-ia',
        'composer require drush/drush'])
d.p('En el sitio de Apache (/etc/apache2/sites-available/000-default.conf) se establece DocumentRoot /var/www/catalogo-ia/web y se permite AllowOverride All para ese directorio. Después se valida y recarga Apache:')
d.code(['sudo apache2ctl configtest', 'sudo systemctl reload apache2'])
d.p('Luego se abre http://<IP pública> en el navegador para ejecutar el instalador web: se elige el idioma español, el perfil estándar y el motor PostgreSQL, se ingresan la base catalogo_ia, el usuario catalogo_nova y su contraseña, y se crea la cuenta del administrador. Al terminar, vendor/bin/drush status debe mostrar Drupal y la base de datos como conectados.')
d.h2('5.4. Instalación de los módulos propios')
d.p('Los módulos del proyecto se copian en web/modules/custom. El módulo nova_catalogo crea la portada /catalogo con filtros, las fichas de producto y la API /api/nova/productos. El módulo nova_chat carga el widget del asistente en las páginas públicas. El catálogo se generó con el script nova_store_con_fotos.sh y el widget con instalar_chat_nova_store.sh.')
d.code(['cd /var/www/catalogo-ia',
        'vendor/bin/drush en nova_catalogo nova_chat -y',
        'vendor/bin/drush config:set system.site page.front /catalogo -y',
        'sudo -u www-data vendor/bin/drush cr'])
d.p('Al abrir la IP pública de la tienda debe aparecer el catálogo con los quince productos y el botón del chat en la esquina inferior derecha.')
d.h2('5.5. Instalación de Drupal Commerce')
d.p('Antes de instalar Commerce se recomienda respaldar la base de datos. Después se descarga el módulo y se habilitan el carrito, el proceso de compra y los pagos:')
d.code(['sudo -u postgres pg_dump catalogo_ia > ~/respaldo_antes_commerce.sql',
        'composer require "drupal/commerce:^3.3" --prefer-dist --no-progress',
        'vendor/bin/drush en commerce_cart commerce_checkout commerce_payment -y'])
d.p('El script nova_store_commerce_prueba.sh completa la configuración: habilita el módulo nova_pedidos, crea la tienda con país Perú y moneda PEN, e importa los quince productos como variantes con el código SKU NOVA-{id}. Cada variante toma el precio promocional cuando el producto está en oferta.')
d.h2('5.6. Instalación del diseño y de la pasarela de pagos')
d.p('El diseño de la tienda, el botón de WhatsApp y la pasarela de pagos se entregan en dos módulos propios que se copian en web/modules/custom:')
d.table('Módulos del diseño y la pasarela', ['Módulo', 'Contenido'],
        [['nova_ui', 'Hoja de estilos con la paleta de la tienda (css/nova-ui.css), script de la cabecera y de las tarjetas (js/nova-ui.js), pie de página, botón flotante de WhatsApp, textos en español del carrito y pantalla de ajustes /admin/config/system/nova-store.'],
         ['nova_pagos', 'Pasarela de Drupal Commerce nova_mercadopago (tipo offsite redirect), página de pago /mercadopago/checkout/{pedido} con pestañas Tarjeta y Yape, estilos, validaciones y configuración inicial de la pasarela mercado_pago.']],
        [1800, 6704])
d.p('Antes de instalarlos se respaldan los módulos propios y la base de datos. Luego se copian los módulos, se asignan al usuario de Apache, se habilitan y se configura el símbolo S/ para la moneda PEN:')
d.code(['mkdir -p ~/backup_nova && cd /var/www/catalogo-ia',
        'sudo tar czf ~/backup_nova/modules_custom.bak.tgz -C web/modules custom',
        'sudo -u postgres pg_dump catalogo_ia | gzip > ~/backup_nova/db_antes.sql.gz',
        'sudo tar xzf nova.tgz -C web/modules/custom',
        'sudo chown -R www-data:www-data web/modules/custom/nova_ui web/modules/custom/nova_pagos',
        'sudo -u www-data vendor/bin/drush en nova_ui nova_pagos -y',
        "sudo -u www-data vendor/bin/drush cset commerce_price.commerce_currency.PEN symbol 'S/' -y",
        'sudo -u www-data vendor/bin/drush cr'])
d.p('Al habilitar nova_pagos se crea la pasarela Mercado Pago · Tarjeta o Yape en modo de prueba. La pasarela Pago de prueba, instalada con Commerce, se mantiene como segunda opción. El tema Olivero sigue activo: todo el diseño nuevo se aplica desde nova_ui, sin modificar el tema.')
d.h2('5.7. Verificación del diseño, WhatsApp y pagos')
d.p(f'Al recargar la tienda debe verse la barra de anuncios, la cabecera con el botón Carrito, las tarjetas con el botón de WhatsApp y los botones flotantes de WhatsApp y del asistente. El botón de WhatsApp abre {F["wa_link"]} con un mensaje predeterminado. En el checkout debe aparecer la forma de pago Mercado Pago · Tarjeta o Yape.')
d.p('Si fuera necesario volver al estado anterior, se desinstalan los módulos con vendor/bin/drush pmu nova_ui nova_pagos -y, se eliminan sus carpetas y se restauran los respaldos.')

d.h1('CAPÍTULO VI: INSTALACIÓN DEL ASISTENTE CONVERSACIONAL')
d.h2('6.1. Instalación de Docker')
d.p('En la instancia nuevo se instalan Docker Engine y el complemento Docker Compose, y se comprueba que el servicio esté activo:')
d.code(['sudo apt-get update',
        'sudo apt-get install -y docker.io docker-compose-v2',
        'sudo systemctl enable --now docker',
        'sudo systemctl is-active docker'])
d.h2('6.2. Instalación de n8n')
d.p('Se crea la carpeta ~/n8n con un archivo docker-compose.yml que fija la imagen de n8n, publica el puerto solo en 127.0.0.1 y guarda los datos en un volumen persistente. Las variables N8N_HOST, N8N_EDITOR_BASE_URL y WEBHOOK_URL se ajustan con el nombre público de la instancia.')
d.code(['services:',
        '  n8n:',
        '    image: docker.n8n.io/n8nio/n8n:<VERSIÓN>',
        '    restart: unless-stopped',
        '    ports: ["127.0.0.1:5678:5678"]',
        '    environment:',
        '      - N8N_HOST=<ip-con-guiones>.sslip.io',
        '      - N8N_PROTOCOL=https',
        '      - N8N_EDITOR_BASE_URL=https://<ip-con-guiones>.sslip.io/',
        '      - WEBHOOK_URL=https://<ip-con-guiones>.sslip.io/',
        '    volumes: ["n8n_data:/home/node/.n8n"]',
        'volumes:',
        '  n8n_data:'])
d.code(['cd ~/n8n && sudo docker compose up -d',
        'sudo docker ps --format "table {{.Names}}\\t{{.Status}}\\t{{.Ports}}"'])
d.h2('6.3. Instalación de Caddy y HTTPS')
d.p('Caddy actúa como proxy inverso y obtiene automáticamente un certificado válido. El servicio sslip.io convierte la IP pública en un nombre de dominio, por ejemplo 34-226-191-224.sslip.io.')
d.code(['sudo apt-get install -y caddy'])
d.p('En /etc/caddy/Caddyfile se escribe el sitio y el destino:')
d.code(['<ip-con-guiones>.sslip.io {', '    reverse_proxy 127.0.0.1:5678', '}'])
d.code(['sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile',
        'sudo systemctl reload caddy',
        'curl -fsS https://<ip-con-guiones>.sslip.io/healthz'])
d.p('La última orden debe responder {"status":"ok"}.')
d.h2('6.4. Creación del flujo del asistente')
d.p('En el editor de n8n se crea la cuenta del propietario y se construye el flujo drupal con los nodos de la Figura 2:')
d.ol(['Chat Trigger, en modo Embedded Chat, que recibe los mensajes del widget.',
      'AI Agent, conectado al modelo Google Gemini Chat Model y al nodo Simple Memory.',
      'HTTP Request como herramienta del agente, con método GET a http://172.31.23.37/api/nova/productos.',
      'Credencial de Google Gemini registrada en n8n, para que la clave no se exponga en el navegador.'])
d.figure('Estructura del flujo del asistente en n8n', f'{IMG}/flujo_n8n.png')
d.p('Finalmente se activa el flujo y se copia la URL de producción del webhook, que se configura en el widget de la tienda según el Manual de configuración.')

d.h1('CAPÍTULO VII: VERIFICACIÓN DE LA INSTALACIÓN')
d.p('Al terminar la instalación se comprueba cada componente con las pruebas de la Tabla 7. Todas deben dar el resultado esperado antes de entregar el sistema.')
tabla_direcciones(d)
d.table('Lista de verificación de la instalación', ['Prueba', 'Resultado esperado'],
        [['Abrir la IP pública de la tienda', 'Se muestra el catálogo con 15 productos, filtros y botón del chat.'],
         ['vendor/bin/drush status', 'Drupal 11 y la base catalogo_ia aparecen conectados.'],
         ['Abrir /api/nova/productos', 'Devuelve en JSON los productos publicados.'],
         ['curl a /healthz de n8n', 'Responde {"status":"ok"} por HTTPS.'],
         ['Preguntar al chat por un producto', 'El asistente responde con precio y stock reales.'],
         ['Agregar al carrito y pagar con Mercado Pago', 'El pago de prueba se aprueba y Drupal registra el pedido.'],
         ['Pulsar el botón de WhatsApp', f'Se abre una conversación con {F["wa_num"]}.']],
        [3600, 4904])

d.h1('CAPÍTULO VIII: SOLUCIÓN DE PROBLEMAS DE INSTALACIÓN')
d.h2('8.1. Composer pide la extensión BCMath')
d.p('Si Composer rechaza la instalación de Commerce por falta de ext-bcmath, se instala php8.3-bcmath, se recarga Apache y se confirma con php -m que bcmath aparece en la lista.')
d.h2('8.2. Error HTTP 500 después de instalar módulos')
d.p('Se revisa el registro con vendor/bin/drush watchdog:show. Si el error indica falta de permisos, se corrige el propietario de los archivos para que Apache pueda leerlos y se reconstruye la caché con sudo -u www-data vendor/bin/drush cr.')
d.h2('8.3. Caddy no obtiene el certificado')
d.p('Se verifica que los puertos 80 y 443 estén abiertos en el grupo de seguridad y que el nombre del Caddyfile coincida con la IP pública actual. Después se valida y recarga Caddy, y se revisa journalctl -u caddy.')
d.h2('8.4. El chat no responde tras la instalación')
d.p('Se comprueba que el flujo esté activo, que el widget use la URL de producción del webhook y que el origen de la tienda esté registrado en Allowed Origins del nodo Chat Trigger.')
d.h2('8.5. Mercado Pago no aparece en el checkout')
d.p('Se confirma con vendor/bin/drush pml | grep nova que nova_pagos está habilitado y, en /admin/commerce/config/payment-gateways, que la pasarela Mercado Pago está habilitada en modo de prueba. Después se limpia la caché.')
d.h2('8.6. Los estilos nuevos no se aplican')
d.p('Si la tienda sigue mostrando el diseño anterior, se aumenta el número version de nova_ui.libraries.yml para forzar la recarga de los archivos CSS y JS, y se limpia la caché de Drupal y del navegador.')

d.h1('CONCLUSIONES')
d.ol(['La instalación de Nova Store se divide en dos servidores EC2, lo que permite instalar y corregir el asistente sin detener la tienda.',
      'Drupal 11 con Drupal Commerce proporciona el catálogo, el carrito y el registro de pedidos, y el módulo nova_pagos completa un flujo de pago con tarjeta o Yape en modo de prueba, sin cobros.',
      'El asistente se instala con n8n en Docker y Caddy, lo que facilita publicarlo por HTTPS y conservar los flujos entre reinicios.',
      'El módulo nova_ui concentra el diseño y el contacto por WhatsApp mediante enlaces wa.me, sin modificar el tema de Drupal ni requerir credenciales.',
      'La lista de verificación del Capítulo VII permite confirmar, en pocos minutos, que todos los componentes quedaron operativos.'])
referencias(d, [('Composer. (s.f.).', 'Introduction', 'https://getcomposer.org/doc/00-intro.md'),
                ('Docker. (s.f.).', 'Install Docker Engine on Ubuntu', 'https://docs.docker.com/engine/install/ubuntu/')])

if __name__ == '__main__':
    d.build(sys.argv[1])
