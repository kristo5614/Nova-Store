<?php

/**
 * Configuración de ejemplo de Nova Store.
 *
 * Copiar a settings.php (junto a default.settings.php, que genera Composer)
 * y completar los valores marcados con < >. No subir settings.php al repositorio.
 */

$databases['default']['default'] = [
  'database' => 'catalogo_ia',
  'username' => '<usuario_postgres>',
  'password' => '<contraseña>',
  'host' => 'localhost',
  'port' => '5432',
  'driver' => 'pgsql',
  'prefix' => '',
  'namespace' => 'Drupal\\pgsql\\Driver\\Database\\pgsql',
  'autoload' => 'core/modules/pgsql/src/Driver/Database/pgsql/',
];

// Generar con: php -r 'echo bin2hex(random_bytes(32));'
$settings['hash_salt'] = '<cadena-aleatoria-larga>';

$settings['config_sync_directory'] = '../config/sync';

$settings['trusted_host_patterns'] = [
  // '^tu-dominio\.com$',
  // '^\d+\.\d+\.\d+\.\d+$',
];

$settings['file_scan_ignore_directories'] = [
  'node_modules',
  'bower_components',
];

$settings['entity_update_batch_size'] = 50;
$settings['entity_update_backup'] = TRUE;
$settings['migrate_node_migrate_type_classic'] = FALSE;
