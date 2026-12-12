from django.core.validators import MinValueValidator
from django.db import models
from django.templatetags.static import static

from .shipping import DELIVERY_CHOICES, HOME


class Produit(models.Model):
    """Un produit affiché sur la page de vente, géré depuis l'admin."""

    # Images déjà dans le site, utilisées tant que le produit n'a pas de photo.
    IMAGES_STATIQUES = {
        "rouge": "commandes/rose-mystik.png",
        "rose": "commandes/musc-blanc.jpg",
    }
    IMAGE_PAR_DEFAUT = "commandes/accueil-poster.jpg"

    nom = models.CharField(max_length=100)
    slogan = models.CharField(
        max_length=100,
        blank=True,
        help_text="Petit titre de la carte (ex. « L’envoûtante »). Pour l'offre Duo : le titre de la bande.",
    )
    description = models.CharField("description courte", max_length=300, blank=True)
    prix = models.PositiveIntegerField("prix (DA)", validators=[MinValueValidator(1)])
    photo = models.ImageField(
        upload_to="produits/",
        blank=True,
        help_text="JPG, PNG ou WebP. L'offre Duo n'affiche pas de photo.",
    )
    ordre = models.PositiveIntegerField("ordre d'affichage", default=0)
    actif = models.BooleanField(default=True, help_text="Décochez pour masquer le produit sur le site.")
    est_offre_duo = models.BooleanField("offre Duo", default=False)
    # Ancienne valeur de Commande.parfum (rouge, rose, duo) : vide pour les nouveaux produits.
    code = models.CharField(max_length=10, unique=True, null=True, blank=True, editable=False)

    class Meta:
        ordering = ["ordre", "pk"]

    def __str__(self):
        return self.nom

    @property
    def image_url(self):
        if self.photo:
            return self.photo.url
        return static(self.IMAGES_STATIQUES.get(self.code, self.IMAGE_PAR_DEFAUT))


class Commande(models.Model):
    PARFUMS = [("rouge", "Rose Mystik"), ("rose", "Musc blanc Tahara"), ("duo", "Le Duo (Rose Mystik + Musc blanc Tahara)")]

    produit = models.ForeignKey(
        Produit,
        on_delete=models.PROTECT,
        related_name="commandes",
        null=True,
        blank=True,
    )
    # Ancien champ, gardé pour les commandes passées avant le modèle Produit.
    parfum = models.CharField("ancien parfum", max_length=10, choices=PARFUMS, null=True, blank=True)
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
        return f"{self.nom} — {self.nom_produit} × {self.quantite}"

    @property
    def nom_produit(self):
        return self.produit.nom if self.produit else (self.get_parfum_display() or "—")
