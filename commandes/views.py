from django.shortcuts import redirect, render

from .communes import COMMUNES
from .forms import CommandeForm
from .models import Commande
from .shipping import rates_for_js, shipping_fee
from .tarifs import PRIX
from .wilayas import WILAYAS


def accueil(request):
    if request.method == "POST":
        form = CommandeForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            prix_produits = PRIX[data["parfum"]] * data["quantite"]
            frais_livraison = shipping_fee(data["wilaya"], data["type_livraison"])
            commande = Commande.objects.create(
                parfum=data["parfum"],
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
        form = CommandeForm()

    merci = None
    order_id = request.session.get("last_order_id")
    if request.GET.get("merci") and order_id:
        merci = Commande.objects.filter(pk=order_id).first()

    return render(request, "commandes/index.html", {
        "form": form,
        "merci": merci,
        "wilayas": WILAYAS,
        "communes": COMMUNES,
        "shipping_rates": rates_for_js(),
        "prices": PRIX,
    })
