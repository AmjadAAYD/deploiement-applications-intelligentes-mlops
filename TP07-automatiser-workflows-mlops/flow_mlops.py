import json
import subprocess
import sys
from pathlib import Path

import yaml
from prefect import flow, task, get_run_logger

ROOT = Path(__file__).resolve().parent


@task(retries=2, retry_delay_seconds=10)
def rejouer_pipeline():
    result = subprocess.run(
        [sys.executable, "-m", "dvc", "repro"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    get_run_logger().info(result.stdout[-800:])
    if result.returncode != 0:
        raise RuntimeError(result.stderr[-1500:])
    return "pipeline rejoue"


@task
def lire_metriques():
    with (ROOT / "reports" / "metrics.json").open() as stream:
        return json.load(stream)


@task
def valider(mets):
    with (ROOT / "params.yaml").open() as stream:
        seuil = yaml.safe_load(stream)["validation"]["seuil_f1"]
    if mets["f1"] < seuil:
        raise ValueError(
            f"F1 {mets['f1']} < seuil {seuil} : modele refuse"
        )
    get_run_logger().info(
        f"F1 {mets['f1']} >= {seuil} : modele accepte"
    )
    return True


@task
def notifier(mets):
    get_run_logger().info(
        f"NOTIFICATION equipe : nouveau modele F1={mets['f1']}"
    )


@flow(name="reentrainement-fraude", log_prints=True)
def reentrainement():
    rejouer_pipeline()
    mets = lire_metriques()
    valider(mets)
    notifier(mets)


if __name__ == "__main__":
    reentrainement()
