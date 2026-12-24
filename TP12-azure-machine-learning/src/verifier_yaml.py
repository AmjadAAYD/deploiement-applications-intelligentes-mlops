"""Verifie hors ligne les fichiers YAML avec le SDK azure-ai-ml (aucun compte Azure necessaire)."""
import sys
from azure.ai.ml import load_compute, load_environment, load_job, load_online_deployment, load_online_endpoint

FICHIERS = [('compute.yml', load_compute), ('env.yml', load_environment), ('job.yml', load_job),
            ('endpoint.yml', load_online_endpoint), ('deploy-bleu.yml', load_online_deployment),
            ('deploy-vert.yml', load_online_deployment)]
erreurs = 0
for nom, charger in FICHIERS:
    try:
        o = charger(source=nom)
        print(f'{nom:16s} OK      {type(o).__name__}  name={o.name}')
    except Exception as e:
        erreurs += 1
        print(f'{nom:16s} ERREUR  {str(e).splitlines()[0][:150]}')
sys.exit(1 if erreurs else 0)
