# Orchestrer les trois responsabilités, puis appliquer la règle externe d'acceptation.
import sys,json,hashlib,platform
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'src'))
from common import *
import preparer,entrainer,evaluer
import mlflow,mlflow.sklearn,joblib,skops.io
from mlflow.models import ModelSignature
from mlflow.types import Schema,ColSpec

def main():
    # Le choix peut être fourni par MLproject ; sinon lire params.yaml.
    conf=settings()
    if len(sys.argv)>1 and sys.argv[1]!='config':
        conf['algorithm']=sys.argv[1]
        conf['hyperparameters']={} if sys.argv[1]=='logistique' else conf['hyperparameters']
        (ROOT/'params.yaml').write_text(yaml.safe_dump(conf,sort_keys=False),encoding='utf-8')
    mlflow.set_tracking_uri(conf['tracking_uri']); mlflow.set_experiment('medicaments-pipeline')
    with mlflow.start_run(run_name=conf['algorithm']+'-pipeline') as parent:
        mlflow.log_params({'algorithm':conf['algorithm'],'test_size':conf['split']['test_size'],'seed':conf['split']['random_state'],'f1_min':conf['validation']['f1_min'],**conf['hyperparameters']})
        mlflow.set_tags({'source':'CNOPS / data.gov.ma','dataset_md5':hashlib.md5(RAW.read_bytes()).hexdigest(),'dataset_sha256':hashlib.sha256(RAW.read_bytes()).hexdigest(),'input_format':'CSV cp1252','machine':platform.node(),'catalogue_context':'complete_unlabelled_reference'})
        for name,action in [('preparer',preparer.main),('entrainer',entrainer.main),('evaluer',evaluer.main)]:
            # Les enfants restent liés au run parent, tout en gardant leurs mesures propres.
            with mlflow.start_run(run_name=name,nested=True):
                metrics=action(); mlflow.log_metrics(metrics)
            mlflow.log_metrics(metrics)
        score=json.loads((ROOT/'reports/metrics.json').read_text())['f1']
        mlflow.log_artifact(str(ROOT/'reports/confusion.png'))
        mlflow.log_artifact(str(ROOT/'params.yaml'))
        if score<conf['validation']['f1_min']:
            # Lever SystemExit dans le contexte marque le run FAILED et remonte code 2.
            mlflow.set_tag('validation','refuse'); print('REFUSE : F1',score,'<',conf['validation']['f1_min'],flush=True)
            raise SystemExit(2)
        mlflow.set_tag('validation','accepte')
        model=joblib.load(ROOT/'models/model.joblib')
        # Auditer le modèle produit ici ; ne jamais approuver en bloc des types inconnus.
        blob=skops.io.dumps(model); discovered=skops.io.get_untrusted_types(data=blob)
        # numpy.dtype est le descripteur de type des tableaux de ce modèle local ;
        # Tree contient ses arbres. N'approuver que ces types identifiés et les pertes connues.
        allowed={'numpy.dtype','sklearn.tree._tree.Tree','sklearn._loss.loss.HalfBinomialLoss','sklearn._loss.link.LogitLink','sklearn._loss._loss.CyHalfBinomialLoss'}
        if not set(discovered)<=allowed: raise RuntimeError('Types a examiner : '+str(discovered))
        print('Types internes approuves de ce modele local :',discovered)
        X=pd.read_csv(ROOT/'data/prepare/test.csv').drop(columns='cible').astype(float)
        signature=ModelSignature(inputs=Schema([ColSpec('double',c) for c in X.columns]),outputs=Schema([ColSpec('long')]))
        info=mlflow.sklearn.log_model(model,name='model',signature=signature,input_example=X.iloc[:2],skops_trusted_types=discovered,pip_requirements=model_requirements(),registered_model_name='medicament-generique')
        mlflow.set_tag('model_uri',info.model_uri)
        print('ACCEPTE : F1',score,'MODEL',info.model_uri,'RUN',parent.info.run_id,flush=True)
        (ROOT/'reports/last_run.json').write_text(json.dumps({'run_id':parent.info.run_id,'model_uri':info.model_uri,'f1':score}),encoding='utf-8')
if __name__=='__main__': main()
