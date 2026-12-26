from pathlib import Path
import csv,requests,re,unicodedata,hashlib
from concurrent.futures import ThreadPoolExecutor
api='https://www.data.gouv.fr/api/1/datasets/'
slug='bases-de-donnees-annuelles-des-accidents-corporels-de-la-circulation-routiere-annees-de-2005-a-2025'
def get(url):
    r=requests.get(url,timeout=100)
    r.raise_for_status()
    return r
resources=get(api+slug+'/').json()['resources']
def clean(s):
    return unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
def fetch(row):
    name=row['file']
    kind,yr=name[:-4].split('_')
    candidates=[r for r in resources if r['format'].lower()=='csv' and 'immat' not in clean(r['title']) and yr in clean(r['title']) and kind[:4] in clean(r['title'])]
    if len(candidates)!=1:
        raise ValueError((name,[r['title'] for r in resources if yr in r['title']]))
    path=Path('raw')/yr/name
    path.parent.mkdir(parents=True,exist_ok=True)
    data=get(candidates[0]['url']).content
    if hashlib.sha256(data).hexdigest()!=row['sha256']:
        raise ValueError('Version différente : '+name)
    path.write_bytes(data)
    print(name,flush=True)
with ThreadPoolExecutor(3) as pool:
    list(pool.map(fetch,csv.DictReader(open('audit.csv'))))
