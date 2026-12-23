"""Recree la foret du projet (300 arbres, profondeur 12, F1 0,8636) et la copie dans un dossier models/.

Usage, depuis la racine du depot :
    python outils/generer_modele.py TP10-api-rest-et-securite/tp10-api
    python outils/generer_modele.py TP08-techniques-xai --donnees v2
"""
import argparse
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

RACINE = Path(__file__).resolve().parents[1]
CSV_V1 = RACINE / "TP02-pipeline-mlops-simple" / "data" / "transactions.csv"

parser = argparse.ArgumentParser()
parser.add_argument("cible", type=Path, help="dossier du TP qui attend models/model.pkl")
parser.add_argument("--donnees", choices=["v1", "v2"], default="v1",
                    help="v2 = montants x 1,30 (TP 04)")
parser.add_argument("--copier-csv", action="store_true", help="ecrit aussi data/transactions.csv")
args = parser.parse_args()
if not args.cible.is_dir():
    parser.error(f"dossier introuvable : {args.cible}")

df = pd.read_csv(CSV_V1)
if args.donnees == "v2":
    df["montant"] = (df["montant"] * 1.30).round(2)
X, y = df.drop(columns="fraude"), df["fraude"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42)
modele = RandomForestClassifier(n_estimators=300, max_depth=12, random_state=42).fit(Xtr, ytr)

sortie = args.cible / "models" / "model.pkl"
sortie.parent.mkdir(exist_ok=True)
joblib.dump(modele, sortie)
f1 = f1_score(yte, modele.predict(Xte))
print(f"F1 = {f1:.4f}, modele ecrit dans {sortie}")

if args.copier_csv:
    csv = args.cible / "data" / "transactions.csv"
    csv.parent.mkdir(exist_ok=True)
    df.to_csv(csv, index=False)
    print(f"donnees {args.donnees} ecrites dans {csv}")
    metriques = args.cible / "reports" / "metrics.json"
    metriques.parent.mkdir(exist_ok=True)
    metriques.write_text(json.dumps({"f1": round(f1, 4)}), encoding="utf-8")
