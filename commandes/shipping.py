"""Tarifs de livraison ZR Express : wilaya -> (à domicile, stop desk) en DA.

None = service non proposé. Une wilaya absente du dictionnaire n'a pas de
tarif connu : les frais sont alors confirmés par téléphone.
"""

from django.utils.translation import gettext_lazy as _

HOME = "home"
DESK = "desk"
DELIVERY_CHOICES = [
    (HOME, _("À domicile")),
    (DESK, _("Stop Desk (point relais)")),
]

SHIPPING_RATES = {
    "Alger": (500, 300),
    "Adrar": (1400, 900),
    "Chlef": (850, 450),
    "Laghouat": (950, 550),
    "Oum El Bouaghi": (850, 450),
    "Batna": (900, 450),
    "Béjaïa": (800, 450),
    "Biskra": (950, 550),
    "Béchar": (1100, 650),
    "Blida": (600, 400),
    "Bouira": (700, 450),
    "Tamanrasset": (1600, 1050),
    "Tébessa": (900, 450),
    "Tlemcen": (900, 500),
    "Tiaret": (850, 450),
    "Tizi Ouzou": (750, 450),
    "Djelfa": (950, 500),
    "Jijel": (900, 450),
    "Sétif": (800, 450),
    "Saïda": (900, 500),
    "Skikda": (900, 450),
    "Sidi Bel Abbès": (900, 450),
    "Annaba": (850, 450),
    "Guelma": (900, 450),
    "Constantine": (800, 450),
    "Médéa": (800, 450),
    "Mostaganem": (900, 450),
    "M'Sila": (850, 500),
    "Mascara": (900, 450),
    "Ouargla": (950, 600),
    "Oran": (800, 450),
    "El Bayadh": (1100, 600),
    "Bordj Bou Arréridj": (800, 450),
    "Boumerdès": (700, 450),
    "El Tarf": (850, 450),
    "Tissemsilt": (900, 520),
    "El Oued": (950, 600),
    "Khenchela": (900, 450),
    "Souk Ahras": (900, 450),
    "Tipaza": (700, 450),
    "Mila": (900, 450),
    "Aïn Defla": (900, 450),
    "Naâma": (1100, 600),
    "Aïn Témouchent": (900, 450),
    "Ghardaïa": (950, 550),
    "Relizane": (900, 450),
    "Timimoun": (1400, 900),
    "Ouled Djellal": (950, 550),
    "Béni Abbès": (1100, 900),
    "In Salah": (1600, 1120),
    "In Guezzam": (1600, None),
    "Touggourt": (950, 600),
    "El M'Ghair": (950, None),
    "El Meniaa": (1000, 670),
}


def shipping_fee(wilaya, delivery):
    """Frais en DA, ou None si aucun tarif n'est connu pour ce choix."""
    rates = SHIPPING_RATES.get(wilaya)
    if not rates:
        return None
    return rates[0] if delivery == HOME else rates[1]


def rates_for_js():
    return {w: {HOME: r[0], DESK: r[1]} for w, r in SHIPPING_RATES.items()}
