from django.contrib import admin

from .models import Commande, Produit


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    list_display = ("nom", "prix", "actif", "ordre", "est_offre_duo")
    list_editable = ("prix", "actif", "ordre")
    list_filter = ("actif", "est_offre_duo")
    search_fields = ("nom",)


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "nom",
        "telephone",
        "produit",
        "parfum",
        "quantite",
        "wilaya",
        "commune",
        "frais_livraison",
        "total",
        "confirmee",
    )
    list_filter = ("confirmee", "produit", "parfum", "wilaya")
    list_editable = ("confirmee",)
    list_select_related = ("produit",)
    search_fields = ("nom", "telephone", "wilaya")
