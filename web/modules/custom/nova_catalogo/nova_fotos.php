<?php

use Drupal\Core\File\FileExists;
use Drupal\Core\File\FileSystemInterface;

/**
 * Fotos de referencia para el catálogo de demostración.
 * Las fotografías pueden no coincidir exactamente con el modelo descrito.
 */
$grupos = [
  [['Tacón Elegance Negro 37', 'Tacón Elegance Negro 38'], 'black high heeled shoes', 'high heel shoes'],
  [['Sandalia Gala Dorada 36', 'Sandalia Gala Dorada 37'], 'gold sandals shoes', 'sandals shoes'],
  [['Zapato Casual Urbano Blanco 37'], 'white sneakers shoes', 'white footwear'],
  [['Bota Siena Marrón 38'], 'brown ankle boots', 'leather boots'],
  [['Zapatilla Everyday Gris 39'], 'grey running sneakers', 'sneakers shoes'],
  [['Cartera Milano Negra'], 'black leather handbag', 'black handbag'],
  [['Cartera Mini Rosa'], 'pink small handbag', 'pink handbag'],
  [['Cartera Cruzada Beige'], 'beige crossbody handbag', 'handbag'],
  [['Bolso Ejecutivo Café'], 'brown tote bag', 'brown handbag'],
  [['Monedero Clásico Negro'], 'black coin purse', 'coin purse'],
  [['Correa Delgada Negra'], 'black leather belt', 'leather belt'],
  [['Billetera Siena Beige'], 'beige wallet', 'leather wallet'],
  [['Lentes Urbanos Negro'], 'black sunglasses', 'sunglasses'],
];

$storage = \Drupal::entityTypeManager()->getStorage('node');
$filesystem = \Drupal::service('file_system');
$destino = 'public://nova-productos';
if (!$filesystem->prepareDirectory($destino, FileSystemInterface::CREATE_DIRECTORY | FileSystemInterface::MODIFY_PERMISSIONS)) {
  throw new \RuntimeException("No se puede preparar $destino. Revisa los permisos de sites/default/files");
}

function obtenerHttpNova(string $url, int $limiteBytes = 2800000): ?string {
  $ch = curl_init($url);
  curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => TRUE,
    CURLOPT_FOLLOWLOCATION => TRUE,
    CURLOPT_CONNECTTIMEOUT => 8,
    CURLOPT_TIMEOUT => 25,
    CURLOPT_USERAGENT => 'NovaStoreDemo/1.0 (educational Drupal catalog; Wikimedia Commons attribution recorded)',
    CURLOPT_HTTPHEADER => ['Accept: application/json,image/jpeg,image/png,image/webp,*/*'],
    CURLOPT_MAXREDIRS => 3,
  ]);
  $result = curl_exec($ch);
  $status = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
  $size = is_string($result) ? strlen($result) : 0;
  curl_close($ch);
  return ($status >= 200 && $status < 300 && is_string($result) && $size > 0 && $size <= $limiteBytes)
    ? $result : NULL;
}

function normalizarTextoNova(string $value): string {
  return trim(html_entity_decode(strip_tags($value), ENT_QUOTES | ENT_HTML5, 'UTF-8'));
}

/** Busca una foto publicada con licencia abierta y una miniatura válida. */
function buscarImagenNova(array $consultas): ?array {
  foreach ($consultas as $consulta) {
    $parametros = http_build_query([
      'action' => 'query', 'generator' => 'search', 'gsrsearch' => $consulta,
      'gsrnamespace' => 6, 'gsrlimit' => 35, 'prop' => 'imageinfo',
      'iiprop' => 'url|extmetadata|mime|size', 'iiurlwidth' => 640, 'format' => 'json',
    ], '', '&', PHP_QUERY_RFC3986);
    $respuesta = obtenerHttpNova('https://commons.wikimedia.org/w/api.php?' . $parametros, 1200000);
    if ($respuesta === NULL) {
      echo "  Consulta sin respuesta: $consulta\n";
      continue;
    }
    $datos = json_decode($respuesta, TRUE);
    $paginas = $datos['query']['pages'] ?? [];
    // Orden alfabético estable para no cambiar de foto cada ejecución.
    usort($paginas, static fn($a, $b) => strcmp($a['title'] ?? '', $b['title'] ?? ''));
    foreach ($paginas as $pagina) {
      $info = $pagina['imageinfo'][0] ?? NULL;
      if (!$info || !isset($info['thumburl'])) continue;
      $mime = $info['mime'] ?? '';
      if (!in_array($mime, ['image/jpeg', 'image/png', 'image/webp'], TRUE)) continue;
      $meta = $info['extmetadata'] ?? [];
      $licencia = normalizarTextoNova($meta['LicenseShortName']['value'] ?? '');
      if (!preg_match('/^(?:CC0|CC BY(?:-SA)?(?:[ -]|$)|Public domain|PD-)/i', $licencia)) continue;
      $titulo = mb_strtolower($pagina['title'] ?? '', 'UTF-8');
      if (preg_match('/logo|icon|illustration|drawing|painting|svg|poster|stamp|flag|advertisement/i', $titulo)) continue;
      $thumbUrl = $info['thumburl'];
      $bytes = obtenerHttpNova($thumbUrl);
      if ($bytes === NULL || strlen($bytes) < 3000) continue;
      $tamano = @getimagesizefromstring($bytes);
      if (!$tamano || $tamano[0] < 160 || $tamano[1] < 160) continue;
      $mimeReal = $tamano['mime'] ?? '';
      $extension = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'][$mimeReal] ?? NULL;
      if (!$extension) continue;
      return [
        'bytes' => $bytes, 'extension' => $extension,
        'licencia' => $licencia,
        'licencia_url' => normalizarTextoNova($meta['LicenseUrl']['value'] ?? ''),
        'autor' => normalizarTextoNova($meta['Artist']['value'] ?? 'No indicado'),
        'fuente' => $info['descriptionurl'] ?? '',
      ];
    }
  }
  return NULL;
}

