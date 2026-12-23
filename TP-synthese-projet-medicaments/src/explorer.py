# Explorer et contrôler le fichier réel avant de construire le moindre modèle.
import sys,json,hashlib,platform
import importlib.metadata as meta
from common import ROOT,RAW,load_raw,settings
import pandas as pd

def explore():
    blob=RAW.read_bytes(); df=load_raw()
    d=dict(machine=platform.node(),session=__import__('getpass').getuser(),bytes=len(blob),md5=hashlib.md5(blob).hexdigest(),shape=list(df.shape),columns=df.columns.tolist(),missing=df.isna().sum().to_dict(),target=df['PRINCEPS_GENERIQUE'].value_counts().to_dict(),taux=df['TAUX_REMBOURSEMENT'].value_counts().to_dict(),ppv=df['PPV'].describe().to_dict(),molecules=int(df['DCI1'].nunique()),dosage_non_numerique=int((df['DOSAGE1'].notna()&pd.to_numeric(df['DOSAGE1'],errors='coerce').isna()).sum()),versions={p:meta.version(p) for p in ['pandas','scikit-learn','openpyxl']},python=platform.python_version())
    # Ne pas poursuivre si la ressource diverge des contrôles explicites de l'énoncé.
    assert hashlib.sha256(blob).hexdigest()==settings()['data']['sha256']
    d['sha256']=hashlib.sha256(blob).hexdigest()
    d['format']='CSV cp1252 / point-virgule / prix français'
    assert d['shape']==[5917,12] and d['target']=={'P':3031,'G':2886}
    assert d['missing']['DOSAGE1']==181 and d['missing']['UNITE_DOSAGE1']==171
    assert sum(d['missing'].values())==352
    assert d['taux']=={'70%':3940,'0%':1977}
    assert d['ppv']['50%']==65.4 and d['ppv']['max']==38480 and d['molecules']==1134
    (ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/exploration.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(d,ensure_ascii=False,indent=2)); return df
if __name__=='__main__': explore()
