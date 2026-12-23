# Responsabilité 3 : évaluer sur le test réservé et sauvegarder les preuves.
import json,joblib
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from sklearn.metrics import f1_score,precision_score,recall_score,ConfusionMatrixDisplay
from common import *
def main():
    df=pd.read_csv(ROOT/'data/prepare/test.csv'); m=joblib.load(ROOT/'models/model.joblib')
    pred=m.predict(df.drop(columns='cible')); y=df['cible']
    metrics={'f1':f1_score(y,pred),'precision':precision_score(y,pred),'recall':recall_score(y,pred)}
    (ROOT/'reports').mkdir(exist_ok=True)
    (ROOT/'reports/metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
    # Le graphique associe les erreurs aux deux classes, pas uniquement à un score moyen.
    ConfusionMatrixDisplay.from_predictions(y,pred,display_labels=['Princeps','Generique'])
    plt.savefig(ROOT/'reports/confusion.png',dpi=150,bbox_inches='tight'); plt.close()
    print('Evaluation :',metrics); return metrics
if __name__=='__main__': main()
