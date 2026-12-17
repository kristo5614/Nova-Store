import sys, os; sys.path.insert(0, '/tmp/build')
from lib import Doc
from common import F, IMG, referencias

d = Doc('MANUAL DE USO DEL SISTEMA NOVA STORE: TIENDA VIRTUAL EN DRUPAL 11 CON ASISTENTE CONVERSACIONAL, PASARELA DE PAGOS Y CONTACTO POR WHATSAPP')
SHOT = lambda n: next((f'{IMG}/{n}.{e}' for e in ('png','jpg') if os.path.exists(f'{IMG}/{n}.{e}')), None)


def fig(title, name, note, fallback=None):
    p = SHOT(name) or fallback
    if p: d.figure(title, p, note)


d.h1('INTRODUCCIÓN')
d.p('Este manual explica cómo usar Nova Store, la tienda virtual de calzado, carteras y accesorios. Está escrito para dos tipos de usuarios: los clientes, que visitan la tienda para buscar productos, consultar al asistente virtual, comprar y pagar; y los administradores, que mantienen el catálogo y revisan los pedidos.')
d.p('La primera parte recorre la experiencia del cliente, desde que abre la tienda hasta que recibe la confirmación de su pedido, incluyendo el pago con Mercado Pago y el contacto con la tienda por WhatsApp. La segunda parte describe las tareas del administrador en el panel de Drupal. Al final se incluyen respuestas a las dudas más frecuentes.')

d.h1('CAPÍTULO I: GENERALIDADES')
d.h2('1.1. Objetivo del manual')
d.p('Orientar a clientes y administradores en el uso de las funciones de Nova Store, de manera que puedan comprar, consultar y administrar la tienda sin conocimientos técnicos.')
d.h2('1.2. Usuarios del sistema')
d.table('Usuarios de Nova Store', ['Usuario', 'Qué puede hacer'],
        [['Cliente (visitante)', 'Ver el catálogo, filtrar productos, consultar al asistente, comprar como invitado, pagar con tarjeta o Yape mediante Mercado Pago y escribir por WhatsApp.'],
         ['Administrador', 'Crear y editar productos, precios, stock y promociones; revisar pedidos y pagos; cambiar el número de WhatsApp y la barra de anuncios; limpiar la caché.']],
        [2600, 5904])
d.h2('1.3. Requisitos para el usuario')
d.p('Solo se necesita un navegador actualizado (Chrome, Edge, Firefox o Safari), en computadora o celular, y conexión a internet. Para usar el botón de WhatsApp conviene tener la aplicación instalada o WhatsApp Web abierto. El administrador necesita además su usuario y contraseña de Drupal.')
d.h2('1.4. Acceso a la tienda')
d.p(f'La tienda se abre en http://{F["ip_drupal"]}. La página de inicio es el propio catálogo. Como el sistema está publicado en un laboratorio de AWS, la dirección puede cambiar si el laboratorio se reinicia; en ese caso el responsable técnico comunicará la nueva dirección.')

d.h1('CAPÍTULO II: USO DE LA TIENDA POR EL CLIENTE')
d.h2('2.1. Pantalla principal')
d.p('Al ingresar, el cliente ve en la parte superior una barra de anuncios con las promociones vigentes, por ejemplo el envío gratis en Lima por compras desde S/ 150. Debajo está la cabecera con el nombre Nova Store, el menú Catálogo e Inicio, el enlace Iniciar sesión y el botón Carrito, que muestra cuántos productos se han agregado. En la esquina inferior derecha aparecen dos botones flotantes: el verde abre WhatsApp y el oscuro abre el asistente virtual. Durante el carrito y el proceso de pago solo se muestra el del asistente, para no distraer al cliente.')
fig('Pantalla principal de Nova Store', 'inicio', 'Captura de la tienda publicada en AWS.')
d.h2('2.2. Búsqueda y filtrado de productos')
d.ol(['Escribir en el campo Buscar producto una palabra del nombre o una característica, por ejemplo tacón o negro.',
      'Opcionalmente, elegir una categoría en la lista: Zapatos, Carteras o Accesorios.',
      'Pulsar Buscar. El catálogo muestra solo los productos que coinciden y el número de resultados.',
      'Para volver a ver todo, borrar el texto y elegir Todas las categorías.'])
