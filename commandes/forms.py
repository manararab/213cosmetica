from django import forms
from django.core.validators import RegexValidator

from .communes import COMMUNES
from .models import Produit
from .shipping import DESK, DELIVERY_CHOICES, HOME, SHIPPING_RATES
from .wilayas import WILAYAS


class CommandeForm(forms.Form):
    # Seuls les produits actifs peuvent être commandés.
    produit = forms.ModelChoiceField(
        queryset=Produit.objects.filter(actif=True),
        widget=forms.HiddenInput(),
        error_messages={
            "required": "Choisissez un parfum.",
            "invalid_choice": "Ce parfum n'est plus disponible.",
        },
    )
    quantite = forms.IntegerField(
        min_value=1,
        max_value=10,
        widget=forms.HiddenInput(),
        initial=1,
    )
    nom = forms.CharField(max_length=100, label="Nom et prénom")
    tel = forms.CharField(
        max_length=20,
        label="Téléphone",
        validators=[RegexValidator(r"^0[5-7][0-9 ]{8,12}$", "Numéro de téléphone invalide.")],
        widget=forms.TextInput(attrs={
            "type": "tel",
            "placeholder": "05 / 06 / 07 ...",
            "pattern": r"0[5-7][0-9 ]{8,12}",
        }),
    )
    wilaya = forms.ChoiceField(
        choices=[("", "Choisissez une wilaya")],
        label="Wilaya",
    )
    commune = forms.ChoiceField(
        choices=[("", "Choisissez d'abord la wilaya")],
        label="Commune",
        widget=forms.Select(attrs={"disabled": True}),
    )
    type_livraison = forms.ChoiceField(
        choices=DELIVERY_CHOICES,
        label="Type de livraison",
        initial=HOME,
        widget=forms.RadioSelect,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["wilaya"].choices = [("", "Choisissez une wilaya")] + [
            (wilaya, wilaya) for wilaya in WILAYAS
        ]
        if self.is_bound:
            wilaya = self.data.get("wilaya", "")
            self.fields["commune"].choices = [("", "Choisissez une commune")] + [
                (commune, commune) for commune in COMMUNES.get(wilaya, [])
            ]
            self.fields["commune"].widget.attrs["data-selected"] = self.data.get("commune", "")

    def clean(self):
        cleaned_data = super().clean()
        wilaya = cleaned_data.get("wilaya")
        commune = cleaned_data.get("commune")
        type_livraison = cleaned_data.get("type_livraison")

        if wilaya and commune and commune not in COMMUNES.get(wilaya, []):
            self.add_error("commune", "Cette commune n'appartient pas à la wilaya choisie.")

        rates = SHIPPING_RATES.get(wilaya)
        if type_livraison == DESK and rates and rates[1] is None:
            self.add_error(
                "type_livraison",
                "Le Stop Desk n'est pas disponible pour cette wilaya.",
            )
        return cleaned_data
