import os,sys,subprocess,json,re,tempfile,hashlib,zipfile,shutil
from pathlib import Path
from urllib.request import urlopen,Request
version='2.2.0'
base='https://api.github.com/repos/shirroow/Waqt'
store=Path(os.environ['LOCALAPPDATA'])/'Waqt'/'downloads'
def number(v):
    if not re.fullmatch(r'\d{1,5}\.\d{1,5}\.\d{1,5}',v):raise ValueError('Version')
    return tuple(map(int,v.split('.')))
def get(url):
    return urlopen(Request(url,headers={'User-Agent':'Waqt/'+version,'Accept':'application/vnd.github+json'}),timeout=25)
pending=None
def verified(path,digest):
    with path.open('rb') as f:
        return 'sha256:'+hashlib.file_digest(f,'sha256').hexdigest()==digest
def install():
    if pending and verified(*pending):
        subprocess.Popen([str(pending[0]),'/NORESTART'],cwd=pending[0].parent)
        return True
    return False
def check():
    global pending
    pending=None
    from urllib.error import HTTPError
    with get(base) as r:
        if json.load(r)['id']!=1319036006:raise ValueError()
    try:
        with get(base+'/releases/latest') as r:j=json.load(r)
    except HTTPError as e:
        if e.code==404:return 'No published releases yet'
        raise
    v=j['tag_name'].removeprefix('v')
    if number(v)<=number(version):return 'Up to date'
    asset=next(x for x in j['assets'] if x['name']=='Waqt-Setup.exe')
    url='https://github.com/shirroow/Waqt/releases/download/'+j['tag_name']+'/Waqt-Setup.exe'
    if asset['browser_download_url']!=url or not asset.get('digest'):raise ValueError()
    store.mkdir(parents=True,exist_ok=True)
    path=store/('Waqt-'+v+'.exe')
    digest=asset['digest']
    if not path.exists() or not verified(path,digest):
        with tempfile.TemporaryDirectory(dir=store) as tmp:
            f=Path(tmp)/'Waqt-Setup.exe'
            with get(url) as r,f.open('wb') as out:
                while chunk:=r.read(1024*1024):
                    out.write(chunk)
                    if out.tell()>180000000:raise ValueError()
            if not verified(f,digest):raise ValueError('Checksum mismatch')
            f.replace(path)
    pending=(path,digest)
    return 'Update ready • install from Settings'

