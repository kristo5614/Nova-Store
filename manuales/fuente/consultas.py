import sys; sys.path.insert(0, '/tmp/build')
from lib import Doc
from common import F, IMG, referencias

d = Doc('MANUAL DE CONSULTAS SQL DE LA BASE DE DATOS DEL SISTEMA NOVA STORE: TIENDA VIRTUAL EN DRUPAL 11 CON ASISTENTE CONVERSACIONAL, PASARELA DE PAGOS Y CONTACTO POR WHATSAPP EN AWS')
SQL = []   # (capitulo, id, titulo, sql) para el archivo .sql


def consulta(cap, qid, titulo, para_que, sql, partes, headers=None, rows=None, widths=None, nota=None):
    d.h2(f'{qid}. {titulo}')
    d.p(para_que)
    d.code(sql.split('\n'))
    if partes:
        d.p('**Qué significa cada parte:**')
        d.ul(partes)
    if headers:
        d.table(f'Resultado de la consulta {qid} en la base de datos actual', headers, rows, widths,
                nota or 'Resultado obtenido en servidor-pruebas el 16 de diciembre de 2026.')
    SQL.append((cap, qid, titulo, sql))


M2 = '::numeric(10,2)'

# ======================================================================
d.h1('INTRODUCCIÓN')
d.p('Nova Store guarda toda su información en una base de datos PostgreSQL: los usuarios del panel, los productos del catálogo, los pedidos, los pagos y los datos de los clientes. Normalmente esa información se consulta desde el panel de Drupal, pero el lenguaje SQL permite verla de forma directa, combinarla y obtener reportes que el panel no muestra, como las ventas por día o los productos más vendidos.')
d.p('Este manual reúne consultas SQL probadas contra la base de datos real de la tienda. Cada consulta se presenta con su objetivo, el código listo para copiar, la explicación de cada parte y el resultado que devolvió el sistema. Al final se incluyen ejemplos de modificación de datos con las precauciones necesarias. Todas las consultas están también en el archivo consultas_nova_store.sql que acompaña a este manual.')

d.h1('CAPÍTULO I: GENERALIDADES')
d.h2('1.1. Objetivo del manual')
d.p('Explicar cómo consultar la base de datos de Nova Store con SQL para obtener información de usuarios, productos, pedidos, pagos y clientes, y cómo hacer cambios puntuales de forma segura.')
d.h2('1.2. Alcance')
d.p('El manual cubre la conexión a la base de datos, la estructura de las tablas principales, consultas de lectura organizadas por tema, reportes de ventas y ejemplos de actualización e inserción. No reemplaza al panel de Drupal: para crear productos o usuarios se recomienda usar el panel, porque Drupal también actualiza cachés, revisiones y tablas relacionadas.')
d.h2('1.3. Datos de la base de datos')
d.table('Datos de conexión de la base de datos', ['Dato', 'Valor'],
        [['Motor', 'PostgreSQL 16.15 (Ubuntu 24.04)'],
         ['Servidor', 'servidor-pruebas (i-095416582ea466486), IP privada 172.31.23.37'],
         ['Nombre de la base de datos', 'catalogo_ia'],
         ['Usuario de Drupal', 'catalogo_ia (la contraseña está en web/sites/default/settings.php)'],
         ['Host y puerto', 'localhost, 5432 (solo accesible desde el propio servidor)'],
         ['Sistema', 'Drupal 11.4.12 con Drupal Commerce 3'],
         ['Prefijo de tablas', 'Ninguno']],
        [3000, 5504], 'Datos verificados con drush status el 16 de diciembre de 2026.')
d.h2('1.4. Convenciones')
d.ul(['Las palabras reservadas de SQL se escriben en mayúsculas (SELECT, FROM, WHERE) y los nombres de tablas y columnas en minúsculas.',
      'Toda consulta termina en punto y coma (;). En psql, si se olvida, el programa espera más texto y muestra el indicador catalogo_ia-#.',
      'Los números de ejemplo (por ejemplo, el pedido 6 o el producto 5) deben reemplazarse por los que se quieran consultar.',
      'Las consultas de los capítulos IV a IX solo leen datos (SELECT) y pueden ejecutarse sin riesgo. Las del Capítulo X modifican datos y requieren un respaldo previo.'])

# ======================================================================
d.h1('CAPÍTULO II: CÓMO EJECUTAR LAS CONSULTAS')
d.h2('2.1. Conectarse al servidor')
d.p('En la consola de AWS se abre EC2, Instances, se selecciona servidor-pruebas y se pulsa Connect, pestaña EC2 Instance Connect, con el usuario ubuntu. Se abre una terminal en el navegador desde la que se ejecutan todos los comandos de este manual.')
d.h2('2.2. Opción 1: cliente psql como administrador de PostgreSQL')
d.p('Es la forma más directa. El usuario postgres es el administrador del motor y no necesita contraseña dentro del servidor:')
d.code(['sudo -u postgres psql -d catalogo_ia'])
d.p('El indicador cambia a catalogo_ia=#, lo que significa que ya se pueden escribir consultas. La Figura 1 muestra dos consultas de este manual ejecutadas de esta forma.')
d.figure('Consultas de pedidos y productos más vendidos ejecutadas en psql', f'{IMG}/psql_consultas.jpg',
         'Captura de la terminal de EC2 Instance Connect en servidor-pruebas.')
d.h2('2.3. Opción 2: Drush')
d.p('Drush se conecta con el mismo usuario y contraseña que usa Drupal, leídos de settings.php. Se ejecuta desde la carpeta del proyecto:')
d.code(['cd /var/www/catalogo-ia',
        'sudo -u www-data vendor/bin/drush sql:cli          # abre psql',
        'sudo -u www-data vendor/bin/drush sql:query "SELECT COUNT(*) FROM node_field_data"'])
d.p('sql:cli abre el mismo cliente psql; sql:query ejecuta una sola consulta y muestra el resultado sin abrir el cliente.')
d.h2('2.4. Ejecutar el archivo de consultas')
d.p('El archivo consultas_nova_store.sql puede copiarse al servidor y ejecutarse completo, o abrirse para copiar solo la consulta que se necesite. Para ejecutarlo completo y guardar el resultado en un archivo de texto:')
d.code(['sudo -u postgres psql -d catalogo_ia -f consultas_nova_store.sql > resultado.txt'])
d.p('Los ejemplos de modificación del archivo terminan en ROLLBACK, por lo que ejecutar el archivo completo no cambia ningún dato.')
d.h2('2.5. Comandos útiles de psql')
d.table('Comandos internos de psql', ['Comando', 'Qué hace'],
        [['\\dt', 'Lista todas las tablas'],
         ['\\dt commerce*', 'Lista las tablas que empiezan con commerce'],
         ['\\d commerce_order', 'Muestra las columnas y tipos de una tabla'],
         ['\\x', 'Activa o desactiva la vista vertical (útil para filas muy anchas)'],
         ['\\pset pager off', 'Muestra los resultados largos sin paginar'],
         ['\\i archivo.sql', 'Ejecuta un archivo de consultas'],
         ['\\copy (consulta) TO \'archivo.csv\' CSV HEADER', 'Exporta el resultado a un archivo CSV para abrirlo en Excel'],
         ['\\q', 'Sale de psql']],
        [3600, 4904])
