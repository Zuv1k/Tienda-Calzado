from django.shortcuts import render, get_object_or_404
from .models import Producte, Categoria, Variant, Estoc,DadesEmpresa, Talla,ItemCistella,Cistella,Usuari, MetodePagament, Enviament,LiniaFactura,Factura,IVA,ContadorFacturas,Favorit
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.utils import timezone
from decimal import Decimal
from django.core.paginator import Paginator
from django.contrib import messages
from django.views.decorators.csrf import csrf_exempt
import re
from datetime import date
import requests
import json
from django.conf import settings
from django.db import transaction
from django.core.mail import EmailMessage


# http://localhost:8080/jasperserver/rest_v2/reports/reports/Factura.pdf?numFactura=3&anyFactura=2025

def toggle_favorit(request):
    if request.method == "POST":
        usuari_id = request.session.get('usuari_id')

        if not usuari_id:
             return redirect('login')

        try:
            usuari = Usuari.objects.get(id=usuari_id)
            producte = Producte.objects.get(id_producte=request.POST.get("producte_id"))
        except (Usuari.DoesNotExist, Producte.DoesNotExist):
             return redirect('login')

        favorit, created = Favorit.objects.get_or_create(usuari=usuari, producte=producte)

        if not created:
            favorit.delete()
            return JsonResponse({'status': 'removed'})
        return JsonResponse({'status': 'added'})
    

def reimprimir_factura(request, id_factura):
    try:
        factura = Factura.objects.get(id_factura=id_factura)
        numFactura, anyFactura = factura.num_factura.split('-')

        # jasper_url = 'http://localhost:8080/jasperserver/rest_v2/reports/reports/factura.pdf'
        response = requests.get(
            settings.JASPER_CONFIG['url'],
            params={'numFactura': numFactura, 'anyFactura': anyFactura},
            auth=(settings.JASPER_CONFIG['user'], settings.JASPER_CONFIG['password'])
        )

        if response.status_code == 200:
            return HttpResponse(
                response.content,
                content_type='application/pdf',
                headers={
                    'Content-Disposition': f'attachment; filename=Factura_{factura.num_factura}.pdf'
                }
            )
        else:
            return HttpResponse("Error al generar la factura", status=500)
    except Factura.DoesNotExist:
        return HttpResponse("Factura no encontrada", status=404)

def historial_comandes(request):
    usuari_id = request.session.get('usuari_id')

    if not usuari_id:
        return redirect('login')

    usuari = get_object_or_404(Usuari, id_usuari=usuari_id)
    nif = usuari.NIF

    factures = Factura.objects.filter(nif_client=nif).order_by('-data_factura')

    for factura in factures:
        try:
            numFactura, anyFactura = factura.num_factura.split('-')
        except ValueError:
            numFactura, anyFactura = '', ''
        factura.numFactura = numFactura
        factura.anyFactura = anyFactura

    return render(request, 'botiga/historial_comandes.html', {
        'factures': factures,
        'nom_usuari': usuari.nom
    })



def vaciar_cistella(request):
    usuari_id = request.session.get('usuari_id')
    
    if not usuari_id:
        messages.error(request, "Debes iniciar sesión para vaciar la cesta.")
        return redirect('login')

    cistella = get_object_or_404(Cistella, propietari=usuari_id)
    items = ItemCistella.objects.filter(cistella=cistella)


    for item in items:
        item.estoc.quantitat += item.quantitat  
        item.estoc.save()
        item.delete()

    messages.success(request, "Cesta vaciada correctamente.")
    return redirect('veure_cistella')

def generar_num_factura():
    """Genera un número de factura basado en el año y un contador"""
    any_actual = date.today().year
    contador, created = ContadorFacturas.objects.get_or_create(any=any_actual, defaults={'numero': 1})
    if not created:
        contador.numero += 1
        contador.save()
    return f"{contador.numero}-{any_actual}"

