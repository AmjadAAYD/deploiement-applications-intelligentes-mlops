# Responsabilité 1 : préparer les variables et le split, sans entraîner le classifieur.
from common import *
from sklearn.model_selection import train_test_split

def main():
    conf=settings(); df=load_raw()
    X,y=features(df)
    # Utiliser la fréquence du catalogue complet, sans cible : contexte transductif déclaré.
    # Les transformateurs appris (médianes, standardisation) restent réservés à train.
    tr,te=train_test_split(np.arange(len(df)),**conf['split'])
    folder=ROOT/'data/prepare'; folder.mkdir(exist_ok=True)
    X.assign(cible=y).iloc[tr].to_csv(folder/'train.csv',index=False)
    X.assign(cible=y).iloc[te].to_csv(folder/'test.csv',index=False)
    assert len(tr)==4437 and len(te)==1480
    print(f'Preparation : {len(tr)} train / {len(te)} test ; {len(X.columns)} variables double')
    return {'train_rows':len(tr),'test_rows':len(te),'features':len(X.columns)}
if __name__=='__main__': main()
