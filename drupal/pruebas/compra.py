"""Compra de prueba de punta a punta en Nova Store (servidor local)."""
import http.cookiejar, urllib.request, urllib.parse, re, sys, json
from html.parser import HTMLParser

BASE = 'http://localhost'
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))

def get(path):
    r = op.open(BASE + path)
    return r.geturl().replace(BASE, ''), r.read().decode('utf-8', 'replace')

def post(path, data):
    r = op.open(BASE + path, urllib.parse.urlencode(data, doseq=True).encode())
    return r.geturl().replace(BASE, ''), r.read().decode('utf-8', 'replace')

class Forms(HTMLParser):
    def __init__(self):
        super().__init__(); self.forms = []; self.cur = None; self.sel = None
    def handle_starttag(self, t, a):
        a = dict(a)
        if t == 'form':
            self.cur = {'action': a.get('action', ''), 'id': a.get('id', ''), 'fields': {}, 'buttons': []}
            self.forms.append(self.cur)
        elif self.cur is None:
            return
        elif t == 'input':
            n = a.get('name'); ty = a.get('type', 'text')
            if not n: return
            if ty == 'submit': self.cur['buttons'].append((n, a.get('value', '')))
            elif ty in ('checkbox', 'radio'):
                if 'checked' in a: self.cur['fields'][n] = a.get('value', 'on')
            else: self.cur['fields'][n] = a.get('value', '')
        elif t == 'select':
            self.sel = a.get('name')
        elif t == 'option' and self.sel and 'selected' in a:
            self.cur['fields'][self.sel] = a.get('value', '')
        elif t == 'button' and a.get('name'):
            self.cur['buttons'].append((a['name'], a.get('value', '')))
    def handle_endtag(self, t):
        if t == 'form': self.cur = None
        if t == 'select': self.sel = None

def form(html, contiene):
    p = Forms(); p.feed(html)
    for f in p.forms:
        if contiene in f['id'] or contiene in f['action']:
            return f
    raise SystemExit('No encontré el formulario ' + contiene + ' en ' + str([f['id'] for f in p.forms]))

def enviar(path_actual, html, contiene, extra=None, boton=None):
    f = form(html, contiene)
    data = dict(f['fields']); data.update(extra or {})
    if boton is None and f['buttons']: boton = next((x for x in f['buttons'] if x[0] == 'op'), f['buttons'][0])
    elif isinstance(boton, str): boton = next(b for b in f['buttons'] if boton in b[1])
    if boton: data[boton[0]] = boton[1]
    accion = urllib.parse.urljoin(path_actual, f['action']) if f['action'] else path_actual
    return post(accion, data)

def errores(html):
    return re.findall(r'(?s)role="alert".{0,400}?</div>', html)[:3]

cmd = sys.argv[1]
usuario, correo, clave, nid = sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]

# 1) Crear cuenta (formulario público /user/register).
url, html = get('/user/register')
url, html = enviar(url, html, 'user-register-form', {'mail': correo, 'name': usuario, 'pass[pass1]': clave, 'pass[pass2]': clave})
print('registro ->', url, 'errores:', [re.sub('<[^>]+>', ' ', e)[:150] for e in errores(html)])
if 'mis-pedidos' not in url:
    url, html = get('/user/login')
    url, html = enviar(url, html, 'user-login-form', {'name': usuario, 'pass': clave})
    print('login ->', url)

# 2) Agregar 1 unidad al carrito.
url, html = get('/comprar/' + nid)
url, html = enviar(url, html, 'nova-agregar-al-carrito', {'cantidad': '1'})
print('carrito ->', url)

# 3) Checkout.
url, html = get('/checkout')
print('checkout ->', url)
for paso in range(4):
    if '/review' in url:
        url, html = enviar(url, html, 'commerce-checkout-flow', boton=None)
    elif '/order_information' in url:
        url, html = enviar(url, html, 'commerce-checkout-flow')
    else:
        break
    print('  paso ->', url, [re.sub('<[^>]+>', ' ', e)[:200] for e in errores(html)])
orden = ''
m = re.search(r'/stripe/pagar/(\d+)', url)
if m:
    orden = m.group(1)
    print('pagina de pago ->', url.split('?')[0], '| menciona Stripe:', 'Stripe' in re.sub(r'(?s)<script.*?</script>', '', html).replace('js.stripe.com', ''))
elif '/payment' in url:
    f = form(html, 'commerce-checkout-flow')
    m = re.search(r'/stripe/pagar/(\d+)', f['action'])
    if m:
        orden = m.group(1)
        url, html = get('/stripe/pagar/' + orden + '?t=' + urllib.parse.quote(f['fields'].get('t', '')))
        print('pagina de pago ->', url.split('?')[0], 'boton Pagar:', 'ns-pagar' in html, '| menciona Stripe:', 'Stripe' in re.sub(r'<script.*?</script>', '', html, flags=re.S).replace('js.stripe.com', ''))
print('pasarela ->', url.split('?')[0])
json.dump({'orden': orden, 'cookies': [(c.name, c.value) for c in cj]}, open('/tmp/nova_test_sesion.json', 'w'))
print('ORDEN', orden)