d.p('Ejemplo de exportación del catálogo a Excel:')
d.code(["\\copy (SELECT nid, title FROM node_field_data WHERE type = 'producto') TO '/tmp/productos.csv' CSV HEADER"])

# ======================================================================
d.h1('CAPÍTULO III: ESTRUCTURA DE LA BASE DE DATOS')
d.h2('3.1. Cómo guarda Drupal la información')
d.p('Drupal no guarda cada producto en una sola fila con todas sus columnas. Los datos básicos (título, fecha, autor) están en una tabla principal y cada campo adicional tiene su propia tabla, llamada node__field_<nombre>. Por eso, para ver un producto completo, hay que unir varias tablas con JOIN usando el identificador del producto: nid en la tabla principal y entity_id en las tablas de campos.')
d.h2('3.2. Tablas principales')
d.table('Tablas principales de Nova Store', ['Tabla', 'Contenido', 'Filas'],
        [['users_field_data', 'Usuarios del panel (nombre, correo, estado, fechas)', '2'],
         ['user__roles', 'Roles asignados a cada usuario', '1'],
         ['node_field_data', 'Productos del catálogo (nid, título, tipo, estado)', '15'],
         ['node__field_precio, _stock, _talla, _color, _categoria, _promocion, _precio_promocional, _descripcion, _imagen', 'Un campo del producto por tabla', '15'],
         ['taxonomy_term_field_data', 'Categorías: Zapatos, Carteras y Accesorios', '3'],
         ['commerce_product_variation_field_data', 'Variantes de Commerce con SKU NOVA-{nid} y precio de venta', '15'],
         ['commerce_order', 'Pedidos y carritos', '9'],
         ['commerce_order_item', 'Productos dentro de cada pedido', '10'],
         ['commerce_payment', 'Pagos registrados (Mercado Pago y pago de prueba)', '4'],
         ['profile__address', 'Direcciones de facturación de los clientes', '1'],
         ['commerce_store_field_data', 'Datos de la tienda Nova Store', '1'],
         ['watchdog', 'Registro de actividad y errores de Drupal', '498']],
        [3400, 4004, 1100], 'Cantidad de filas al 16 de diciembre de 2026. Las tablas que empiezan con cache guardan datos temporales y no deben consultarse ni modificarse.')
d.h2('3.3. Relaciones entre tablas')
d.ul(['Un producto (node_field_data.nid) se une con sus campos mediante node__field_*.entity_id.',
      'La categoría se obtiene con node__field_categoria.field_categoria_target_id = taxonomy_term_field_data.tid.',
      'Cada producto tiene una variante de Commerce cuyo SKU es NOVA- seguido del nid (por ejemplo, NOVA-5 corresponde al producto 5).',
      'Un pedido (commerce_order.order_id) tiene varios productos en commerce_order_item.order_id, y cada uno apunta a su variante con purchased_entity = variation_id.',
      'Un pago (commerce_payment.order_id) pertenece a un pedido.',
      'La dirección de facturación se une con commerce_order.billing_profile__target_id = profile__address.entity_id.',
      'El rol de un usuario se une con user__roles.entity_id = users_field_data.uid.'])
d.h2('3.4. Detalles importantes de los datos')
d.ul(['**Fechas:** Drupal guarda las fechas como números enteros (segundos desde 1970, formato Unix). Para leerlas se usa to_timestamp(columna) AT TIME ZONE \'America/Lima\'.',
      '**Montos:** Commerce guarda los importes con seis decimales (109.000000). En las consultas se usa ::numeric(10,2) para mostrarlos con dos.',
      '**Estados de pedido:** draft es un carrito que no terminó la compra; completed es un pedido pagado y cerrado; canceled es un pedido anulado.',
      '**Usuario 0:** es el visitante anónimo que Drupal crea internamente. Se excluye con WHERE uid > 0.',
      '**Clientes:** la tienda permite comprar como invitado, por eso los clientes se identifican por el correo del pedido (commerce_order.mail) y no por una cuenta de usuario.'])

# ======================================================================
d.h1('CAPÍTULO IV: CONSULTAS DE EXPLORACIÓN Y USUARIOS')
consulta('IV', '4.1', 'Ver todas las tablas con datos',
 'Muestra qué tablas tienen información y cuántas filas tiene cada una. Es el primer paso para conocer una base de datos.',
"""SELECT relname    AS tabla,
       n_live_tup AS filas
FROM   pg_stat_user_tables
WHERE  n_live_tup > 0
ORDER  BY relname;""",
 ['**pg_stat_user_tables:** vista interna de PostgreSQL con estadísticas de cada tabla.',
  '**relname AS tabla:** el nombre de la tabla; AS le pone un nombre más claro a la columna del resultado.',
  '**n_live_tup:** cantidad aproximada de filas vigentes.',
  '**WHERE n_live_tup > 0:** solo muestra tablas que tienen datos.',
  '**ORDER BY relname:** ordena alfabéticamente.'],
 ['tabla', 'filas'], [['commerce_order', '9'], ['commerce_order_item', '10'], ['commerce_payment', '4'], ['node_field_data', '15'], ['users_field_data', '2'], ['…', '…']], [5000, 3504],
 'Extracto del resultado; la consulta devuelve 87 tablas.')
consulta('IV', '4.2', 'Ver las columnas de una tabla',
 'Lista las columnas y el tipo de dato de una tabla. Sirve para saber qué se puede consultar antes de escribir una consulta nueva. Equivale al comando \\d commerce_order de psql.',
"""SELECT column_name AS columna,
       data_type   AS tipo
FROM   information_schema.columns
WHERE  table_name = 'commerce_order'
ORDER  BY ordinal_position;""",
 ['**information_schema.columns:** catálogo estándar de SQL con la descripción de todas las columnas.',
  "**table_name = 'commerce_order':** la tabla que se quiere revisar; se cambia por cualquier otra.",
  '**ordinal_position:** el orden en que fueron creadas las columnas.'],
 ['columna', 'tipo'], [['order_id', 'integer'], ['order_number', 'character varying'], ['mail', 'character varying'], ['total_price__number', 'numeric'], ['state', 'character varying'], ['placed', 'integer'], ['…', '…']], [5000, 3504],
 'Extracto del resultado; la tabla tiene 30 columnas.')
consulta('IV', '4.3', 'Listar los usuarios registrados',
 'Muestra los usuarios que pueden ingresar al panel de Drupal, con su correo, si están activos y cuándo ingresaron por última vez.',
"""SELECT uid   AS id,
       name  AS usuario,
       mail  AS correo,
       CASE status WHEN 1 THEN 'Activo' ELSE 'Bloqueado' END AS estado,
       to_char(to_timestamp(created) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI') AS creado,
       CASE WHEN login = 0 THEN 'Nunca'
            ELSE to_char(to_timestamp(login) AT TIME ZONE 'America/Lima',
                         'YYYY-MM-DD HH24:MI') END AS ultimo_ingreso
FROM   users_field_data
WHERE  uid > 0
ORDER  BY uid;""",
 ['**users_field_data:** tabla de usuarios de Drupal.',
  '**CASE status WHEN 1 THEN … ELSE … END:** traduce el número 1/0 a las palabras Activo o Bloqueado.',
  '**to_timestamp(created):** convierte la fecha Unix en fecha legible; AT TIME ZONE la pasa a la hora de Perú.',
  "**to_char(…, 'YYYY-MM-DD HH24:MI'):** da formato año-mes-día hora:minuto.",
  '**login = 0:** el usuario nunca inició sesión.',
  '**WHERE uid > 0:** excluye al usuario anónimo.',
  '**La columna pass** guarda la contraseña cifrada; nunca se muestra ni se modifica por SQL.'],
 ['id', 'usuario', 'correo', 'estado', 'creado', 'ultimo_ingreso'],
 [['1', 'admin', '(correo del administrador)', 'Activo', '2026-11-17 14:56', '2026-11-24 20:24']], [600, 1100, 2500, 1000, 1650, 1654])
