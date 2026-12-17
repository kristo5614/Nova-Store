import sys
p = sys.argv[1]
s = open(p, encoding='utf-8').read()
viejo = '<span class="nova-disponible">En stock</span>'
nuevo = ('<span class="nova-disponible nova-stock-cat{{ producto.stock <= 3 ? \' nova-stock-cat--pocas\' }}">'
         '{% if producto.stock == 1 %}¡Última unidad!{% elseif producto.stock <= 3 %}¡Últimas {{ producto.stock }} unidades!'
         '{% else %}{{ producto.stock }} disponibles{% endif %}</span>')
if viejo in s:
    s = s.replace(viejo, nuevo)
    open(p, 'w', encoding='utf-8').write(s)
    print('catalogo: parcheado')
else:
    print('catalogo: sin cambios')
