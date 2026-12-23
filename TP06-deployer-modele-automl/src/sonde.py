"""Sonde de sante : envoie une vraie prediction a chaque service et affiche le code HTTP.
Un port ouvert ne suffit pas, le service H2O repond meme quand son modele a disparu.
Usage : python src/sonde.py 8100 8101"""
import sys

import requests

CORPS = {"dataframe_records": [{"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}]}

for port in sys.argv[1:] or ["8100", "8101"]:
    r = requests.post(f"http://127.0.0.1:{port}/invocations", json=CORPS, timeout=60)
    if r.ok:
        detail = r.json()["predictions"]
    else:
        erreurs = [x.strip() for x in r.json().get("stack_trace", r.text).splitlines() if x.strip()]
        detail = next((x for x in reversed(erreurs) if "Error" in x or "not found" in x), erreurs[-1])[:170]
    print(port, r.status_code, detail)