consulta('IV', '4.4', 'Usuarios con sus roles',
 'Muestra qué rol tiene cada usuario (por ejemplo, administrator). Los usuarios sin rol especial aparecen como authenticated.',
"""SELECT u.uid,
       u.name AS usuario,
       COALESCE(string_agg(r.roles_target_id, ', '), 'authenticated') AS roles
FROM   users_field_data u
LEFT   JOIN user__roles r ON r.entity_id = u.uid
WHERE  u.uid > 0
GROUP  BY u.uid, u.name
ORDER  BY u.uid;""",
 ['**u y r:** alias (nombres cortos) de las tablas, para escribir u.name en lugar de users_field_data.name.',
  '**LEFT JOIN:** une cada usuario con sus roles y conserva también a los usuarios que no tienen ninguno.',
  '**string_agg(…, \', \'):** junta en un solo texto todos los roles de un mismo usuario.',
  '**COALESCE(x, \'authenticated\'):** si x está vacío (NULL), muestra authenticated.',
  '**GROUP BY:** agrupa una fila por usuario.'],
 ['uid', 'usuario', 'roles'], [['1', 'admin', 'administrator']], [1500, 3000, 4004])
consulta('IV', '4.5', 'Contar usuarios activos y bloqueados',
 'Cuenta cuántos usuarios hay en cada estado.',
"""SELECT CASE status WHEN 1 THEN 'Activos' ELSE 'Bloqueados' END AS estado,
       COUNT(*) AS cantidad
FROM   users_field_data
WHERE  uid > 0
GROUP  BY status;""",
 ['**COUNT(*):** cuenta las filas de cada grupo.', '**GROUP BY status:** forma un grupo por cada valor de status.'],
 ['estado', 'cantidad'], [['Activos', '1']], [4252, 4252])

# ======================================================================
d.h1('CAPÍTULO V: CONSULTAS DE PRODUCTOS')
consulta('V', '5.1', 'Catálogo completo con categoría, precio y stock',
 'Reúne en una sola tabla toda la información que se ve en el catálogo de la tienda. Es la consulta más útil para revisar los productos.',
"""SELECT n.nid                 AS id,
       n.title               AS producto,
       t.name                AS categoria,
       p.field_precio_value  AS precio,
       CASE WHEN pr.field_promocion_value = 1
            THEN pp.field_precio_promocional_value END AS precio_oferta,
       s.field_stock_value   AS stock,
       ta.field_talla_value  AS talla,
       c.field_color_value   AS color
FROM   node_field_data n
LEFT   JOIN node__field_categoria ca ON ca.entity_id = n.nid
LEFT   JOIN taxonomy_term_field_data t ON t.tid = ca.field_categoria_target_id
LEFT   JOIN node__field_precio p     ON p.entity_id  = n.nid
LEFT   JOIN node__field_promocion pr ON pr.entity_id = n.nid
LEFT   JOIN node__field_precio_promocional pp ON pp.entity_id = n.nid
LEFT   JOIN node__field_stock s      ON s.entity_id  = n.nid
LEFT   JOIN node__field_talla ta     ON ta.entity_id = n.nid
LEFT   JOIN node__field_color c      ON c.entity_id  = n.nid
WHERE  n.type = 'producto'
ORDER  BY t.name, n.title;""",
 ['**node_field_data n:** tabla principal de contenidos; n es su alias.',
  "**WHERE n.type = 'producto':** solo toma contenidos de tipo producto (no páginas u otros).",
  '**Cada LEFT JOIN** agrega un campo del producto desde su propia tabla, uniendo por entity_id = nid. Se usa LEFT JOIN para que un producto aparezca aunque le falte algún campo.',
  '**taxonomy_term_field_data t:** da el nombre de la categoría a partir de su identificador.',
  '**CASE WHEN … THEN … END:** muestra el precio de oferta solo si la promoción está activa; si no, queda vacío.',
  '**ORDER BY t.name, n.title:** ordena por categoría y luego por nombre.'],
 ['id', 'producto', 'categoría', 'precio', 'oferta', 'stock', 'talla', 'color'],
 [['14', 'Billetera Siena Beige', 'Accesorios', '48.00', '39.00', '5', 'Única', 'Beige'],
  ['13', 'Correa Delgada Negra', 'Accesorios', '28.00', '', '6', 'Única', 'Negro'],
  ['11', 'Bolso Ejecutivo Café', 'Carteras', '129.00', '', '3', 'Única', 'Café'],
  ['8', 'Cartera Milano Negra', 'Carteras', '89.00', '79.00', '4', 'Única', 'Negro'],
  ['6', 'Bota Siena Marrón 38', 'Zapatos', '149.00', '', '4', '38', 'Marrón'],
  ['1', 'Tacón Elegance Negro 37', 'Zapatos', '129.00', '109.00', '3', '37', 'Negro'],
  ['2', 'Tacón Elegance Negro 38', 'Zapatos', '129.00', '', '0', '38', 'Negro'],
  ['…', '…', '…', '…', '…', '…', '…', '…']],
 [500, 2350, 1150, 850, 850, 700, 800, 1304], 'Extracto del resultado; la consulta devuelve los 15 productos.')
consulta('V', '5.2', 'Productos agotados o con poco stock',
 'Avisa qué productos hay que reponer. El límite de 3 unidades se puede cambiar.',
"""SELECT n.nid, n.title AS producto, s.field_stock_value AS stock
FROM   node_field_data n
JOIN   node__field_stock s ON s.entity_id = n.nid
WHERE  n.type = 'producto'
  AND  s.field_stock_value <= 3
ORDER  BY s.field_stock_value, n.title;""",
 ['**JOIN (sin LEFT):** solo incluye productos que tienen stock registrado.',
  '**AND s.field_stock_value <= 3:** segunda condición; ambas deben cumplirse.',
  '**ORDER BY stock:** los agotados (0) aparecen primero.'],
 ['nid', 'producto', 'stock'],
 [['2', 'Tacón Elegance Negro 38', '0'], ['10', 'Cartera Cruzada Beige', '2'], ['4', 'Sandalia Gala Dorada 37', '2'], ['11', 'Bolso Ejecutivo Café', '3'], ['1', 'Tacón Elegance Negro 37', '3']],
 [1200, 5300, 2004])
