from django.shortcuts import redirect, render

from .communes import COMMUNES
from .forms import CommandeForm
from .models import Commande, Produit
from .shipping import rates_for_js, shipping_fee
from .wilayas import WILAYAS


def accueil(request):
    produits = list(Produit.objects.filter(actif=True))
    parfums = [p for p in produits if not p.est_offre_duo]
    offres_duo = [p for p in produits if p.est_offre_duo]
    choix_produits = parfums + offres_duo

    if request.method == "POST":
        form = CommandeForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            # Le prix vient toujours de la base, jamais du navigateur.
            prix_produits = data["produit"].prix * data["quantite"]
            frais_livraison = shipping_fee(data["wilaya"], data["type_livraison"])
            commande = Commande.objects.create(
                produit=data["produit"],
                quantite=data["quantite"],
                nom=data["nom"].strip(),
                telephone=data["tel"].strip(),
                wilaya=data["wilaya"],
                commune=data["commune"],
                type_livraison=data["type_livraison"],
                frais_livraison=frais_livraison,
                prix_produits=prix_produits,
                total=prix_produits + (frais_livraison or 0),
            )
            request.session["last_order_id"] = commande.pk
            return redirect("/?merci=1#commande")
    else:
        form = CommandeForm(initial={"produit": choix_produits[0].pk if choix_produits else None})

    merci = None
    order_id = request.session.get("last_order_id")
    if request.GET.get("merci") and order_id:
        merci = Commande.objects.select_related("produit").filter(pk=order_id).first()

    return render(request, "commandes/index.html", {
        "form": form,
        "merci": merci,
        "wilayas": WILAYAS,
        "communes": COMMUNES,
        "shipping_rates": rates_for_js(),
        "parfums": parfums,
        "offres_duo": offres_duo,
        "choix_produits": choix_produits,
        "prix_min": min((p.prix for p in parfums or offres_duo), default=None),
        "produits_js": {str(p.pk): {"nom": p.nom, "prix": p.prix} for p in choix_produits},
    })