def pago_exito(request, id_factura):
    try:
        factura = Factura.objects.get(id_factura=id_factura)
        lineas_factura = LiniaFactura.objects.filter(factura=factura)

        
        num_factura_str = factura.num_factura  
        numFactura, anyFactura = num_factura_str.split('-')

        jasper_url = settings.JASPER_CONFIG['url']
        jasper_user = settings.JASPER_CONFIG['user']
        jasper_pass = settings.JASPER_CONFIG['password']
        params = {
            'numFactura': numFactura,
            'anyFactura': anyFactura,
        }

        response = requests.get(jasper_url, params=params, auth=(jasper_user, jasper_pass))

        if response.status_code == 200:
            pdf_content = response.content
            usuari_id = request.session.get('usuari_id')
            if not usuari_id:
                return redirect('login')
            usuari = get_object_or_404(Usuari, id_usuari=usuari_id)


            email = EmailMessage(
                  subject=f"Factura {num_factura_str} - Botiga Moreno",
                    body="""  
                Benvolgut/da client/a,

                Gràcies per la seva compra a Botiga Moreno.

                Adjunt trobarà la factura corresponent a la seva compra recent. Si té alguna pregunta o necessita assistència, no dubti a contactar-nos.

                Moltes gràcies per confiar en nosaltres.

                Atentament,
                L'equip de Botiga Moreno

                *Si us plau, no respongui a aquest correu electrònic. Si necessita més informació, pot contactar-nos al nostre servei d'atenció al client.*
                    """,
                from_email=settings.EMAIL_HOST_USER,
                to=['kmoreno@milaifontanals.org',usuari.email],  #aqui va el mail del usario que esta loginado, pero para poder testear añado uno para ver el contenido
            )
            email.attach(f"Factura_{num_factura_str}.pdf", pdf_content, "application/pdf")
            email.send()

        else:
            messages.warning(request, "No se pudo generar el PDF de la factura.")
        
        return render(request, 'botiga/pago_exito.html', {'factura': factura, 'lineas': lineas_factura})
    except Factura.DoesNotExist:
        messages.error(request, "No se encontró la factura.")
        return redirect('product-list') 

@csrf_exempt
def procesar_pago(request):
    if request.method != "POST":
        return JsonResponse({"success": False, "error": "Método no permitido"}, status=405)

    try:
      
        usuari_id = request.session.get('usuari_id')
        if not usuari_id:
            messages.error(request, "Debes iniciar sesión.")
            return redirect('login')

        usuari = get_object_or_404(Usuari, pk=usuari_id)
        cistella = get_object_or_404(Cistella, propietari=usuari)

        items_cistella = ItemCistella.objects.filter(cistella=cistella)
        if not items_cistella.exists():
            messages.error(request, "La cesta está vacía.")
            return redirect('veure_cistella')  

        num_factura = generar_num_factura()
        empresa = DadesEmpresa.objects.filter(nom="Botiga Moreno").first()
        with transaction.atomic():
           
            factura = Factura.objects.create(
                num_factura=num_factura,
                data_factura=date.today(),
                noms_client=usuari.nom,
                nif_client=usuari.NIF,
                adre_client=usuari.adre,
                localitat_client=usuari.localitat,
                codi_postal_C=usuari.codiPostal,
                nom_empresa=empresa.nom,
                nif_empr=empresa.nif,
                codPos_empr=empresa.codiPostial,
                adre_empr=empresa.adre,
                localitat_empr=empresa.localitat,
                telefon_empr=empresa.telefon,
                baseImp=0,
                total_iva=0,
                total_factura=0,
                metodePaga=cistella.metodePagament.id_metode if cistella.metodePagament else None,
                metodeEnvit=cistella.metodeEnviament.id_envio if cistella.metodeEnviament else None,
                importEnvit=cistella.metodeEnviament.import_envio if cistella.metodeEnviament else 0,
            )

           
            base_imp = 0
            total_iva = 0
            total_factura = 0

            for index, item in enumerate(items_cistella, start=1):
                estoc = item.estoc
                producte = estoc.variant.producte
                preu_unitat = Decimal(estoc.variant.preu)  
                iva_percentatge = Decimal(producte.iva.percentatge)
                descompte = Decimal(estoc.variant.descompte or 0)

                preu_final = preu_unitat * (Decimal(1) - (descompte / Decimal(100)))
                import_total = preu_final * Decimal(item.quantitat)
                iva_import = import_total * (iva_percentatge / Decimal(100))
                total_amb_iva = import_total + iva_import

                base_imp += import_total
                total_iva += iva_import
                total_factura += import_total + iva_import

              
                LiniaFactura.objects.create(
                    num_linia=index,
                    factura=factura,
                    preu_unitat=preu_unitat,
                    iva=iva_percentatge,
                    quantitat=item.quantitat,
                    descompte=descompte,
                    producte=producte.nom,
                    preu_final=preu_final,
                    import_total=import_total,
                    total_amb_iva=total_amb_iva,
                    refe_pro=producte,
                    refe_iva=producte.iva,
                    variant=estoc.variant.color,
                    talla=estoc.talla.num
                )

     
            factura.baseImp = base_imp
            factura.total_iva = total_iva
            factura.total_factura = total_factura
            factura.save()

            items_cistella.delete()

        return redirect('pago_exito', id_factura=factura.id_factura)




    except Exception as e:
        messages.error(request, f"Error en el pago: {str(e)}")
        print(f"Error en procesar_pago: {e}") 
        return redirect('veure_cistella')  


