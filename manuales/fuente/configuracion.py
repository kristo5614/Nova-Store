import sys; sys.path.insert(0, '/tmp/build')
from lib import Doc
from common import F, IMG, tabla_direcciones, tabla_instancias, referencias

d = Doc('MANUAL DE CONFIGURACIÓN DEL SISTEMA NOVA STORE: TIENDA VIRTUAL EN DRUPAL 11 CON ASISTENTE CONVERSACIONAL, PASARELA DE PAGOS Y CONTACTO POR WHATSAPP EN AWS')
N8N = F['ip_n8n'].replace('.', '-') + '.sslip.io'

d.h1('INTRODUCCIÓN')
d.p('Este manual explica cómo configurar Nova Store una vez instalados sus componentes. Mientras el Manual de instalación describe cómo poner en marcha los servidores y el software, este documento reúne los parámetros que el responsable técnico debe revisar o modificar durante la operación: los datos del sitio, el catálogo, Drupal Commerce, la pasarela Mercado Pago, el botón de WhatsApp, el asistente de n8n y las direcciones que cambian al reiniciar el laboratorio de AWS.')
d.p('Cada sección indica dónde se encuentra el valor que se configura, ya sea en el panel de Drupal, en un archivo del servidor o en el editor de n8n, y qué comando aplica el cambio. Al final se describen las tareas de respaldo y mantenimiento.')

d.h1('CAPÍTULO I: GENERALIDADES')
d.h2('1.1. Objetivo del manual')
d.p('Documentar todos los parámetros configurables de Nova Store y el procedimiento para modificarlos sin afectar el funcionamiento de la tienda, el asistente ni la pasarela de pagos.')
d.h2('1.2. Alcance')
d.p('Se incluyen la configuración de red en AWS, la configuración general de Drupal, el tipo de contenido producto, Drupal Commerce, la pasarela Mercado Pago en modo de prueba, el número de WhatsApp, la paleta de colores, el flujo de n8n, el proxy Caddy y el procedimiento posterior a cada reinicio del laboratorio.')
d.h2('1.3. Accesos requeridos')
d.ul(['Cuenta de administrador de Drupal.',
      'Acceso a la consola de AWS Academy y conexión por EC2 Instance Connect con el usuario ubuntu.',
      'Cuenta de propietario del editor de n8n.',
      'Opcionalmente, acceso a Mercado Pago Developers para consultar credenciales de prueba.'])
d.h2('1.4. Convenciones')
d.p('Los comandos de Drupal se ejecutan desde /var/www/catalogo-ia en la instancia servidor-pruebas; los de n8n y Caddy, en la instancia nuevo. Los valores entre < y > se reemplazan por los datos propios.')

d.h1('CAPÍTULO II: CONFIGURACIÓN DE LA INFRAESTRUCTURA EN AWS')
d.h2('2.1. Instancias y direcciones')
d.p('La Tabla 1 identifica las instancias del sistema. Las direcciones privadas no cambian mientras exista la instancia, por eso n8n consulta el catálogo usando la IP privada de Drupal.')
tabla_instancias(d)
tabla_direcciones(d)
d.h2('2.2. Grupo de seguridad')
d.p('Ambas instancias usan el grupo launch-wizard-1. Para revisarlo se abre EC2, Security Groups, launch-wizard-1 y la pestaña Inbound rules. Deben estar permitidos HTTP (80), HTTPS (443) y SSH (22). No deben abrirse PostgreSQL (5432) ni el puerto interno de n8n (5678).')
d.h2('2.3. Direcciones IP públicas')
d.p('En AWS Academy no se usan direcciones IP elásticas, por lo que las IP públicas cambian cada vez que el laboratorio se detiene y se vuelve a iniciar. Después de cada inicio debe seguirse el procedimiento del Capítulo VII.')