consulta('V', '5.3', 'Productos en oferta y su descuento',
 'Lista los productos con promoción activa y calcula el porcentaje de descuento.',
"""SELECT n.title                             AS producto,
       p.field_precio_value                AS precio_normal,
       pp.field_precio_promocional_value   AS precio_oferta,
       ROUND(100 - pp.field_precio_promocional_value * 100
                   / p.field_precio_value, 0) AS descuento_pct
FROM   node_field_data n
JOIN   node__field_promocion pr ON pr.entity_id = n.nid
                               AND pr.field_promocion_value = 1
JOIN   node__field_precio p     ON p.entity_id  = n.nid
JOIN   node__field_precio_promocional pp ON pp.entity_id = n.nid
ORDER  BY descuento_pct DESC;""",
 ['**field_promocion_value = 1:** la casilla En oferta está marcada.',
  '**100 - oferta × 100 / precio:** fórmula del porcentaje de descuento.',
  '**ROUND(…, 0):** redondea sin decimales.'],
 ['producto', 'precio_normal', 'precio_oferta', 'descuento_pct'],
 [['Billetera Siena Beige', '48.00', '39.00', '19'], ['Tacón Elegance Negro 37', '129.00', '109.00', '16'], ['Sandalia Gala Dorada 37', '95.00', '85.00', '11'], ['Cartera Milano Negra', '89.00', '79.00', '11']],
 [3400, 1700, 1700, 1704])
consulta('V', '5.4', 'Cantidad de productos y stock por categoría',
 'Resume el inventario por categoría: cuántos productos hay, cuántas unidades suman y su precio promedio.',
"""SELECT t.name                               AS categoria,
       COUNT(*)                             AS productos,
       SUM(s.field_stock_value)             AS unidades_en_stock,
       ROUND(AVG(p.field_precio_value), 2)  AS precio_promedio
FROM   node_field_data n
JOIN   node__field_categoria ca   ON ca.entity_id = n.nid
JOIN   taxonomy_term_field_data t ON t.tid = ca.field_categoria_target_id
JOIN   node__field_stock s        ON s.entity_id = n.nid
JOIN   node__field_precio p       ON p.entity_id = n.nid
WHERE  n.type = 'producto'
GROUP  BY t.name
ORDER  BY t.name;""",
 ['**SUM:** suma los valores del grupo.', '**AVG:** calcula el promedio.', '**GROUP BY t.name:** una fila por categoría.'],
 ['categoria', 'productos', 'unidades_en_stock', 'precio_promedio'],
 [['Accesorios', '4', '32', '36.50'], ['Carteras', '4', '16', '88.00'], ['Zapatos', '7', '27', '115.00']],
 [2500, 1800, 2200, 2004])
consulta('V', '5.5', 'Buscar productos por nombre',
 'Encuentra productos cuyo nombre contiene un texto, sin importar mayúsculas o minúsculas. Es la misma búsqueda que hace el buscador de la tienda.',
"""SELECT n.nid, n.title AS producto, p.field_precio_value AS precio
FROM   node_field_data n
JOIN   node__field_precio p ON p.entity_id = n.nid
WHERE  n.type = 'producto'
  AND  n.title ILIKE '%zapat%';""",
 ['**ILIKE:** compara textos sin distinguir mayúsculas (LIKE sí las distingue).',
  "**'%zapat%':** el signo % significa cualquier texto; encuentra Zapato, Zapatilla, zapatos, etc."],
 ['nid', 'producto', 'precio'], [['5', 'Zapato Casual Urbano Blanco 37', '99.00'], ['7', 'Zapatilla Everyday Gris 39', '109.00']], [1200, 5300, 2004])
consulta('V', '5.6', 'Variantes de Commerce (SKU y precio de venta)',
 'Muestra el precio con el que Commerce cobra cada producto en el carrito. Si un producto está en oferta, aquí aparece el precio de oferta.',
f"""SELECT v.variation_id,
       v.sku,
       v.title                AS producto,
       v.price__number{M2}    AS precio_venta,
       v.price__currency_code AS moneda,
       CASE v.status WHEN 1 THEN 'Publicado' ELSE 'Oculto' END AS estado
FROM   commerce_product_variation_field_data v
ORDER  BY v.variation_id;""",
 ['**sku:** código único NOVA-{id del producto}.', '**price__number::numeric(10,2):** el precio con dos decimales.', '**status:** una variante oculta no se puede comprar (por ejemplo, porque su stock es 0).'],
 ['variation_id', 'sku', 'producto', 'precio_venta', 'moneda', 'estado'],
 [['1', 'NOVA-1', 'Tacón Elegance Negro 37', '109.00', 'PEN', 'Publicado'], ['2', 'NOVA-2', 'Tacón Elegance Negro 38', '129.00', 'PEN', 'Oculto'], ['8', 'NOVA-8', 'Cartera Milano Negra', '79.00', 'PEN', 'Publicado'], ['…', '…', '…', '…', '…', '…']],
 [1200, 1100, 2700, 1300, 900, 1304], 'Extracto del resultado; la consulta devuelve 15 variantes.')

# ======================================================================
d.h1('CAPÍTULO VI: CONSULTAS DE PEDIDOS')
consulta('VI', '6.1', 'Listar los pedidos realizados',
 'Muestra los pedidos que llegaron a enviarse, del más reciente al más antiguo, con su cliente, total, monto pagado y pasarela.',
f"""SELECT o.order_id                        AS id,
       o.order_number                    AS numero,
       o.mail                            AS cliente,
       o.state                           AS estado,
       o.total_price__number{M2}         AS total,
       o.total_paid__number{M2}          AS pagado,
       o.payment_gateway                 AS pasarela,
       to_char(to_timestamp(o.placed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI')     AS fecha
FROM   commerce_order o
WHERE  o.cart = 0
  AND  o.state <> 'draft'
ORDER  BY o.placed DESC;""",
 ['**order_id:** identificador interno; **order_number:** número visible para el cliente.',
  '**cart = 0:** descarta los carritos en curso.',
  "**state <> 'draft':** <> significa distinto de; excluye pedidos no terminados.",
  '**placed:** fecha en que se envió el pedido.', '**ORDER BY … DESC:** orden descendente (más reciente primero).'],
 ['id', 'número', 'cliente', 'estado', 'total', 'pagado', 'pasarela', 'fecha'],
 [['8', '4', 'cliente.demo@example.com', 'completed', '39.00', '39.00', 'mercado_pago', '2026-12-15 19:43'],
  ['7', '3', 'cliente.demo@example.com', 'completed', '85.00', '85.00', 'mercado_pago', '2026-12-15 19:37'],
  ['6', '2', 'cliente.demo@example.com', 'completed', '188.00', '188.00', 'mercado_pago', '2026-12-15 19:34'],
  ['1', '1', 'prueba@nova-store.invalid', 'completed', '109.00', '', 'nova_pago_prueba', '2026-11-19 10:37']],
 [450, 750, 2250, 1050, 800, 800, 1300, 1104])
consulta('VI', '6.2', 'Detalle de un pedido',
 'Muestra los productos que contiene un pedido, con cantidad, precio unitario y subtotal. Se cambia el número 6 por el order_id del pedido que se quiere revisar.',
f"""SELECT o.order_number                 AS pedido,
       i.title                        AS producto,
       i.quantity::int                AS cantidad,
       i.unit_price__number{M2}       AS precio_unitario,
       i.total_price__number{M2}      AS subtotal
FROM   commerce_order_item i
JOIN   commerce_order o ON o.order_id = i.order_id
WHERE  o.order_id = 6
ORDER  BY i.order_item_id;""",
 ['**commerce_order_item i:** cada fila es un producto dentro de un pedido.',
  '**JOIN commerce_order o ON o.order_id = i.order_id:** une cada producto con su pedido.',
  '**::int:** convierte la cantidad (guardada con decimales) a número entero.'],
 ['pedido', 'producto', 'cantidad', 'precio_unitario', 'subtotal'],
 [['2', 'Billetera Siena Beige', '1', '39.00', '39.00'], ['2', 'Bota Siena Marrón 38', '1', '149.00', '149.00']],
 [1000, 3300, 1200, 1700, 1304])
