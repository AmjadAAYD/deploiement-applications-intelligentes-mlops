from unittest.mock import Mock, patch

import requests
from django.conf import settings
from django.test import TestCase

from .models import Verification

BENALI = {"montant": "1800", "anciennete": "30", "freq_24h": "4", "nuit": "on"}


def reponse(statut=200):
    r = Mock(status_code=statut)
    r.json.return_value = {"fraude": True, "probabilite": 0.8899,
                           "version_modele": "1.0.0", "id_requete": "abcd1234"}
    if statut != 200:
        r.raise_for_status.side_effect = requests.HTTPError(f"{statut}")
    return r


class VerifierTests(TestCase):
    @patch("fraude.views.requests.post")
    def test_benali_affiche_le_verdict_et_garde_une_ligne(self, post):
        post.return_value = reponse()
        page = self.client.post("/", BENALI)
        self.assertContains(page, "Fraude probable")
        self.assertEqual(Verification.objects.get().id_requete, "abcd1234")
        # la case cochee doit partir en 1, et la cle dans l'en-tete
        self.assertEqual(post.call_args.kwargs["json"]["nuit"], 1)
        self.assertEqual(post.call_args.kwargs["headers"], {"X-API-Key": settings.API_KEY})

    @patch("fraude.views.requests.post")
    def test_montant_negatif_n_appelle_pas_l_api(self, post):
        self.client.post("/", dict(BENALI, montant="-5"))
        post.assert_not_called()
        self.assertEqual(Verification.objects.count(), 0)

    @patch("fraude.views.requests.post", side_effect=requests.ConnectionError)
    def test_api_arretee_affiche_un_message(self, post):
        page = self.client.post("/", BENALI)
        self.assertContains(page, "Service de prediction indisponible")
        self.assertEqual(Verification.objects.count(), 0)

    @patch("fraude.views.requests.post")
    def test_cle_refusee_affiche_un_message(self, post):
        post.return_value = reponse(401)
        self.assertContains(self.client.post("/", BENALI), "Service de prediction indisponible")
        self.assertEqual(Verification.objects.count(), 0)
