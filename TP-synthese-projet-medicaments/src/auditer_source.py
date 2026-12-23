# Vérifier la conversion CSV contre la référence XLSX, sans utiliser les étiquettes
# pour corriger une variable ni modifier les deux fichiers bruts.
import json,hashlib
import pandas as pd
from common import ROOT,RAW,load_raw,features,settings

def main():
    blob=RAW.read_bytes(); csv=load_raw()
    reference=pd.read_excel(ROOT/'data/brut/ref-des-medicaments-cnops-2014.xlsx')
    diffs={}
    for column in csv:
        # Comparer les prix en nombres, les autres valeurs en texte normalisé.
        if column in ['PPV','PH','PRIX_BR']:
            diff=(csv[column]-reference[column]).abs()>1e-8
            diff|=csv[column].isna()!=reference[column].isna()
        else:
            diff=csv[column].fillna('').astype(str).str.strip()!=reference[column].fillna('').astype(str).str.strip()
        diffs[column]=int(diff.sum())
    Xcsv,ycsv=features(csv); Xref,yref=features(reference)
    # Ce contrôle explique pourquoi les performances ne doivent pas artificiellement changer.
    pd.testing.assert_frame_equal(Xcsv,Xref,check_exact=False,rtol=0,atol=1e-12)
    pd.testing.assert_series_equal(ycsv,yref)
    assert not any(diffs.values())
    raw=pd.read_csv(RAW,sep=';',encoding=settings()['data']['encoding'],dtype=str)
    audit={'csv_bytes':len(blob),'csv_sha256':hashlib.sha256(blob).hexdigest(),'csv_md5':hashlib.md5(blob).hexdigest(),'encoding':settings()['data']['encoding'],'rows':len(csv),'columns':len(csv.columns),'differences_after_normalization':diffs,'feature_matrices_identical':True,'targets_identical':True,'price_dashes':{col:int(raw[col].str.strip().eq('-').sum()) for col in ['PPV','PH','PRIX_BR']}}
    (ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/audit_csv.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(audit,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
