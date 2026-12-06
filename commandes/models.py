from django.db import models


class Commande(models.Model):
    PARFUMS = [("rouge", "Rose Mystik"), ("rose", "Le Rose"), ("duo", "Le Duo")]

    parfum = models.CharField(max_length=10, choices=PARFUMS)
    quantite = models.PositiveIntegerField(default=1)
    nom = models.CharField("Nom et prénom", max_length=100)
    telephone = models.CharField(max_length=20)
    wilaya = models.CharField(max_length=50)
    commune = models.CharField(max_length=50)
    date = models.DateTimeField(auto_now_add=True)
    confirmee = models.BooleanField("Confirmée", default=False)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.nom} — {self.get_parfum_display()} × {self.quantite}"