d.h1('CAPÍTULO III: CONFIGURACIÓN DE DRUPAL')
d.h2('3.1. Datos generales del sitio')
d.p('En Configuración, Sistema, Configuración básica del sitio (/admin/config/system/site-information) se definen el nombre Nova Store, el correo del sitio y la página de inicio, que debe ser /catalogo. El mismo valor puede fijarse por consola:')
d.code(['vendor/bin/drush config:set system.site name "Nova Store" -y',
        'vendor/bin/drush config:set system.site page.front /catalogo -y'])
d.p('El idioma predeterminado es español. Las traducciones de la interfaz se actualizan en Configuración, Región e idioma, Traducción de la interfaz de usuario.')
d.h2('3.2. Tipo de contenido producto')
d.p('El catálogo, la API y el asistente leen los campos del tipo de contenido producto. Sus nombres técnicos no deben cambiarse, porque el módulo nova_catalogo los utiliza directamente.')
d.table('Campos del tipo de contenido producto', ['Campo', 'Tipo', 'Uso'],
        [['title', 'Texto', 'Nombre del producto'],
         ['field_descripcion', 'Texto largo', 'Descripción en la ficha'],
         ['field_categoria', 'Referencia a término', 'Zapatos, Carteras o Accesorios'],
         ['field_precio', 'Decimal', 'Precio normal en soles'],
         ['field_promocion', 'Booleano', 'Indica si el producto está en oferta'],
         ['field_precio_promocional', 'Decimal', 'Precio de oferta'],
         ['field_color', 'Texto', 'Color mostrado en la tarjeta'],
         ['field_talla', 'Texto', 'Talla o Talla Única'],
         ['field_stock', 'Entero', 'Unidades disponibles; 0 muestra Agotado'],
         ['field_imagen', 'Imagen', 'Fotografía del producto']],
        [2900, 2100, 3504])
d.h2('3.3. Categorías')
d.p('Las categorías pertenecen al vocabulario categorias y se administran en Estructura, Taxonomía. Las tres categorías actuales son Zapatos, Carteras y Accesorios. Una categoría nueva aparece automáticamente en el filtro del catálogo.')
d.h2('3.4. Módulos propios')
d.table('Módulos propios de Nova Store', ['Módulo', 'Función', 'Ubicación'],
        [['nova_catalogo', 'Portada /catalogo, fichas y API /api/nova/productos', 'web/modules/custom/nova_catalogo'],
         ['nova_chat', 'Widget del asistente y sus estilos', 'web/modules/custom/nova_chat'],
         ['nova_pedidos', 'Vincula los productos con las variantes de Commerce y la ruta /comprar/{id}', 'web/modules/custom/nova_pedidos'],
         ['nova_ui', 'Diseño, cabecera, pie, WhatsApp y ajustes de la tienda', 'web/modules/custom/nova_ui'],
         ['nova_pagos', 'Pasarela Mercado Pago (tarjeta y Yape) en modo de prueba', 'web/modules/custom/nova_pagos']],
        [2300, 3600, 2604])
d.p('La API acepta los parámetros q (texto), categoria y talla; por ejemplo, /api/nova/productos?categoria=zapatos&talla=37.')
d.h2('3.5. Caché')
d.p('Después de modificar archivos de módulos, estilos o configuración se reconstruye la caché. El comando se ejecuta como www-data para no dejar archivos con propietario incorrecto:')
d.code(['cd /var/www/catalogo-ia', 'sudo -u www-data vendor/bin/drush cr'])