def finalitzar_compra(request):

    usuari_id = request.session.get('usuari_id')
    if not usuari_id:
        return redirect('login')

    try:
        usuari = Usuari.objects.get(pk=usuari_id)
        cistella = Cistella.objects.get(propietari=usuari)
    except (Usuari.DoesNotExist, Cistella.DoesNotExist):
        messages.error(request, "No s'ha trobat la informació de l'usuari o la cistella.")
        return redirect('login')

    total_pagar = Decimal("0.00")
    items_info = []

    for item in cistella.itemcistella_set.all():
        preu_original = Decimal(item.estoc.variant.preu) 
        descompte = item.estoc.variant.descompte if item.estoc.variant.descompte is not None else Decimal("0")  
        iva = item.estoc.variant.producte.iva.percentatge if item.estoc.variant.producte.iva.percentatge is not None else Decimal("0")  

        preu_descompte = preu_original * (Decimal("1") - descompte / Decimal("100"))

        preu_final = preu_descompte * (Decimal("1") + iva / Decimal("100"))

        subtotal_item = preu_final * Decimal(item.quantitat)

        total_pagar += subtotal_item

        items_info.append({
            "nom": item.estoc.variant.producte.nom,
            "quantitat": item.quantitat,
            "preu_unitari": round(preu_original, 2),
            "preu_final_unitari": round(preu_final, 2),
            "subtotal": round(subtotal_item, 2),
            "iva": round(iva),  
            "descompte": round(descompte)  
        })

    cost_enviament = Decimal(cistella.metodeEnviament.import_total) if cistella.metodeEnviament else Decimal('0')
    total_pagar += cost_enviament

    return render(request, "botiga/finalitzar_compra.html", {
        "usuari": usuari,
        "cistella": cistella,
        "items_info": items_info,
        "total_pagar": round(total_pagar, 2),
        "cost_enviament": round(cost_enviament, 2),
    })


def user_login(request):
    if request.method == "POST":
        email = request.POST['username']  
        password = request.POST['password']

        try:
            usuari = Usuari.objects.get(email=email)
            if usuari.password == password: 
           
                request.session['usuari_id'] = usuari.id_usuari  
                return redirect('product-list')   
        except Usuari.DoesNotExist:
            pass  

    return redirect('product-list') 

def user_logout(request):
    request.session.flush()  
    return redirect('product-list') 

def eliminar_item_cistella(request, item_id):
    item = get_object_or_404(ItemCistella, id_itemCistella=item_id, cistella__propietari=request.session['usuari_id'])

    item.estoc.quantitat += item.quantitat
    item.estoc.save()

    item.delete()
    return redirect('veure_cistella')

def afegir_a_cistella(request):
    if request.method == 'POST':
        talla_id = request.POST.get('talla_id')
        quantitat = int(request.POST.get('quantitat'))
        variant_id = request.POST.get('variant_id')

        estoc_obj = get_object_or_404(Estoc, variant_id=variant_id, talla_id=talla_id)

        if estoc_obj.quantitat < quantitat:         
            return redirect('variant_detail', variant_id=variant_id)

        usuari = Usuari.objects.get(pk=request.session['usuari_id'])
        
        cistella, _ = Cistella.objects.get_or_create(
            propietari=usuari,
            defaults={'time_stamp': timezone.now().date(), 'metodePagament_id': 1, 'metodeEnviament_id': 1}
        )
       
        cistella.eliminar_items_expirats(hores=24)


        item_exist = ItemCistella.objects.filter(cistella=cistella, estoc=estoc_obj).first()

        if item_exist:
          
            item_exist.quantitat += quantitat
            item_exist.save()
        else:
            
            ItemCistella.objects.create(
                cistella=cistella,
                estoc=estoc_obj,
                quantitat=quantitat
            )

        estoc_obj.quantitat -= quantitat
        estoc_obj.save()

        return redirect('product-list') 
    

