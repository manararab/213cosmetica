from django.contrib.auth import get_user_model
from django.db.models import ProtectedError
from django.test import TestCase, override_settings

from .models import Commande, Produit


@override_settings(SECURE_SSL_REDIRECT=False)  # les tests passent en http, même sur le serveur
class CommandeTestCase(TestCase):
    # Les 3 produits (rouge, rose, duo) sont créés par la migration 0007.
    def setUp(self):
        self.rouge = Produit.objects.get(code="rouge")

    def commande_data(self, **overrides):
        data = {
            "produit": str(self.rouge.pk),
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


class CommandeCheckoutTests(CommandeTestCase):
    def test_prices_and_delivery_are_calculated_on_server(self):
        Produit.objects.filter(pk=self.rouge.pk).update(prix=1200)
        response = self.client.post("/", self.commande_data())

        self.assertRedirects(response, "/?merci=1#commande", fetch_redirect_response=False)
        order = Commande.objects.get()
        self.assertEqual(order.produit, self.rouge)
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


class ProduitTests(CommandeTestCase):
    def test_initial_products(self):
        self.assertEqual(
            list(Produit.objects.values_list("code", "prix", "est_offre_duo")),
            [("rouge", 8800, False), ("rose", 8800, False), ("duo", 17000, True)],
        )

    def test_new_product_is_shown_counted_and_orderable(self):
        nouveau = Produit.objects.create(nom="Ambre Test", prix=9500, ordre=0)
        response = self.client.get("/")

        self.assertContains(response, "<h3>Ambre Test</h3>")
        self.assertContains(response, "<b>3</b><span>parfums</span>")
        self.assertEqual([p.nom for p in response.context["parfums"]],
                         ["Ambre Test", "Rose Mystik", "Musc blanc Tahara"])
        self.client.post("/", self.commande_data(produit=str(nouveau.pk), quantite="1"))
        self.assertEqual(Commande.objects.get().prix_produits, 9500)

    def test_hidden_product_is_not_shown_nor_orderable(self):
        Produit.objects.filter(pk=self.rouge.pk).update(actif=False)
        response = self.client.get("/")

        self.assertNotContains(response, "<h3>Rose Mystik</h3>")
        self.assertContains(response, "<b>1</b><span>parfum</span>")
        response = self.client.post("/", self.commande_data())
        self.assertContains(response, "Ce parfum n&#x27;est plus disponible.")
        self.assertEqual(Commande.objects.count(), 0)

    def test_page_works_without_any_active_product(self):
        Produit.objects.update(actif=False)

        self.assertContains(self.client.get("/"), "Aucun parfum disponible")

    def test_old_order_without_product_still_displays(self):
        order = Commande.objects.create(parfum="rose", nom="Ancienne", telephone="0550000000")

        self.assertEqual(str(order), "Ancienne — Musc blanc Tahara × 1")

    def test_ordered_product_cannot_be_deleted(self):
        self.client.post("/", self.commande_data())
        with self.assertRaises(ProtectedError):
            self.rouge.delete()

    def test_admin_pages(self):
        self.client.post("/", self.commande_data())
        self.client.force_login(get_user_model().objects.create_superuser("admin", password="x"))
        for url in ("produit/", "produit/add/", f"produit/{self.rouge.pk}/change/",
                    "commande/", f"commande/{Commande.objects.get().pk}/change/"):
            with self.subTest(url=url):
                self.assertEqual(self.client.get("/admin/commandes/" + url).status_code, 200)