consulta('VI', '6.3', 'Pedidos por estado',
 'Cuenta los pedidos y suma sus montos por estado. Permite ver de un vistazo cuántos carritos quedaron sin terminar.',
f"""SELECT state                         AS estado,
       COUNT(*)                      AS pedidos,
       SUM(total_price__number){M2}  AS monto
FROM   commerce_order
GROUP  BY state
ORDER  BY pedidos DESC;""",
 ['**GROUP BY state:** una fila por estado.', '**SUM(…)::numeric(10,2):** suma de importes con dos decimales.'],
 ['estado', 'pedidos', 'monto'], [['draft', '5', '437.00'], ['completed', '4', '421.00']], [3000, 2500, 3004])
consulta('VI', '6.4', 'Carritos abandonados',
 'Lista los carritos de clientes que agregaron productos pero no terminaron la compra, y el paso del checkout en el que se quedaron.',
f"""SELECT o.order_id,
       COALESCE(o.mail, '(sin correo)') AS cliente,
       o.total_price__number{M2}        AS total,
       o.checkout_step                  AS se_quedo_en,
       to_char(to_timestamp(o.changed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI')    AS ultima_actividad
FROM   commerce_order o
WHERE  o.state = 'draft'
ORDER  BY o.changed DESC;""",
 ['**COALESCE(o.mail, \'(sin correo)\'):** si el cliente aún no escribió su correo, muestra (sin correo).',
  '**checkout_step:** order_information indica que se quedó en el formulario de datos; vacío indica que no entró al checkout.',
  '**changed:** fecha de la última modificación del carrito.'],
 ['order_id', 'cliente', 'total', 'se_quedo_en', 'ultima_actividad'],
 [['9', '(sin correo)', '85.00', 'order_information', '2026-12-15 20:24'], ['5', '(sin correo)', '75.00', '', '2026-11-24 20:43'], ['4', '(correo del administrador)', '129.00', '', '2026-11-24 20:24'], ['…', '…', '…', '…', '…']],
 [1000, 2600, 1000, 2000, 1904], 'Extracto del resultado; hay 5 carritos sin terminar.')

# ======================================================================
d.h1('CAPÍTULO VII: CONSULTAS DE PAGOS Y CLIENTES')
consulta('VII', '7.1', 'Listar los pagos',
 'Muestra cada pago registrado con su pasarela, el código de operación de Mercado Pago, el estado y la fecha.',
f"""SELECT p.payment_id               AS id,
       o.order_number             AS pedido,
       p.payment_gateway          AS pasarela,
       p.remote_id                AS codigo_operacion,
       p.state                    AS estado,
       p.amount__number{M2}       AS monto,
       p.amount__currency_code    AS moneda,
       to_char(to_timestamp(p.completed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI') AS pagado_el
FROM   commerce_payment p
JOIN   commerce_order o ON o.order_id = p.order_id
ORDER  BY p.payment_id;""",
 ['**remote_id:** código que devuelve la pasarela; en modo de prueba empieza con MP-TEST.',
  '**state:** completed es un pago aprobado; pending, un pago aún no confirmado.',
  '**completed:** fecha en que se aprobó el pago.'],
 ['id', 'pedido', 'pasarela', 'código_operación', 'estado', 'monto', 'moneda', 'pagado_el'],
 [['1', '1', 'nova_pago_prueba', '', 'pending', '109.00', 'PEN', ''],
  ['2', '2', 'mercado_pago', 'MP-TEST-261215894569', 'completed', '188.00', 'PEN', '2026-12-15 19:34'],
  ['3', '3', 'mercado_pago', 'MP-TEST-261215854640', 'completed', '85.00', 'PEN', '2026-12-15 19:37'],
  ['4', '4', 'mercado_pago', 'MP-TEST-261215460720', 'completed', '39.00', 'PEN', '2026-12-15 19:43']],
 [450, 700, 1450, 2150, 1050, 750, 750, 1204])
consulta('VII', '7.2', 'Total cobrado por pasarela',
 'Suma los pagos aprobados por cada método de pago.',
f"""SELECT payment_gateway              AS pasarela,
       COUNT(*)                     AS pagos,
       SUM(amount__number){M2}      AS total
FROM   commerce_payment
WHERE  state = 'completed'
GROUP  BY payment_gateway;""",
 ["**WHERE state = 'completed':** solo cuenta pagos aprobados."],
 ['pasarela', 'pagos', 'total'], [['mercado_pago', '3', '312.00']], [3500, 2000, 3004])
consulta('VII', '7.3', 'Pedidos completados sin pago aprobado',
 'Control de calidad: encuentra pedidos cerrados que no tienen un pago aprobado asociado.',
f"""SELECT o.order_number, o.mail, o.total_price__number{M2} AS total
FROM   commerce_order o
LEFT   JOIN commerce_payment p
       ON p.order_id = o.order_id AND p.state = 'completed'
WHERE  o.state = 'completed'
  AND  p.payment_id IS NULL;""",
 ['**LEFT JOIN … AND p.state = \'completed\':** busca un pago aprobado para cada pedido.',
  '**p.payment_id IS NULL:** se queda solo con los pedidos para los que no se encontró ese pago.'],
 ['order_number', 'mail', 'total'], [['1', 'prueba@nova-store.invalid', '109.00']], [2000, 4000, 2504],
 'El pedido 1 se hizo con el método Pago de prueba, que deja el pago en estado pending.')
consulta('VII', '7.4', 'Clientes con cantidad de compras y monto gastado',
 'Agrupa los pedidos por correo para saber quiénes son los mejores clientes.',
f"""SELECT mail                           AS cliente,
       COUNT(*)                       AS compras,
       SUM(total_price__number){M2}   AS total_gastado,
       to_char(to_timestamp(MAX(placed)) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD')          AS ultima_compra
FROM   commerce_order
WHERE  state NOT IN ('draft', 'canceled')
GROUP  BY mail
ORDER  BY total_gastado DESC;""",
 ["**NOT IN ('draft', 'canceled'):** excluye carritos y pedidos anulados.", '**MAX(placed):** la fecha de compra más reciente de cada cliente.'],
 ['cliente', 'compras', 'total_gastado', 'ultima_compra'],
 [['cliente.demo@example.com', '3', '312.00', '2026-12-15'], ['prueba@nova-store.invalid', '1', '109.00', '2026-11-19']],
 [3400, 1400, 1900, 1804])
