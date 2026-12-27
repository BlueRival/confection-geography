# Downloads the sources of the map data into sources/files, each kind into a folder of its own, and writes sources/manifest.json with the address, the
# license, the date and the checksum of each file. Run: python3 -I sources/download.py sources
import json,hashlib,os,subprocess,datetime,sys
from concurrent.futures import ThreadPoolExecutor
B=os.path.realpath(sys.argv[1]); assert os.path.basename(B)=='sources' and os.path.exists(os.path.join(B,'download.py'))
NE='https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/'; GN='https://download.geonames.org/export/dump/'; UC='https://www2.census.gov/geo/tiger/GENZ2024/shp/'
J=[]
for f in ['ne_10m_admin_0_countries','ne_50m_admin_0_countries','ne_10m_admin_0_disputed_areas','ne_10m_admin_1_states_provinces','ne_10m_populated_places']: J.append(('natural-earth',f+'.geojson',NE+f+'.geojson','Public domain',{}))
for f in ['cities500.zip','countryInfo.txt','admin1CodesASCII.txt','admin2Codes.txt','readme.txt']: J.append(('geonames',f,GN+f,'CC BY 4.0',{}))
for f in ['state','county','place']: J.append(('us-census',f'cb_2024_us_{f}_500k.zip',UC+f'cb_2024_us_{f}_500k.zip','Public domain (work of the United States government)',{}))
for lv in ['ADM0','ADM1','ADM2']:
    r=json.loads(subprocess.run(['curl','-sL','-m','120',f'https://www.geoboundaries.org/api/current/gbOpen/ALL/{lv}/'],capture_output=True,check=True).stdout)
    for x in r:
        iso=x['boundaryISO']; assert iso.isalnum() and len(iso)<=4, iso
        u=x['simplifiedGeometryGeoJSON']; assert u.startswith('https://www.geoboundaries.org/data/') and '..' not in u,u
        J.append(('geoboundaries/'+lv,iso+'.geojson',u,x.get('boundaryLicense',''),{'source':x.get('boundarySource',''),'year':x.get('boundaryYearRepresented',''),'units':x.get('admUnitCount',''),'name':x.get('boundaryName','')}))
print(len(J),'files',flush=True)
def get(j):
    d,f,u,lic,extra=j; folder=os.path.join(B,'files',d); os.makedirs(folder,exist_ok=True); p=os.path.join(folder,f); assert os.path.realpath(folder).startswith(B+'/')
    if not os.path.exists(p):
        r=subprocess.run(['curl','-sSL','--fail','--retry','4','-m','600','-o',p+'.part',u],capture_output=True,text=True)
        if r.returncode: return dict(file=d+'/'+f,url=u,error=r.stderr.strip()[:150])
        os.rename(p+'.part',p)
    b=open(p,'rb').read(); return dict(file=d+'/'+f,url=u,license=lic,bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),downloaded=datetime.date.today().isoformat(),**{k:v for k,v in extra.items() if v})
with ThreadPoolExecutor(6) as e: R=list(e.map(get,J))
json.dump(sorted(R,key=lambda r:r['file']),open(os.path.join(B,'manifest.json'),'w'),indent=1,ensure_ascii=False)
bad=[r for r in R if 'error' in r]; print('failed',len(bad),bad[:5]); print('MB',round(sum(r.get('bytes',0) for r in R)/1e6))
import collections; print(collections.Counter(r.get('license') for r in R).most_common(30))
