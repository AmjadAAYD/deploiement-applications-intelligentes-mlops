"""Préparation unique et modèles ; aucun RandomForest ni LightGBM."""
from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
import yaml
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import GradientBoostingClassifier, HistGradientBoostingClassifier

ROOT=Path(__file__).resolve().parents[1]

def model_requirements():
    # Enregistrer les seules dépendances utiles au modèle, pas les bibliothèques
    # ambiantes (par exemple torch) découvertes dans l'environnement de travail.
    from importlib.metadata import version
    return [f'{p}=={version(p)}' for p in ['mlflow','numpy','pandas','scipy','scikit-learn','skops','joblib']]

def settings():
    # Les réglages sont externes : le seuil ne doit jamais être codé dans le pipeline.
    return yaml.safe_load((ROOT/'params.yaml').read_text(encoding='utf-8'))

# Le lecteur et les tags de provenance doivent désigner le même fichier configuré.
# Chaque commande importe cette valeur depuis params.yaml au démarrage.
RAW=ROOT/settings()['data']['file']

def load_raw():
    # Lire le fichier fourni sans le réécrire : son encodage et séparateur sont dans YAML.
    conf=settings()["data"]
    source=ROOT/conf["file"]
    # Empêcher un entraînement sur un fichier modifié sans mise à jour de sa provenance.
    expected=conf.get('sha256')
    if expected and hashlib.sha256(source.read_bytes()).hexdigest()!=expected:
        raise ValueError('Empreinte SHA-256 différente de params.yaml : vérifier les données brutes.')
    if conf["format"] == "xlsx":
        return pd.read_excel(source)
    if conf['format']!='csv':
        raise ValueError('Format de données non pris en charge : '+str(conf['format']))
    df=pd.read_csv(source,sep=conf["separator"],encoding=conf["encoding"],dtype=str)
    # Les colonnes de prix ont des espaces de milliers et une virgule décimale.
    # Le tiret comptable vaut zéro : cette interprétation a été vérifiée contre le XLSX.
    for column in ["PPV","PH","PRIX_BR"]:
        values=df[column].str.strip().str.replace(r"\s+","",regex=True)
        values=values.replace({"-":"0","\u2013":"0","\u2014":"0"})
        values=values.str.replace(",",".",regex=False)
        # Refuser un prix invalide plutôt que de l'imputer silencieusement.
        df[column]=pd.to_numeric(values,errors="raise")
    return df

def features(df,counts=None,rich=True):
    # Les cinq colonnes numériques d'origine excluent tous les identifiants et noms.
    # Le dosage invalide devient NaN ; l'imputation sera ajustée sur train seulement.
    x=pd.DataFrame(index=df.index)
    for c in ['PPV','PH','PRIX_BR','DOSAGE1']:
        x[c.lower()]=pd.to_numeric(df[c],errors='coerce')
    x['taux']=pd.to_numeric(df['TAUX_REMBOURSEMENT'].str.rstrip('%'),errors='coerce')/100
    # Construire deux ratios de prix : un prix public nul ne doit pas provoquer inf.
    denom=x['ppv'].replace(0,np.nan)
    x['ratio_hopital']=x['ph']/denom
    x['ratio_remboursement']=x['prix_br']/denom
    if rich:
        # Fréquence dans le catalogue sans consulter la cible : proxy de concurrence.
        # Si counts est fourni, utiliser le seul catalogue d'entraînement (bonus honnête).
        mapping=df['DCI1'].value_counts() if counts is None else counts
        x['nombre_presentations_dci']=df['DCI1'].map(mapping).fillna(0)
    # Doubles explicites pour une signature et des requêtes HTTP homogènes.
    return x.astype('float64'),df['PRINCEPS_GENERIQUE'].map({'G':1,'P':0}).astype('int64')

def build(name,params=None):
    params=params or {}
    # La graine et les réglages de comparaison viennent aussi du YAML, pas du code.
    conf=settings(); seed=conf['split']['random_state']
    logistic_defaults=conf['comparisons']['logistique']
    factories={
        'logistique':lambda:LogisticRegression(**{**logistic_defaults,**params}),
        'knn':lambda:KNeighborsClassifier(**params),
        'arbre':lambda:DecisionTreeClassifier(random_state=seed,**params),
        'gradient':lambda:GradientBoostingClassifier(random_state=seed,**params),
        'hist_gradient':lambda:HistGradientBoostingClassifier(random_state=seed,**params),
    }
    # Imputation dans le Pipeline : sa médiane est calculée uniquement par fit(train).
    steps=[SimpleImputer(strategy='median')]
    if name in ['logistique','knn']: steps.append(StandardScaler())
    steps.append(factories[name]())
    return make_pipeline(*steps)
