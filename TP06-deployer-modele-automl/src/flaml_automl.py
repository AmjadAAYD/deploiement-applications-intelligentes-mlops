import pandas as pd
import joblib
import mlflow
import mlflow.sklearn

from flaml import AutoML
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Charger exactement le meme fichier de transactions.
df = pd.read_csv("data/transactions.csv")
X = df.drop(columns="fraude")
y = df["fraude"]

# Conserver le meme decoupage que pour H2O.
Xtr, Xte, ytr, yte = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
)

# Chercher une configuration avec un budget de 25 essais.
automl = AutoML()

automl.fit(
    Xtr,
    ytr,
    task="classification",
    metric="f1",
    time_budget=-1,
    max_iter=25,
    seed=42,
    verbose=0,
)

# Evaluer le modele retenu sur les donnees de test.
f1 = f1_score(yte, automl.predict(Xte))

print(
    "modele retenu :",
    automl.best_estimator,
    "| F1 test =",
    round(f1, 4),
)

# Recuperer et sauvegarder le modele sous-jacent.
modele = automl.model.estimator
joblib.dump(modele, "models/model_flaml.pkl")

# Enregistrer le modele dans le meme registre MLflow.
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp6-automl-deploiement")

with mlflow.start_run(run_name="flaml-25-essais"):
    mlflow.log_params({
        "outil": "flaml",
        "max_iter": 25,
        "modele": automl.best_estimator,
    })

    mlflow.log_metric("f1", f1)

    # Utiliser cloudpickle comme demande dans le PDF.
    mlflow.sklearn.log_model(
        modele,
        name="model",
        input_example=Xte[:3],
        serialization_format="cloudpickle",
        registered_model_name="fraude-flaml",
    )