consulta('VII', '7.5', 'Datos de facturación de cada pedido',
 'Muestra el nombre y la dirección que el cliente escribió en el checkout.',
"""SELECT o.order_number                 AS pedido,
       o.mail                         AS correo,
       a.address_given_name || ' ' || a.address_family_name AS nombre,
       a.address_address_line1        AS direccion,
       a.address_locality             AS ciudad,
       a.address_country_code         AS pais
FROM   commerce_order o
JOIN   profile__address a ON a.entity_id = o.billing_profile__target_id
ORDER  BY o.order_id;""",
 ['**profile__address:** direcciones guardadas como perfiles de cliente.', "**||:** une textos; aquí junta nombre y apellido con un espacio."],
 ['pedido', 'correo', 'nombre', 'dirección', 'ciudad', 'país'],
 [['1', 'prueba@nova-store.invalid', 'Compra Prueba', 'Dirección de prueba 123', 'Juliaca', 'PE']],
 [800, 2400, 1500, 2004, 1000, 800])

# ======================================================================
d.h1('CAPÍTULO VIII: REPORTES DE VENTAS')
consulta('VIII', '8.1', 'Ventas por día',
 'Suma los pedidos completados de cada día. Para ver ventas por mes se cambia el formato YYYY-MM-DD por YYYY-MM.',
f"""SELECT to_char(to_timestamp(placed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD')          AS dia,
       COUNT(*)                       AS pedidos,
       SUM(total_price__number){M2}   AS ventas
FROM   commerce_order
WHERE  state = 'completed'
GROUP  BY dia
ORDER  BY dia;""",
 ['**GROUP BY dia:** agrupa usando la fecha ya formateada, sin la hora.'],
 ['día', 'pedidos', 'ventas'], [['2026-11-19', '1', '109.00'], ['2026-12-15', '3', '312.00']], [3000, 2500, 3004])
consulta('VIII', '8.2', 'Productos más vendidos',
 'Ranking de los diez productos con más unidades vendidas.',
f"""SELECT i.title                          AS producto,
       SUM(i.quantity)::int             AS unidades,
       SUM(i.total_price__number){M2}   AS ingresos
FROM   commerce_order_item i
JOIN   commerce_order o ON o.order_id = i.order_id
WHERE  o.state = 'completed'
GROUP  BY i.title
ORDER  BY unidades DESC, ingresos DESC
LIMIT  10;""",
 ['**ORDER BY unidades DESC, ingresos DESC:** primero por unidades; si empatan, por ingresos.', '**LIMIT 10:** devuelve solo las diez primeras filas.'],
 ['producto', 'unidades', 'ingresos'],
 [['Billetera Siena Beige', '2', '78.00'], ['Bota Siena Marrón 38', '1', '149.00'], ['Tacón Elegance Negro 37', '1', '109.00'], ['Sandalia Gala Dorada 37', '1', '85.00']],
 [4500, 1800, 2204])
consulta('VIII', '8.3', 'Ventas por categoría',
 'Relaciona lo vendido con la categoría del catálogo, pasando por el SKU de la variante.',
f"""SELECT t.name                           AS categoria,
       SUM(i.quantity)::int             AS unidades,
       SUM(i.total_price__number){M2}   AS ingresos
FROM   commerce_order_item i
JOIN   commerce_order o ON o.order_id = i.order_id
JOIN   commerce_product_variation_field_data v
       ON v.variation_id = i.purchased_entity
JOIN   node__field_categoria ca
       ON ca.entity_id = CAST(substring(v.sku FROM 6) AS int)
JOIN   taxonomy_term_field_data t ON t.tid = ca.field_categoria_target_id
WHERE  o.state = 'completed'
  AND  v.sku LIKE 'NOVA-%'
GROUP  BY t.name
ORDER  BY ingresos DESC;""",
 ['**purchased_entity:** la variante comprada.',
  '**substring(v.sku FROM 6):** toma el texto del SKU desde el sexto carácter; de NOVA-8 obtiene 8, que es el id del producto.',
  '**CAST(… AS int):** convierte ese texto en número para unirlo con entity_id.'],
 ['categoría', 'unidades', 'ingresos'], [['Zapatos', '3', '343.00'], ['Accesorios', '2', '78.00']], [3500, 2000, 3004])
consulta('VIII', '8.4', 'Resumen general de la tienda',
 'Un tablero en una sola fila con los indicadores principales. Usa subconsultas: consultas dentro de otra consulta.',
f"""SELECT
  (SELECT COUNT(*) FROM node_field_data WHERE type = 'producto')  AS productos,
  (SELECT COUNT(*) FROM users_field_data WHERE uid > 0)           AS usuarios,
  (SELECT COUNT(*) FROM commerce_order WHERE state = 'completed') AS pedidos,
  (SELECT COALESCE(SUM(total_price__number), 0){M2}
     FROM commerce_order WHERE state = 'completed')               AS ventas_totales,
  (SELECT ROUND(AVG(total_price__number), 2)
     FROM commerce_order WHERE state = 'completed')               AS ticket_promedio;""",
 ['**(SELECT …) AS nombre:** cada subconsulta devuelve un solo valor que se convierte en una columna.',
  '**ticket_promedio:** monto promedio por pedido (ventas ÷ pedidos).'],
 ['productos', 'usuarios', 'pedidos', 'ventas_totales', 'ticket_promedio'],
 [['15', '1', '4', '421.00', '105.25']], [1500, 1500, 1500, 2000, 2004])

# ======================================================================
d.h1('CAPÍTULO IX: DATOS DEL ASISTENTE Y REGISTRO DEL SISTEMA')
d.h2('9.1. Dónde están los datos del asistente')
d.p('El asistente conversacional no guarda las conversaciones en la base de datos de Drupal. Las conversaciones las procesa n8n en la instancia nuevo, y el asistente solo consulta el catálogo a través de la API /api/nova/productos, que lee las mismas tablas de productos descritas en el Capítulo V. Por eso, para saber qué información puede responder el asistente, basta consultar el catálogo con los mismos filtros que usa la API.')
consulta('IX', '9.2', 'Productos que el asistente ofrecería para una talla',
 'Reproduce la respuesta del asistente a una pregunta como "¿qué tienen en talla 37?": productos publicados, con stock y con el precio final que paga el cliente.',
"""SELECT n.title AS producto,
       t.name  AS categoria,
       COALESCE(CASE WHEN pr.field_promocion_value = 1
                     THEN pp.field_precio_promocional_value END,
                p.field_precio_value) AS precio_final,
       ta.field_talla_value AS talla,
       s.field_stock_value  AS stock
FROM   node_field_data n
JOIN   node__field_categoria ca   ON ca.entity_id = n.nid
JOIN   taxonomy_term_field_data t ON t.tid = ca.field_categoria_target_id
JOIN   node__field_precio p       ON p.entity_id = n.nid
LEFT   JOIN node__field_promocion pr ON pr.entity_id = n.nid
LEFT   JOIN node__field_precio_promocional pp ON pp.entity_id = n.nid
LEFT   JOIN node__field_talla ta  ON ta.entity_id = n.nid
LEFT   JOIN node__field_stock s   ON s.entity_id = n.nid
WHERE  n.type = 'producto' AND n.status = 1
  AND  s.field_stock_value > 0
  AND  ta.field_talla_value ILIKE '%37%';""",
 ['**n.status = 1:** solo productos publicados.', '**COALESCE(oferta, precio):** usa el precio de oferta si existe; si no, el precio normal.', "**ILIKE '%37%':** cambiar 37 por la talla buscada."],
 ['producto', 'categoría', 'precio_final', 'talla', 'stock'],
 [['Tacón Elegance Negro 37', 'Zapatos', '109.00', '37', '3'], ['Sandalia Gala Dorada 37', 'Zapatos', '85.00', '37', '2'], ['Zapato Casual Urbano Blanco 37', 'Zapatos', '99.00', '37', '6']],
 [3300, 1400, 1500, 1000, 1304])
