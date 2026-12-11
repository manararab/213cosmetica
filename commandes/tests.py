from unittest.mock import patch

from django.test import TestCase

from .models import Commande


class CommandeCheckoutTests(TestCase):
    def commande_data(self, **overrides):
        data = {
            "parfum": "rouge",
            "quantite": "2",
            "nom": "Client Test",
            "tel": "0551234567",
            "wilaya": "Alger",
            "commune": "Alger Centre",
            "type_livraison": "home",
            "prix_produits": "999999",
            "frais_livraison": "1",
            "total": "1",
        }
        data.update(overrides)
        return data

    @patch("commandes.views.PRIX", {"rouge": 1200, "rose": 1500, "duo": 2400})
    def test_prices_and_delivery_are_calculated_on_server(self):
        response = self.client.post("/", self.commande_data())

        self.assertRedirects(response, "/?merci=1#commande", fetch_redirect_response=False)
        order = Commande.objects.get()
        self.assertEqual(order.prix_produits, 2400)
        self.assertEqual(order.frais_livraison, 500)
        self.assertEqual(order.total, 2900)
        thanks = self.client.get("/?merci=1")
        self.assertContains(thanks, "Total à payer à la livraison : 2900 DA")

    def test_rejects_unknown_wilaya_and_commune(self):
        for data in (
            self.commande_data(wilaya="Wilaya inventée"),
            self.commande_data(commune="Commune inventée"),
        ):
            with self.subTest(data=data):
                response = self.client.post("/", data)
                self.assertEqual(response.status_code, 200)
                self.assertEqual(Commande.objects.count(), 0)

    def test_rejects_stop_desk_when_unavailable(self):
        response = self.client.post("/", self.commande_data(
            wilaya="In Guezzam",
            commune="Ain Guezzam",
            type_livraison="desk",
        ))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(Commande.objects.count(), 0)

    def test_form_renders_wilaya_commune_and_delivery_selectors(self):
        response = self.client.get("/")

        self.assertContains(response, 'name="wilaya"')
        self.assertContains(response, 'name="commune"')
        self.assertContains(response, 'name="type_livraison"')