fig('Buscador y filtro por categoría', 'busqueda', 'Captura del catálogo con sus filtros.')
d.h2('2.3. Tarjetas de producto')
d.p('Cada producto se muestra en una tarjeta con su foto, la categoría, el nombre, el color, la talla, el precio y la disponibilidad (En stock o Agotado). Los productos en oferta llevan la etiqueta Oferta y muestran el precio normal tachado junto al precio promocional. Cada tarjeta tiene dos botones: Agregar al carrito y un botón con el ícono de WhatsApp para consultar ese producto directamente con la tienda.')
fig('Tarjetas de producto del catálogo', 'catalogo', 'La Billetera Siena Beige muestra el precio normal tachado y el precio de oferta.')
d.h2('2.4. Agregar un producto al carrito')
d.ol(['Pulsar Agregar al carrito en la tarjeta del producto.',
      'En la pantalla que se abre, revisar la foto y el nombre del producto y elegir la cantidad.',
      'Pulsar Agregar al carrito. El número del botón Carrito, en la cabecera, aumenta.'])
fig('Pantalla para agregar un producto al carrito', 'comprar', 'Captura de la pantalla de cantidad del producto.')
d.h2('2.5. Revisión del carrito')
d.p('Al pulsar el botón Carrito de la cabecera, o Ver carrito en el catálogo, se abre la cesta de la compra. Ahí se ven el precio, la cantidad y el total de cada producto, además del subtotal y el total en soles. Para cambiar una cantidad se modifica el número y se pulsa Actualizar carrito; para quitar un producto se pulsa Eliminar. Cuando todo está correcto se pulsa Finalizar compra.')
fig('Carrito de compras', 'carrito', 'Carrito con dos unidades de la Billetera Siena Beige.')
d.h2('2.6. Datos del pedido')
d.ol(['En la pantalla de inicio de sesión, pulsar Continuar como invitado. No es necesario crear una cuenta; quien ya tenga una puede ingresar con su usuario y contraseña.',
      'Escribir el correo electrónico y confirmarlo.',
      'En Forma de pago, elegir Mercado Pago · Tarjeta o Yape.',
      'Pulsar Continuar para revisar.',
      'Revisar el correo, la forma de pago y el resumen del pedido, y pulsar Pagar y completar compra.'])
fig('Opción de compra como invitado', 'checkout_login', 'Captura del primer paso del proceso de compra.')
fig('Selección de la forma de pago', 'checkout_info', 'El resumen del pedido se muestra a la derecha durante todo el proceso.')
fig('Revisión del pedido antes de pagar', 'revision', 'Captura del paso de revisión.')
d.h2('2.7. Pago con tarjeta en Mercado Pago')
d.p('Después de la revisión se abre la página Pago seguro con Mercado Pago. En la parte superior derecha se indica Modo prueba · no se realizan cobros, porque la pasarela está configurada para demostración. A la derecha se muestran el número de pedido, el producto y el total a pagar.')
d.ol(['Elegir la pestaña Tarjeta de crédito o débito.',
      'Escribir el número de la tarjeta; la vista previa de la tarjeta se actualiza y reconoce la marca (Visa, Mastercard o American Express).',
      'Escribir el nombre del titular, la fecha de vencimiento y el código de seguridad.',
      'Elegir el tipo y número de documento (DNI o RUC) y el número de cuotas.',
      'Pulsar Pagar. Aparece el mensaje Procesando tu pago… y, si el pago es aprobado, se muestra la confirmación.'])
