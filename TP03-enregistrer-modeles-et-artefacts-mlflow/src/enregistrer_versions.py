# Enregistrer les trois runs dans l'ordre du compte rendu (v1 = 500/16, v2 = 300/12, v3 = 200/8).
import mlflow
c = mlflow.MlflowClient()
e = c.get_experiment_by_name("tp3-registre")
for r in c.search_runs([e.experiment_id], order_by=["attributes.start_time ASC"]):
    uri = r.outputs.model_outputs[0].model_id
    v = mlflow.register_model(f"models:/{uri}", "fraude")
    print("version", v.version, r.info.run_name, {k: round(x, 6) for k, x in r.data.metrics.items()})
