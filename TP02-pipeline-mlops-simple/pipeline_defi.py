import subprocess, json, yaml, sys, os, mlflow
BINOME=sys.argv[1] if len(sys.argv)>1 else 'amjad-local'
P=yaml.safe_load(open('params.yaml'))
mlflow.set_tracking_uri(os.environ.get('MLFLOW_TRACKING_URI',P.get('tracking',{}).get('uri','http://127.0.0.1:5000')))
mlflow.set_experiment('defi-tp2')
with mlflow.start_run(run_name=BINOME):
    for etape in ['preparer','entrainer','evaluer','mesurer']:
        subprocess.run([sys.executable,f'src/{etape}.py'],check=True)
    mets=json.load(open('reports/metrics.json')); mes=json.load(open('reports/mesures.json'))
    ok=mes['taille_mo']<=P['defi']['taille_max_mo'] and mes['latence_ms']<=P['defi']['latence_max_ms']
    mlflow.log_params(P['entrainement']); mlflow.log_metrics({**mets,**mes})
    mlflow.log_artifact('params.yaml'); mlflow.log_artifact('reports/confusion.png')
    mlflow.set_tags({'binome':BINOME,'contraintes':'ok' if ok else 'hors-contraintes','destination':'local'})
    print(f"{BINOME} : F1 {mets['f1']} | {mes['taille_mo']:.4f} Mo | {mes['latence_ms']:.3f} ms | contraintes {'OK' if ok else 'NON respectees'}")
