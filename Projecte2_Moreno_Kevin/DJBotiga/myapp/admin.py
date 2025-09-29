from django.contrib import admin

from .models import (IVA, Categoria, Producte, Variant, Talla, Estoc,
                     Usuari, Factura, LiniaFactura, MetodePagament,
                     Enviament, DadesEmpresa, Cistella, ItemCistella, ContadorFacturas)

admin.site.register(IVA)
admin.site.register(Categoria)
admin.site.register(Producte)
admin.site.register(Variant)
admin.site.register(Talla)
admin.site.register(Estoc)
admin.site.register(Usuari)
admin.site.register(Factura)
admin.site.register(LiniaFactura)
admin.site.register(MetodePagament)
admin.site.register(Enviament)
admin.site.register(DadesEmpresa)
admin.site.register(Cistella)
admin.site.register(ItemCistella)
admin.site.register(ContadorFacturas)