consulta('IX', '9.3', 'Registro de actividad del sitio',
 'Muestra los últimos eventos que registró Drupal (errores, páginas no encontradas, cambios). Es lo mismo que se ve en Informes, Mensajes recientes del registro.',
"""SELECT wid,
       type     AS origen,
       severity AS nivel,
       to_char(to_timestamp(timestamp) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI') AS fecha,
       left(message, 60) AS mensaje
FROM   watchdog
ORDER  BY wid DESC
LIMIT  10;""",
 ['**severity:** 3 = error, 4 = advertencia, 5 = aviso, 6 = información.',
  '**left(message, 60):** muestra los primeros 60 caracteres del mensaje.',
  '**message** contiene marcadores como @uri o %language, que Drupal reemplaza con los valores de la columna variables al mostrarlo en el panel.'],
 ['wid', 'origen', 'nivel', 'fecha', 'mensaje'],
 [['498', 'locale', '5', '2026-12-15 19:51', 'Updated JavaScript translation file…'], ['497', 'page not found', '4', '2026-12-15 19:46', '@uri'], ['…', '…', '…', '…', '…']],
 [700, 1500, 700, 1800, 3804], 'Extracto del resultado.')

# ======================================================================
d.h1('CAPÍTULO X: MODIFICAR DATOS CON SEGURIDAD')
d.h2('10.1. Advertencias antes de modificar')
d.p('**Las sentencias UPDATE, INSERT y DELETE cambian la base de datos de forma inmediata y no se pueden deshacer con el panel de Drupal.** Antes de ejecutarlas se debe cumplir lo siguiente:')
d.ol(['Hacer un respaldo completo de la base de datos (sección 10.2).',
      'Escribir siempre la condición WHERE. Un UPDATE sin WHERE modifica todas las filas de la tabla.',
      'Ejecutar el cambio dentro de una transacción (BEGIN … ROLLBACK) y revisar el resultado antes de confirmarlo con COMMIT.',
      'Después de confirmar, limpiar la caché de Drupal con drush cr para que la tienda muestre el cambio.',
      'Preferir el panel de Drupal para crear o eliminar productos, usuarios y pedidos, porque el panel actualiza también las revisiones, los índices de búsqueda y las tablas relacionadas.'])
d.h2('10.2. Respaldo y restauración')
d.code(['# Respaldo comprimido con fecha',
        'sudo -u postgres pg_dump catalogo_ia | gzip > ~/respaldo_$(date +%F_%H%M).sql.gz',
        '',
        '# Restaurar (reemplaza toda la base de datos por el respaldo)',
        'sudo -u postgres dropdb catalogo_ia',
        'sudo -u postgres createdb -O catalogo_ia catalogo_ia',
        'gunzip -c ~/respaldo_AAAA-MM-DD_HHMM.sql.gz | sudo -u postgres psql -d catalogo_ia'])
d.p('Ya existe un respaldo previo al rediseño en ~/backup_nova_20261216-0028/db_antes.sql.gz.')
d.h2('10.3. Cómo funciona una transacción')
d.table('Sentencias de control de transacciones', ['Sentencia', 'Qué hace'],
        [['BEGIN;', 'Inicia una transacción: los cambios siguientes quedan pendientes.'],
         ['ROLLBACK;', 'Descarta todos los cambios pendientes. La base queda como estaba.'],
         ['COMMIT;', 'Confirma y guarda definitivamente los cambios.']],
        [2500, 6004])
d.p('Todos los ejemplos siguientes terminan en ROLLBACK para que puedan probarse sin riesgo; se probaron así en el servidor y la base de datos no cambió. Para aplicar el cambio de verdad se reemplaza ROLLBACK por COMMIT y luego se ejecuta:')
d.code(['cd /var/www/catalogo-ia && sudo -u www-data vendor/bin/drush cr'])

consulta('X', '10.4', 'Cambiar el stock de un producto (UPDATE)',
 'Cambia a 20 las unidades disponibles del producto 5. Drupal guarda el valor actual y el de la revisión vigente, por eso se actualizan dos tablas.',
"""BEGIN;

UPDATE node__field_stock
SET    field_stock_value = 20
WHERE  entity_id = 5;

UPDATE node_revision__field_stock
SET    field_stock_value = 20
WHERE  entity_id = 5
  AND  revision_id = (SELECT vid FROM node_field_data WHERE nid = 5);

SELECT entity_id, field_stock_value FROM node__field_stock WHERE entity_id = 5;

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio""",
 ['**UPDATE tabla SET columna = valor:** cambia el valor de la columna.',
  '**WHERE entity_id = 5:** limita el cambio al producto 5. Sin esta línea se cambiaría el stock de todos los productos.',
  '**revision_id = (SELECT vid …):** actualiza solo la revisión vigente del producto.',
  '**El SELECT final** permite comprobar el cambio antes de decidir entre COMMIT y ROLLBACK.'],
 ['Mensaje de psql', 'Significado'],
 [['BEGIN', 'Transacción iniciada'], ['UPDATE 1', 'Se modificó 1 fila (si aparece UPDATE 0, el WHERE no encontró nada)'], ['UPDATE 1', 'Se modificó la revisión'], ['5 | 20', 'El stock del producto 5 quedaría en 20'], ['ROLLBACK', 'Cambio descartado']],
 [2500, 6004])
consulta('X', '10.5', 'Cambiar el precio de un producto (UPDATE)',
 'Cambia el precio del producto 5 a S/ 149.90 en el catálogo y en Commerce, para que el carrito cobre el mismo precio que se muestra.',
"""BEGIN;

UPDATE node__field_precio
SET    field_precio_value = 149.90
WHERE  entity_id = 5;

UPDATE node_revision__field_precio
SET    field_precio_value = 149.90
WHERE  entity_id = 5
  AND  revision_id = (SELECT vid FROM node_field_data WHERE nid = 5);

UPDATE commerce_product_variation_field_data
SET    price__number = 149.90
WHERE  sku = 'NOVA-5';

SELECT sku, price__number FROM commerce_product_variation_field_data
WHERE  sku = 'NOVA-5';

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio""",
 ['**Tres UPDATE:** precio del catálogo, su revisión y precio de venta de Commerce.',
  "**WHERE sku = 'NOVA-5':** identifica la variante del producto 5.",
  '**Si el producto está en oferta,** el precio de Commerce debe ser el de oferta, no el normal.'],
 ['Mensaje de psql', 'Significado'],
 [['UPDATE 1 (tres veces)', 'Se modificó una fila en cada tabla'], ['NOVA-5 | 149.900000', 'Nuevo precio de venta'], ['ROLLBACK', 'Cambio descartado']],
 [2500, 6004])
consulta('X', '10.6', 'Bloquear o desbloquear un usuario (UPDATE)',
 'Impide que un usuario ingrese al panel sin borrarlo. Se reemplaza 2 por el id que muestra la consulta 4.3. No debe bloquearse al usuario 1 (admin), porque es el único administrador.',
"""BEGIN;

UPDATE users_field_data
SET    status = 0          -- 0 = bloqueado, 1 = activo
WHERE  uid = 2;

SELECT uid, name, status FROM users_field_data WHERE uid = 2;

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio""",
 ['**status = 0:** bloquea; para desbloquear se usa status = 1.',
  '**-- texto:** dos guiones inician un comentario que SQL no ejecuta.',
  '**Hoy no existe el usuario 2,** por eso la prueba respondió UPDATE 0 y (0 rows): no se modificó nada.'],
 None)
