from django.db import models
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

class IVA(models.Model):
    tipus = models.AutoField(primary_key=True)
    percentatge = models.IntegerField()
    nom = models.CharField(max_length=255)

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(percentatge__gte=0, percentatge__lte=100), name='iva_percentatge_range')
        ]
    def __str__(self):
        return f"{self.nom} ({self.percentatge}%)"

class Categoria(models.Model):
    id_categoria = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=255)
    subcategories = models.ForeignKey(
        'self', null=True, blank=True, on_delete=models.SET_NULL, related_name='subcategories_set'
    )

    def __str__(self):
        return self.nom

    def get_breadcrumb(self):
        """Devuelve una lista con el camino de la categoría hasta la raíz."""
        categories = []
        cat = self
        while cat:
            categories.append(cat)
            cat = cat.subcategories
        return reversed(categories)

    def get_all_subcategories(self):
        """Retorna todas las subcategorías de manera recursiva."""
        subcats = list(self.subcategories_set.all())
        for subcat in self.subcategories_set.all():
            subcats.extend(subcat.get_all_subcategories())

        return subcats


class Producte(models.Model):
    id_producte = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=255)
    descripcio = models.TextField(null=True, blank=True)
    iva = models.ForeignKey(IVA, on_delete=models.CASCADE)
    categories = models.ManyToManyField(Categoria, through='CategoriaProducte')

    def __str__(self):
        return self.nom

class CategoriaProducte(models.Model):
    producte = models.ForeignKey(Producte, on_delete=models.CASCADE)
    categoria = models.ForeignKey(Categoria, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('producte', 'categoria')  

    def __str__(self):
        return f"{self.producte.nom} - {self.categoria.nom}"

class Variant(models.Model):
    id_variant = models.AutoField(primary_key=True)
    color = models.CharField(max_length=50)
    preu = models.DecimalField(max_digits=10, decimal_places=2)
    descompte = models.IntegerField(null=True, blank=True)
    producte = models.ForeignKey(Producte, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(preu__gt=0), name='variant_preu_positiu'),
            models.CheckConstraint(check=models.Q(descompte__gte=0, descompte__lte=100), name='variant_descompte_range')
        ]
    
    def __str__(self):
        return f"{self.producte.nom} - {self.color} - {self.preu}€"
    
def variant_image_upload_path(instance, filename):
    return f"variant/{instance.variant.id_variant}/{filename}"


class FotoVariant(models.Model):
    variant = models.ForeignKey('Variant', related_name='fotos', on_delete=models.CASCADE)
    imatge = models.ImageField(upload_to=variant_image_upload_path)
    ordre = models.PositiveIntegerField(default=0)

class Talla(models.Model):
    id_talla = models.AutoField(primary_key=True)
    num = models.IntegerField(unique=True)

    def __str__(self):
        return f"Talla {self.num}"

class Estoc(models.Model):
    id_estoc = models.AutoField(primary_key=True)
    variant = models.ForeignKey(Variant, on_delete=models.CASCADE)
    talla = models.ForeignKey(Talla, on_delete=models.CASCADE)
    quantitat = models.IntegerField()

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(quantitat__gte=0), name='estoc_quantitat_positiva')
        ]
    
    def __str__(self):
        return f"{self.variant.producte.nom} - {self.variant.color} - Talla {self.talla.num} - {self.quantitat} unitats"
    
    @property
    def quantitat_disponible(self):
        return self.quantitat  



class Usuari(models.Model):
    id_usuari = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)
    adre = models.CharField(max_length=255)
    localitat = models.CharField(max_length=255)
    codiPostal = models.IntegerField()
    NIF = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.nom

class Factura(models.Model):
    id_factura = models.AutoField(primary_key=True)
    num_factura = models.CharField(max_length=50, unique=True)
    data_factura = models.DateField()
    noms_client = models.CharField(max_length=255)
    nif_client = models.CharField(max_length=20)
    adre_client = models.CharField(max_length=255)
    localitat_client = models.CharField(max_length=255)
    codi_postal_C = models.IntegerField()
    nom_empresa = models.CharField(max_length=255)
    nif_empr = models.CharField(max_length=20)
    codPos_empr = models.IntegerField()
    adre_empr = models.CharField(max_length=255)
    telefon_empr = models.CharField(max_length=255)
    localitat_empr = models.CharField(max_length=255)
    baseImp = models.DecimalField(max_digits=10, decimal_places=2)
    total_iva = models.DecimalField(max_digits=10, decimal_places=2)
    total_factura = models.DecimalField(max_digits=10, decimal_places=2)
    logo = models.TextField(null=True, blank=True)
    metodePaga = models.IntegerField()
    metodeEnvit = models.IntegerField()
    importEnvit = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(baseImp__gte=0, total_factura__gte=0, importEnvit__gte=0), name='factura_valors_positius')
        ]

    def __str__(self):
        return f"Factura {self.num_factura} - {self.noms_client}"

