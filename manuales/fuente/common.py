import json, os
IMG = '/tmp/build/img'
# Datos variables (IPs, fecha, WhatsApp) leídos de facts.json
F = json.load(open('/tmp/build/facts.json'))


def tabla_direcciones(d):
    d.table(f'Direcciones de acceso verificadas el {F["fecha_ver"]}',
            ['Servicio', 'Dirección'],
            [['Nova Store (catálogo)', f'http://{F["ip_drupal"]}/catalogo'],
             ['Panel de administración de Drupal', f'http://{F["ip_drupal"]}/user/login'],
             ['n8n (editor y webhook)', f'https://{F["ip_n8n"].replace(".", "-")}.sslip.io'],
             ['API del catálogo (red privada)', 'http://172.31.23.37/api/nova/productos'],
             ['Contacto por WhatsApp', F['wa_link']]],
            [3200, 5304],
            'Las direcciones públicas pueden cambiar al detener y volver a iniciar las instancias del laboratorio.')


def tabla_instancias(d):
    d.table('Instancias EC2 del sistema',
            ['Instancia', 'Función', 'IP privada'],
            [['servidor-pruebas (i-095416582ea466486)', 'Tienda: Apache, PHP 8.3, PostgreSQL y Drupal 11', '172.31.23.37'],
             ['nuevo (i-0b714a5482155d511)', 'Asistente: Docker, n8n y Caddy', '172.31.19.157']],
            [3100, 3700, 1704],
            'Ambas instancias están en la región N. Virginia (us-east-1) y usan el grupo de seguridad launch-wizard-1.')


def referencias(d, extra=()):
    d.h1('REFERENCIAS')
    refs = [
        ('Amazon Web Services. (s.f.).', 'Amazon EC2 instance state changes', 'https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-instance-lifecycle.html'),
        ('Caddy. (s.f.).', 'Reverse proxy quick-start', 'https://caddyserver.com/docs/quick-starts/reverse-proxy'),
        ('Centarro. (s.f.).', 'Drupal Commerce documentation', 'https://docs.drupalcommerce.org/'),
        ('Drupal. (s.f.).', 'Installing Drupal', 'https://www.drupal.org/docs/getting-started/installing-drupal'),
        ('Mercado Pago. (s.f.).', 'Tarjetas de prueba', 'https://www.mercadopago.com.co/developers/es/docs/checkout-pro/test-cards'),
        ('n8n. (s.f.-a).', 'Chat Trigger node', 'https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-langchain.chattrigger/'),
        ('n8n. (s.f.-b).', 'Docker Compose', 'https://docs.n8n.io/hosting/installation/server-setups/docker-compose/'),
        ('WhatsApp. (s.f.).', 'Cómo usar la función de chat con un clic', 'https://faq.whatsapp.com/5913398998672934'),
    ] + list(extra)
    for r in sorted(refs, key=lambda x: x[0].lower()):
        d.ref(*r)
