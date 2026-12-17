"""Vuelve del pago como lo haría Stripe y muestra el resultado."""
import http.cookiejar, urllib.request, json, sys, re
d = json.load(open('/tmp/nova_test_sesion.json'))
cj = http.cookiejar.CookieJar()
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
req = urllib.request.Request('http://localhost/checkout/%s/payment/return?payment_intent=%s' % (d['orden'], sys.argv[1]),
                             headers={'Cookie': '; '.join('%s=%s' % tuple(c) for c in d['cookies'])})
r = op.open(req)
html = r.read().decode()
print('retorno ->', r.geturl().replace('http://localhost', ''))
print('gracias:', 'Gracias por tu compra' in html, '| mensajes:', [re.sub('<[^>]+>', '', m).strip()[:120] for m in re.findall(r'(?s)messages__content.{0,300}?</div>', html)][:3])
for p in ['/mis-pedidos', '/mis-pedidos/' + d['orden']]:
    r = op.open(urllib.request.Request('http://localhost' + p, headers={'Cookie': '; '.join('%s=%s' % tuple(c) for c in d['cookies'])}))
    h = r.read().decode()
    print(p, r.status, re.findall(r'nc-estado--\w+[^>]*>([^<]+)<', h)[:3], re.findall(r'Pedido #\d+', h)[:3])
