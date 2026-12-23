# Comparer cinq algorithmes de quatre familles ; même split et même préparation.
import json,time,platform
import mlflow
from sklearn.model_selection import train_test_split,GroupShuffleSplit
from sklearn.metrics import f1_score,precision_score,recall_score
from common import *

def main():
    conf=settings(); mlflow.set_tracking_uri(conf['tracking_uri']); mlflow.set_experiment('medicaments-exploration')
    df=load_raw(); tr,te=train_test_split(np.arange(len(df)),**conf['split'])
    models=conf['comparisons']
    results=[]
    for rich in [False,True]:
        X,y=features(df,rich=rich)
        for name,params in models.items():
            with mlflow.start_run(run_name=name+('-avec_dci' if rich else '-sans_dci')):
                m=build(name,params); start=time.perf_counter(); m.fit(X.iloc[tr],y.iloc[tr]); elapsed=time.perf_counter()-start; pred=m.predict(X.iloc[te])
                values={'f1':f1_score(y.iloc[te],pred),'precision':precision_score(y.iloc[te],pred),'recall':recall_score(y.iloc[te],pred),'training_seconds':elapsed}
                mlflow.log_params({'algorithm':name,'n_features':len(X.columns),'rich':rich,**params}); mlflow.log_metrics(values)
                mlflow.set_tags({'dataset':'CNOPS 2014 / export CSV utilisateur','source':'https://data.gov.ma/data/fr/dataset/referentiel-des-medicaments','input_format':'CSV cp1252','dataset_sha256':conf['data']['sha256'],'machine':platform.node()})
                results.append({'algorithm':name,'rich':rich,**values}); print(results[-1],flush=True)
    # Bonus : calculer la fréquence exclusivement depuis train et comparer un split par DCI.
    bonus=[]
    gtr,gte=next(GroupShuffleSplit(n_splits=1,test_size=.25,random_state=42).split(df,groups=df['DCI1']))
    for label,a,b in [('random_train_counts',tr,te),('group_train_counts',gtr,gte)]:
        counts=df.iloc[a]['DCI1'].value_counts(); X,y=features(df,counts=counts)
        m=build('gradient',models['gradient']); m.fit(X.iloc[a],y.iloc[a]); pred=m.predict(X.iloc[b])
        bonus.append({'split':label,'train':len(a),'test':len(b),'f1':f1_score(y.iloc[b],pred),'unknown_dci_test':int((~df.iloc[b]['DCI1'].isin(counts.index)).sum())})
    # Contrôle : distinguer le problème du proxy inconnu du changement de population.
    X,y=features(df,rich=False); m=build('gradient',models['gradient'])
    m.fit(X.iloc[gtr],y.iloc[gtr]); pred=m.predict(X.iloc[gte])
    bonus.append({'split':'group_without_count','f1':f1_score(y.iloc[gte],pred),'train':len(gtr),'test':len(gte)})
    # Mesurer les présentations presque identiques en excluant uniquement leur code-barres.
    keys=df.drop(columns=['CODE']).astype(str).agg('|'.join,axis=1)
    duplicate_test=int(keys.iloc[te].isin(set(keys.iloc[tr])).sum())
    molecule_overlap=int(df.iloc[te]['DCI1'].isin(set(df.iloc[tr]['DCI1'])).sum())
    data={'comparison':results,'bonus':bonus,'duplicate_test_seen_in_train':duplicate_test,'test_rows':len(te),'test_dci_seen_in_train':molecule_overlap}
    (ROOT/'reports/comparison.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print('BONUS / risques :',json.dumps({k:v for k,v in data.items() if k!='comparison'},indent=2),flush=True)
if __name__=='__main__': main()
