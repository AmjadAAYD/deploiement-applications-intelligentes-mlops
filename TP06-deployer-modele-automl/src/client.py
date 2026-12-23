import sys
import time
import statistics
import requests

# Utiliser le port fourni : 8100 pour H2O, 8101 pour FLAML.
PORT = sys.argv[1] if len(sys.argv) > 1 else "8100"
URL = f"http://127.0.0.1:{PORT}/invocations"

# Envoyer toutes les variables attendues par le modele.
CORPS = {
    "dataframe_records": [{
        "montant": 8500.0,
        "anciennete": 3,
        "freq_24h": 9,
        "nuit": 1,
    }]
}

# Afficher une premiere reponse du service.
reponse = requests.post(URL, json=CORPS, timeout=10)
print("reponse :", reponse.status_code, reponse.json())

# Mesurer cinquante appels HTTP comme dans le PDF.
latences = []

for _ in range(50):
    debut = time.perf_counter()
    requests.post(URL, json=CORPS, timeout=10)
    latences.append((time.perf_counter() - debut) * 1000)

# Trier les durees et afficher les indicateurs demandes.
latences.sort()

print("mediane", round(statistics.median(latences), 1), "ms")
print("p95    ", round(latences[int(0.95 * len(latences))], 1), "ms")
