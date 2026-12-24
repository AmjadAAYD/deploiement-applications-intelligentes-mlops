"""Envoie N requetes au point de terminaison et compte quel deploiement repond (en-tete azureml-model-deployment)."""
import argparse, json, statistics, time, urllib.error, urllib.request
from collections import Counter

p = argparse.ArgumentParser()
p.add_argument('--uri', required=True)
p.add_argument('--cle', required=True)
p.add_argument('--requete', default='requete.json')
p.add_argument('-n', type=int, default=200)
p.add_argument('--detail', type=int, default=0, help='nombre de requetes affichees une par une')
a = p.parse_args()

corps = open(a.requete, 'rb').read()
entetes = {'Content-Type': 'application/json', 'Authorization': 'Bearer ' + a.cle}
qui, codes, reponses, durees = Counter(), Counter(), Counter(), []
for i in range(1, a.n + 1):
    t = time.perf_counter()
    try:
        with urllib.request.urlopen(urllib.request.Request(a.uri, corps, entetes), timeout=30) as r:
            code, dep, rep = r.status, r.headers.get('azureml-model-deployment'), json.loads(r.read())
    except urllib.error.HTTPError as e:
        code, dep, rep = e.code, e.headers.get('azureml-model-deployment'), 'erreur'
    durees.append((time.perf_counter() - t) * 1000)
    qui[dep] += 1; codes[code] += 1; reponses[str(rep)] += 1
    if i <= a.detail:
        print(f'requete {i:2d} -> {dep}  reponse {rep}')
durees.sort()
print('requetes    :', a.n)
print('deploiement :', ', '.join(f'{k} {v} ({100 * v / a.n:.1f} %)' for k, v in qui.most_common()))
print('codes HTTP  :', dict(codes), ' reponses :', dict(reponses))
print(f'latence     : moyenne {statistics.mean(durees):.1f} ms, mediane {statistics.median(durees):.1f} ms, p95 {durees[int(.95 * a.n) - 1]:.1f} ms')
