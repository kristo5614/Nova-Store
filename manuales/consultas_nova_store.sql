-- =====================================================================
-- Nova Store: consultas SQL para la base de datos catalogo_ia (PostgreSQL 16)
-- Servidor: servidor-pruebas (/var/www/catalogo-ia)
-- Ejecutar:  sudo -u postgres psql -d catalogo_ia
--       o:  cd /var/www/catalogo-ia && sudo -u www-data vendor/bin/drush sql:cli
-- Explicación de cada consulta: Manual_Consultas_SQL_Nova_Store.docx
-- Los ejemplos del Capítulo X terminan en ROLLBACK (no cambian nada).
-- Para aplicarlos: hacer respaldo, cambiar ROLLBACK por COMMIT y luego drush cr.
--   sudo -u postgres pg_dump catalogo_ia | gzip > ~/respaldo_$(date +%F_%H%M).sql.gz
-- =====================================================================

\pset pager off


-- #####################################################################
-- CAPÍTULO IV: EXPLORACIÓN Y USUARIOS
-- #####################################################################

-- 4.1. Ver todas las tablas con datos
\echo '== 4.1. Ver todas las tablas con datos =='
SELECT relname    AS tabla,
       n_live_tup AS filas
FROM   pg_stat_user_tables
WHERE  n_live_tup > 0
ORDER  BY relname;

-- 4.2. Ver las columnas de una tabla
\echo '== 4.2. Ver las columnas de una tabla =='
SELECT column_name AS columna,
       data_type   AS tipo
FROM   information_schema.columns
WHERE  table_name = 'commerce_order'
ORDER  BY ordinal_position;

-- 4.3. Listar los usuarios registrados
\echo '== 4.3. Listar los usuarios registrados =='
SELECT uid   AS id,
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
ORDER  BY uid;

-- 4.4. Usuarios con sus roles
\echo '== 4.4. Usuarios con sus roles =='
SELECT u.uid,
       u.name AS usuario,
       COALESCE(string_agg(r.roles_target_id, ', '), 'authenticated') AS roles
FROM   users_field_data u
LEFT   JOIN user__roles r ON r.entity_id = u.uid
WHERE  u.uid > 0
GROUP  BY u.uid, u.name
ORDER  BY u.uid;

-- 4.5. Contar usuarios activos y bloqueados
\echo '== 4.5. Contar usuarios activos y bloqueados =='
SELECT CASE status WHEN 1 THEN 'Activos' ELSE 'Bloqueados' END AS estado,
       COUNT(*) AS cantidad
FROM   users_field_data
WHERE  uid > 0
GROUP  BY status;


-- #####################################################################
-- CAPÍTULO V: PRODUCTOS
-- #####################################################################

-- 5.1. Catálogo completo con categoría, precio y stock
\echo '== 5.1. Catálogo completo con categoría, precio y stock =='
SELECT n.nid                 AS id,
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
ORDER  BY t.name, n.title;

-- 5.2. Productos agotados o con poco stock
\echo '== 5.2. Productos agotados o con poco stock =='
SELECT n.nid, n.title AS producto, s.field_stock_value AS stock
FROM   node_field_data n
JOIN   node__field_stock s ON s.entity_id = n.nid
WHERE  n.type = 'producto'
  AND  s.field_stock_value <= 3
ORDER  BY s.field_stock_value, n.title;

-- 5.3. Productos en oferta y su descuento
\echo '== 5.3. Productos en oferta y su descuento =='
SELECT n.title                             AS producto,
       p.field_precio_value                AS precio_normal,
       pp.field_precio_promocional_value   AS precio_oferta,
       ROUND(100 - pp.field_precio_promocional_value * 100
                   / p.field_precio_value, 0) AS descuento_pct
FROM   node_field_data n
JOIN   node__field_promocion pr ON pr.entity_id = n.nid
                               AND pr.field_promocion_value = 1
JOIN   node__field_precio p     ON p.entity_id  = n.nid
JOIN   node__field_precio_promocional pp ON pp.entity_id = n.nid
ORDER  BY descuento_pct DESC;

-- 5.4. Cantidad de productos y stock por categoría
\echo '== 5.4. Cantidad de productos y stock por categoría =='
SELECT t.name                               AS categoria,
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
ORDER  BY t.name;

-- 5.5. Buscar productos por nombre
\echo '== 5.5. Buscar productos por nombre =='
SELECT n.nid, n.title AS producto, p.field_precio_value AS precio
FROM   node_field_data n
JOIN   node__field_precio p ON p.entity_id = n.nid
WHERE  n.type = 'producto'
  AND  n.title ILIKE '%zapat%';

-- 5.6. Variantes de Commerce (SKU y precio de venta)
\echo '== 5.6. Variantes de Commerce (SKU y precio de venta) =='
SELECT v.variation_id,
       v.sku,
       v.title                AS producto,
       v.price__number::numeric(10,2)    AS precio_venta,
       v.price__currency_code AS moneda,
       CASE v.status WHEN 1 THEN 'Publicado' ELSE 'Oculto' END AS estado
