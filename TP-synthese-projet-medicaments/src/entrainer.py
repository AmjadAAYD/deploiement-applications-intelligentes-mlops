# Responsabilité 2 : ajuster l'imputation, l'échelle éventuelle et le modèle sur train.
import time,joblib
from common import *
def main():
    conf=settings(); df=pd.read_csv(ROOT/'data/prepare/train.csv')
    X=df.drop(columns='cible'); y=df['cible']
    m=build(conf['algorithm'],conf['hyperparameters'])
    start=time.perf_counter(); m.fit(X,y); elapsed=time.perf_counter()-start
    (ROOT/'models').mkdir(exist_ok=True); joblib.dump(m,ROOT/'models/model.joblib')
    print('Entrainement :',conf['algorithm'],'duree',round(elapsed,4),'s')
    return {'training_seconds':elapsed}
if __name__=='__main__': main()