$creditos = ["Nova Store - Fotografías ilustrativas (fuentes y licencias)",
  'El inventario, las marcas y los precios son datos ficticios de demostración.',
  'Las fotos sirven como referencia visual, no muestran necesariamente el producto descrito.',
  ''];
$asignadas = 0;
$gruposSinImagen = 0;
$creadas = 0;
$pruebaConexion = obtenerHttpNova('https://commons.wikimedia.org/w/api.php?action=query&meta=siteinfo&format=json', 200000);
if ($pruebaConexion === NULL) {
  echo "Wikimedia Commons no responde desde AWS. No se descargaron imágenes.\n";
  echo "El catálogo seguirá funcionando; puedes volver a ejecutar el script cuando haya conexión.\n";
  exit(0);
}
foreach ($grupos as $grupo) {
  [$nombres, $consultaPrincipal, $consultaRespaldo] = $grupo;
  $nodosPendientes = [];
  foreach ($nombres as $nombre) {
    $coincidencias = $storage->loadByProperties(['type' => 'producto', 'title' => $nombre]);
    foreach ($coincidencias as $nodo) {
      if ($nodo->hasField('field_imagen') && $nodo->get('field_imagen')->isEmpty()) {
        $nodosPendientes[] = $nodo;
      }
    }
  }
  if (!$nodosPendientes) {
    echo "Sin cambios: {$nombres[0]} (no existe o ya tiene foto)\n";
    continue;
  }
  echo "Buscando foto para: {$nombres[0]}\n";
  $imagen = buscarImagenNova([$consultaPrincipal, $consultaRespaldo]);
  if ($imagen === NULL) {
    $gruposSinImagen++;
    echo "  No se halló fotografía reutilizable; se deja el producto sin imagen.\n";
    continue;
  }
  $nombreArchivo = 'nova-' . substr(hash('sha256', $nombres[0]), 0, 15) . '.' . $imagen['extension'];
  try {
    $archivo = \Drupal::service('file.repository')->writeData(
      $imagen['bytes'], $destino . '/' . $nombreArchivo, FileExists::Replace
    );
    $archivo->setPermanent();
    $archivo->save();
    foreach ($nodosPendientes as $nodo) {
      $nodo->set('field_imagen', [
        'target_id' => $archivo->id(),
        'alt' => 'Fotografía ilustrativa de ' . $nodo->label(),
        'title' => 'Imagen ilustrativa; ver créditos de las fotografías',
      ]);
      $nodo->save();
      $asignadas++;
      echo "  Foto aplicada a: {$nodo->label()}\n";
    }
    $creadas++;
    $creditos[] = implode(' / ', $nombres);
    $creditos[] = 'Autor: ' . $imagen['autor'];
    $creditos[] = 'Licencia: ' . $imagen['licencia'];
    $creditos[] = 'Licencia URL: ' . $imagen['licencia_url'];
    $creditos[] = 'Fuente: ' . $imagen['fuente'];
    $creditos[] = '';
  }
  catch (\Throwable $e) {
    echo '  Error al guardar imagen: ' . $e->getMessage() . "\n";
    $gruposSinImagen++;
  }
}
$creditsPath = $filesystem->realpath($destino);
if ($creditsPath) {
  file_put_contents($creditsPath . '/creditos.txt', implode("\n", $creditos) . "\n");
}
echo "\nResultados: $asignadas productos con foto nueva; $creadas fotos originales; $gruposSinImagen grupos sin foto.\n";