consulta('X', '10.7', 'INSERT seguro: tabla propia de notas de pedidos',
 'Insertar filas directamente en las tablas de Drupal puede dejar datos incompletos, porque cada producto o usuario ocupa varias tablas. La forma segura de practicar INSERT es crear una tabla propia, que Drupal no usa, por ejemplo para anotar observaciones de los pedidos.',
"""BEGIN;

CREATE TABLE IF NOT EXISTS nova_notas_pedido (
    id        SERIAL PRIMARY KEY,
    order_id  INTEGER NOT NULL,
    nota      TEXT    NOT NULL,
    creado    TIMESTAMP DEFAULT now()
);

INSERT INTO nova_notas_pedido (order_id, nota)
VALUES (6, 'Cliente pidió envío por la tarde');

SELECT * FROM nova_notas_pedido;

ROLLBACK;   -- cámbielo por COMMIT; para guardar la tabla y la nota""",
 ['**CREATE TABLE IF NOT EXISTS:** crea la tabla solo si todavía no existe.',
  '**SERIAL PRIMARY KEY:** número que se asigna solo (1, 2, 3…) e identifica cada fila.',
  '**NOT NULL:** la columna es obligatoria.', '**DEFAULT now():** guarda la fecha y hora actuales si no se indican.',
  '**INSERT INTO tabla (columnas) VALUES (valores):** agrega una fila nueva.',
  '**Para ver las notas con su pedido:** SELECT n.nota, o.mail FROM nova_notas_pedido n JOIN commerce_order o ON o.order_id = n.order_id;'],
 ['id', 'order_id', 'nota', 'creado'], [['1', '6', 'Cliente pidió envío por la tarde', '2026-12-16 01:24:58']], [700, 1100, 4200, 2504],
 'Resultado de la prueba dentro de la transacción; al terminar en ROLLBACK la tabla no quedó creada.')
d.h2('10.8. Eliminar datos (DELETE)')
d.p('DELETE borra filas de forma definitiva. Solo debe usarse sobre tablas propias, como la del ejemplo anterior, y siempre con WHERE. Los pedidos y productos de Drupal se eliminan desde el panel (Comercio, Pedidos o Contenido), porque el panel también borra sus productos, pagos y revisiones asociados.')
d.code(['BEGIN;', 'DELETE FROM nova_notas_pedido WHERE id = 1;', 'ROLLBACK;   -- cámbielo por COMMIT; para borrar'])

# ======================================================================
d.h1('CAPÍTULO XI: ERRORES FRECUENTES')
d.table('Errores frecuentes y su solución', ['Mensaje', 'Causa', 'Solución'],
        [['relation "producto" does not exist', 'La tabla no existe con ese nombre', 'Revisar el nombre con \\dt; los productos están en node_field_data'],
         ['column "precio" does not exist', 'La columna tiene otro nombre', 'Revisar con \\d tabla; el precio es field_precio_value en node__field_precio'],
         ['syntax error at or near …', 'Falta una coma, un paréntesis o una comilla', 'Revisar la línea indicada; los textos van entre comillas simples'],
         ['El indicador cambia a catalogo_ia-#', 'Falta el punto y coma final', 'Escribir ; y pulsar Enter'],
         ['current transaction is aborted', 'Hubo un error dentro de BEGIN', 'Ejecutar ROLLBACK; y volver a empezar'],
         ['permission denied for table', 'El usuario no tiene permisos', 'Conectarse con sudo -u postgres psql -d catalogo_ia'],
         ['El cambio no se ve en la tienda', 'Drupal muestra datos guardados en caché', 'Ejecutar drush cr']],
        [2900, 2600, 3004])

d.h1('CONCLUSIONES')
d.ol(['La base de datos catalogo_ia de PostgreSQL concentra toda la información de Nova Store y puede consultarse desde el servidor con psql o con Drush, sin instalar programas adicionales.',
      'Drupal reparte cada producto en varias tablas, una por campo; por eso las consultas de productos se construyen uniendo tablas con JOIN por el identificador del producto.',
      'Las consultas de pedidos, pagos y clientes permiten obtener reportes de ventas, productos más vendidos y carritos abandonados que el panel no ofrece directamente.',
      'Las modificaciones deben hacerse con respaldo previo, dentro de una transacción y con la condición WHERE, y deben limitarse a cambios puntuales; las altas y bajas se hacen desde el panel.'])
referencias(d, [
    ('Drush. (s.f.).', 'sql:cli', 'https://www.drush.org/latest/commands/sql_cli/'),
    ('Drupal. (s.f.).', 'Entity API: database tables', 'https://www.drupal.org/docs/drupal-apis/entity-api'),
    ('PostgreSQL Global Development Group. (s.f.-a).', 'PostgreSQL 16 documentation: queries', 'https://www.postgresql.org/docs/16/queries.html'),
    ('PostgreSQL Global Development Group. (s.f.-b).', 'psql', 'https://www.postgresql.org/docs/16/app-psql.html'),
    ('PostgreSQL Global Development Group. (s.f.-c).', 'pg_dump', 'https://www.postgresql.org/docs/16/app-pgdump.html'),
])

if __name__ == '__main__':
    d.build(sys.argv[1])
    # archivo .sql
    out = ['-- =====================================================================',
           '-- Nova Store: consultas SQL para la base de datos catalogo_ia (PostgreSQL 16)',
           '-- Servidor: servidor-pruebas (/var/www/catalogo-ia)',
           '-- Ejecutar:  sudo -u postgres psql -d catalogo_ia',
           '--       o:  cd /var/www/catalogo-ia && sudo -u www-data vendor/bin/drush sql:cli',
           '-- Explicación de cada consulta: Manual_Consultas_SQL_Nova_Store.docx',
           '-- Los ejemplos del Capítulo X terminan en ROLLBACK (no cambian nada).',
           '-- Para aplicarlos: hacer respaldo, cambiar ROLLBACK por COMMIT y luego drush cr.',
           '--   sudo -u postgres pg_dump catalogo_ia | gzip > ~/respaldo_$(date +%F_%H%M).sql.gz',
           '-- =====================================================================', '', '\\pset pager off', '']
    caps = {'IV': 'EXPLORACIÓN Y USUARIOS', 'V': 'PRODUCTOS', 'VI': 'PEDIDOS', 'VII': 'PAGOS Y CLIENTES',
            'VIII': 'REPORTES DE VENTAS', 'IX': 'ASISTENTE Y REGISTRO DEL SISTEMA', 'X': 'MODIFICAR DATOS (¡HACER RESPALDO ANTES!)'}
    last = None
    for cap, qid, tit, sql in SQL:
        if cap != last:
            out += ['', '-- #####################################################################', f'-- CAPÍTULO {cap}: {caps[cap]}', '-- #####################################################################', '']
            last = cap
        out += [f'-- {qid}. {tit}', f"\\echo '== {qid}. {tit} =='", sql, '']
    open(sys.argv[2], 'w', encoding='utf-8').write('\n'.join(out))
