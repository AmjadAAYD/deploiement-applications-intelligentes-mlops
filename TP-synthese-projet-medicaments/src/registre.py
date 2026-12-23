# Promouvoir puis restaurer les alias ; recharger le même URI à chaque décision.
import json,platform
import mlflow
from mlflow import MlflowClient
from common import *

def main():
    conf=settings(); mlflow.set_tracking_uri(conf['tracking_uri']); c=MlflowClient()
    versions=list(c.search_model_versions("name='medicament-generique'"))
    scores={v.version:c.get_run(v.run_id).data.metrics['f1'] for v in versions}
    # Trier par F1 mesuré, sans supposer que le numéro le plus récent est le meilleur.
    ordered=sorted(versions,key=lambda v:scores[v.version],reverse=True)
    best,candidate=ordered[0],ordered[1]
    for v in ordered: print('Version',v.version,'F1',scores[v.version])
    c.set_registered_model_alias('medicament-generique','production',best.version)
    c.set_registered_model_alias('medicament-generique','staging',candidate.version)
    c.update_model_version('medicament-generique',best.version,description='Selection academique : meilleur F1 mesure, sans validation clinique ; Amjad Aayd, 5IASD1.')
    df=load_raw(); X,y=features(df)
    uri='models:/medicament-generique@production'
    events=[]
    def predict(label):
        # Le client ne change pas d'URI : seule la résolution de l'alias change.
        version=c.get_model_version_by_alias('medicament-generique','production')
        model=mlflow.pyfunc.load_model(uri); pred=model.predict(X.iloc[:1])
        event={'phase':label,'version':version.version,'prediction':[int(z) for z in pred]}
        events.append(event); print(event,flush=True); return model
    predict('initial')
    try:
        c.set_registered_model_alias('medicament-generique','production',candidate.version); predict('promotion')
    finally:
        c.set_registered_model_alias('medicament-generique','production',best.version)
    model=predict('rollback')
    # Choisir deux vraies lignes, une par classe, correctement prédites par le modèle.
    # Ce test vérifie l'API, pas une estimation non biaisée de performance.
    predictions=model.predict(X)
    indices=[int(np.flatnonzero((y.to_numpy()==k)&(predictions==k))[0]) for k in [1,0]]
    selected=X.iloc[indices]
    payload={'dataframe_split':{'columns':selected.columns.tolist(),'data':selected.values.tolist()}}
    (ROOT/'reports/http_valid.json').write_text(json.dumps(payload,indent=2),encoding='utf-8')
    bad=selected.drop(columns='dosage1')
    (ROOT/'reports/http_invalid.json').write_text(json.dumps({'dataframe_split':{'columns':bad.columns.tolist(),'data':bad.values.tolist()}},indent=2),encoding='utf-8')
    details={'machine':platform.node(),'versions':scores,'best':best.version,'staging':candidate.version,'events':events,'selected_rows':df.iloc[indices][['CODE','NOM','PRINCEPS_GENERIQUE']].to_dict('records')}
    (ROOT/'reports/registry.json').write_text(json.dumps(details,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
    print('Exemples reels :',details['selected_rows'])
if __name__=='__main__': main()