from decimal import Decimal
def veure_cistella(request):
    try:
        usuari = Usuari.objects.get(pk=request.session['usuari_id'])
        cistella = Cistella.objects.get(propietari=usuari)
        items = ItemCistella.objects.filter(cistella=cistella)
    except Cistella.DoesNotExist:
        items = []
        cistella = None

    total_preu_sense_iva = Decimal('0.00')
    total_iva = Decimal('0.00')

    for item in items:
        preu_base = item.estoc.variant.preu
        descompte = item.estoc.variant.descompte if item.estoc.variant.descompte else Decimal('0.00')
        preu_amb_descompte = preu_base * (Decimal('1.00') - (descompte / Decimal('100.00')))

        iva_percent = item.estoc.variant.producte.iva.percentatge  

        subtotal = preu_amb_descompte * item.quantitat
        iva_total = subtotal * Decimal(iva_percent) / Decimal('100.00')
        total_amb_iva = subtotal + iva_total

        item.iva_percent = iva_percent
        item.iva_amount = iva_total.quantize(Decimal('0.01'))
        item.descompte_percent = descompte
        item.preu_unitari_amb_descompte = preu_amb_descompte.quantize(Decimal('0.01'))
        item.subtotal = subtotal
        item.total_amb_iva = total_amb_iva

        total_preu_sense_iva += subtotal
        total_iva += iva_total


    total_sense_envio = total_preu_sense_iva + total_iva
    enviament_gratis = total_sense_envio >= Decimal(cistella.enviamenteFree) if cistella else False

    metode_envio_gratis = Enviament.objects.filter(import_envio=0).first()  
    
    if enviament_gratis and cistella and metode_envio_gratis:
  
        cistella.metodeEnviament = metode_envio_gratis
        cistella.save()
        import_envio_amb_iva = Decimal('0')
        iva_envio_total = Decimal('0')
    else:
        if cistella and cistella.metodeEnviament:
            import_envio_amb_iva = Decimal(cistella.metodeEnviament.import_total)
            iva_envio_total = import_envio_amb_iva - Decimal(cistella.metodeEnviament.import_envio)
        else:
            import_envio_amb_iva = Decimal('0')
            iva_envio_total = Decimal('0')

    total_pagament = Decimal(cistella.metodePagament.import_metode) if cistella and cistella.metodePagament else Decimal('0.00')
    total_final = total_sense_envio + import_envio_amb_iva + total_pagament

    metodes_pagament = MetodePagament.objects.all()
    metodes_enviament = Enviament.objects.all()

    return render(request, 'botiga/veure_cistella.html', {
        'items': items,
        'total_preu_sense_iva': total_preu_sense_iva,
        'total_iva': total_iva,
        'total_pagament': total_pagament,
        'import_envio_amb_iva': import_envio_amb_iva,
        'iva_envio_total': iva_envio_total,
        'total_final': total_final,
        'metodes_pagament': metodes_pagament,
        'metodes_enviament': metodes_enviament,
        'cistella': cistella,
        'enviament_gratis': enviament_gratis,  
        'llindar_envio_gratis': cistella.enviamenteFree if cistella else 250,  
    })
def actualitzar_quantitat(request, item_id):
    item = get_object_or_404(ItemCistella, id_itemCistella=item_id)
    estoc = item.estoc  

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "increase":
            if estoc.quantitat > 0: 
                item.quantitat += 1
                item.save()
                estoc.quantitat -= 1  
                estoc.save()
            else:
                messages.warning(request, "No hi ha més unitats disponibles en stock.")

        elif action == "decrease":
            if item.quantitat > 1:
                item.quantitat -= 1
                item.save()
                estoc.quantitat += 1  
                estoc.save()
            else:
                messages.warning(request, "La quantitat mínima és 1.")

    return redirect('veure_cistella')



def afegir_stock(request):
    if request.method == 'POST':
        talla_id = request.POST.get('talla_id')
        variant_id = request.POST.get('variant_id')

        if not talla_id or not variant_id:
            messages.error(request, "Els identificadors de talla i variant són necessaris.")
            return redirect(request.META.get('HTTP_REFERER', 'veure_producte'))

        try:
          
            estoc_obj = Estoc.objects.get(talla_id=talla_id, variant_id=variant_id)
        except Estoc.DoesNotExist:
            messages.error(request, "No s'ha trobat estoc per aquesta talla i variant.")
            return redirect(request.META.get('HTTP_REFERER', 'veure_producte'))

        estoc_obj.quantitat += 10
        estoc_obj.save()

        messages.success(request, f"S'han afegit 10 unitats al estoc de la talla {estoc_obj.talla.num} i variant {estoc_obj.variant.color}.")
        return redirect(request.META.get('HTTP_REFERER', 'veure_producte'))


def get_stock(request):
    talla_id = request.GET.get('talla_id')
    variant_id = request.GET.get('variant_id')

    if talla_id and variant_id:
        try:
            estoc = Estoc.objects.get(talla_id=talla_id, variant_id=variant_id)
            return JsonResponse({
                'success': True,
                'stock': estoc.quantitat,
                'estoc_id': estoc.id_estoc  
            })
        except Estoc.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'No hi ha estoc per aquesta combinació'})
    return JsonResponse({'success': False, 'error': 'Paràmetres invàlids'})