class LiniaFactura(models.Model):
    id_linea = models.AutoField(primary_key=True)
    num_linia = models.IntegerField()
    factura = models.ForeignKey(Factura, on_delete=models.CASCADE)
    preu_unitat = models.DecimalField(max_digits=10, decimal_places=2)
    iva = models.IntegerField()
    quantitat = models.IntegerField()
    descompte = models.IntegerField(null=True, blank=True)
    producte = models.CharField(max_length=255)
    variant = models.CharField(max_length=255, default="Desconocido")
    talla = models.IntegerField(default=0)
    preu_final = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    import_total = models.DecimalField(max_digits=10, decimal_places=2)
    total_amb_iva = models.DecimalField(max_digits=10, decimal_places=2)
    refe_pro = models.ForeignKey(Producte, on_delete=models.CASCADE)
    refe_iva = models.ForeignKey(IVA, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(quantitat__gte=0, preu_unitat__gte=0), name='linia_factura_valors_positius'),
            models.CheckConstraint(check=models.Q(descompte__gte=0, descompte__lte=100), name='linia_factura_descompte_range')
        ]

    def __str__(self):
        return f"Factura {self.factura.num_factura} - {self.producte} ({self.quantitat} unitats)"

class MetodePagament(models.Model):
    id_metode = models.AutoField(primary_key=True)
    nom_pagament = models.CharField(max_length=255, default="Desconocido")
    import_metode = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Pagament {self.id_metode} - {self.import_metode}€"

class Enviament(models.Model):
    id_envio = models.AutoField(primary_key=True)
    nom_envi= models.CharField(max_length=255, default="Desconocido")
    import_envio = models.DecimalField(max_digits=10, decimal_places=2)
    iva_enviament = models.IntegerField(default=21)

    @property
    def import_total(self):
        return self.import_envio * (Decimal('1') + Decimal(self.iva_enviament) / Decimal('100'))
    

    def __str__(self):
        return f"Enviament {self.id_envio} - {self.import_envio}€"

class DadesEmpresa(models.Model):
    id_empresa = models.AutoField(primary_key=True)
    nom = models.CharField(max_length=255)
    adre = models.CharField(max_length=255)
    localitat = models.CharField(max_length=255)
    codiPostial = models.IntegerField()
    telefon = models.CharField(max_length=20)
    email = models.EmailField()
    nif = models.CharField(max_length=20, unique=True)
    logo = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.nom

class Cistella(models.Model):
    id_cistella = models.AutoField(primary_key=True)
    propietari = models.OneToOneField(Usuari, on_delete=models.CASCADE)
    time_stamp = models.DateField()
    metodePagament = models.ForeignKey(MetodePagament, on_delete=models.CASCADE)
    metodeEnviament = models.ForeignKey(Enviament, on_delete=models.CASCADE)
    enviamenteFree = models.IntegerField(default=250)

    def eliminar_items_expirats(self, hores=24):
        expiracio = timezone.now() - timedelta(hours=hores)
        items_expirats = self.itemcistella_set.filter(data_afegit__lt=expiracio)

        for item in items_expirats:
            item.estoc.quantitat += item.quantitat
            item.estoc.save()
            item.delete()

    def __str__(self):
        return f"Cistella de {self.propietari.nom} - {self.time_stamp}"

class ItemCistella(models.Model):
    id_itemCistella = models.AutoField(primary_key=True)
    quantitat = models.IntegerField()
    estoc = models.ForeignKey(Estoc, on_delete=models.CASCADE)
    cistella = models.ForeignKey(Cistella, on_delete=models.CASCADE)
    data_afegit = models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints = [
            models.CheckConstraint(check=models.Q(quantitat__gte=0), name='item_cistella_quantitat_positiva')
        ]
  
    def __str__(self):
        return f"Item {self.estoc.variant.producte.nom} - {self.quantitat} unitats"

class ContadorFacturas(models.Model):
    numero = models.IntegerField()
    any = models.IntegerField()

    class Meta:
        unique_together = ('numero', 'any')

    def __str__(self):
        return f"{self.numero}/{self.any}"
    

class Favorit(models.Model):
    usuari = models.ForeignKey(Usuari, on_delete=models.CASCADE)
    producte = models.ForeignKey('Producte', on_delete=models.CASCADE)

    class Meta:
        unique_together = ('usuari', 'producte') 
