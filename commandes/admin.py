from django.contrib import admin

from .models import Commande


@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    list_display = (
        "date",
        "nom",
        "telephone",
        "parfum",
        "quantite",
        "wilaya",
        "commune",
        "frais_livraison",
        "total",
        "confirmee",
    )
    list_filter = ("confirmee", "parfum", "wilaya")
    list_editable = ("confirmee",)
    search_fields = ("nom", "telephone", "wilaya")