fig('Pago con tarjeta en Mercado Pago', 'pago_tarjeta', 'Vista previa de la tarjeta de prueba Mastercard con titular APRO.')
d.p('Para la presentación, la misma página incluye el panel Datos de prueba para la demostración, con las tarjetas de prueba y el botón Autocompletar tarjeta de prueba, que llena el formulario automáticamente. Con el titular APRO el pago se aprueba y con OTHE se rechaza.')
fig('Datos de prueba para la demostración', 'datos_prueba', 'Tarjetas, titulares y datos de Yape de prueba.')
d.h2('2.8. Pago con Yape')
d.ol(['Elegir la pestaña Yape.',
      'Escribir el número de celular vinculado a Yape.',
      'Abrir la aplicación Yape, ir a Código de aprobación y escribir los 6 dígitos en la tienda.',
      'Pulsar Pagar. En la demostración, el celular 987654321 con el código 123456 aprueba el pago y el código 000000 lo rechaza.'])
fig('Pago con Yape', 'pago_yape', 'Captura de la pestaña Yape de la página de pago.')
d.h2('2.9. Confirmación del pedido')
d.p('Cuando el pago es aprobado, la tienda muestra la pantalla ¡Gracias por tu compra! con el número de pedido y el resumen de lo comprado. Desde esta misma pantalla el cliente puede escribir por WhatsApp si tiene dudas, y opcionalmente crear una cuenta para sus próximas compras.')
fig('Confirmación del pedido', 'confirmacion', 'Pedido de prueba pagado con la tarjeta Mastercard de prueba.')
d.h2('2.10. Contacto por WhatsApp')
d.p(f'El cliente puede escribir a la tienda desde el botón verde flotante del catálogo, desde el botón de WhatsApp de cada tarjeta de producto o desde la pantalla de confirmación. Al pulsarlo se abre una conversación con Nova Store al número {F["wa_num"]} con un mensaje ya escrito; cuando se consulta desde una tarjeta, el mensaje incluye el nombre del producto. En el celular se abre la aplicación de WhatsApp y en la computadora se puede elegir entre la aplicación o WhatsApp Web.')
fig('Conversación de WhatsApp abierta desde la tienda', 'whatsapp', 'El mensaje predeterminado se puede modificar antes de enviarlo.')
d.h2('2.11. Uso del asistente virtual')
d.p('El botón redondo oscuro, en la esquina inferior derecha, abre el Asistente Nova Store. El cliente escribe su consulta en lenguaje natural y el asistente responde con la información publicada en ese momento en la tienda: precios, promociones, tallas y stock. Algunos ejemplos de preguntas son:')
d.ul(['¿Cuánto cuesta el Tacón Elegance Negro talla 37 y cuántas unidades quedan?',
      '¿Qué carteras tienen en promoción?',
      '¿Qué productos están en oferta?',
      '¿Tienen zapatillas en talla 39?'])
d.p('El asistente recuerda lo conversado dentro de la misma sesión, por lo que se pueden hacer preguntas de seguimiento, como consultar otra talla del mismo modelo. Para cerrar la ventana se pulsa nuevamente el botón redondo.')
fig('Asistente virtual de Nova Store', 'chat', 'El asistente responde con los precios de oferta vigentes en el catálogo.')

d.h1('CAPÍTULO III: USO DEL SISTEMA POR EL ADMINISTRADOR')
d.h2('3.1. Inicio de sesión')
d.ol([f'Abrir http://{F["ip_drupal"]}/user/login o pulsar Iniciar sesión en la cabecera.',
      'Escribir el nombre de usuario y la contraseña del administrador y pulsar Iniciar sesión.',
      'En la parte superior aparece la barra de administración con los menús Contenido, Estructura, Comercio y Configuración.'])
d.h2('3.2. Crear un producto')
d.ol(['Ir a Contenido, Añadir contenido, Producto.',
      'Completar el nombre, la descripción, la categoría, el precio, el color, la talla, el stock y la imagen.',
      'Si el producto está en oferta, marcar Promoción y escribir el precio promocional.',
      'Dejar marcada la opción Publicado y pulsar Guardar.'])
