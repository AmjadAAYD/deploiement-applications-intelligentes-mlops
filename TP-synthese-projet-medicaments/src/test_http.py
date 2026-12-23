# Tester l'API avec les deux lignes réelles sélectionnées par registre.py.
# Les réponses sont archivées telles quelles ; une capture terminal n'est pas simulée.
import json,requests,platform
from common import ROOT
def main():
    results=[]
    for label,expected in [('valid',200),('invalid',400)]:
        body=json.loads((ROOT/f'reports/http_{label}.json').read_text())
        response=requests.post('http://127.0.0.1:8000/invocations',json=body,timeout=30)
        data={'case':label,'machine':platform.node(),'request':body,'status':response.status_code,'response':response.json()}
        assert response.status_code==expected,data
        if label=='valid': assert data['response']['predictions']==[1,0]
        else: assert 'dosage1' in data['response']['message']
        print(json.dumps(data,ensure_ascii=False,indent=2),flush=True); results.append(data)
    (ROOT/'reports/http_results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
if __name__=='__main__': main()