def variant_detail(request, variant_id):
    variant = get_object_or_404(Variant, pk=variant_id)
    producte = variant.producte
    fotos = variant.fotos.all()
    estoc = variant.estoc_set.all()

    if variant.descompte and variant.descompte > 0:
        descompte_decimal = Decimal(variant.descompte) / Decimal(100)
        preu_descompte = round(variant.preu * (Decimal(1) - descompte_decimal), 2)
    else:
        preu_descompte = None

    altres_variants = Variant.objects.filter(producte=producte).exclude(pk=variant_id)

    context = {
        'variant': variant,
        'producte': producte,
        'fotos': fotos,
        'preu_descompte': preu_descompte,
        'estoc': estoc,
        'altres_variants': altres_variants, 
    }
    return render(request, 'botiga/variant_detail.html', context)

from django.views.decorators.http import require_POST

@require_POST
def actualitzar_metodes(request):
    usuari = Usuari.objects.get(pk=request.session['usuari_id'])
    cistella = Cistella.objects.get(propietari=usuari)

    total = sum(item.estoc.variant.preu * item.quantitat for item in cistella.itemcistella_set.all())
    enviament_gratis = total >= cistella.enviamenteFree
    
    if not enviament_gratis:
        metode_enviament_id = request.POST.get('metode_enviament')
        if metode_enviament_id:
            cistella.metodeEnviament_id = metode_enviament_id
    
    metode_pagament_id = request.POST.get('metode_pagament')
    if metode_pagament_id:
        cistella.metodePagament_id = metode_pagament_id
    
    cistella.save()
    return redirect('veure_cistella')

# def img_variants(request):
#     variant = Variant.object.filter(id_variant=resquest.POST(id))

# Función para obtener todas las subcategorías (hijos, nietos, etc.) de una categoría
def obtener_stock(request, variant_id):
    try:
        variant = Variant.objects.get(id_variant=variant_id)
        stock = sum(estoc.quantitat for estoc in variant.estoc_set.all())
        return JsonResponse({"stock": stock})
    except Variant.DoesNotExist:
        return JsonResponse({"error": "Variant not found"}, status=404)

    
def obtener_subcategorias(categoria):
    subcategorias = Categoria.objects.filter(subcategories=categoria)
    subcategorias_incluidas = set(subcategorias)
    
    for subcat in subcategorias:
        subcategorias_incluidas.update(obtener_subcategorias(subcat))
    
    return subcategorias_incluidas

def product_list(request):
    categoria_id = request.GET.get('categoria', None)
    nom = request.GET.get('nom', '')
    preu_min = request.GET.get('preu_min', 0)
    preu_max = request.GET.get('preu_max', 1200)
    talla = request.GET.get('talla', None)
    per_page = request.GET.get('per_page', 12) 

    try:
        per_page = int(per_page)
    except ValueError:
        per_page = 12

    productes = Producte.objects.all()

    breadcrumb = []
    categoria_actual = None

    if categoria_id:
        categoria_actual = get_object_or_404(Categoria, id_categoria=categoria_id)
        
        subcategorias_incluidas = obtener_subcategorias(categoria_actual)

        productes = productes.filter(categories__in=[categoria_actual] + list(subcategorias_incluidas))
        
        breadcrumb = categoria_actual.get_breadcrumb()

    if nom:
        productes = productes.filter(nom__icontains=nom)

    if preu_min is not None and preu_max is not None:
        try:
            preu_min = float(preu_min)
            preu_max = float(preu_max)
            productes = productes.filter(variant__preu__gte=preu_min, variant__preu__lte=preu_max).distinct()
        except ValueError:
            pass  

    if talla:
        productes = productes.filter(variant__estoc__talla__num=talla).distinct()

    for producte in productes:
        for variant in producte.variant_set.all():
            variant.stock_total = sum(estoc.quantitat for estoc in variant.estoc_set.all())

    paginator = Paginator(productes, per_page)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    if categoria_actual:

        subcategorias = categoria_actual.subcategories_set.all()
    else:
    
        subcategorias = Categoria.objects.filter(subcategories=None)

    return render(request, 'botiga/product_list.html', {
        'page_obj': page_obj,
        'subcategorias': subcategorias,
        'categoria_actual': categoria_actual,
        'breadcrumb': breadcrumb,
        'per_page': per_page 
    })
