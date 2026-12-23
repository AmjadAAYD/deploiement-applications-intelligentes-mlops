from pathlib import Path
import joblib, pandas as pd
from sklearn.model_selection import train_test_split
Path('reports').mkdir(exist_ok=True)                         # figures des scripts
m = joblib.load('models/model.pkl')                          # foret du TP 2/3 (300 arbres)
df = pd.read_csv('data/transactions.csv')
X, y = df.drop(columns='fraude'), df['fraude']
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=42) # meme decoupage
import os                                                    # ajout : cas equivalent (voir compte rendu)
MONTANT = float(os.environ.get('XAI_MONTANT', 1800))         # 1800 = cas du PDF ; 2340 = cas equivalent
SUF = '' if MONTANT == 1800 else '_eq'                       # suffixe des fichiers de sortie
CAS = pd.DataFrame([{'montant': MONTANT, 'anciennete': 30, 'freq_24h': 4, 'nuit': 1}]) # Mme Benali