d.h1('CAPÍTULO IV: CONFIGURACIÓN DE DRUPAL COMMERCE')
d.h2('4.1. Tienda y moneda')
d.p('En Comercio, Configuración, Tiendas (/admin/commerce/config/stores) se encuentra la tienda Nova Store con país Perú y moneda Sol peruano (PEN). Los precios se muestran con el prefijo S/.')
d.h2('4.2. Variantes de producto')
d.p('Cada producto del catálogo tiene una variante de Commerce con SKU NOVA-{id}. La variante toma el precio promocional cuando field_promocion está activo y el precio normal en los demás casos. Si se cambia el precio de un producto, el script de sincronización o el módulo nova_pedidos actualiza la variante.')
d.h2('4.3. Proceso de compra')
d.p('En Comercio, Configuración, Flujos de checkout se revisa el flujo predeterminado. Está habilitada la compra como invitado, de modo que el cliente no necesita crear una cuenta. Los pasos son: información del pedido, revisión, pago y confirmación.')
d.h2('4.4. Métodos de pago')
d.p('Los métodos se administran en Comercio, Configuración, Pasarelas de pago (/admin/commerce/config/payment-gateways). La Tabla 5 resume las pasarelas configuradas.')
d.table('Pasarelas de pago configuradas', ['Pasarela', 'Modo', 'Uso'],
        [['Mercado Pago · Tarjeta o Yape (mercado_pago)', 'Prueba', 'Pago principal de la demostración, sin cobro real'],
         ['Pago de prueba', 'Prueba', 'Registra el pedido sin pasar por la página de Mercado Pago']],
        [2600, 2200, 3704], 'Ambas pasarelas operan sin cobros reales.')

d.h1('CAPÍTULO V: CONFIGURACIÓN DE MERCADO PAGO')
d.h2('5.1. Funcionamiento de la pasarela')
d.p('La pasarela Mercado Pago · Tarjeta o Yape la proporciona el módulo nova_pagos mediante el plugin nova_mercadopago, de tipo offsite redirect. Al confirmar la compra, Drupal redirige al cliente a la página /mercadopago/checkout/{pedido}, protegida con un token firmado del pedido, donde el cliente elige pagar con tarjeta o con Yape. La página valida el número de tarjeta, la fecha de vencimiento y el código de seguridad antes de enviar el pago.')
d.p('En esta entrega la pasarela trabaja en modo simulado: no se conecta con la API de Mercado Pago ni realiza cobros. Al aprobarse un pago, Commerce lo registra como completado con un código de operación que empieza con MP-TEST.')
d.h2('5.2. Configuración de la pasarela en Drupal')
d.ol(['Abrir Comercio, Configuración, Pasarelas de pago (/admin/commerce/config/payment-gateways).',
      'Editar la pasarela Mercado Pago · Tarjeta o Yape.',
      'Verificar que el estado sea Habilitado y el modo, Prueba.',
      'Opcionalmente, registrar la Public Key y el Access Token de prueba de la cuenta de Mercado Pago Developers. Los valores quedan guardados para una futura integración real.',
      'Guardar y limpiar la caché.'])
d.p('Las credenciales no deben escribirse en documentos ni en el código fuente; solo se registran en la configuración de la pasarela.')
d.h2('5.3. Datos de prueba')
d.p('La página de pago incluye el panel Datos de prueba para la demostración, con el botón Autocompletar tarjeta de prueba. La Tabla 6 resume los datos disponibles.')
d.table('Datos de prueba de la pasarela', ['Medio', 'Dato de prueba', 'Resultado'],
        [['Mastercard', '5031 7557 3453 0604, vence 11/30, CVV 123', 'Según el titular'],
         ['Visa', '4009 1753 3280 6176, vence 11/30, CVV 123', 'Según el titular'],
         ['American Express', '3711 803032 57522, vence 11/30, CVV 1234', 'Según el titular'],
         ['Titular APRO', 'Nombre del titular de la tarjeta', 'Pago aprobado'],
         ['Titular OTHE', 'Nombre del titular de la tarjeta', 'Pago rechazado'],
         ['Yape', 'Celular 987654321 y código 123456', 'Pago aprobado'],
         ['Yape', 'Celular 987654321 y código 000000', 'Pago rechazado']],
        [2000, 4304, 2200], 'Los números de tarjeta corresponden a las tarjetas de prueba publicadas por Mercado Pago para Perú.')
d.h2('5.4. Paso a cobros reales')
d.p('Para cobrar de forma real se necesita una cuenta de Mercado Pago verificada, credenciales de producción, HTTPS válido en la tienda y reemplazar la simulación del controlador MercadoPagoController por la llamada a la API de Mercado Pago (Checkout Pro o Checkout Bricks), junto con la recepción de notificaciones. Esta entrega se mantiene en modo de prueba.')

