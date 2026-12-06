from django.shortcuts import redirect, render

from .models import Commande


def accueil(request):
    if request.method == "POST":
        parfum = request.POST.get("parfum", "rouge")
        if parfum not in dict(Commande.PARFUMS):
            parfum = "rouge"
        try:
            quantite = max(1, min(10, int(request.POST.get("quantite", 1))))
        except ValueError:
            quantite = 1

        commande = Commande.objects.create(
            parfum=parfum,
            quantite=quantite,
            nom=request.POST.get("nom", "").strip()[:100],
            telephone=request.POST.get("tel", "").strip()[:20],
            wilaya=request.POST.get("wilaya", "").strip()[:50],
            commune=request.POST.get("commune", "").strip()[:50],
        )
        # Redirection pour éviter une double commande si la cliente actualise la page
        return redirect(f"/?merci={commande.get_parfum_display()} × {commande.quantite}#commande")

    return render(request, "commandes/index.html", {"merci": request.GET.get("merci")})
