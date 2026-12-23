import h2o
import pandas as pd
import mlflow
import mlflow.h2o

from h2o.automl import H2OAutoML
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Se connecter au serveur H2O du terminal 1.
h2o.init(url="http://127.0.0.1:54321")

# Charger les transactions des TP precedents.
df = pd.read_csv("data/transactions.csv")

# Garder le meme decoupage que dans les TP precedents.
tr, te = train_test_split(
    df,
    test_size=0.25,
    random_state=42,
)

# Envoyer les deux tableaux au serveur H2O.
htr = h2o.H2OFrame(tr, destination_frame="fraude_train")
hte = h2o.H2OFrame(te, destination_frame="fraude_test")

# Transformer fraude en categorie pour faire de la classification.
for frame in (htr, hte):
    frame["fraude"] = frame["fraude"].asfactor()

# Fixer le nombre de modeles et la graine comme demande dans le PDF.
# Exclure Deep Learning pour limiter les variations entre executions.
aml = H2OAutoML(
    max_models=10,
    seed=42,
    exclude_algos=["DeepLearning"],
    sort_metric="AUC",
)

# Entrainer les modeles uniquement sur les donnees d'entrainement.
aml.train(y="fraude", training_frame=htr)

# Afficher le nom du projet pour le retrouver dans H2O Flow.
print("projet AutoML :", aml.project_name)

# Afficher le classement produit par la validation croisee.
lb = aml.leaderboard.as_data_frame()
print(lb[["model_id", "auc", "logloss"]].head(8).to_string(index=False))

# Evaluer le meilleur modele sur les donnees de test.
pred = aml.leader.predict(hte).as_data_frame()["predict"].astype(int)
f1 = f1_score(te["fraude"], pred)

print(
    "modele retenu :",
    aml.leader.model_id,
    "| F1 test =",
    round(f1, 4),
)

# Enregistrer les parametres, le F1 et le modele dans MLflow.
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp6-automl-deploiement")

with mlflow.start_run(run_name="h2o-automl-10-modeles"):
    mlflow.log_params({
        "outil": "h2o",
        "max_models": 10,
        "modele": aml.leader.model_id,
    })

    mlflow.log_metric("f1", f1)

    mlflow.h2o.log_model(
        aml.leader,
        name="model",
        input_example=te.drop(columns="fraude").head(3),
        registered_model_name="fraude-h2o",
    )