d.h1('CAPÍTULO VI: CONFIGURACIÓN DE WHATSAPP Y DEL ASISTENTE')
d.h2('6.1. Enlace de WhatsApp')
d.p(f'Los botones de WhatsApp de la tienda usan el enlace {F["wa_link"]}, que corresponde al número {F["wa_num"]}, seguido del parámetro text con el mensaje inicial. El botón flotante usa el mensaje predeterminado y el botón de cada tarjeta agrega el nombre del producto.')
d.p('Estos valores se cambian sin editar código en Configuración, Sistema, Nova Store: WhatsApp y diseño (/admin/config/system/nova-store), que se guarda en la configuración nova_ui.settings:')
d.table('Ajustes de la pantalla Nova Store: WhatsApp y diseño', ['Campo', 'Valor actual o uso'],
        [['Número de WhatsApp', '51946735619 (con código de país, sin + ni espacios)'],
         ['Mensaje predeterminado del botón flotante', 'Hola Nova Store, quisiera más información sobre sus productos.'],
         ['Barra de anuncio (parte superior)', 'Texto de la franja superior; admite negrita y se oculta si se deja vacío']],
        [3400, 5104])
d.h2('6.2. Variables de n8n')
d.p('El archivo ~/n8n/docker-compose.yml de la instancia nuevo define las variables de la Tabla 8. Tras modificarlas se recrea el contenedor con sudo docker compose up -d.')
d.table('Variables de entorno de n8n', ['Variable', 'Valor actual'],
        [['N8N_HOST', N8N], ['N8N_PROTOCOL', 'https'],
         ['N8N_EDITOR_BASE_URL', f'https://{N8N}/'], ['N8N_WEBHOOK_URL / WEBHOOK_URL', f'https://{N8N}/']],
        [3400, 5104])
d.h2('6.3. Caddy')
d.p('El archivo /etc/caddy/Caddyfile contiene el nombre público y el destino local:')
d.code([N8N + ' {', '    reverse_proxy 127.0.0.1:5678', '}'])
d.code(['sudo caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile', 'sudo systemctl reload caddy'])
d.h2('6.4. Flujo del asistente')
d.p('En el editor de n8n, el flujo drupal contiene los nodos Chat Trigger, AI Agent, Google Gemini Chat Model, Simple Memory y HTTP Request. Los parámetros que se configuran son:')
d.ul([f'Chat Trigger: modo Embedded Chat y Allowed Origins (CORS) igual a http://{F["ip_drupal"]}, sin barra final.',
      'AI Agent: mensaje de sistema que indica responder solo con datos de la tienda, en español y con precios en soles.',
      'Google Gemini Chat Model: credencial con la clave de API de Gemini.',
      'HTTP Request: GET a http://172.31.23.37/api/nova/productos; no cambia al reiniciar porque usa la IP privada.'])
d.h2('6.5. Widget del chat en Drupal')
d.p('La URL del webhook se define en web/modules/custom/nova_chat/js/nova-chat.js, en la constante webhookUrl. Debe usar la URL de producción del Chat Trigger:')
d.code([f'const webhookUrl = "https://{N8N}/webhook/<id-del-chat>/chat";'])
d.code(['sudo -u www-data vendor/bin/drush cr'])

d.h2('6.6. Colores y estilo de la tienda')
d.p('La paleta de la tienda está definida en variables CSS al inicio de web/modules/custom/nova_ui/css/nova-ui.css. Al cambiar una variable se actualiza toda la tienda:')
d.table('Variables principales de la paleta', ['Variable', 'Color', 'Uso'],
        [['--nv-bg', '#faf7f2 (crema)', 'Fondo general'],
         ['--nv-ink', '#1d1a17 (casi negro)', 'Textos, cabecera y botones principales'],
         ['--nv-accent', '#b9563c (terracota)', 'Precios de oferta, etiquetas y detalles']],
        [2300, 2600, 3604], 'Las fuentes son Fraunces para los títulos y Plus Jakarta Sans para el texto.')