FROM   commerce_product_variation_field_data v
ORDER  BY v.variation_id;


-- #####################################################################
-- CAPÍTULO VI: PEDIDOS
-- #####################################################################

-- 6.1. Listar los pedidos realizados
\echo '== 6.1. Listar los pedidos realizados =='
SELECT o.order_id                        AS id,
       o.order_number                    AS numero,
       o.mail                            AS cliente,
       o.state                           AS estado,
       o.total_price__number::numeric(10,2)         AS total,
       o.total_paid__number::numeric(10,2)          AS pagado,
       o.payment_gateway                 AS pasarela,
       to_char(to_timestamp(o.placed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI')     AS fecha
FROM   commerce_order o
WHERE  o.cart = 0
  AND  o.state <> 'draft'
ORDER  BY o.placed DESC;

-- 6.2. Detalle de un pedido
\echo '== 6.2. Detalle de un pedido =='
SELECT o.order_number                 AS pedido,
       i.title                        AS producto,
       i.quantity::int                AS cantidad,
       i.unit_price__number::numeric(10,2)       AS precio_unitario,
       i.total_price__number::numeric(10,2)      AS subtotal
FROM   commerce_order_item i
JOIN   commerce_order o ON o.order_id = i.order_id
WHERE  o.order_id = 6
ORDER  BY i.order_item_id;

-- 6.3. Pedidos por estado
\echo '== 6.3. Pedidos por estado =='
SELECT state                         AS estado,
       COUNT(*)                      AS pedidos,
       SUM(total_price__number)::numeric(10,2)  AS monto
FROM   commerce_order
GROUP  BY state
ORDER  BY pedidos DESC;

-- 6.4. Carritos abandonados
\echo '== 6.4. Carritos abandonados =='
SELECT o.order_id,
       COALESCE(o.mail, '(sin correo)') AS cliente,
       o.total_price__number::numeric(10,2)        AS total,
       o.checkout_step                  AS se_quedo_en,
       to_char(to_timestamp(o.changed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI')    AS ultima_actividad
FROM   commerce_order o
WHERE  o.state = 'draft'
ORDER  BY o.changed DESC;


-- #####################################################################
-- CAPÍTULO VII: PAGOS Y CLIENTES
-- #####################################################################

-- 7.1. Listar los pagos
\echo '== 7.1. Listar los pagos =='
SELECT p.payment_id               AS id,
       o.order_number             AS pedido,
       p.payment_gateway          AS pasarela,
       p.remote_id                AS codigo_operacion,
       p.state                    AS estado,
       p.amount__number::numeric(10,2)       AS monto,
       p.amount__currency_code    AS moneda,
       to_char(to_timestamp(p.completed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI') AS pagado_el
FROM   commerce_payment p
JOIN   commerce_order o ON o.order_id = p.order_id
ORDER  BY p.payment_id;

-- 7.2. Total cobrado por pasarela
\echo '== 7.2. Total cobrado por pasarela =='
SELECT payment_gateway              AS pasarela,
       COUNT(*)                     AS pagos,
       SUM(amount__number)::numeric(10,2)      AS total
FROM   commerce_payment
WHERE  state = 'completed'
GROUP  BY payment_gateway;

-- 7.3. Pedidos completados sin pago aprobado
\echo '== 7.3. Pedidos completados sin pago aprobado =='
SELECT o.order_number, o.mail, o.total_price__number::numeric(10,2) AS total
FROM   commerce_order o
LEFT   JOIN commerce_payment p
       ON p.order_id = o.order_id AND p.state = 'completed'
WHERE  o.state = 'completed'
  AND  p.payment_id IS NULL;

-- 7.4. Clientes con cantidad de compras y monto gastado
\echo '== 7.4. Clientes con cantidad de compras y monto gastado =='
SELECT mail                           AS cliente,
       COUNT(*)                       AS compras,
       SUM(total_price__number)::numeric(10,2)   AS total_gastado,
       to_char(to_timestamp(MAX(placed)) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD')          AS ultima_compra
FROM   commerce_order
WHERE  state NOT IN ('draft', 'canceled')
GROUP  BY mail
ORDER  BY total_gastado DESC;

-- 7.5. Datos de facturación de cada pedido
\echo '== 7.5. Datos de facturación de cada pedido =='
SELECT o.order_number                 AS pedido,
       o.mail                         AS correo,
       a.address_given_name || ' ' || a.address_family_name AS nombre,
       a.address_address_line1        AS direccion,
       a.address_locality             AS ciudad,
       a.address_country_code         AS pais
FROM   commerce_order o
JOIN   profile__address a ON a.entity_id = o.billing_profile__target_id
ORDER  BY o.order_id;


-- #####################################################################
-- CAPÍTULO VIII: REPORTES DE VENTAS
-- #####################################################################

-- 8.1. Ventas por día
\echo '== 8.1. Ventas por día =='
SELECT to_char(to_timestamp(placed) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD')          AS dia,
       COUNT(*)                       AS pedidos,
       SUM(total_price__number)::numeric(10,2)   AS ventas
FROM   commerce_order
WHERE  state = 'completed'
GROUP  BY dia
ORDER  BY dia;

-- 8.2. Productos más vendidos
\echo '== 8.2. Productos más vendidos =='
SELECT i.title                          AS producto,
       SUM(i.quantity)::int             AS unidades,
       SUM(i.total_price__number)::numeric(10,2)   AS ingresos
FROM   commerce_order_item i
JOIN   commerce_order o ON o.order_id = i.order_id
WHERE  o.state = 'completed'
GROUP  BY i.title
ORDER  BY unidades DESC, ingresos DESC
LIMIT  10;

-- 8.3. Ventas por categoría
\echo '== 8.3. Ventas por categoría =='
SELECT t.name                           AS categoria,
       SUM(i.quantity)::int             AS unidades,
       SUM(i.total_price__number)::numeric(10,2)   AS ingresos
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
ORDER  BY ingresos DESC;

-- 8.4. Resumen general de la tienda
\echo '== 8.4. Resumen general de la tienda =='
SELECT
  (SELECT COUNT(*) FROM node_field_data WHERE type = 'producto')  AS productos,
  (SELECT COUNT(*) FROM users_field_data WHERE uid > 0)           AS usuarios,
  (SELECT COUNT(*) FROM commerce_order WHERE state = 'completed') AS pedidos,
  (SELECT COALESCE(SUM(total_price__number), 0)::numeric(10,2)
     FROM commerce_order WHERE state = 'completed')               AS ventas_totales,
  (SELECT ROUND(AVG(total_price__number), 2)
     FROM commerce_order WHERE state = 'completed')               AS ticket_promedio;


-- #####################################################################
-- CAPÍTULO IX: ASISTENTE Y REGISTRO DEL SISTEMA
-- #####################################################################

-- 9.2. Productos que el asistente ofrecería para una talla
\echo '== 9.2. Productos que el asistente ofrecería para una talla =='
SELECT n.title AS producto,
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
  AND  ta.field_talla_value ILIKE '%37%';

-- 9.3. Registro de actividad del sitio
\echo '== 9.3. Registro de actividad del sitio =='
SELECT wid,
       type     AS origen,
       severity AS nivel,
       to_char(to_timestamp(timestamp) AT TIME ZONE 'America/Lima',
               'YYYY-MM-DD HH24:MI') AS fecha,
       left(message, 60) AS mensaje
FROM   watchdog
ORDER  BY wid DESC
LIMIT  10;


-- #####################################################################
-- CAPÍTULO X: MODIFICAR DATOS (¡HACER RESPALDO ANTES!)
-- #####################################################################

-- 10.4. Cambiar el stock de un producto (UPDATE)
\echo '== 10.4. Cambiar el stock de un producto (UPDATE) =='
BEGIN;

UPDATE node__field_stock
SET    field_stock_value = 20
WHERE  entity_id = 5;

UPDATE node_revision__field_stock
SET    field_stock_value = 20
WHERE  entity_id = 5
  AND  revision_id = (SELECT vid FROM node_field_data WHERE nid = 5);

SELECT entity_id, field_stock_value FROM node__field_stock WHERE entity_id = 5;

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio

-- 10.5. Cambiar el precio de un producto (UPDATE)
\echo '== 10.5. Cambiar el precio de un producto (UPDATE) =='
BEGIN;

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

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio

-- 10.6. Bloquear o desbloquear un usuario (UPDATE)
\echo '== 10.6. Bloquear o desbloquear un usuario (UPDATE) =='
BEGIN;

UPDATE users_field_data
SET    status = 0          -- 0 = bloqueado, 1 = activo
WHERE  uid = 2;

SELECT uid, name, status FROM users_field_data WHERE uid = 2;

ROLLBACK;   -- cámbielo por COMMIT; para guardar el cambio

-- 10.7. INSERT seguro: tabla propia de notas de pedidos
\echo '== 10.7. INSERT seguro: tabla propia de notas de pedidos =='
BEGIN;

CREATE TABLE IF NOT EXISTS nova_notas_pedido (
    id        SERIAL PRIMARY KEY,
    order_id  INTEGER NOT NULL,
    nota      TEXT    NOT NULL,
    creado    TIMESTAMP DEFAULT now()
);

INSERT INTO nova_notas_pedido (order_id, nota)
VALUES (6, 'Cliente pidió envío por la tarde');

SELECT * FROM nova_notas_pedido;

ROLLBACK;   -- cámbielo por COMMIT; para guardar la tabla y la nota
