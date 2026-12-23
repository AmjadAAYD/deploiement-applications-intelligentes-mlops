import mlflow, pandas as pd
c = mlflow.MlflowClient(); X = pd.DataFrame([{"montant": 8500.0, "anciennete": 3, "freq_24h": 9, "nuit": 1}])
def etat(titre):
    v = c.get_model_version_by_alias("fraude", "production").version
    p = mlflow.sklearn.load_model("models:/fraude@production").predict(X)
    print(f"{titre} - version: {v} -> prediction {p.tolist()}")
c.set_registered_model_alias("fraude", "production", 1); c.set_registered_model_alias("fraude", "staging", 2); etat("Etat initial")
c.set_registered_model_alias("fraude", "production", 2); etat("Before rollback")
c.set_registered_model_alias("fraude", "production", 1); etat("After rollback")