d.p('El producto aparece de inmediato en el catálogo, en la API y en las respuestas del asistente.')
d.h2('3.3. Editar precio, stock o promoción')
d.p('En Contenido se busca el producto, se pulsa Editar, se cambian los valores y se guarda. Para retirar un producto sin borrarlo se desmarca Publicado. Cuando el stock llega a cero, la tienda muestra el producto como Agotado.')
d.h2('3.4. Revisar pedidos')
d.p('En Comercio, Pedidos (/admin/commerce/orders) se listan los pedidos con su número, fecha, cliente, estado y total. Al abrir un pedido se ven los productos, los datos del cliente y el pago asociado.')
d.h2('3.5. Revisar pagos')
d.p('Dentro de cada pedido, la pestaña Pagos muestra el método utilizado, el importe y el estado. Los pagos hechos con Mercado Pago aparecen con estado completado y un código de operación que empieza con MP-TEST, lo que indica que se trata de un pago de demostración.')
d.h2('3.6. Cambiar el número de WhatsApp y la barra de anuncios')
d.ol(['Ir a Configuración, Sistema, Nova Store: WhatsApp y diseño (/admin/config/system/nova-store).',
      'En Número de WhatsApp, escribir el número con código de país, sin el signo + ni espacios; por ejemplo, 51946735619.',
      'En Mensaje predeterminado del botón flotante, escribir el texto con el que se abrirá la conversación.',
      'En Barra de anuncio, escribir el texto de la franja superior o dejarlo vacío para ocultarla.',
      'Pulsar Guardar configuración. Los botones de toda la tienda usan el nuevo número de inmediato.'])
d.h2('3.7. Limpiar la caché')
d.p('Si un cambio no aparece en la tienda, se va a Configuración, Desarrollo, Rendimiento y se pulsa Vaciar todas las cachés.')
d.h2('3.8. Cerrar sesión')
d.p('Al terminar se pulsa el nombre de usuario en la barra superior y luego Cerrar sesión, sobre todo si se usa una computadora compartida.')

d.h1('CAPÍTULO IV: PREGUNTAS FRECUENTES')
d.table('Preguntas frecuentes y soluciones', ['Situación', 'Qué hacer'],
        [['La página no carga', 'Confirmar la dirección vigente con el responsable técnico; el laboratorio de AWS pudo reiniciarse.'],
         ['El chat no responde', 'Recargar la página y volver a preguntar. Si persiste, avisar al responsable técnico para revisar el asistente.'],
         ['No puedo agregar un producto', 'El producto está agotado o la cantidad supera el stock disponible.'],
         ['El pago fue rechazado', 'En modo de pruebas, verificar que el titular sea APRO o usar Autocompletar tarjeta de prueba; en Yape, usar el código 123456.'],
         ['WhatsApp no se abre', 'Instalar WhatsApp o iniciar sesión en WhatsApp Web y volver a pulsar el botón.'],
         ['Un cambio del administrador no se ve', 'Vaciar todas las cachés en Configuración, Desarrollo, Rendimiento.']],
        [3000, 5504])

d.h1('CONCLUSIONES')
d.ol(['Nova Store permite al cliente encontrar productos, resolver dudas y comprar desde el celular o la computadora sin crear una cuenta.',
      'El asistente virtual responde con precios y stock reales porque consulta el catálogo en cada pregunta.',
      'El pago con Mercado Pago en modo de pruebas reproduce el flujo de una compra real sin realizar cobros.',
      'El botón de WhatsApp ofrece un canal de atención directa con el comercio.',
      'El administrador gestiona productos, pedidos y pagos desde el panel de Drupal sin editar código.'])
referencias(d)

if __name__ == '__main__':
    d.build(sys.argv[1])
