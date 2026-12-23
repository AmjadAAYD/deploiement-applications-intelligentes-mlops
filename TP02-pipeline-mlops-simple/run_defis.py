from pathlib import Path
import os, sys, subprocess, json, yaml, hashlib, shutil, time, statistics, platform
ROOT=Path(__file__).resolve().parent; EVIDENCE=ROOT/'reports/action_logs'; EVIDENCE.mkdir(parents=True,exist_ok=True)
PY=Path(sys.executable)
os.environ['MLFLOW_TRACKING_URI']='http://127.0.0.1:5000'
os.environ['PATH']=str(PY.parent)+os.pathsep+os.environ['PATH']
import mlflow, pandas as pd, joblib, sklearn
from sklearn.metrics import f1_score,precision_score,recall_score
mlflow.set_tracking_uri(os.environ['MLFLOW_TRACKING_URI']); mlflow.set_experiment('defi-tp2')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
fixed={str(p.relative_to(ROOT)):sha(p) for p in [ROOT/'src/preparer.py',ROOT/'data/prepare/train.csv',ROOT/'data/prepare/test.csv',ROOT/'data/transactions.csv']}
P=yaml.safe_load((ROOT/'params.yaml').read_text()); P['entrainement']['random_state']=42
P['mesure']={'repetitions':20}; P['cout']={'faux_negatif':1000,'faux_positif':50,'seuil_min':0.05,'seuil_max':0.95,'pas':0.01}
P['defi']['acceleration_min']=3
def save(): (ROOT/'params.yaml').write_text(yaml.safe_dump(P,sort_keys=False),encoding='utf-8')
def command(label,args):
 r=subprocess.run([str(PY),*args],cwd=ROOT,env=os.environ,capture_output=True,text=True,encoding='utf-8',errors='replace')
 log=f'ACTION: {label}\nCOMMAND: python '+ ' '.join(args)+f'\nEXIT CODE: {r.returncode}\n\n'+r.stdout+r.stderr
 (EVIDENCE/(label+'.txt')).write_text(log,encoding='utf-8');print(log,flush=True)
 if r.returncode: raise RuntimeError(label)
 return log
def measure():
 m=joblib.load(ROOT/'models/model.pkl');te=pd.read_csv(ROOT/'data/prepare/test.csv');X=te.drop(columns='fraude');y=te.fraude
 pred=m.predict(X); t=[]
 for _ in range(P['mesure']['repetitions']):
  d=time.perf_counter();m.predict(X);t.append((time.perf_counter()-d)*1000)
 return {'f1':round(f1_score(y,pred),4),'precision':round(precision_score(y,pred),4),'recall':round(recall_score(y,pred),4),'taille_mo':(ROOT/'models/model.pkl').stat().st_size/1e6,'latence_ms':statistics.median(t),'latences_ms':t}
result=[]
for n,depth in [(300,12),(60,14),(50,16),(40,12),(60,12)]:
 P['entrainement'].update(n_estimators=n,max_depth=depth);save()
 name=f'rf-{n}-{depth}'
 with mlflow.start_run(run_name='defi1-'+name) as run:
  command('defi1-'+name,['src/entrainer.py']);command('eval-'+name,['src/evaluer.py'])
  r=measure();r.update(n_estimators=n,max_depth=depth,run_id=run.info.run_id)
  if not result:
   P['defi']['latence_max_ms']=r['latence_ms']/P['defi']['acceleration_min'];save()
   shutil.copy2(ROOT/'models/model.pkl',ROOT/'models/baseline.pkl')
   shutil.copy2(ROOT/'reports/confusion.png',ROOT/'reports/confusion_baseline.png')
  r['acceleration']=result[0]['latence_ms']/r['latence_ms'] if result else 1
  r['contraintes_ok']=r['taille_mo']<=P['defi']['taille_max_mo'] and r['latence_ms']<=P['defi']['latence_max_ms']
  mlflow.log_params(P['entrainement']);mlflow.log_metrics({k:v for k,v in r.items() if isinstance(v,(float,int)) and not isinstance(v,bool)})
  mlflow.set_tags({'binome':'amjad-local','contraintes':'ok' if r['contraintes_ok'] else 'hors-contraintes','destination':'serveur local'})
  mlflow.log_artifact(str(ROOT/'params.yaml'));mlflow.log_artifact(str(ROOT/'reports/confusion.png'))
  shutil.copy2(ROOT/'models/model.pkl',ROOT/f'models/{name}.pkl')
  result.append(r)
  (EVIDENCE/f'mesure-{name}.txt').write_text('MESURE REELLE - '+name+'\n'+json.dumps(r,indent=2),encoding='utf-8')
  print('MEASURE',json.dumps(r),flush=True)
best=max([r for r in result if r['contraintes_ok']],key=lambda r:r['f1'])
P['entrainement'].update(n_estimators=best['n_estimators'],max_depth=best['max_depth']);save()
shutil.copy2(ROOT/f"models/rf-{best['n_estimators']}-{best['max_depth']}.pkl",ROOT/'models/model.pkl')
command('defi1-selection',['src/evaluer.py'])
summary={'baseline':result[0],'essais':result,'selection':best,'latence_max_ms':P['defi']['latence_max_ms'],'fixed_hashes':fixed,'versions':{'python':platform.python_version(),'mlflow':mlflow.__version__,'sklearn':sklearn.__version__,'pandas':pd.__version__}}
for file,h in fixed.items(): assert sha(ROOT/file)==h,file+' changed'
(ROOT/'reports/defi1.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
(EVIDENCE/'defi1-synthese.txt').write_text(json.dumps(summary,indent=2),encoding='utf-8')
command('defi2-seuil-cout',['src/seuil_cout.py'])
cout=json.loads((ROOT/'reports/seuil_cout.json').read_text())
with mlflow.start_run(run_name='defi2-seuil-cout') as run:
 mlflow.log_params(P['cout']);mlflow.log_param('modele',f"rf-{best['n_estimators']}-{best['max_depth']}")
 mlflow.log_metrics({'seuil_optimal':cout['meilleur']['seuil'],'cout_base_mad':cout['base']['cout_mad'],'cout_optimal_mad':cout['meilleur']['cout_mad'],'economie_mad':cout['economie_mad'],'fn':cout['meilleur']['fn'],'fp':cout['meilleur']['fp']})
 mlflow.log_artifact(str(ROOT/'reports/seuil_cout.json'))
print('ALL CHALLENGES EXECUTED; FIXED SPLIT AND PREPARER UNCHANGED',flush=True)