d.p('Después de editar el CSS o el JavaScript se aumenta el número version en nova_ui.libraries.yml y se limpia la caché, para que los navegadores descarguen los archivos nuevos.')

d.h1('CAPÍTULO VII: CONFIGURACIÓN TRAS REINICIAR EL LABORATORIO')
d.p('Cada vez que se inicia de nuevo el laboratorio, las IP públicas cambian. Para que la tienda, el asistente y el HTTPS sigan funcionando se actualizan los valores de la Tabla 10.')
d.table('Valores que dependen de las IP públicas', ['Instancia', 'Archivo o lugar', 'Valor que se actualiza'],
        [['nuevo', '/etc/caddy/Caddyfile', 'Nombre <nueva-ip-n8n>.sslip.io'],
         ['nuevo', '~/n8n/docker-compose.yml', 'N8N_HOST, N8N_EDITOR_BASE_URL y WEBHOOK_URL'],
         ['nuevo', 'Flujo drupal, nodo Chat Trigger', 'Allowed Origins = http://<nueva-ip-drupal>'],
         ['servidor-pruebas', 'nova_chat/js/nova-chat.js', 'Dominio de webhookUrl']],
        [1900, 3100, 3504])
d.ol(['Iniciar el laboratorio y anotar las nuevas IP públicas en EC2, Instances.',
      'En la instancia nuevo, editar el Caddyfile y el docker-compose.yml con el nuevo nombre sslip.io; luego ejecutar sudo systemctl reload caddy y sudo docker compose up -d.',
      'Con n8n detenido, actualizar Allowed Origins del Chat Trigger (o editarlo desde el editor de n8n) y volver a activar el flujo.',
      'En servidor-pruebas, actualizar webhookUrl en nova-chat.js y limpiar la caché de Drupal.',
      'Comprobar /healthz de n8n, abrir la tienda y hacer una pregunta de prueba al chat.'])

d.h1('CAPÍTULO VIII: RESPALDO Y MANTENIMIENTO')
d.h2('8.1. Respaldo de la base de datos')
d.code(['sudo -u postgres pg_dump catalogo_ia > ~/respaldo_$(date +%F).sql'])
d.p('Para restaurar se usa psql -d catalogo_ia -f <archivo.sql> sobre una base vacía.')
d.h2('8.2. Respaldo de archivos')
d.code(['sudo tar czf ~/catalogo-ia_$(date +%F).tar.gz -C /var/www catalogo-ia'])
d.h2('8.3. Respaldo de n8n')
d.p('Los flujos y credenciales están en el volumen n8n_data. Se respalda exportando los flujos desde el editor o copiando el volumen con el contenedor detenido.')
d.h2('8.4. Pedidos de prueba')
d.p('Los pedidos generados durante las demostraciones se identifican por el correo cliente.demo@example.com y por pagos con código MP-TEST. Pueden eliminarse desde Comercio, Pedidos antes de usar la tienda con clientes reales.')
d.h2('8.5. Actualizaciones')
d.p('Antes de actualizar Drupal o Commerce con composer update se respalda la base de datos y los archivos. Después se ejecutan vendor/bin/drush updb y la reconstrucción de la caché.')

d.h1('CONCLUSIONES')
d.ol(['La mayor parte de la configuración de Nova Store se realiza desde el panel de Drupal, lo que permite modificar productos, precios y pagos sin editar código.',
      'Los nombres técnicos de los campos del producto son la base común del catálogo, la API y el asistente, por lo que deben mantenerse.',
      'La pasarela Mercado Pago queda en modo de prueba, con tarjetas y Yape de demostración, suficiente para presentar el flujo de pago completo sin cobros.',
      'El número y el mensaje de WhatsApp se cambian desde una pantalla de ajustes, sin editar código.',
      'El procedimiento del Capítulo VII resuelve el cambio de IP públicas del laboratorio en pocos minutos.'])
referencias(d)

if __name__ == '__main__':
    d.build(sys.argv[1])
