import sys
import time
import pandas as pd
import mlflow
from flaml import AutoML
from sklearn.model_selection import train_test_split
from sklearn.metrics import f1_score

# Read the search budget supplied on the command line.
budget = int(sys.argv[1]) if len(sys.argv) > 1 else 60

# Separate the input columns from the fraud label.
df = pd.read_csv("data/transactions.csv")
X = df.drop(columns="fraude")
y = df["fraude"]

# Use the same split as the reference model for comparison.
Xtr, Xte, ytr, yte = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# Let FLAML search model families and settings within the budget.
debut = time.time()
automl = AutoML()
automl.fit(
    Xtr, ytr,
    task="classification",
    metric="f1",
    time_budget=budget,
    verbose=0
)
duree = round(time.time() - debut, 1)

# Evaluate the selected model on the separate test data.
f1 = f1_score(yte, automl.predict(Xte))
print("budget", budget, "s | modele", automl.best_estimator,
      "| F1", round(f1, 4))
print("config :", automl.best_config)

# Record the search settings and results in MLflow.
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp5-automl")

with mlflow.start_run(run_name=f"flaml-{budget}s"):
    mlflow.log_params({
        "outil": "flaml",
        "budget_s": budget,
        "modele_retenu": automl.best_estimator
    })
    mlflow.log_metrics({"f1": f1, "duree_s": duree})
