import joblib, numpy as np, pandas as pd, yaml, json
from sklearn.metrics import confusion_matrix
p=yaml.safe_load(open('params.yaml'))['cout']
te=pd.read_csv('data/prepare/test.csv'); m=joblib.load('models/model.pkl')
proba=m.predict_proba(te.drop(columns='fraude'))[:,list(m.classes_).index(1)]
def cout(seuil):
    tn,fp,fn,tp=confusion_matrix(te['fraude'],(proba>=seuil).astype(int),labels=[0,1]).ravel()
    return {'seuil':float(seuil),'cout_mad':int(p['faux_negatif']*fn+p['faux_positif']*fp),'fn':int(fn),'fp':int(fp),'tp':int(tp),'tn':int(tn)}
seuils=np.round(np.arange(p['seuil_min'],p['seuil_max']+p['pas']/2,p['pas']),2)
base=cout(0.5); meilleur=min((cout(s) for s in seuils),key=lambda x:x['cout_mad'])
r={'base':base,'meilleur':meilleur,'economie_mad':base['cout_mad']-meilleur['cout_mad'],'seuils_testes':len(seuils)}
json.dump(r,open('reports/seuil_cout.json','w'),indent=2)
print(json.dumps(r,indent=2))
