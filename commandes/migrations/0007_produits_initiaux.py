from django.db import migrations

PRODUITS = [
    {
        "code": "rouge",
        "nom": "Rose Mystik",
        "slogan": "L’envoûtante",
        "description": "Un parfum de rose intense et mystérieux, pour une sensation de fraîcheur qui dure.",
        "prix": 8800,
        "ordre": 1,
        "est_offre_duo": False,
    },
    {
        "code": "rose",
        "nom": "Musc blanc Tahara",
        "slogan": "L’irrésistible",
        "description": "Une note douce et poudrée, légère et délicate, pour se sentir bien toute la journée.",
        "prix": 8800,
        "ordre": 2,
        "est_offre_duo": False,
    },
    {
        "code": "duo",
        "nom": "Le Duo (Rose Mystik + Musc blanc Tahara)",
        "slogan": "Les deux parfums ensemble",
        "description": "Un pour chaque humeur — Rose Mystik et Musc blanc Tahara.",
        "prix": 17000,
        "ordre": 3,
        "est_offre_duo": True,
    },
]


def creer_produits(apps, schema_editor):
    Produit = apps.get_model("commandes", "Produit")
    Commande = apps.get_model("commandes", "Commande")
    for donnees in PRODUITS:
        produit, _ = Produit.objects.get_or_create(code=donnees["code"], defaults=donnees)
        # Les anciennes commandes sont reliées au produit correspondant.
        Commande.objects.filter(parfum=produit.code, produit=None).update(produit=produit)


class Migration(migrations.Migration):

    dependencies = [
        ("commandes", "0006_produit"),
    ]

    operations = [
        migrations.RunPython(creer_produits, migrations.RunPython.noop),
    ]
