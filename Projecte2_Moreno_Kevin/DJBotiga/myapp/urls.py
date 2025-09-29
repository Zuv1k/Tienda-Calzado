from django.urls import path
from .views import reimprimir_factura,historial_comandes,toggle_favorit,vaciar_cistella,pago_exito,procesar_pago,finalitzar_compra,actualitzar_quantitat,user_login,user_logout,product_list,obtener_stock,variant_detail,get_stock,afegir_a_cistella,veure_cistella,eliminar_item_cistella,actualitzar_metodes,afegir_stock
urlpatterns = [
    path('', product_list, name='product-list'),
    path('obtener_stock/<int:variant_id>/', obtener_stock, name='obtener-stock'),
    path('variant/<int:variant_id>/', variant_detail, name='variant_detail'),
    path('get-stock/', get_stock, name='get_stock'),
    path('afegir-a-cistella/', afegir_a_cistella, name='afegir_a_cistella'),
    path('cistella/', veure_cistella, name='veure_cistella'),
    path('cistella/eliminar/<int:item_id>/', eliminar_item_cistella, name='eliminar_item_cistella'),
    path('actualitzar_metodes/', actualitzar_metodes, name='actualitzar_metodes'),
    path('actualitzar-quantitat/<int:item_id>/', actualitzar_quantitat, name='actualitzar_quantitat'),
    path('afegir-stock/', afegir_stock, name='afegir_stock'),
    path('login/', user_login, name='login'),
    path('logout/', user_logout, name='logout'),
    path('finalitzar_compra/', finalitzar_compra, name='finalitzar_compra'),
    path('procesar_pago/', procesar_pago, name='procesar_pago'),  
    path('pago_exito/<int:id_factura>/', pago_exito, name='pago_exito'),
    path('vaciar_cistella/', vaciar_cistella, name='vaciar_cistella'),
    path('toggle-favorit/', toggle_favorit, name='toggle_favorit'),
    path('historial-comandes/', historial_comandes, name='historial_comandes'),
    path('reimprimir-factura/<int:id_factura>/', reimprimir_factura, name='reimprimir_factura'),






]
