from django.core.management.base import BaseCommand
from myapp.models import MetodePagament,Enviament,IVA, DadesEmpresa,Categoria, Producte, FotoVariant,CategoriaProducte, Variant, Talla, Estoc, Usuari, Factura, LiniaFactura, MetodePagament, Enviament, DadesEmpresa, Cistella, ItemCistella, ContadorFacturas
import random
import os


class Command(BaseCommand):
    help = "Populate the database with initial data"

    BASE_PATH = "variants"

    def assign_images_to_variant(self, variant, producte_id):
        folder_name = f"p{producte_id.id_producte}{variant.color.lower()}"
        folder_path = os.path.join(self.BASE_PATH, folder_name)

        if os.path.exists(os.path.join("media", folder_path)):
            image_files = os.listdir(os.path.join("media", folder_path))
            for index, img in enumerate(image_files):
                FotoVariant.objects.create(
                    variant=variant,
                    imatge=os.path.join(folder_path, img),
                    ordre=index
                )
                

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding database...")
        ...

        # Crear IVAs
        iva1 = IVA.objects.create(percentatge=21, nom="IVA General")
        iva2 = IVA.objects.create(percentatge=10, nom="IVA Reduit")
        iva3= IVA.objects.create(percentatge=4, nom="IVA Superreduit")
        iva4= IVA.objects.create(percentatge=0, nom="IVA Especial")

        # Crear categorías
        categoria1 = Categoria.objects.create(nom="Home")
        categoria2 = Categoria.objects.create(nom="Dona")
        categoria3 = Categoria.objects.create(nom="Infants")

        categoria_deportivo_hombre = Categoria.objects.create(nom="Deportivo", subcategories=categoria1)
        categoria_casual_hombre = Categoria.objects.create(nom="Casual", subcategories=categoria1)

        categoria_deportivo_mujer = Categoria.objects.create(nom="Deportivo", subcategories=categoria2)
        categoria_moda_mujer = Categoria.objects.create(nom="Alpinisme", subcategories=categoria2)

        categoria_deportivo_ninos = Categoria.objects.create(nom="Deportivo", subcategories=categoria3)
        categoria_casual_ninos = Categoria.objects.create(nom="Moda", subcategories=categoria3)

        categoria4 = Categoria.objects.create(nom="Impermeable",subcategories=categoria_deportivo_hombre)
        categoria5 = Categoria.objects.create(nom="Impermeable",subcategories=categoria_moda_mujer)
        categoria6 = Categoria.objects.create(nom="Mocassí",subcategories=categoria_casual_ninos)
        categoria8 = Categoria.objects.create(nom="Running",subcategories=categoria_deportivo_hombre)
        categoria9 = Categoria.objects.create(nom="Futbol",subcategories=categoria_deportivo_hombre)
        categoria10 = Categoria.objects.create(nom="Bota",subcategories=categoria_casual_hombre )
        categoria11 = Categoria.objects.create(nom="Handbol",subcategories=categoria_deportivo_mujer )
        categoria12 = Categoria.objects.create(nom="Baquetbol",subcategories=categoria_deportivo_ninos )
        
        categoria7 = Categoria.objects.create(nom="Neu",subcategories=categoria5)

        # Crear tallas
        talla1 = Talla.objects.create(num=40)
        talla2 = Talla.objects.create(num=42)
        talla3 = Talla.objects.create(num=41)
        talla4 = Talla.objects.create(num=43)
        talla5 = Talla.objects.create(num=44)
        talla6 = Talla.objects.create(num=39)
        talla7 = Talla.objects.create(num=38)

        # Producto 1: Zapatillas Nike Air Max (Home -> Deportivo)
        producte1 = Producte.objects.create(nom="Sabatilles Nike Air Max", iva=iva1,descripcio="<p>Les <b>Air Max</b> t'aporten solidesa i comoditat, el millor de tots dos mons, per als teus entrenaments més exigents.</p>")
        producte1.categories.add(categoria_deportivo_hombre)

        variant1_1 = Variant.objects.create(producte=producte1, color="Negre", preu=129.99, descompte=10)
        variant1_2 = Variant.objects.create(producte=producte1, color="Blanc", preu=139.99, descompte=None)
        self.assign_images_to_variant(variant1_1, variant1_1.producte)
        self.assign_images_to_variant(variant1_2, variant1_2.producte)

        # Producto 2: Zapatillas Adidas Ultraboost (Home -> Deportivo)
        producte2 = Producte.objects.create(nom="Sabatilles Adidas Ultraboost", iva=iva2,descripcio="<p>Conquesta noves distàncies i sé més veloç. Aquesta <b>sabatilla de running adidas</b> t'ajuda a aconseguir els teus objectius</p>")
        producte2.categories.add(categoria_deportivo_hombre)

        variant2_1 = Variant.objects.create(producte=producte2, color="Blanc", preu=159.99, descompte=None)
        variant2_2 = Variant.objects.create(producte=producte2, color="Negre", preu=149.99, descompte=15)
        self.assign_images_to_variant(variant2_1, variant2_1.producte)
        self.assign_images_to_variant(variant2_2, variant2_2.producte)

        # Producto 3: Botas Timberland (Home -> Casual)
        producte3 = Producte.objects.create(nom="Botes Timberland", iva=iva3,descripcio="<p><b>Botes Timberland</b>, les millors botes per el dia a dia.</p>")
        producte3.categories.add(categoria_casual_hombre)

        variant3_1 = Variant.objects.create(producte=producte3, color="Marró", preu=179.99, descompte=20)
        variant3_2 = Variant.objects.create(producte=producte3, color="Negre", preu=169.99, descompte=None)
        self.assign_images_to_variant(variant3_1, variant3_1.producte)
        self.assign_images_to_variant(variant3_2, variant3_2.producte)

        # Producto 4: Zapatos de cuero Clarks (Home -> Casual)
        producte4 = Producte.objects.create(nom="Sabates de cuir Clarks", iva=iva1,descripcio="<p><b>Sabates de cuir Clarks </b>, qualitat per defecte.</p>")
        producte4.categories.add(categoria_casual_hombre)

        variant4_1 = Variant.objects.create(producte=producte4, color="Cafè", preu=99.99, descompte=None)
        variant4_2 = Variant.objects.create(producte=producte4, color="Negre", preu=109.99, descompte=10)
        self.assign_images_to_variant(variant4_1, variant4_1.producte)
        self.assign_images_to_variant(variant4_2, variant4_2.producte)


        # Producto 5: Zapatillas Reebok Nano X (Dona -> Deportivo)
        producte5 = Producte.objects.create(nom="Sabatilles Reebok Nano X", iva=iva2, descripcio="<p><b>Sabatilles Reebok Nano X</b>, NUMERO 1 qualitat preu al mercat.</p>")
        producte5.categories.add(categoria_deportivo_mujer)

        variant5_1 = Variant.objects.create(producte=producte5, color="Rosa", preu=119.99, descompte=5)
        variant5_2 = Variant.objects.create(producte=producte5, color="Violeta", preu=129.99, descompte=None)
        self.assign_images_to_variant(variant5_1, variant5_1.producte)
        self.assign_images_to_variant(variant5_2, variant5_2.producte)

        # Producto 6: Zapatillas Asics Gel Kayano (Dona -> Deportivo)
        producte6 = Producte.objects.create(nom="Sabatilles Asics Gel Kayano", iva=iva3 ,descripcio="<p><b>Sabatilles Asics Gel Kayano</b>, boost de velocitat garantit.</p>")
        producte6.categories.add(categoria_deportivo_mujer)

        variant6_1 = Variant.objects.create(producte=producte6, color="Blau", preu=159.99, descompte=None)
        variant6_2 = Variant.objects.create(producte=producte6, color="Negre", preu=169.99, descompte=10)
        self.assign_images_to_variant(variant6_1, variant6_1.producte)
        self.assign_images_to_variant(variant6_2, variant6_2.producte)

        # Producto 7: Sandalias UGG Australia (Dona -> Alpinisme)
        producte7 = Producte.objects.create(nom="Sandàlies UGG Australia", iva=iva1 ,descripcio="<p><b>Sandàlies UGG Australia</b> comoditat i transpiracio garantida.</p>")
        producte7.categories.add(categoria_moda_mujer)

        variant7_1 = Variant.objects.create(producte=producte7, color="Beige", preu=79.99, descompte=15)
        variant7_2 = Variant.objects.create(producte=producte7, color="Marró", preu=89.99, descompte=None)
        self.assign_images_to_variant(variant7_1, variant7_1.producte)
        self.assign_images_to_variant(variant7_2, variant7_2.producte)

        # Producto 8: Zapatillas New Balance 574 (Infants -> Deportivo)
        producte8 = Producte.objects.create(nom="Sabatilles New Balance 574", iva=iva2,descripcio="<p><b>Sabatilles New Balance 574</b> comoditat , moda i salut per defecte.</p>")
        producte8.categories.add(categoria_deportivo_ninos)

        variant8_1 = Variant.objects.create(producte=producte8, color="Verd", preu=69.99, descompte=None)
        variant8_2 = Variant.objects.create(producte=producte8, color="Blau", preu=74.99, descompte=10)
        self.assign_images_to_variant(variant8_1, variant8_1.producte)
        self.assign_images_to_variant(variant8_2, variant8_2.producte)

        # Producto 9: Botines Timberland Niños (Infants -> Casual)
        producte9 = Producte.objects.create(nom="Botins Timberland Nens", iva=iva3,descripcio="<p><b>Botins Timberland Nens</b> perfectes per peus en formació.</p>")
        producte9.categories.add(categoria_casual_ninos)

        variant9_1 = Variant.objects.create(producte=producte9, color="Groc", preu=79.99, descompte=None)
        variant9_2 = Variant.objects.create(producte=producte9, color="Rosa", preu=89.99, descompte=5)
        self.assign_images_to_variant(variant9_1, variant9_1.producte)
        self.assign_images_to_variant(variant9_2, variant9_2.producte)

        # Producto 10: Mocasines Clarks Niños (Infants -> Casual)
        producte10 = Producte.objects.create(nom="Mocasines Clarks Nens", iva=iva1,descripcio="<p><b>Mocasines Clarks Nens</b> elegancia desde el dia 1.</p>")
        producte10.categories.add(categoria_casual_ninos)

        variant10_1 = Variant.objects.create(producte=producte10, color="Caqui", preu=59.99, descompte=None)
        variant10_2 = Variant.objects.create(producte=producte10, color="Negre", preu=64.99, descompte=10)
        self.assign_images_to_variant(variant10_1, variant10_1.producte)
        self.assign_images_to_variant(variant10_2, variant10_2.producte)


        # Crear stock para los productos
        # Zapatillas Nike Air Max
        Estoc.objects.create(variant=variant1_1, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant1_2, talla=talla2, quantitat=20)
        Estoc.objects.create(variant=variant1_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant1_2, talla=talla1, quantitat=20)
        Estoc.objects.create(variant=variant1_1, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant1_2, talla=talla4, quantitat=20)

        # Zapatillas Adidas Ultraboost
        Estoc.objects.create(variant=variant2_1, talla=talla3, quantitat=15)
        Estoc.objects.create(variant=variant2_2, talla=talla4, quantitat=10)
        Estoc.objects.create(variant=variant2_1, talla=talla1, quantitat=15)
        Estoc.objects.create(variant=variant2_2, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant2_1, talla=talla2, quantitat=15)
        Estoc.objects.create(variant=variant2_2, talla=talla1, quantitat=10)

        # Botas Timberland
        Estoc.objects.create(variant=variant3_1, talla=talla5, quantitat=12)
        Estoc.objects.create(variant=variant3_2, talla=talla6, quantitat=8)
        Estoc.objects.create(variant=variant3_1, talla=talla1, quantitat=12)
        Estoc.objects.create(variant=variant3_2, talla=talla2, quantitat=8)
        Estoc.objects.create(variant=variant3_1, talla=talla3, quantitat=12)
        Estoc.objects.create(variant=variant3_2, talla=talla5, quantitat=8)

        # Zapatos de cuero Clarks
        Estoc.objects.create(variant=variant4_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant4_2, talla=talla3, quantitat=5)
        Estoc.objects.create(variant=variant4_1, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant4_2, talla=talla2, quantitat=5)
        Estoc.objects.create(variant=variant4_1, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant4_2, talla=talla1, quantitat=5)

        # Zapatillas Reebok Nano X
        Estoc.objects.create(variant=variant5_1, talla=talla4, quantitat=10)
        Estoc.objects.create(variant=variant5_2, talla=talla5, quantitat=15)
        Estoc.objects.create(variant=variant5_1, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant5_2, talla=talla3, quantitat=15)
        Estoc.objects.create(variant=variant5_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant5_2, talla=talla4, quantitat=15)

        # Zapatillas Asics Gel Kayano
        Estoc.objects.create(variant=variant6_1, talla=talla1, quantitat=20)
        Estoc.objects.create(variant=variant6_2, talla=talla6, quantitat=10)
        Estoc.objects.create(variant=variant6_1, talla=talla2, quantitat=20)
        Estoc.objects.create(variant=variant6_2, talla=talla5, quantitat=10)
        Estoc.objects.create(variant=variant6_1, talla=talla3, quantitat=20)
        Estoc.objects.create(variant=variant6_2, talla=talla4, quantitat=10)

        # Sandalias UGG Australia
        Estoc.objects.create(variant=variant7_1, talla=talla2, quantitat=8)
        Estoc.objects.create(variant=variant7_2, talla=talla3, quantitat=12)
        Estoc.objects.create(variant=variant7_1, talla=talla1, quantitat=8)
        Estoc.objects.create(variant=variant7_2, talla=talla2, quantitat=12)
        Estoc.objects.create(variant=variant7_1, talla=talla4, quantitat=8)
        Estoc.objects.create(variant=variant7_2, talla=talla4, quantitat=12)

        # Zapatillas New Balance 574
        Estoc.objects.create(variant=variant8_1, talla=talla4, quantitat=10)
        Estoc.objects.create(variant=variant8_2, talla=talla5, quantitat=5)
        Estoc.objects.create(variant=variant8_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant8_2, talla=talla2, quantitat=5)
        Estoc.objects.create(variant=variant8_1, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant8_2, talla=talla3, quantitat=5)

        # Botines Timberland Niños
        Estoc.objects.create(variant=variant9_1, talla=talla2, quantitat=8)
        Estoc.objects.create(variant=variant9_2, talla=talla3, quantitat=12)
        Estoc.objects.create(variant=variant9_1, talla=talla1, quantitat=8)
        Estoc.objects.create(variant=variant9_2, talla=talla1, quantitat=12)
        Estoc.objects.create(variant=variant9_1, talla=talla4, quantitat=8)
        Estoc.objects.create(variant=variant9_2, talla=talla5, quantitat=12)

        # Mocasines Clarks Niños
        Estoc.objects.create(variant=variant10_1, talla=talla4, quantitat=6)
        Estoc.objects.create(variant=variant10_2, talla=talla5, quantitat=4)
        Estoc.objects.create(variant=variant10_1, talla=talla6, quantitat=6)
        Estoc.objects.create(variant=variant10_2, talla=talla6, quantitat=4)
        Estoc.objects.create(variant=variant10_1, talla=talla3, quantitat=6)
        Estoc.objects.create(variant=variant10_2, talla=talla3, quantitat=4)
                

        # Producto 1: Zapatillas Impermeables Salomon (Impermeable -> Deportivo Hombre)
        producte11 = Producte.objects.create(nom="Sabatilles Impermeables Salomon", iva=iva1,descripcio="<p><b>Sabatilles Impermeables Salomon</b> corra en les pitjors condicions.</p>")
        producte11.categories.add(categoria4)

        variant11_1 = Variant.objects.create(producte=producte11, color="Negre", preu=139.99, descompte=10)
        variant11_2 = Variant.objects.create(producte=producte11, color="Gris", preu=129.99, descompte=None)
        self.assign_images_to_variant(variant11_1, variant11_1.producte)
        self.assign_images_to_variant(variant11_2, variant11_2.producte)

        # Producto 2: Botines Impermeables The North Face (Impermeable -> Moda Mujer)
        producte12 = Producte.objects.create(nom="Botins Mishansha Impermeables", iva=iva2,descripcio="<p><b>Botins Mishansha Impermeables</b> la elegancia també es sinonim de salut.</p>")
        producte12.categories.add(categoria5)

        variant12_1 = Variant.objects.create(producte=producte12, color="Blau", preu=109.99, descompte=None)
        variant12_2 = Variant.objects.create(producte=producte12, color="Marró", preu=119.99, descompte=15)
        self.assign_images_to_variant(variant12_1, variant12_1.producte)
        self.assign_images_to_variant(variant12_2, variant12_2.producte)

        # Producto 3: Mocasines Timberland Niños (Mocassí -> Casual Niños)
        producte13 = Producte.objects.create(nom="Mocasines Nen Serratge Antifaç", iva=iva3,descripcio="<p><b>Mocasines Nen Serratge Antifaç</b> primer pas a ser mes elegant</p>")
        producte13.categories.add(categoria6)

        variant13_1 = Variant.objects.create(producte=producte13, color="Marró", preu=79.99, descompte=None)
        variant13_2 = Variant.objects.create(producte=producte13, color="Negre", preu=89.99, descompte=5)
        self.assign_images_to_variant(variant13_1, variant13_1.producte)
        self.assign_images_to_variant(variant13_2, variant13_2.producte)

        # Producto 4: Zapatillas Running Nike Air Zoom (Running -> Deportivo Hombre)
        producte14 = Producte.objects.create(nom="Sabatilles Running Nike Air Zoom", iva=iva1,descripcio="<p><b>Sabatilles Running Nike Air Zoom</b> les sabatilles mes utilitzaces al 2024</p>")
        producte14.categories.add(categoria8)

        variant14_1 = Variant.objects.create(producte=producte14, color="Blanc", preu=159.99, descompte=10)
        variant14_2 = Variant.objects.create(producte=producte14, color="Negre", preu=169.99, descompte=None)
        self.assign_images_to_variant(variant14_1, variant14_1.producte)
        self.assign_images_to_variant(variant14_2, variant14_2.producte)

        # Producto 5: Zapatillas Futbol Adidas Predator (Futbol -> Deportivo Hombre)
        producte15 = Producte.objects.create(nom="Sabatilles Futbol Adidas Predator", iva=iva2,descripcio="<p><b>Sabatilles Futbol Adidas Predator</b> Leo Messi les necessita per jugar, i tu ?</p>")
        producte15.categories.add(categoria9)

        variant15_1 = Variant.objects.create(producte=producte15, color="Blau", preu=199.99, descompte=None)
        variant15_2 = Variant.objects.create(producte=producte15, color="Negre", preu=189.99, descompte=5)
        self.assign_images_to_variant(variant15_1, variant15_1.producte)
        self.assign_images_to_variant(variant15_2, variant15_2.producte)

        # Producto 6: Botines Casual UGG Australia (Bota -> Casual Hombre)
        producte16 = Producte.objects.create(nom="Botins Casual UGG Australia", iva=iva3,descripcio="<p><b>Botins Casual UGG Australia</b> comodes com si estiguessis a un borsa de un cangur</p>")
        producte16.categories.add(categoria10)

        variant16_1 = Variant.objects.create(producte=producte16, color="Negre", preu=109.99, descompte=10)
        variant16_2 = Variant.objects.create(producte=producte16, color="Marró", preu=119.99, descompte=None)
        self.assign_images_to_variant(variant16_1, variant16_1.producte)
        self.assign_images_to_variant(variant16_2, variant16_2.producte)

        # Producto 7: Zapatillas Handbol Asics (Handbol -> Deportivo Mujer)
        producte17 = Producte.objects.create(nom="Sabatilles Handbol Asics", iva=iva1,descripcio="<p><b>Sabatilles Handbol Asics</b> anti relliscadas y boost de potencia gartits.</p>")
        producte17.categories.add(categoria11)

        variant17_1 = Variant.objects.create(producte=producte17, color="Blau", preu=109.99, descompte=None)
        variant17_2 = Variant.objects.create(producte=producte17, color="Negre", preu=119.99, descompte=5)
        self.assign_images_to_variant(variant17_1, variant17_1.producte)
        self.assign_images_to_variant(variant17_2, variant17_2.producte)

        # Producto 8: Zapatillas Baquetbol Nike Air (Baquetbol -> Deportivo Niños)
        producte18 = Producte.objects.create(nom="Sabatilles Basquetbol Nike Air", iva=iva2,descripcio="<p><b>Sabatilles Basquetbol Nike Air</b> les mes utilitzaces per els atletes profesionals de la NBA</p>")
        producte18.categories.add(categoria11)

        variant18_1 = Variant.objects.create(producte=producte18, color="Vermell", preu=89.99, descompte=None)
        variant18_2 = Variant.objects.create(producte=producte18, color="Negre", preu=99.99, descompte=10)
        self.assign_images_to_variant(variant18_1, variant18_1.producte)
        self.assign_images_to_variant(variant18_2, variant18_2.producte)

        # Producto 9: Botines Impermeables Columbia (Neu -> Impermeable Mujer)
        producte19 = Producte.objects.create(nom="Botins Impermeables Columbia", iva=iva3,descripcio="<p><b>Botins Impermeables Columbia</b>camina per neu mai a sigut tan càlid</p>")
        producte19.categories.add(categoria7)

        variant19_1 = Variant.objects.create(producte=producte19, color="Verd", preu=119.99, descompte=5)
        variant19_2 = Variant.objects.create(producte=producte19, color="Blau", preu=129.99, descompte=None)
        self.assign_images_to_variant(variant19_1, variant19_1.producte)
        self.assign_images_to_variant(variant19_2, variant19_2.producte)

        # Crear stock para los productos
        # Zapatillas Impermeables Salomon
        Estoc.objects.create(variant=variant11_1, talla=talla1, quantitat=15)
        Estoc.objects.create(variant=variant11_2, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant11_1, talla=talla2, quantitat=15)
        Estoc.objects.create(variant=variant11_2, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant11_1, talla=talla4, quantitat=15)
        Estoc.objects.create(variant=variant11_2, talla=talla4, quantitat=10)

        # Botines Impermeables The North Face
        Estoc.objects.create(variant=variant12_1, talla=talla3, quantitat=8)
        Estoc.objects.create(variant=variant12_2, talla=talla4, quantitat=12)
        Estoc.objects.create(variant=variant12_1, talla=talla5, quantitat=8)
        Estoc.objects.create(variant=variant12_2, talla=talla5, quantitat=12)
        Estoc.objects.create(variant=variant12_1, talla=talla6, quantitat=8)
        Estoc.objects.create(variant=variant12_2, talla=talla6, quantitat=12)

        # Mocasines Timberland Niños
        Estoc.objects.create(variant=variant13_1, talla=talla5, quantitat=6)
        Estoc.objects.create(variant=variant13_2, talla=talla6, quantitat=10)
        Estoc.objects.create(variant=variant13_1, talla=talla2, quantitat=6)
        Estoc.objects.create(variant=variant13_2, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant13_1, talla=talla6, quantitat=6)
        Estoc.objects.create(variant=variant13_2, talla=talla5, quantitat=10)

        # Zapatillas Running Nike Air Zoom
        Estoc.objects.create(variant=variant14_1, talla=talla2, quantitat=12)
        Estoc.objects.create(variant=variant14_2, talla=talla3, quantitat=8)
        Estoc.objects.create(variant=variant14_1, talla=talla4, quantitat=12)
        Estoc.objects.create(variant=variant14_2, talla=talla4, quantitat=8)
        Estoc.objects.create(variant=variant14_1, talla=talla1, quantitat=12)
        Estoc.objects.create(variant=variant14_2, talla=talla1, quantitat=8)

        # Zapatillas Futbol Adidas Predator
        Estoc.objects.create(variant=variant15_1, talla=talla4, quantitat=10)
        Estoc.objects.create(variant=variant15_2, talla=talla5, quantitat=14)
        Estoc.objects.create(variant=variant15_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant15_2, talla=talla2, quantitat=14)
        Estoc.objects.create(variant=variant15_1, talla=talla6, quantitat=10)
        Estoc.objects.create(variant=variant15_2, talla=talla6, quantitat=14)

        # Botines Casual UGG Australia
        Estoc.objects.create(variant=variant16_1, talla=talla2, quantitat=10)
        Estoc.objects.create(variant=variant16_2, talla=talla3, quantitat=7)
        Estoc.objects.create(variant=variant16_1, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant16_2, talla=talla2, quantitat=7)
        Estoc.objects.create(variant=variant16_1, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant16_2, talla=talla1, quantitat=7)

        # Zapatillas Handbol Asics
        Estoc.objects.create(variant=variant17_1, talla=talla4, quantitat=15)
        Estoc.objects.create(variant=variant17_2, talla=talla5, quantitat=5)
        Estoc.objects.create(variant=variant17_1, talla=talla2, quantitat=15)
        Estoc.objects.create(variant=variant17_2, talla=talla2, quantitat=5)
        Estoc.objects.create(variant=variant17_1, talla=talla3, quantitat=15)
        Estoc.objects.create(variant=variant17_2, talla=talla3, quantitat=5)

        # Zapatillas Baquetbol Nike Air
        Estoc.objects.create(variant=variant18_1, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant18_2, talla=talla4, quantitat=12)
        Estoc.objects.create(variant=variant18_1, talla=talla4, quantitat=10)
        Estoc.objects.create(variant=variant18_2, talla=talla3, quantitat=12)
        Estoc.objects.create(variant=variant18_1, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant18_2, talla=talla1, quantitat=12)

        # Botines Impermeables Columbia
        Estoc.objects.create(variant=variant19_1, talla=talla2, quantitat=8)
        Estoc.objects.create(variant=variant19_2, talla=talla3, quantitat=10)
        Estoc.objects.create(variant=variant19_1, talla=talla1, quantitat=8)
        Estoc.objects.create(variant=variant19_2, talla=talla1, quantitat=10)
        Estoc.objects.create(variant=variant19_1, talla=talla4, quantitat=8)
        Estoc.objects.create(variant=variant19_2, talla=talla4, quantitat=10)
                    
        
        MetodePagament.objects.create(nom_pagament="Tarjeta de credit o debit", import_metode=0.00)
        Enviament.objects.create(nom_envi="Estandar", import_envio=5.00)
        Enviament.objects.create(nom_envi="Expres", import_envio=9.00)
        MetodePagament.objects.create(nom_pagament="Transferencia Bancaria", import_metode=0.00)
        MetodePagament.objects.create(nom_pagament="Billetera Electronica", import_metode=0.00)
        Enviament.objects.create(nom_envi="Free", import_envio=0.00)

        # Crear usuario
        usuario = Usuari.objects.create(nom="Kevin Moreno", email="kevin@gmail.com", password="123", adre="c/ Barcelona 123", localitat="Barcelona", codiPostal=28292, NIF="12345678Z")
        empresa = DadesEmpresa.objects.create( nom="Botiga Moreno", adre="Carrer de l'Exemple, 123", localitat="Igualada", codiPostial=8700, telefon="+34 600 123 456", email="info@botigamoreno.com", nif="B12345678", logo="" )
        self.stdout.write(self.style.SUCCESS("Database seeded successfully!"))
