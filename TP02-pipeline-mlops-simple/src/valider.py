import sys, pandas as pd, yaml
p=yaml.safe_load(open('params.yaml'))['donnees']
fichier=sys.argv[1] if len(sys.argv)>1 else 'data/transactions.csv'
try: df=pd.read_csv(fichier)
except Exception as e: print('VALIDATION ECHOUEE:',e); sys.exit(1)
erreurs=[]
manquantes=sorted(set(p['colonnes'])-set(df.columns))
if manquantes: erreurs.append('colonnes manquantes : '+', '.join(manquantes))
if df.empty: erreurs.append('jeu de donnees vide')
if df.isna().any().any(): erreurs.append(f'valeurs manquantes : {int(df.isna().sum().sum())}')
for c in set(p['colonnes']) & set(df.columns):
    v=pd.to_numeric(df[c],errors='coerce')
    if (df[c].notna() & v.isna()).any(): erreurs.append(c+' doit etre numerique')
    df[c]=v
if 'montant' in df and (df.montant<=p['montant_min_exclusif']).any(): erreurs.append(f'montants <= 0 : {int((df.montant<=0).sum())} lignes')
if 'nuit' in df and not df.nuit.isin(p['binaires']).all(): erreurs.append('nuit doit valoir 0 ou 1')
if 'freq_24h' in df and (df.freq_24h<p['frequence_min']).any(): erreurs.append('freq_24h doit etre >= 1')
if 'fraude' in df:
    if not df.fraude.isin(p['binaires']).all(): erreurs.append('fraude doit valoir 0 ou 1')
    if not p['fraude_min']<=df.fraude.mean()<=p['fraude_max']: erreurs.append('taux de fraude hors de [1%,50%]')
if erreurs:
    print('VALIDATION ECHOUEE'); [print(' -',e) for e in erreurs]; sys.exit(1)
print(f'validation OK : {len(df)} lignes, taux de fraude {df.fraude.mean():.1%}')
