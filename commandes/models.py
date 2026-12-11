from django.db import models

from .shipping import DELIVERY_CHOICES, HOME


class Commande(models.Model):
    PARFUMS = [("rouge", "Rose Mystik"), ("rose", "Musc blanc Tahara"), ("duo", "Le Duo (Rose Mystik + Musc blanc Tahara)")]

    parfum = models.CharField(max_length=10, choices=PARFUMS)
    quantite = models.PositiveIntegerField(default=1)
    nom = models.CharField("Nom et prénom", max_length=100)
    telephone = models.CharField(max_length=20)
    wilaya = models.CharField(max_length=50)
    commune = models.CharField(max_length=50)
    type_livraison = models.CharField(
        max_length=10,
        choices=DELIVERY_CHOICES,
        default=HOME,
    )
    frais_livraison = models.PositiveIntegerField(null=True, blank=True)
    prix_produits = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    date = models.DateTimeField(auto_now_add=True)
    confirmee = models.BooleanField("Confirmée", default=False)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.nom} — {self.get_parfum_display()} × {self.quantite}"
