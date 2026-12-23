# Import tools for loading data, tracking runs, and linking them to Git.
import sys
import json
import subprocess
from pathlib import Path

import pandas as pd
import mlflow
import mlflow.sklearn

# Save plots without opening a graphical window.
# The backend must be selected before importing pyplot.
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Import the classifier, data split, evaluation measures, and signature tool.
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    ConfusionMatrixDisplay,
)
from mlflow.models import infer_signature


# Read the number of trees and maximum depth from the command line.
# Example: python src/train_complet.py 200 8
if len(sys.argv) != 3:
    raise SystemExit(
        "Usage: python src/train_complet.py <n_estimators> <max_depth>"
    )

n_estimators = int(sys.argv[1])
max_depth = int(sys.argv[2])


# Connect to the running MLflow tracking server.
# Group the new runs in a separate TP3 experiment.
mlflow.set_tracking_uri("http://127.0.0.1:5000")
mlflow.set_experiment("tp3-registre")


# Load the existing dataset without modifying it.
# "fraude" is the target; all remaining columns are model inputs.
df = pd.read_csv("data/transactions.csv")
X = df.drop(columns="fraude")
y = df["fraude"]


# Reserve 25% of the data for evaluation, as prescribed by TP3.
# The fixed seed gives each configuration the same training/test split.
Xtr, Xte, ytr, yte = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
)


# Create the directory for the evaluation files if needed.
Path("reports").mkdir(exist_ok=True)


# Open one run to group this model's settings, metrics, tags, and artifacts.
with mlflow.start_run(
    run_name=f"rf-{n_estimators}-{max_depth}"
) as run:

    # Train only on the training split.
    # Tree count and maximum depth are the two settings being compared.
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=42,
    )
    model.fit(Xtr, ytr)

    # Predict classes for precision, recall, and F1.
    # Locate the probability column for fraud class 1 to calculate ROC AUC.
    pred = model.predict(Xte)
    fraud_index = list(model.classes_).index(1)
    proba = model.predict_proba(Xte)[:, fraud_index]

    # Record the configuration so the run can be identified and reproduced.
    mlflow.log_params({
        "n_estimators": n_estimators,
        "max_depth": max_depth,
    })

    # Evaluate on held-out data.
    # Precision measures the correctness of fraud alerts.
    # Recall measures how many actual frauds are detected.
    # F1 combines precision and recall; ROC AUC evaluates probability ranking.
    metrics = {
        "f1": f1_score(yte, pred, zero_division=0),
        "precision": precision_score(yte, pred, zero_division=0),
        "recall": recall_score(yte, pred, zero_division=0),
        "roc_auc": roc_auc_score(yte, proba),
    }
    mlflow.log_metrics(metrics)

    # Read the current Git commit to link the run to committed code.
    # This identifier does not include uncommitted changes.
    commit = subprocess.check_output(
        ["git", "rev-parse", "--short", "HEAD"],
        text=True,
    ).strip()

    # Add descriptive metadata.
    # "transactions v1" is a dataset label, not a verified content hash.
    mlflow.set_tags({
        "auteur": "Amjad Aayd",
        "commit": commit,
        "jeu_de_donnees": "transactions v1",
    })

    # Plot the confusion matrix to show correct predictions and error types.
    # Upload the saved image as an artifact of this run.
    ConfusionMatrixDisplay.from_predictions(yte, pred)
    plt.savefig(
        "reports/confusion.png",
        dpi=110,
        bbox_inches="tight",
    )
    plt.close()
    mlflow.log_artifact("reports/confusion.png")

    # Associate each input column with its learned feature importance.
    # Convert the NumPy values to ordinary floats for JSON serialization.
    importances = {
        column: round(float(value), 4)
        for column, value in zip(
            X.columns,
            model.feature_importances_,
        )
    }

    # Save and upload the feature importances as the second evaluation artifact.
    with open(
        "reports/importances.json",
        "w",
        encoding="utf-8",
    ) as fichier:
        json.dump(importances, fichier, indent=2)

    mlflow.log_artifact("reports/importances.json")

    # Infer input column names/types and the output schema from actual examples.
    # This signature defines the input contract used during model inference.
    signature = infer_signature(Xte, pred)

    # Package the model with its signature, example input, and environment files.
    # Explicitly trust only the internal tree type of this locally trained forest.
    # This addresses the skops validation error observed during the first run.
    model_info = mlflow.sklearn.log_model(
        model,
        name="model",
        signature=signature,
        input_example=Xte.iloc[:3],
        skops_trusted_types=["sklearn.tree._tree.Tree"],
    )

    # Print the identifiers and score after packaging succeeds.
    print("Run ID:", run.info.run_id)
    print("Model URI:", model_info.model_uri)
    print("F1 =", round(metrics["f1"], 4))