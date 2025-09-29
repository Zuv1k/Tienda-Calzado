from myapp.models import Usuari,Cistella

def usuari_defecte(request):
    
    usuari_id = request.session.get('usuari_id')
    if usuari_id:
        try:
            usuari = Usuari.objects.get(pk=usuari_id)
        except Usuari.DoesNotExist:
            usuari = None
    else:
      
        try:
            usuari = Usuari.objects.get(email="kevin@gmail.com")  
            request.session['usuari_id'] = usuari.id_usuari
        except Usuari.DoesNotExist:
            usuari = None

    return {'usuari': usuari}


from .models import Cistella

def item_count(request):
    count = 0
    usuari_id = request.session.get('usuari_id')  
    if usuari_id:
        try:
            cistella = Cistella.objects.get(propietari_id=usuari_id)  
            count = cistella.itemcistella_set.count()
        except Cistella.DoesNotExist:
            pass
    return {'item_count': count}

